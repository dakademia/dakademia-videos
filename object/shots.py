"""8.8 sticky notes: every move is taken from the words of timing.json (T.at / T.end), never typed as a number.
Wall: y = 0, notes stand on it at y = NY. Upright note = euler (90 deg, 0, 0); a note lying on the pad or the shelf = euler (0, 0, 0).
Layout on the wall (x, z): the square at the top (ZS), the blue row (ZB), the yellow row (ZY); the shelf top is at SH."""
import math

import numpy as np
from object_kit.core import clamp, ease, euler, go, hop, keys, orbit

HP = math.pi / 2
NY, ZS, ZB, ZY, SH = -.02, 7.6, 3.0, -2.0, -6.0
HID = (0., 0., -60., 0., 0., 0.)
BX = lambda k: 1.5 * k                      # blue note k in its row
YX = lambda j: 1.12 * (j - 4.5)             # yellow note j in its row
PAD_B, PAD_Y = (-4.7, -1.1), (4.7, -1.1)    # x, y of the two pads
PAD_TOP = SH + 1.2 + .016
PLANE = {'o': [0, -.03, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
out_ = lambda u: 1 - (1 - clamp(u)) ** 3
fall_ = lambda u: clamp(u) ** 2
rad = math.radians


# ------------------------------------------------------------------ one rigid note: states are (x, y, z, rx, ry, rz)
def wall(x, z, tw=0.):
    return (x, NY, z, HP, tw, 0.)


def lying(x, y, rz=0., top=SH):
    return (x, y, top + .016, 0., 0., rz)


def eul(R):
    return math.atan2(R[2, 1], R[2, 2]), -math.asin(max(-1., min(1., R[2, 0]))), math.atan2(R[1, 0], R[0, 0])


def rot(axis, a):
    k = np.asarray(axis, float)
    k = k / np.linalg.norm(k)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * (K @ K)


def hinge_state(st, P, axis, a):
    """The note `st` turned by angle a about the line through its local point P with the world direction `axis`."""
    R, c = euler(*st[3:]), np.array(st[:3])
    p = c + R @ np.array(P)
    Q = rot(axis, a)
    c2 = p + Q @ (c - p)
    return (*[float(v) for v in c2], *eul(Q @ R))


def corner_hinge(sx, sz):
    """Local point and world axis that lift the outer corner (sx, sz) of an upright note toward the camera."""
    P = (-sx * .5, -sz * .5, 0.)                       # the note stays stuck at the opposite corner, so that nothing goes into the wall
    ax = np.array([sx, 0., -sz])
    p = np.array([sx * .5, 0., sz * .5])
    if np.cross(ax, p)[1] > 0:
        ax = -ax
    return P, ax


class Track:
    """A note over time: a list of moves one after the other. Between moves it stands where the last one left it."""

    def __init__(s, s0=HID):
        s.s0, s.cur, s.segs, s.end, s.hops, s.ev = tuple(s0), tuple(s0), [], -1e9, [], []

    def _put(s, ta, tb, fn, end, ev=None):
        if ta < s.end - 1e-6:
            raise ValueError(f'a move at {ta:.2f} s starts before the last one ended at {s.end:.2f} s')
        s.segs.append((ta, tb, fn))
        s.cur, s.end = tuple(end), tb
        if ev:
            s.ev.append((ev, ta, tb, tuple(end)))

    def jump(s, t, B):
        s._put(t, t, lambda u, B=B: B, B)

    def to(s, ta, dur, B, f=ease, lift=0., ly=0., ev='move'):
        A = tuple(s.cur)

        def fn(u):
            k = f(u)
            p = [a + (b - a) * k for a, b in zip(A, B)]
            arc = math.sin(math.pi * clamp(k))
            return (p[0], p[1] - ly * arc, p[2] + lift * arc, *p[3:])
        s._put(ta, ta + dur, fn, B, ev)

    def hinge(s, keys, P, axis, f=ease, ev='peel'):
        """keys = [(time, angle in degrees), ...]: the note from where it stands now, turned about P / axis."""
        A = tuple(s.cur)
        for (t0, a0), (t1, a1) in zip(keys, keys[1:]):
            s._put(t0, t1, lambda u, a0=a0, a1=a1: hinge_state(A, P, axis, rad(a0 + (a1 - a0) * f(u))), hinge_state(A, P, axis, rad(a1)),
                   ev if (t0, a0) == keys[0] else None)

    def at(s, t):
        st = s.s0
        for ta, tb, fn in s.segs:
            if t < ta:
                break
            st = fn(1. if tb <= ta else clamp((t - ta) / (tb - ta)))
            if t < tb:
                break
        return st

    # ---- things that happen to a note on the wall
    def emerge(s, t0, pad, dest, dur=.5):
        """A note comes off the top of its pad and flies to `dest`."""
        s.jump(t0, lying(*pad, top=PAD_TOP - .016))
        s.to(t0, dur, dest, lift=2.2, ly=1.3, ev='fly')

    def fall(s, t0, land, peel=.2, g=46., half=.5, ev='fall'):
        """The note peels off at its top edge (bottom toward the camera) and falls to `land`. land[2] <= -20 means: out of the picture."""
        P, ax = (0., half, 0.), (1., 0., 0.)
        s.hinge([(t0, 0.), (t0 + peel, -34.)], P, ax, ev='peel')
        dz = s.cur[2] - land[2]
        dur = max(.34, min(1.1, math.sqrt(2 * max(dz, 1.) / g)))
        s.to(t0 + peel, dur, land, f=fall_, ev=ev)
        if land[2] <= -20:
            s.jump(t0 + peel + dur, HID)
        else:
            s.hops.append((t0 + peel + dur, .26, .16))
        return t0 + peel + dur


# ------------------------------------------------------------------ the whole cast
def tracks(T):
    w, e, D = T.at, T.end, T.D
    tr = {}
    closed = lambda sx, sz: wall(.52 * sx, ZS + .52 * sz)
    opened = lambda sx, sz: wall(1.04 * sx, ZS + 1.04 * sz)
    quad = {'tl': (-1, 1), 'tr': (1, 1), 'bl': (-1, -1), 'br': (1, -1)}
    # ---------------- the square: four notes
    hook = {'tr': [(0., 14), (.45, 30), (.65, 23), (.95, 36), (1.15, 30), (1.6, 44)],
            'tl': [(.25, 0), (.7, 24), (.9, 16), (1.3, 30), (1.6, 34)],
            'br': [(.45, 0), (.9, 22), (1.1, 14), (1.5, 30)],
            'bl': [(.65, 0), (1.1, 20), (1.3, 12), (1.6, 28)]}
    for i, (n, (sx, sz)) in enumerate(quad.items()):
        P, ax = corner_hinge(sx, sz)
        base = closed(sx, sz)
        t = Track(hinge_state(base, P, ax, rad(14)) if n == 'tr' else base)
        t.cur = base if n == 'tr' else base                       # the hinge is measured from the flat note
        t.hinge(hook[n], P, ax)
        t.to(1.84 + .13 * i, .95, opened(sx, sz), ly=.7, ev='fly')                              # q: each one to the corner of a bigger square
        t.to(5.25 + .10 * i, .75, closed(sx, sz), ly=.5, ev='fly')                               # side: back to two by two
        for k, a in enumerate((w('side', 6), w('trap', 10))):                                    # four: each one hops, one after the other
            t.hops.append((a + .13 * [0, 1, 3, 2][i], .30, .24))
        t.to(w('proof', 2) + .09 * i, .62, opened(sx, sz), ly=.5, ev='fly')           # proof: the square opens up to three by three
        t.to(w('proof', 13) + .12 * [0, 1, 3, 2][i] + .5, .7, closed(sx, sz), ly=.5, ev='fly')   # and back to four
        if n == 'br':                                                                            # three: only three notes, and a corner stays empty
            t.to(w('three', 0) + .1, .8, wall(2.45, ZS - .55, .22), ly=.7, ev='fly')
            t.to(w('cod', 0) - .62, .7, closed(sx, sz), ly=.7, ev='fly')
        t.to(w('ask', 0) + .05 + .08 * i, .75, opened(sx, sz), ly=.5, ev='fly')                  # ask: open, and close again: frame 0
        t.to(89.05 + .10 * i, .7, closed(sx, sz), ly=.5, ev='fly')
        if n == 'tr':
            t.hinge([(89.9, 0.), (90.4, 14)], P, ax)
        tr[n] = t
    # ---------------- five more notes make three by three (they come in from the edges of the close picture)
    ex = {'ew': ((-4.3, NY - .3, ZS, HP, 0., 0.), wall(-1.04, ZS), 31.35), 'ee': ((4.3, NY - .3, ZS, HP, 0., 0.), wall(1.04, ZS), 31.5),
          'ec': ((0., NY - .3, ZS + 5.4, HP, 0., 0.), wall(0., ZS), 31.65), 'en': ((0., NY - .3, ZS + 5.4, HP, 0., 0.), wall(0., ZS + 1.04), 31.8),
          'es': ((0., NY - .3, ZS - 5.4, HP, 0., 0.), wall(0., ZS - 1.04), 31.92)}
    for i, (n, (a, b, t0)) in enumerate(ex.items()):
        t = Track()
        t.jump(t0 - .02, a)
        t.to(t0, .36, b, f=out_, ev='knock')
        t.fall(w('proof', 11) + .12 * [2, 1, 3, 4, 0][i] + .1, (b[0] + [.3, -.2, .1, .4, -.3][i], -3.2, -24., -.5, .2, .3 * (i - 2)))
        tr[n] = t
    # ---------------- blue notes
    t = Track()                                                  # 2: knocks in from the left and stays beside the square, then joins the row
    t.jump(w('side', 3) - .3, (-6.2, NY - .5, ZS + .5, HP - .3, .5, 0.))
    t.to(w('side', 3) - .25, .55, wall(-1.66, ZS), f=out_, ev='knock')
    t.hops.append((w('trap', 7), .32, .22))
    t.to(w('dom', 10) - .25, .6, wall(BX(2), ZB), lift=.4, ly=1.0, ev='fly')
    tr['b2'] = t
    m2 = Track()                                                 # -2: knocks in from the right, falls to the shelf, comes back for the row
    m2.jump(w('trap', 11) - .05, (6.2, NY - .5, ZS + .5, HP - .3, -.5, 0.))
    m2.to(w('trap', 11), .55, wall(1.66, ZS), f=out_, ev='knock')
    AX = (1., 0., 0.)
    m2.hinge([(w('but', 4), 0.), (w('but', 4) + .08, -8), (w('but', 4) + .16, -2), (w('but', 4) + .26, -12), (w('but', 4) + .36, -26)], (0., .4, 0.), AX)
    m2.to(w('but', 4) + .36, .78, lying(1.2, -1.0, .5), f=fall_, ev='fall')
    m2.hops.append((w('but', 4) + 1.14, .26, .16))
    m2.to(w('neg', 5) - .16, .55, wall(BX(-2), ZB), lift=2.0, ly=1.4, ev='fly')
    tr['b-2'] = m2
    for k, rest in ((-3, (-1.0, -1.3, -.4)), (-2, (.3, -.7, .3)), (-1, (1.5, -1.4, -.7))):
        t = tr.get(f'b{k}') or Track()
        if k != -2:
            t.emerge(w('neg', 5) - .41 + (.0 if k == -3 else .5), PAD_B, wall(BX(k), ZB))
        t.fall(e('msg') + .08 + .13 * (k + 3), lying(rest[0], rest[1], rest[2]), half=.55)
        t.to(w('recap', 5) - .1 + .12 * (k + 3), .5, wall(BX(k), ZB), lift=2.0, ly=1.4, ev='fly')
        t.fall(90.05 + .05 * (k + 3), (BX(k) + .3, -3.2, -24., -.5, .2, .4), peel=.12, g=90., half=.55)
        tr[f'b{k}'] = t
    for k in (0, 1, 3):
        t = Track()
        t.emerge(w('dom', 8 + (k if k < 3 else 3)) - .33 - (.05 if k == 3 else 0), PAD_B, wall(BX(k), ZB))
        tr[f'b{k}'] = t
    for k in (0, 1, 2, 3):
        t = tr[f'b{k}']
        t.fall(w('recap', 10) + .12 * (3 - k), (BX(k) + .3, -3.2, -24., -.5, .2, -.3), peel=.18, g=90., half=.55)
    # ---------------- yellow notes
    for j in range(10):
        tr[f'y{j}'] = Track()
    for i, j in enumerate((0, 1, 4, 9)):
        tr[f'y{j}'].emerge(w('func', 0) - .22 + .12 * i, PAD_Y, wall(YX(j), ZY))
    for i, j in enumerate((2, 3, 5, 6, 7, 8)):
        tr[f'y{j}'].emerge(w('range', 9) - .2 + .2 * i, PAD_Y, wall(YX(j), ZY))
    for i, j in enumerate((0, 1, 4, 9)):                           # inj: each result hops, one after the other
        tr[f'y{j}'].hops += [(w('inj', 4) + .22 * i, .3, .3), (w('onto', 1) + .12 * (j + 1), .3, .28), (w('cod', 5 + i), .3, .3)]
    tr['y3'].hops += [(w('three', 5), .34, .5), (w('three', 7), .34, .5)]
    for i, j in enumerate((2, 3, 5, 6, 7, 8)):
        tr[f'y{j}'].fall(w('cod', 2) + .1 * i, (YX(j) + .2, -3.2, -24., -.5, .2, .3 * (i - 2)), peel=.18, g=90.)
    for i, j in enumerate((2, 3)):
        tr[f'y{j}'].emerge(w('recap', 6) - .3 + .2 * i, PAD_Y, wall(YX(j), ZY))
    for i, j in enumerate((0, 1, 2, 3, 4, 9)):
        tr[f'y{j}'].fall(90.15 + .05 * i, (YX(j) + .3, -3.2, -24., -.5, .2, .3), peel=.12, g=90.)
    for n, t in tr.items():
        t.segs.sort(key=lambda s: s[0])
    return tr


_cache = {}


def cast(T):
    if id(T) not in _cache:
        _cache.clear()
        _cache[id(T)] = tracks(T)
    return _cache[id(T)]


# ------------------------------------------------------------------ camera: (x, y, z of what it looks at, distance, degrees aside, degrees up, f-stop)
A_ = (0., 0., ZS, 7.19, -4., 3., 5.6)
C_ = (0., 0., ZS - .2, 15.2, -14., 6., 6.3)
L_ = (1.0, -1.0, -4.6, 12., 24., 5., 6.3)
W_ = (0., 0., 0., 39.2, 0., 12., 9.)
C2a, C2b = (0., 0., ZS, 10.7, 12., 4., 6.3), (0., 0., ZS, 10.7, 6., 4., 6.3)


def Wd(t, T):
    """The wide shot drifts a little, slowly, where nothing else would change in the picture."""
    az = keys(t, [(18.7, 0.), (36.0, 0.), (41.6, 2.4), (75.0, 2.4), (80.0, 0.), (99., 0.)], ease)
    return (*W_[:4], az, *W_[5:])


def camera(t, T):
    cuts = (T.at('but', 6) + .03, T.at('proof', 0), T.at('proof', 7) - .05)
    if t < cuts[0]:
        c = go(t, T.at('q', 0) + .55, T.at('q', 0) + 2.05, A_, C_)
    elif t < T.at('dom', 0) + .05:
        c = L_
    elif t < cuts[1]:
        c = go(t, T.at('dom', 0) + .05, T.at('dom', 0) + 1.15, L_, W_)
    elif t < cuts[2]:
        c = go(t, cuts[1], cuts[2], C2a, C2b)
    elif t < T.at('ask', 3) + .3:
        c = Wd(t, T)
    else:
        c = go(t, T.at('ask', 3) + .3, T.at('ask', 3) + 1.5, Wd(t, T), A_)
    return c


def cuts(T):
    return [T.at('but', 6) + .03, T.at('proof', 0), T.at('proof', 7) - .05]


def pose(t, T):
    obj = {}
    for name, tk in cast(T).items():
        st = tk.at(t)
        if st == HID:
            continue
        lift = sum(hop(t, a, d, h) for a, d, h in tk.hops)
        obj[name] = (st[0], st[1], st[2] + lift, st[3], st[4], st[5])
    c = camera(t, T)
    ctr = c[:3]
    return {'objects': obj, 'cam': {'loc': orbit(ctr, c[3], c[4], c[5]), 'to': ctr, 'lens': 50, 'fstop': c[6], 'focus': ctr}}


# ------------------------------------------------------------------ chalk
def writing(T):
    w, e, D = T.at, T.end, T.D
    P = dict(plane=PLANE, col='cream')
    st = lambda pts, a, b, wr, wd=.06, **k: dict(stroke=pts, a=a, b=b, write=wr, w=wd, chalk=True, plane=PLANE, col=k.pop('col', 'cream'), **k)
    tx = lambda text, a, b, wr, size, pos, **k: dict(text=text, a=a, b=b, write=wr, size=size, pos=pos, **P, **k)
    line = lambda xb, xy, a, b, col='cream', wd=.09, wr=.35: st([(xb, ZB - .66), (xy, ZY + .65)], a, b, wr, wd, col=col)
    R = w('recap', 0)
    CUT1, CUT2, CUT3 = cuts(T)[0], cuts(T)[1], cuts(T)[2]
    scr = lambda text, a, b, wr: dict(text=text, a=a, b=b, write=wr, size=84, screen=(540, 1440), col='cream', fade=.15)
    o = [scr('יש פה מלכודת', -1., e('hook') + .2, 0.),
         scr('יש פה מלכודת', D - .5, D + 1., .35),
         st([(-1.065, ZS - 1.0), (-1.065, ZS + 1.0)], w('side', 0) + .1, CUT1, .5, .045),
         tx('אפשר', w('trap', 2), CUT1, .5, .42, (0, ZS - 2.05)),
         st([(-.78, ZS - 1.72), (.78, ZS - 2.0)], w('but', 1), CUT1, .3, .075, col='#ff5a45'),
         tx('תחום', w('dom', 1), e('recap'), .5, .8, (-3.6, 4.0)),
         line(BX(0), YX(0), w('func', 2), R), line(BX(1), YX(1), w('func', 3), R),
         line(BX(2), YX(4), w('func', 4), R), line(BX(3), YX(9), w('func', 6), R),
         tx('x', w('func', 11), w('three', 0), .5, 1.0, (3.75, 7.2)),
         st(two(4.05, 7.2 + .42, .55), w('func', 11) + .3, w('three', 0), .4, .07),
         line(BX(2), YX(4), w('proof', 7), e('proof') + .1, wd=.2, wr=.3),
         tx('חח”ע', w('inj', 10), w('onto', 1), .6, .85, (3.2, 5.3)),
         line(BX(-2), YX(4), w('neg', 10), e('msg') + .05, wr=.4),
         line(BX(-1), YX(1), w('neg', 12), e('msg') + .05, col='#7d878c', wr=.4),
         line(BX(-3), YX(9), w('neg', 14), e('msg') + .05, col='#7d878c', wr=.5),
         tx('לא', w('neg', 19), e('msg') + .05, .3, .9, (4.95, 5.3)),
         st([(-5.0, 2.2), (5.0, 2.2)], w('msg', 3), w('range', 0) - .15, .55, .13),
         st([(-4.7, 3.82), (-2.5, 3.82)], w('msg', 3) + .1, w('range', 0) - .15, .4, .1),
         tx('טווח', w('range', 6), e('recap'), .5, .8, (-3.6, -3.7)),
         tx('על?', w('onto', 10), w('recap', 9), .4, .9, (-3.6, 5.3)),
         tx('לא', w('three', 9), w('cod', 11), .3, .9, (-2.1, 5.3)),
         tx('חח”ע?', R, w('ask', 3) + .25, .5, .85, (3.15, 5.3)),
         tx('לא', w('recap', 5) + .15, w('recap', 9), .3, .9, (5.0, 5.3)),
         tx('לא', w('recap', 6) + .3, w('recap', 9), .3, .9, (-2.1, 5.3))]
    return gap(o, CUT2, CUT3)


def two(x, z, h):
    """A hand-drawn small 2 (the superscript of x): the kit's fonts have no superscript two."""
    c, r = (x + .19 * h / .56, z + .36 * h / .56), .18 * h / .56
    arc = [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in range(165, -45, -15)]
    return arc + [(x, z), (x + .4 * h / .56, z)]


def gap(items, a, b):
    """Writing that is up while the camera is in the close shot (a to b) and is not in that picture: it goes at the cut and is back at the cut."""
    out = []
    for i in items:
        if i['a'] < a < i['b'] and i['b'] > b - .01:
            out.append({**i, 'b': a, 'write': min(i['write'], max(0., a - i['a']))})
            out.append({**i, 'a': b, 'write': 0.})
        elif a <= i['a'] < b:
            out.append({**i, 'a': b, 'write': 0.} if i['b'] > b else i)
        else:
            out.append(i)
    return out


def solids(T):
    return {}


def sounds(T):
    out = []
    for name, tk in cast(T).items():
        for kind, ta, tb, end in tk.ev:
            x = max(-.7, min(.7, end[0] / 6))
            if kind == 'peel':
                out.append(dict(kind='paper', t=ta, len=.28, gain=.16, pan=x))
            elif kind == 'fly':
                out.append(dict(kind='paper', t=ta, len=min(.5, tb - ta), gain=.13, pan=x))
                out.append(dict(kind='knock', t=tb - .04, gain=.22, pan=x, pitch=1.9))
            elif kind == 'knock':
                out.append(dict(kind='knock', t=tb - .04, gain=.3, pan=x, pitch=1.7))
            elif kind == 'fall':
                out.append(dict(kind='air', t=ta, len=max(.3, tb - ta), gain=.09, pan=x))
                if end[2] > -20:
                    out.append(dict(kind='thump', t=tb - .03, gain=.3, pan=x, pitch=1.4))
        out += [dict(kind='tick', t=a + .27 * d / .3, gain=.14, pan=max(-.7, min(.7, tk.at(a)[0] / 6)), pitch=1.8) for a, d, h in tk.hops]
    for i in writing(T):
        if i['a'] >= 0 and i['write'] > .05:
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.12))
    out.append(dict(kind='pencil', t=T.D - .55, len=.35, gain=.12))
    return [s for s in out if 0 <= s['t'] <= T.D]
