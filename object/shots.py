"""7.1 equivalence relation: a tower of notebooks. Dan (blue) on top, Noa's blue and mustard tied together, Omer (mustard) below.
Pulling Noa out lets Dan's blue fall on Omer's mustard: no direct step. The same pull on grey notebooks (equality), wooden
triangles (congruence) and piles of thin notebooks (same remainder) always lands the top on a matching bottom.
Every time comes from the words (T.at / T.end)."""
import math

import re

import numpy as np

from object_kit import core as _core
from object_kit.core import clamp, ease, go, hop, keys, orbit, soft

# the kit draws the Hebrew quotation marks ״ (gershayim) from the maths font, which has no such glyph: they come out as empty boxes.
# Treat them as Hebrew letters so that the Hebrew font draws them.
_core.HEB = re.compile(r'[\u05d0-\u05ea\u05f3\u05f4]')

SX, SY, SZ = 3.4, 2.3, .62
TX, TY, TZ = 1.3, .98, .15
GAP = .012
PH = 5 * TZ + 4 * GAP                      # a pack of five thin notebooks
STEP = TZ + GAP
TH = .22                                   # a wooden triangle
TILT = math.radians(8)
BY, BH = 2.6, 6.4
SIT = {'omer': .31, 'noam': .94, 'noab': 1.56, 'dan': 2.20}          # the tower: centres of the notebooks
FALL = {'dan': .93}                        # Dan on Omer
OFF = 9.0

