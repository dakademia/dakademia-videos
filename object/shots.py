"""Chapter 8.3: two fridges, old {1,2} and new {1,2,3}. The boxes move straight sideways from one to the other, at the same height;
the lit empty shelf 3 is the only difference; pulling it out shows that nothing else differs. All times come from the words."""
import math

from object_kit.core import clamp, ease, hop, keys, soft, go, orbit

try:
    from object_kit import ink
except Exception:                                       # the pictures are made without writing
    ink = None

FX = {'o': -1.0, 'n': 1.0}
SLOT = (-.38, .38)
Z = (.34, 1.24, 2.14)
Y0, YOUT = -.05, -1.0
BOXES = ('dan', 'noa', 'omer')
HOME = {'dan': (1, 0), 'noa': (1, 1), 'omer': (2, 0)}       # shelf, slot
WALL = {'o': [0, .69, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
SHELVES = ('o1', 'o2', 'n1', 'n2', 'n3')
FR = 24


def fr(t):
    return round(t * FR) / FR


def spot(f, shelf, slot, y=Y0):
    return (FX[f] + SLOT[slot], y, Z[shelf - 1] + .20)


def bump(u):
    s = lambda x: ease(clamp(x))
    return s(u / .28) * (1 - s((u - .72) / .28))


def path(t, start, segs):
    """One thing moved by hand. seg = (a, d, (x, y, z), kind, lift): 'jump' leaves the shelf to the front, goes across and comes in again."""
    p = start
    for a, d, q, kind, h in segs:
        if t <= a:
            return p
        if t >= a + d:
            p = q
            continue
        u = (t - a) / d
        e = ease(u)
        x, y, z = (p[i] + (q[i] - p[i]) * e for i in range(3))
        if kind == 'jump':
            y += (YOUT - p[1]) * bump(u) + 0
            z += h * math.sin(math.pi * e)
        return x, y, z
    return p


def moves(T):
    w = T.at
    M = {n: [] for n in BOXES}
    at = {n: spot('o', *HOME[n]) for n in BOXES}

    def jump(n, a, f, d=.62, shelf=None, slot=None, lift=.14):
        s, sl = HOME[n]
        to = spot(f, shelf or s, sl if slot is None else slot)
        M[n].append((a, d, to, 'jump', lift))

    def slide(n, a, d, y, f='n'):
        s, sl = HOME[n]
        x, _, z = spot(f, s, sl)
        M[n].append((a, d, (x, y, z), 'slide', 0))

    for n, a in (('noa', .10), ('dan', .36), ('omer', .62)):                     # the hook: old -> new, Noa first
        jump(n, a, 'n')
    jump('dan', w('old', 3) - .56, 'o')                                              # their names, back to the old one
    jump('noa', w('old', 4) - .52, 'o')
    jump('omer', w('old', 11) - .58, 'o')
    for n, a in (('noa', w('g', 4)), ('dan', w('g', 4) + .28), ('omer', w('g', 4) + .56)):   # the same place in the new one
        jump(n, a, 'n')
    for n, a, b in (('dan', w('same', 11), .0), ('noa', w('same', 11) + .2, .0), ('omer', w('same', 11) + .42, .0)):   # there and back
        jump(n, a - .3, 'o', .56)
    jump('noa', T.at('same', 12) + .62, 'n', .56)
    jump('dan', T.at('same', 12) + .86, 'n', .56)
    jump('omer', T.at('same', 12) + 1.1, 'n', .56)
    slide('dan', w('sin', 8), .40, -.24)                                              # Dan to the edge and back
    slide('dan', w('sin', 9) - .04, .38, Y0)
    for n, a in (('dan', w('diff', 1) - .03), ('noa', w('diff', 1) + .20), ('omer', w('diff', 1) + .44)):   # straight sideways to the old one
        jump(n, a, 'o')
    jump('noa', w('ask', 3) - .13, 'o', .50, shelf=2, slot=1, lift=0)                # Noa moves to shelf 2 and comes back
    jump('noa', w('ask', 4) + .28, 'o', .48, shelf=1, slot=1, lift=0)
    return at, M


def shelf3(T):
    w = T.at
    z = Z[2] - .02
    a = w('answer', 8) - .08
    b = w('sin', 5) - .75
    return (FX['n'], 0, z), [(a, .5, (FX['n'], -1.5, z), 'slide', 0), (a + .52, .62, (4.3, -1.5, z), 'slide', 0),
                              (b, .62, (FX['n'], -1.5, z), 'slide', 0), (b + .64, .46, (FX['n'], 0, z), 'slide', 0)]


def hops(T):
    """(name, time, height): a short lift says "this one" without an arrow."""
    w = T.at
    out = []

    def three(a, h=.22, gap=.16):
        out.extend((n, a + gap * i, h) for i, n in enumerate(BOXES))

    three(w('f', 3) - .06)
    three(w('trap', 6) + .0, .2, .28)
    three(w('why', 10) + .0)
    three(w('dom', 1) + .0)
    three(w('dom', 6) - .0, .22, .12)
    three(w('same', 3) - .0, .18, .0)
    three(w('val', 3) - .02, .2, .28)
    three(w('same', 5) - .0, .2, .14)
    three(w('rule', 4) - .0, .22, .0)
    three(w('rule', 9) - .0, .22, .14)
    three(w('map', 4) - .0, .22, .12)
    return out


def glows(T):
    """(shelf, time, hold): the lip of a shelf lights up."""
    w = T.at
    out = [('n1', w('g', 2) - .0, .3), ('n2', w('g', 2) + .2, .3), ('n3', w('g', 2) + .4, .3),
           ('o1', w('trap', 6), .62), ('o2', w('trap', 9) - .0, .5),
           ('n3', w('but', 2), w('why', 3) + .3 - w('but', 2))]
    for t, keysel, hold in ((w('why', 14), SHELVES, .3), (w('cod', 3), SHELVES, .75), (w('same', 8), SHELVES, .45), (w('rule', 6), SHELVES, .6)):
        out += [(k, t + .045 * i, hold) for i, k in enumerate(keysel)]
    out += [('n3', w('cod', 7), .75)]
    out += [('n1', w('sin', 13), 1.35), ('n2', w('sin', 15) - .2, 1.05)]
    out += [(k, w('map', 10), .6) for k in ('n1', 'n2', 'n3')]
    out += [('n3', w('three', 4), w('three', 14) - w('three', 4))]
    return out


def glow(t, G):
    v = 0.
    rise, fall = .12, .25
    return {k: max([clamp(min((t - a) / rise, (a + h + fall - t) / fall)) for kk, a, h in G if kk == k] + [0.]) for k in SHELVES}


def cuts(T):
    w = T.at
    return [fr(w('but', 5) - .04), fr(w('why', 0) - .4), fr(w('answer', 4) - .06), fr(w('sin', 0) - .1)]


# camera: looks at x, y, z from: distance, degrees aside, degrees up
W = (0., 0., 1.85, 12.3, 0., 7.)
WD = (.15, 0., 1.85, 11.5, 3.2, 8.5)
B0 = (1.0, 0., 2.60, 5.0, -4., -7.)
B1 = (-1.0, 0., 2.85, 5.0, -4., -7.)
C = (.2, 0., 1.5, 11.4, -34., 10.)


def cam(t, T):
    w = T.at
    cB, cW1, cC, cW2 = cuts(T)
    if cB <= t < cW1:
        c = go(t, w('but', 8), w('but', 8) + .95, B0, B1, soft)
        return c, (c[0], 0., 2.0)
    if cC <= t < cW2:
        return C, (0., 0., 1.4)
    c = keys(t, [(w('diff', 0) + .9, W), (w('diff', 10) - .6, WD), (w('ask', 2) - .5, W)])
    return c, (0., -.05, 1.5)


_cache = {}


def pose(t, T):
    if id(T) not in _cache:
        _cache[id(T)] = moves(T), hops(T), glows(T), shelf3(T)
    (at, M), HP, G, S3 = _cache[id(T)]
    obj = {}
    for n in BOXES:
        x, y, z = path(t, at[n], M[n])
        obj[n] = (x, y, z + sum(hop(t, a, .30, h) for m, a, h in HP if m == n))
    obj['shelf3'] = path(t, *S3)
    c, focus = cam(t, T)
    return {'objects': obj, 'cam': {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 5.6, 'focus': focus}, 'props': glow(t, G)}


# ------------------------------------------------------------------ writing
def width(text, size):
    return ink.layout(text, size * 100)[1] / 100 if ink else len(text) * size * .55


def chalk(**k):
    return dict(plane=WALL, col='cream', **k)


def writing(T):
    w, e = T.at, T.end
    cB, cW1, cC, cW2 = cuts(T)
    cut = 1 / 48
    LX, RX, ZL = FX['o'], FX['n'], 4.2
    eq = lambda a, b, **k: [dict(stroke=[(-.4, ZL + .16), (.4, ZL + .16)], a=a, b=b, write=.2, w=.06, plane=WALL, col='cream', chalk=True, fade=0 if k.get('hard') else .12),
                           dict(stroke=[(-.4, ZL + .40), (.4, ZL + .40)], a=a + .2, b=b, write=.2, w=.06, plane=WALL, col='cream', chalk=True, fade=0 if k.get('hard') else .12, seed=2)]
    gone = w('dom', 3) + .1
    out = [dict(text='f', a=w('f', 8), b=cB - cut, write=.3, size=.9, pos=(LX, ZL), fade=0, **chalk()),
           dict(text='f', a=cW1, b=gone, write=0, size=.9, pos=(LX, ZL), fade=0, **chalk()),
           dict(text='g', a=w('g', 3), b=cB - cut, write=.3, size=.9, pos=(RX, ZL), fade=0, **chalk()),
           dict(text='g', a=cW1, b=gone, write=0, size=.9, pos=(RX, ZL), fade=0, **chalk())]
    out += [dict(x, a=w('trap', 3), b=cB - cut, fade=0) for x in eq(0, 0)[:0]]
    s1 = [(-.4, ZL + .16), (.4, ZL + .16)]
    s2 = [(-.4, ZL + .40), (.4, ZL + .40)]
    for a, b, wr in ((w('trap', 3), cB - cut, .2), (cW1, gone, 0)):
        out += [dict(stroke=s1, a=a, b=b, write=wr, w=.06, plane=WALL, col='cream', chalk=True, fade=0),
                dict(stroke=s2, a=a + wr, b=b, write=wr, w=.06, plane=WALL, col='cream', chalk=True, fade=0, seed=2)]
    out += [dict(text='f(x)=g(x)', a=w('trap', 5), b=w('but', 3) - .05, write=.3, size=.5, pos=(0, 3.4), **chalk()),
            dict(stroke=[(-.55, ZL - .12), (.55, ZL + .62)], a=w('why', 1) + .1, b=gone, write=.3, w=.09, plane=WALL, col='red', chalk=True, fade=.2)]
    sx = -1.05
    for word, key, z in (('תחום', ('dom', 8), 3.75), ('טווח', ('cod', 9), 3.15), ('ערך', ('val', 7), 2.55)):
        b = w('answer', 2) + .2 if word != 'טווח' else w('answer', 8) - .05
        out.append(dict(text=word, a=w(*key), b=b, write=.4, size=.55, pos=(sx, z), fade=.25, **chalk()))
        under = {'תחום': ('rule', 4), 'טווח': ('rule', 6), 'ערך': ('rule', 9)}[word]
        ww = width(word, .55)
        out.append(dict(stroke=[(sx - ww / 2, z - .1), (sx + ww / 2, z - .1)], a=w(*under), b=b, write=.3, w=.05, plane=WALL, col='cream', chalk=True, fade=.25))
    out += [dict(text='{1,2}≠{1,2,3}', a=cC + .12, b=w('answer', 8) - .05, write=.7, size=.44, pos=(.3, 4.0), fade=.2, **chalk()),
            dict(text='{1,2}={1,2}', a=w('answer', 8) - .05, b=w('sin', 5) - .55, write=.8, size=.44, pos=(.3, 4.0), fade=.2, **chalk())]
    # sin -> sin:R->R without a seam: the second text is centred so that its first three letters land on the first
    s, s2s = .8, .34
    out += [dict(text='sin', a=w('sin', 5) + .05, b=w('three', 2), write=.4, size=s, pos=(RX, ZL - .2), fade=.15, **chalk()),
            dict(text='sin:R→R', a=w('three', 2), b=w('diff', 16), write=.55, size=s2s, pos=(RX + .3, ZL), fade=.2, **chalk())]
    f2 = 'sin:R→[−1,1]'
    s2 = .34
    out.append(dict(text=f2, a=w('diff', 3), b=w('ask', 2) - .06, write=.9, size=s2, pos=(-.95, ZL), fade=.25, **chalk()))
    for i, (word, z) in enumerate((('תחום', 3.5), ('טווח', 2.95), ('ערך', 2.4))):
        out.append(dict(text=word, a=w('diff', 16) + .1 + .3 * i, b=w('ask', 2) - .06, write=.3, size=.55, pos=(sx, z), fade=.25, **chalk()))
    return out


def solids(T):
    return {n: (.36, .47) for n in BOXES}


def sounds(T):
    out = []
    (at, M), HP, G, S3 = moves(T), hops(T), glows(T), shelf3(T)
    for n, segs in M.items():
        for a, d, q, kind, h in segs:
            pan = max(-.6, min(.6, q[0] / 3))
            out.append(dict(kind='slide', t=a, len=d * .8, gain=.16, pan=pan))
            out.append(dict(kind='clack', t=a + d - .05, gain=.30, pan=pan, pitch=1.0))
    out += [dict(kind='tick', t=a + .26, gain=.14, pan=.0, pitch=1.3) for n, a, h in HP]
    for k, a, h in G:
        out.append(dict(kind='click', t=a, gain=.07, pan=-.3 if k[0] == 'o' else .3))
    for a, d, q, kind, h in S3[1]:
        out.append(dict(kind='slide', t=a, len=d, gain=.2, pan=.3))
    out.append(dict(kind='thump', t=S3[1][-1][0] + S3[1][-1][1] - .05, gain=.35, pan=.3))
    out.append(dict(kind='thump', t=S3[1][0][0] - .02, gain=.18, pan=.3))
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=max(i['write'], .12), gain=.10))
    for c in cuts(T):
        out.append(dict(kind='air', t=c, gain=.12))
    return out