# ------------------------------------------------------------------ the slate, the notebooks' spines, the table
BN = (0., -math.cos(TILT), math.sin(TILT))
BV = (0., math.sin(TILT), math.cos(TILT))
BO = (0., BY + .055 * BN[1], BH / 2 + .055 * BN[2])
BOARD = {'o': list(BO), 'u': [1, 0, 0], 'v': list(BV)}
DIAG = {'o': [0, -SY / 2 - .06, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}          # in front of the spines of the tower, x and z
TABLE = {'o': [0, 0, .012], 'u': [1, 0, 0], 'v': [0, 1, 0]}
CREAM, DIM = '#FFFFFF', '#FFFFFF'
BLUE, MUST, RED = '#9CC2F5', '#F0C04A', '#E5483C'


def label(name, x=-.75, dz=0.):
    return {'o': [x, -SY / 2 - .016 - .015, dz], 'u': [1, 0, 0], 'v': [0, 0, 1], 'on': name}


# ------------------------------------------------------------------ cameras: look at (x, y, z), distance, degrees aside, degrees up
def cam(to, r, az, el):
    return (*to, r, az, el)


W = cam((0., .3, 1.85), 13.6, 0., 15.)              # front, wide: frame 0
B = cam((-.15, .2, 1.2), 11., 17., 7.)               # low and close: the pull
H = cam((0., .4, 1.95), 14.4, 0., 17.)              # higher: the board
Q = cam((0., .2, 1.3), 12.6, 3., 17.)               # linen notebooks
TY0 = -2.7                                           # the triangles lie here: the slate stays out of the picture
TP = cam((0., TY0, .1), 12.2, 0., 83.)               # from above: triangles
D3 = cam((0., -.2, .45), 12.8, 10., 44.)            # three quarters: piles
D4 = cam((0., -.4, .35), 14.2, 6., 50.)             # pulled back: three piles


def cam_pose(t, T):
    w, e = T.at, T.end
    c = W
    c = go(t, w('but', 0) - .75, w('but', 0) + .45, c, B, soft)
    c = go(t, w('steps', 0) - .15, w('steps', 0) + 1.4, c, W, soft)
    c = go(t, w('three', 0) - .1, w('three', 0) + 1.5, c, H, soft)
    c = go(t, w('answer', 17) + .15, w('eq', 0) + .35, c, Q, soft)
    if t >= cut_time(T):
        c = TP
    c = go(t, w('cong', 17) + .3, w('rem', 0) + .5, c, D3, soft)
    c = go(t, w('why', 6) - .3, w('why', 8) + .9, c, D4, soft)
    c = go(t, w('why', 18) + .2, w('comments', 3) + .4, c, W, soft)
    return c


def cut_time(T):
    return round((T.at('cong', 0) - .08) * 24) / 24 - 1e-4


def cuts(T):
    return [cut_time(T)]


# ------------------------------------------------------------------ one thing that is moved: moves = [(time, seconds, (x, y, z), lift, easing)]
def run(t, start, moves):
    p = tuple(start)
    last = -1e9
    for m in moves:
        a, d, q = m[0], m[1], m[2]
        lift = m[3] if len(m) > 3 else 0.
        f = m[4] if len(m) > 4 else ease
        if a < last - 1e-6:
            raise ValueError(f'the move at {a:.2f} s starts before the last one ended at {last:.2f} s')
        last = a + d
        if t >= a:
            u = clamp((t - a) / d)
            p = tuple(x + (y - x) * f(u) for x, y in zip(p, q))
            if lift and 0 < u < 1:
                p = p[0], p[1], p[2] + lift * math.sin(math.pi * ease(u))
    return p


def drop(x):
    """A fall: slow at first, fast at the end."""
    return clamp(x) ** 2


def spin(t, a, d, r0, r1=0.):
    return go(t, a, a + d, r0, r1, soft)


class Thing:
    def __init__(self, start, moves, hops=(), rot=None, show=None, spin_=(), lift=None):
        self.start, self.moves, self.hops, self.rot, self.show, self.spin, self.lift = start, moves, hops, rot, show, spin_, lift

    def at(self, t):
        if self.show and not any(a <= t < b for a, b in self.show):
            return None
        x, y, z = run(t, self.start, self.moves)
        z += self.lift(t) if self.lift else sum(hop(t, a, .30, h) for a, h in self.hops)
        r = self.rot(t) if self.rot else (0., 0., 0.)
        return (x, y, z, *r)


def scene(T):
    w, e, D = T.at, T.end, T.D
    X0 = (0., 0., 0.)
    # ---------------------------------------------------------------- the tower
    out_a = e('answer') + .05                                            # the tower slides out in the pause
    gone = out_a + .66
    back = w('comments', 0) - .1                                         # and is built again, while the piles leave
    show_t = [(-1, gone), (back - .6, D + 1)]
    pull = w('but', 3) - .12
    come = w('steps', 0) + .2
    ng = lambda z: [(.30, .5, (.9, 0, z)), (.95, .55, (0, 0, z)),
                    (pull, .62, (OFF, 0, z)), (come, .9, (0, 0, z)),
                    (out_a + .0, .6, (OFF, 0, z)), (gone + .05, .02, (OFF, 0, z + 1.2)),
                    ]
    hopsN = {'dan': [(w('who', 0), .2), (w('rel', 3) - .05, .16)],
             'noab': [(w('who', 1) + .02, .2), (w('rel', 3) - .05, .16)],
             'noam': [(w('who', 4), .2), (w('rel', 5) - .02, .16)],
             'omer': [(w('who', 5) - .02, .2), (w('rel', 5) - .02, .16)]}
    for t0 in (w('self', 2),):                                           # a small wave runs through the tower, top to bottom
        for k, n in enumerate(('dan', 'noab', 'noam', 'omer')):
            hopsN[n].append((t0 + .12 * k, .14))
    # a notebook that is lifted carries everything above it; Noa's two are tied, so they go up together with the band
    Hf = {n: (lambda t, L=L: sum(hop(t, a, .30, h) for a, h in L)) for n, L in hopsN.items()}
    lift_noa = lambda t: max(Hf['omer'](t), Hf['noab'](t), Hf['noam'](t))
    lift_dan = lambda t: max(lift_noa(t), Hf['dan'](t))
    things = {}
    for n in ('noab', 'noam'):
        z = SIT[n]
        mv = ng(z)
        if n == 'noam':
            mv += [(back + .4, .75, (0, 0, z), .55)]
        else:
            mv += [(back + .95, .75, (0, 0, z), .55)]
        # the entry comes from the left edge: the move before it ends at (-OFF, ., z + 1.2)
        things[n] = Thing((0, 0, z), mv, hopsN[n], show=show_t, lift=lift_noa)
    mv = ng(1.25)
    mv += [(back + .95, .75, (0, 0, 1.25), .55)]
    things['band'] = Thing((0, 0, 1.25), mv, [], show=show_t, lift=lift_noa)
    things['omer'] = Thing((0, 0, SIT['omer']), [(out_a, .6, (OFF, 0, SIT['omer'])), (gone + .05, .02, (OFF, 0, SIT['omer'] + 1.2)),
                                                 (back - .05, .7, (0, 0, SIT['omer']), 0)], hopsN['omer'], show=show_t, lift=Hf['omer'])
    fall_a = pull + .48
    lift_a = w('steps', 0)
    land_a = lift_a + 0.95
    dm = [(pull + .0, .01, (0, 0, SIT['dan'])),
          (fall_a, .32, (0, 0, FALL['dan']), 0, drop),
          (lift_a, .5, (0, 0, 2.78), 0, ease),
          (land_a, .38, (0, 0, SIT['dan']), 0, ease),
          (out_a, .6, (OFF, 0, SIT['dan'])), (gone + .05, .02, (OFF, 0, SIT['dan'] + 1.2)),
          (back + 1.5, .75, (0, 0, SIT['dan']), .55)]

    def dan_rot(t):
        wob = keys(t, [(0, 0.), (.3, 0.), (.75, -.05), (1.1, .035), (1.5, -.015), (2.0, 0.)])
        shake = hop(t, fall_a + .3, .25, .03) * 0
        return (0., 0., wob + (.0 if t > 2.0 else 0.))

    class Dan(Thing):
        def at(self, t):
            r = super().at(t)
            if r is None:
                return None
            x, y, z, rx, ry, rz = r
            if t < 2.05:
                x += keys(t, [(0, 0.), (.3, 0.), (.75, .26), (1.1, .1), (1.5, .17), (2.0, 0.)])
            if fall_a + .3 <= t < fall_a + .9:
                u = t - fall_a - .3
                z += .03 * math.exp(-u * 9) * abs(math.sin(u * 22))
            return x, y, z, rx, ry, rz

    things['dan'] = Dan((0, 0, SIT['dan']), dm, hopsN['dan'], rot=dan_rot, show=show_t, lift=lift_dan)

    # ---------------------------------------------------------------- grey linen notebooks: equality
    lin = lambda a, d, z, lift=0.: (a, d, (0, 0, z), lift)
    c0 = e('answer') + .1
    pb = w('eq', 6) - .0
    fa = w('eq', 9) - .26
    vis = [(c0 - .05, cut_time(T))]
    things['lc'] = Thing((-5.4, 0, .31), [(c0, .6, (0, 0, .31))], [], show=vis)
    things['lb'] = Thing((-OFF, 0, 1.6), [(c0 + .55, .55, (0, 0, .93), .45), (pb, .6, (OFF, 0, .93))], [], show=vis)
    things['la'] = Thing((-OFF, 0, 2.6), [(w('eq', 3) + .02, .55, (0, 0, 1.55), .5), (fa, .3, (0, 0, .93), 0, drop)], [], show=vis)

    # ---------------------------------------------------------------- wooden triangles: congruence (from above)
    tv = [(cut_time(T), e('cong') + .35 + .9)]
    TZ0 = TH / 2
    ct = cut_time(T) + .02
    t_exit = e('cong') + .35
    tx = Thing((-3.6, TY0, TZ0), [(ct, .65, (0, TY0, TZ0)), (t_exit, .8, (0, TY0 - 12, TZ0))], [], show=tv)
    m_in = w('cong', 3) - .68
    m_out = w('cong', 11) - .1
    tm = Thing((OFF, TY0 + 1.6, 1.0), [(m_in, .8, (0, TY0, TZ0 + TH), 0, ease), (w('cong', 9) + .02, .22, (.55, TY0, TZ0 + TH), 0, ease),
                                       (w('cong', 10) + .14, .2, (0, TY0, TZ0 + TH), 0, ease),
                                       (m_out, 1.0, (4.8, TY0, TZ0 + TH))], [],
               rot=lambda t: (0., 0., spin(t, m_in, .8, 1.1)), show=tv)
    a_in = w('cong', 6) - .55
    ta = Thing((-OFF, TY0 - 1.4, 1.5), [(a_in, .8, (0, TY0, TZ0 + 2 * TH), 0, ease), (w('cong', 11) - .55, .35, (0, TY0, 1.15), 0, ease),
                                        (w('cong', 16) - .1, .34, (0, TY0, TZ0 + TH), 0, drop),
                                        (t_exit, .8, (0, TY0 - 12, TZ0 + TH))], [],
               rot=lambda t: (0., 0., spin(t, a_in, .8, -.9)), show=tv)
    things['tx'], things['tm'], things['ta'] = tx, tm, ta

    # ---------------------------------------------------------------- thin notebooks: the same remainder
    XA, XB, XC = -1.1, 1.1, 1.85
    pv = [(w('rem', 0) - .6, e('why') + 1.2)]
    enter_a = w('rem', 0) - .45
    enter_b = enter_a + .15
    a_pull = w('rem', 7) - .5
    b_pull1 = w('rem', 12) - .0
    b_pull2 = b_pull1 + .84
    shift = w('why', 6) - .1
    leave = e('why') + .35
    zA = {'pa': TZ / 2, 'a1': PH + TZ / 2, 'a2': PH + 1.5 * TZ + .004}
    zB = {'pb1': TZ / 2, 'pb2': PH + TZ / 2, 'b1': 2 * PH + TZ / 2, 'b2': 2 * PH + 1.5 * TZ + .004}
    fall1, fall2 = .28, .28

    def drop_to(z0, z1, a, d=.28):
        return (a, d, None, 0, drop), z0, z1

    for n, z in zA.items():
        x0 = (-5.5, 0, z)
        if n == 'pa':
            mv = [(enter_a, .7, (XA, 0, z)), (a_pull, .7, (-OFF, 0, z))]
        else:
            zf = z - PH
            mv = [(enter_a, .7, (XA, 0, z)), (a_pull + .45, .3, (XA, 0, zf), 0, drop),
                  (shift, .6, (-1.85, 0, zf)), (leave - .05, .7, (-OFF, 0, zf))]
        things[n] = Thing(x0, mv if n != 'pa' else mv, [], show=pv if n != 'pa' else [(enter_a - .1, a_pull + .9)])
    for n, z in zB.items():
        x0 = (5.5, 0, z)
        if n == 'pb1':
            mv = [(enter_b, .7, (XB, 0, z)), (b_pull1, .65, (OFF, 0, z))]
            sh = [(enter_b - .1, b_pull1 + .8)]
        elif n == 'pb2':
            z1 = z - PH
            mv = [(enter_b, .7, (XB, 0, z)), (b_pull1 + .5, .28, (XB, 0, z1), 0, drop), (b_pull2, .65, (OFF, 0, z1))]
            sh = [(enter_b - .1, b_pull2 + .8)]
        else:
            z1, z2 = z - PH, z - 2 * PH
            mv = [(enter_b, .7, (XB, 0, z)), (b_pull1 + .5, .28, (XB, 0, z1), 0, drop), (b_pull2 + .42, .28, (XB, 0, z2), 0, drop),
                  (shift, .6, (0, 0, z2)), (leave, .7, (-OFF, 0, z2))]
            sh = pv
        things[n] = Thing(x0, mv, [], show=sh)
    for n, z in (('c1', TZ / 2), ('c2', TZ * 1.5 + .004)):
        things[n] = Thing((OFF, 0, z), [(shift + .15, .8, (XC, 0, z)), (leave + .1, .7, (OFF, 0, z))], [], show=[(shift, leave + .9)])
    return things


_cache = {}


def things(T):
    if id(T) not in _cache:
        _cache.clear()
        _cache[id(T)] = scene(T)
    return _cache[id(T)]


def pose(t, T):
    obj = {}
    for n, th in things(T).items():
        v = th.at(t)
        if v is not None:
            obj[n] = v
    c = cam_pose(t, T)
    to = c[:3]
    return {'objects': obj, 'cam': {'loc': orbit(to, *c[3:]), 'to': to, 'lens': 50, 'fstop': 8., 'focus': (to[0], to[1], to[2] - .3)}}


# ------------------------------------------------------------------ writing
def chalk(text, a, b, pos, size, col=CREAM, write=.45, **k):
    return dict(text=text, a=a, b=b, plane=BOARD, pos=pos, size=size, col=col, write=write, chalk=True, **k)


def line(pts, a, b, col=CREAM, write=.4, w=.042, plane=None, **k):
    return dict(stroke=pts, a=a, b=b, plane=plane or DIAG, col=col, write=write, w=w, chalk=True, **k)


def head(tip, ang, n=.12):
    """Two short strokes of an arrow head at `tip`, as a path through the tip: wing, tip, wing."""
    a1, a2 = ang + math.radians(150), ang - math.radians(150)
    return [(tip[0] + n * math.cos(a1), tip[1] + n * math.sin(a1)), tip, (tip[0] + n * math.cos(a2), tip[1] + n * math.sin(a2))]


def arrow(p, q, n=.17):
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    return [p, q] + head(q, ang, n)


def arc(p, q, bulge, steps=16, base=None):
    """A curve from p to q, pushed sideways by `bulge`."""
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    nrm = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
    return [tuple(p + d * s + nrm * bulge * math.sin(math.pi * s)) for s in np.linspace(0, 1, steps)]


def loop(cx, cz, r=.17):
    """A small loop with an arrow head: leaves the spine at the top, goes round, comes back."""
    ph = np.linspace(math.radians(-60), math.radians(235), 18)
    pts = [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in ph]
    tip = pts[-1]
    ang = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
    return pts + head(tip, ang, .11)


LX, DX1, DX2 = .34, .70, 1.02               # where on the spine: loops, arrow down, arrow up
ZNOA = (SIT['noab'] + SIT['noam']) / 2       # Noa is one person: one strip, one loop, between her two spines


def curve(p, q, bulge, n=.17, steps=20):
    pts = arc(p, q, bulge, steps)
    a2 = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
    return pts + head(pts[-1], a2, n)


def diagram(T):
    """Loops, arrows and the direct arc, on the spines of the tower."""
    w, e, D = T.at, T.end, T.D
    out = []
    zs = {'dan': SIT['dan'] + .02, 'noab': SIT['noab'] + .02, 'noam': SIT['noam'] + .02, 'omer': SIT['omer'] + .02}
    d1 = ((DX1, zs['dan'] - .02), (DX1, zs['noab'] + .04))
    u1 = ((DX2, zs['noab'] + .04), (DX2, zs['dan'] - .02))
    d2 = ((DX1, zs['noam'] - .02), (DX1, zs['omer'] + .04))
    u2 = ((DX2, zs['omer'] + .04), (DX2, zs['noam'] - .02))
    dasharc = arc((1.58, zs['dan'] - .12), (1.58, zs['omer'] + .12), -.18, 40)
    L = {'dan': loop(LX, zs['dan']), 'noa': loop(LX, ZNOA + .02), 'omer': loop(LX, zs['omer'])}
    but_a = w('but', 0) + .1
    end_rule = e('answer') - .07                # the chalk on the tower is gone before the tower moves
    W_ = .055
    # --- the trap: loops (reflexive), arrows back and forth (symmetric), lit on "two"
    for k, t in zip(('dan', 'noa', 'omer'), (w('self', 4), w('self', 4) + .14, w('self', 4) + .28)):
        out.append(line(L[k], t, but_a, CREAM, .4, w=W_, seed=3))
        out.append(line(L[k], w('trap', 5), but_a, '#FFEFA8', .01, w=.08, seed=3, fade=.25))
    for (p, q), t, sd in ((d1, w('mutual', 5), 5), (d2, w('mutual', 5) + .14, 5), (u1, w('mutual', 6), 6), (u2, w('mutual', 6) + .14, 6)):
        out.append(line(arrow(p, q), t, but_a, CREAM, .35, w=W_, seed=sd))
        out.append(line(arrow(p, q), w('trap', 5), but_a, '#FFEFA8', .01, w=.08, seed=sd, fade=.25))
    PU0 = '#FFEFA8'
    for t0 in (w('self', 10), w('mutual', 1)):                                      # the chalk lights up where the wave used to run
        for k in L:
            out.append(line(L[k], t0, t0 + .7, PU0, .0, .08, fade=.2, seed=3))
    for t0 in (w('mutual', 7), w('trap', 1), w('trap', 8)):
        for k in L:
            out.append(line(L[k], t0, t0 + .7, PU0, .0, .08, fade=.2, seed=3))
        for (p, q) in (d1, d2, u1, u2):
            out.append(line(arrow(p, q), t0, t0 + .7, PU0, .0, .08, fade=.2, seed=5))
    # --- the steps: Dan to Noa, Noa to Omer (the two arrows down), then the missing direct arc
    for (p, q), t, sd in ((d1, w('steps', 7) - .25, 5), (d2, w('steps', 11) - .25, 7)):
        out.append(line(arrow(p, q), t, end_rule, CREAM, .4, w=W_, seed=sd))
        out.append(line(arrow(p, q), w('three', 3) + (0 if sd == 5 else .35), w('three', 3) + (0 if sd == 5 else .35) + .8, '#FFEFA8', .01, w=.08, seed=sd, fade=.25))
    out += _dashed(dasharc, w('gap', 3) - .1, end_rule, CREAM, W_)
    out.append(line(dasharc, w('three', 9), w('three', 9) + .8, '#FFEFA8', .01, w=.08, seed=2, fade=.25))
    # --- the rule: loops, back and forth
    for k, t in zip(('dan', 'noa', 'omer'), (w('rule', 4) - .15, w('rule', 4) - .05, w('rule', 4) + .05)):
        out.append(line(L[k], t, end_rule, CREAM, .4, w=W_, seed=3))
    for (p, q), t, sd in ((u1, w('rule', 5) - .2, 6), (u2, w('rule', 5) - .1, 6)):
        out.append(line(arrow(p, q), t, end_rule, CREAM, .3, w=W_, seed=sd))
    # the answer lights each property of the course once more, on its words
    PU = '#FFEFA8'
    pl = lambda pts, a: line(pts, a, a + .8, PU, .0, .08, fade=.2, seed=2)
    for k, key in enumerate(('dan', 'noa', 'omer')):
        out.append(pl(L[key], w('answer', 5) - .1 + .1 * k))
    for k, (p, q) in enumerate((d1, u1, d2, u2)):
        out.append(pl(arrow(p, q), w('answer', 8) - .2 + .1 * k))
    out += _dashed(dasharc, w('answer', 10), w('answer', 10) + .8, PU, .085, stagger=0.)
    return out


def _dashed(pts, a, b, col, w, stagger=.8):
    """The arc as dashes (a dashed line is a missing step), with an arrow head at the end; the last dash is left out so the head stands alone."""
    n = len(pts)
    out = []
    k = cnt = 0
    while k < n - 7:
        seg = pts[k:k + 3]
        out.append(line(seg, a + stagger * cnt / 8, b, col, .08 if stagger else .0, w=w, seed=9 + cnt, fade=.1 if stagger else .2))
        cnt += 1
        k += 4
    ang = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
    out.append(line(head(pts[-1], ang, .2), a + stagger, b, col, .1 if stagger else .0, w=w, seed=19, fade=.1 if stagger else .2))
    return out


def writing(T):
    w, e, D = T.at, T.end, T.D
    out = []
    pull = w('but', 3) - .12
    out_a = e('answer') + .05
    # the three names, in ink on paper strips: there from frame 0, Noa's one strip runs across both of her spines
    NOA = label('noab', dz=-.31)
    names = (('dan', 'דן', label('dan'), .34, w('three', 0)), ('omer', 'עומר', label('omer'), .34, w('three', 0)),
             ('noab', 'נועה', NOA, .42, pull + .05))
    for n, text, pl, size, b in names:
        out.append(dict(text=text, a=-1., b=b, plane=pl, pos=(0, -.12 if size > .4 else -.1), size=size, col='ink', write=0.))
    out.append(dict(text='נועה', a=w('steps', 7), b=w('three', 0), plane=NOA, pos=(0, -.12), size=.42, col='ink', write=.3))
    # and again at the end, when the tower is built: the last frame is frame 0
    for n, text, pl, size, k in (('dan', 'דן', label('dan'), .34, 0), ('noab', 'נועה', NOA, .42, 1), ('omer', 'עומר', label('omer'), .34, 2)):
        out.append(dict(text=text, a=e('comments') + .2 + .02 * k, b=D + 1., plane=pl, pos=(0, -.12 if size > .4 else -.1), size=size, col='ink', write=.25))
    # the courses, in chalk, in the colour of the notebooks
    out.append(chalk('בדידה', w('who', 3), w('rel', 0) - .1, (-1.6, 1.0), .62, BLUE))
    out.append(chalk('אינפי', w('who', 7), w('rel', 0) - .1, (1.6, 1.0), .62, MUST))
    out.append(chalk('כן', w('trap', 11), w('steps', 0), (0, .5), .8, CREAM, .4))
    out.append(line([(-.6, .38), (.6, .88)], w('but', 10), w('steps', 0), RED, .3, .09, plane=BOARD, seed=4))
    out += diagram(T)
    # the rule
    out.append(chalk('יחס שקילות', w('rule', 0), out_a, (0, 2.2), .62, CREAM, w('rule', 1) - w('rule', 0) + .3))
    rows = (('רפלקסיבי', 1.5, 1.0, w('rule', 4), .7), ('סימטרי', .7, .78, w('rule', 5), .5), ('טרנזיטיבי', -.1, 1.05, w('rule', 6), .7))
    for k, (txt, sv, wd, t0, wr) in enumerate(rows):
        out.append(chalk(txt, t0, out_a, (0, sv), .5, CREAM, wr))
        out.append(line([(-wd, sv - .36), (wd, sv - .36)], w('rule', 8) + .08 * k, out_a, CREAM, .3, .05, plane=BOARD, seed=8 + k))
    # red: the missing third property of the course, across the dashed arc
    out.append(line([(1.24, 1.07), (1.66, 1.60)], w('answer', 15), e('answer') - .07, RED, .3, .075, plane=DIAG, seed=11))
    # equality: 5 on 5, a = b and b = c, so a = c
    for n, a in (('lc', w('eq', 4) + .1), ('lb', w('eq', 4) + .26), ('la', w('eq', 4) + .42)):
        out.append(dict(text='5', a=a, b=(w('eq', 6) + .05 if n == 'lb' else cut_time(T) - .1), plane={**label(n, 0.), 'o': [0., -SY / 2 - .033, 0]}, pos=(0, -.12), size=.42, col='ink', write=.2))
    out.append(chalk('a = b, b = c ⇒ a = c', w('eq', 5) - .25, w('eq', 10) + .6, (0, .65), .5, CREAM, .9))
    # remainder, on the table in ink
    out.append(dict(text='7', a=w('rem', 0) + .85, b=w('rem', 8) + .1, plane=TABLE, pos=(-1.1, -1.45), size=.6, col='ink', write=.2))
    out.append(dict(text='12', a=w('rem', 0) + .95, b=w('rem', 13) - .1, plane=TABLE, pos=(1.1, -1.45), size=.6, col='ink', write=.2))
    out.append(dict(text='7 = 5 + 2', a=w('rem', 8) + .05, b=w('why', 0) - .4, plane=TABLE, pos=(-.9, -1.35), size=.44, col='ink', write=.5))
    out.append(dict(text='12 = 5 + 5 + 2', a=w('rem', 13) - .05, b=w('why', 0) - .4, plane=TABLE, pos=(.5, -2.0), size=.44, col='ink', write=.7))
    out.append(dict(stroke=curve((-.9, .75), (.9, .75), .4), a=w('rem', 16), b=w('why', 0) + .3, plane=TABLE, col='ink', write=.4, w=.06, seed=2))
    out.append(dict(text='אותה שארית', a=w('why', 4), b=w('why', 18) + .6, plane=TABLE, pos=(0, 1.35), size=.5, col='ink', write=.7))
    ink = dict(plane=TABLE, col='ink', w=.06)
    out.append(dict(stroke=curve((-1.75, -.95), (-.2, -.95), -.5), a=w('why', 9), b=e('why') + .3, write=.45, seed=3, **ink))
    out.append(dict(stroke=curve((.2, -.95), (1.75, -.95), -.5), a=w('why', 14) - .1, b=e('why') + .3, write=.45, seed=4, **ink))
    out.append(dict(stroke=curve((-1.85, -1.15), (1.85, -1.15), -1.7), a=w('why', 17), b=e('why') + .3, write=.9, seed=5, **ink))
    out.append(chalk('״נולד באותו חודש״', w('comments', 2) - .1, D - .75, (0, 1.2), .5, CREAM, 1.2))
    return out


def solids(T):
    return {}


def sounds(T):
    out = []
    TH_ = things(T)
    for n, th in TH_.items():
        p = th.start
        wood = n in ('tx', 'tm', 'ta')
        thin = n in ('pa', 'pb1', 'pb2', 'a1', 'a2', 'b1', 'b2', 'c1', 'c2')
        for m in th.moves:
            a, d, q = m[0], m[1], m[2]
            lift = m[3] if len(m) > 3 else 0.
            f = m[4] if len(m) > 4 else ease
            far = abs(q[0]) > 8 or abs(p[0]) > 8
            pan = max(-.6, min(.6, q[0] / 4))
            down_ = q[2] < p[2] - .05 and abs(q[0] - p[0]) < .05
            if d > .05 and (abs(q[0] - p[0]) > .3) and not lift:
                if not (abs(p[0]) > 8 and abs(q[0]) > 8):
                    out.append(dict(kind='slide', t=a, len=d, gain=.2, pan=pan))
            if (lift or down_) and d > .05 and abs(q[0]) < 8:
                out.append(dict(kind='knock' if wood else 'thump', t=a + d - .05, gain=.3 if not thin else .16, pan=pan, pitch=1.4 if wood or thin else 1.0))
            elif d > .05 and abs(q[0]) < 8 and not down_ and q[2] <= p[2] + .01 and not lift and abs(q[0] - p[0]) > .3:
                out.append(dict(kind='thump', t=a + d - .04, gain=.16, pan=pan, pitch=1.3))
            p = q
        for a, h in th.hops:
            out.append(dict(kind='knock', t=a + .26, gain=.1, pan=0, pitch=1.6))
    for i in writing(T):
        if 0 < i['a'] < T.D - .7 and i.get('write', 0) >= .2:
            out.append(dict(kind='pencil', t=i['a'], len=min(i['write'], 1.0), gain=.1))
    out.append(dict(kind='pencil', t=T.D - .55, len=.35, gain=.1))
    return out
