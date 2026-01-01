"""8.6 onto function. A straw is a domain element, a cup is an element of the range. The cup with no straw is still on the tray: not onto.
Take that cup off the tray, move nothing else: onto. Every time is taken from the words; x right, y away from the camera, z up."""
import math

from object_kit.core import clamp, ease, go, orbit, soft

FZ = .14                                                    # floor of the tray
UP = 1.56                                                   # bottom of a straw in a cup, above the floor of the cup
CUPX = {'a': -1.30, 'b': 0., 'c': 1.30}
IN = {'1': ('a', .05, .07, -.17), '2': ('a', -.05, -.07, .17), '3': ('b', -.04, 0., .17)}   # cup, dx, dy, lean
WY = 2.45                                                   # the wall (its face is at WY - .15)
CORNER = (1.56, -.52)
PI2 = math.pi / 2


def snap(t):
    return math.ceil(t * 24 - 1e-6) / 24


def arch(t, a, d):
    u = (t - a) / d
    return math.sin(math.pi * u) if 0 < u < 1 else 0.


def glow(t, a, d, rise=.14, fall=.25):
    """0..1: on at a, held, off by a + d."""
    return clamp((t - a) / rise) * clamp((a + d - t) / fall) if a < t < a + d else 0.


def cut_times(T):
    w = T.at
    return {k: snap(w(k, 0) - .12) for k in ('range', 'check', 'name', 'dmut', 'ask')}


def cuts(T):
    return list(cut_times(T).values())


# ------------------------------------------------------------------ events
def straw_hops(T):
    """(straw, start, seconds, height): up out of the hole and down again, a knock when it lands."""
    w = T.at
    out = [('1', .10, .42, .80), ('2', .34, .42, .80), ('3', .58, .42, .80)]
    two = w('data', 5)
    out += [('1', two, .55, .85), ('2', two + .06, .55, .85), ('3', w('data', 9), .55, .85)]
    out += [('1', w('data', 16) - .06, .34, .34), ('2', w('data', 16) + .18, .34, .34), ('3', w('data', 17) + .12, .34, .34)]
    out += [('3', w('source', 0), .62, .85)]
    out += [(n, w('rule', 1) + .22 * i, .34, .20) for i, n in enumerate('123')]
    out += [('3', w('dmut', 2), .62, .85)]
    out += [('1', w('same', 3), .34, .22), ('2', w('same', 3) + .03, .34, .22), ('3', w('same', 4) + .12, .34, .22)]
    out += [('1', w('new', 4), .34, .32), ('2', w('new', 4) + .04, .34, .32), ('3', w('new', 5) + .06, .34, .32)]
    return out


def bobs(T):
    """(cup, start, sound): a cup that is pointed at steps back a little and returns."""
    w = T.at
    out = [('a', w('data', 1), 'tick'), ('b', w('data', 1) + .22, 'tick'), ('c', w('data', 1) + .44, 'tick')]
    out += [('a', w('member', 0) + .05, 'tick'), ('b', w('member', 0) + .35, 'tick'), ('c', w('member', 0) + .65, 'tick'), ('c', w('member', 6), 'tick')]
    out += [('a', w('name', 1), 'knock'), ('b', w('name', 2) + .05, 'knock'), ('c', w('name', 4) - .05, None)]
    return out


def shakes(T):
    w = T.at
    return [('c', 1.06, .46), ('c', w('not', 8), .60), ('c', w('im', 10), .55)]


def ty(t, T):
    """The tray pulled towards us in "but" (everything on it rides along)."""
    C = cut_times(T)
    return -.45 * ease((t - T.at('but', 2)) / .85) if t < C['range'] else 0.


def cup_at(k, t, T):
    """(x, y, z) of a cup, or None when it is not on the table."""
    C, w = cut_times(T), T.at
    x, y, z = CUPX[k], 0., FZ
    if k == 'c' and t < C['range']:
        a, b = w('trap', 7), w('but', 6)
        x, y = go(t, a, a + .80, (x, y), CORNER)
        if t >= b:
            x, y = go(t, b, b + .70, CORNER, (CUPX['c'], 0.))
    if k == 'c' and C['range'] <= t < C['ask']:
        a = w('new', 0)
        z += 1.0 * ease((t - a) / .45)
        if t >= a + .40:
            x = go(t, a + .40, a + 1.35, x, 7.2)
        if t >= a + 1.35:
            return None
    if k == 'c' and t >= C['ask']:
        a = w('ask', 0)
        x = go(t, a, a + .85, 6.8, CUPX['c'])
        z = FZ + 1.0 * (1 - ease((t - a - .75) / .40))
    if k in 'ab' and C['range'] <= t < C['ask']:
        y += -.45 * ease((t - w('tmuna', 2)) / .95)
    for kk, a, _ in bobs(T):
        if kk == k:
            y += .20 * arch(t, a, .34)
            z += .10 * arch(t, a, .34)
    for kk, a, d in shakes(T):
        if kk == k:
            x += .065 * math.sin(2 * math.pi * 6.5 * (t - a)) * arch(t, a, d)
    return x, y + ty(t, T), z


def lying(n):
    return (-2.02, -.80, FZ + .07) if n == '1' else (.10, -.99, FZ + .07)


def in_cup(n, t, T):
    k, dx, dy, lean = IN[n]
    p = cup_at(k, t, T) or (CUPX[k], 0., FZ)
    return (p[0] + dx, p[1] + dy, p[2] + UP, 0., lean, 0.)


def drops(T):
    """(straw, land): it comes in from above the picture, after the cut to the lids."""
    return [('1', T.at('check', 13) + .02), ('2', T.at('check', 13) + .36), ('3', T.at('check', 17) + .02)]


DROP = .50


def returns(T):
    """When the straws of the last beat start to go home."""
    return {'1': T.at('ask', 7) + .02, '2': T.at('ask', 8) - .02, '3': T.at('ask', 8) + .30}


def straw_at(n, t, T):
    C = cut_times(T)
    rest = in_cup(n, t, T)
    if C['range'] <= t < C['check']:
        return None
    if C['check'] <= t < C['name']:
        land = dict(drops(T))[n]
        if t < land - DROP:
            return None
        u = clamp((t - land + DROP) / DROP)
        return (rest[0], rest[1], rest[2] + 5.4 * (1 - u ** 1.6)) + rest[3:]
    if t >= C['ask']:
        a = returns(T)[n]
        if n == '3':
            gone = C['ask'] + .06
            if t < gone + .60:                               # it leaves the picture upwards
                return (rest[0], rest[1], rest[2] + 5.6 * clamp((t - gone) / .60) ** 2) + rest[3:]
            if t < a:
                return None
            u = clamp((t - a) / .55)
            return (rest[0], rest[1], rest[2] + 5.4 * (1 - u ** 1.6)) + rest[3:]
        p = lying(n)
        low = (p[0], p[1], p[2], 0., PI2, 0.)
        if t < a:
            return low
        # up and over: first rise in front of the cups while it turns upright, then over the hole, then down into it
        top = (rest[0], -.80, FZ + 2.55)
        if t < a + .36:
            u = (t - a) / .36
            v, h = ease(u), ease(min(1., u * 1.35))
            return (low[0] + (top[0] - low[0]) * v, -.80 + (low[1] + .80) * (1 - h), low[2] + (top[2] - low[2]) * h,
                    0., PI2 + (rest[4] - PI2) * v, 0.)
        if t < a + .54:
            y = go(t, a + .36, a + .54, -.80, rest[1])
            return (rest[0], y, top[2], 0., rest[4], 0.)
        return (rest[0], rest[1], go(t, a + .54, a + .76, top[2], rest[2]), 0., rest[4], 0.)
    z = rest[2]
    for m, a, d, h in straw_hops(T):
        if m == n and a < t < a + d:
            u = (t - a) / d
            z += h * 4 * u * (1 - u)
    return (rest[0], rest[1], z) + rest[3:]


# ------------------------------------------------------------------ the camera: (looks at), distance, degrees aside, degrees up
WIDE = (0., 0., 1.75, 15.4, 0., 24.)
TOPV = (0., .30, 1.0, 15.3, 0., 89.3)
NEAR0 = (-.70, 0., 1.60, 9.6, -10., 44.)
NEAR_A = (-.80, 0., 1.70, 8.2, -7., 47.)
NEAR_B = (.02, 0., 1.70, 8.2, 0., 47.)
NEAR_C = (.90, 0., 1.65, 7.7, 5., 52.)
DIAG = (-.05, -.15, 1.70, 15.2, 25., 31.)
FLIP = (-.55, -.30, 2.00, 13.0, 17., 28.)


def cam_of(t, T):
    C, w = cut_times(T), T.at
    if t >= C['ask']:
        return WIDE
    if t >= C['dmut']:
        return go(t, w('flip', 0), w('flip', 6) + .5, DIAG, FLIP, soft)
    if t >= C['name']:
        return WIDE
    if t >= C['check']:
        c = go(t, w('check', 0) + .2, w('check', 10), NEAR0, NEAR_A, soft)
        c = go(t, w('check', 16) - .05, w('check', 16) + .60, c, NEAR_B)
        return go(t, w('check', 18), w('check', 18) + .65, c, NEAR_C)
    if t >= C['range']:
        return TOPV
    return WIDE


# ------------------------------------------------------------------ light
def lights(t, T):
    w = T.at
    p = {'off': 0.}                         # never empty: apply() runs only then, and a light would stay on

    def on(name, a, d, k=1., **kw):
        v = k * glow(t, a, d, **kw)
        if v > .001:
            p[name] = round(max(p.get(name, 0.), v), 2)

    for i, k in enumerate('abc'):
        on('lid_' + k, w('trap', 2) + .2 * i, .55)
        on('cup_' + k, w('rule', 4) + .34 * i, .55, .8)
    for a, b in ((w('range', 0) + .45, 1.35), (w('im', 7), 1.3), (w('flip', 5), 1.15)):
        if a < t < a + b:
            p['rim'] = round(glow(t, a, b, .2, .3), 2)
            p['rim_x'] = round(-2.7 + 5.4 * (t - a) / b, 2)
    on('lid_a', w('check', 8), 1.1, .6)
    on('ring_c', w('not', 2), 1.25)
    on('ring_c', w('not', 11), .9, .8)
    on('straw3', w('dmut', 2) + .50, .75)
    on('cup_b', w('dmut', 3) + .55, .95)
    on('cup_a', w('same', 3), .55, .9)
    on('cup_b', w('same', 4) + .12, .55, .9)
    on('cup_c', w('same', 5) + .30, 1.35)
    for i, k in enumerate('abc'):
        on('ring_' + k, w('ask', 4) + .30 * i, .42)
    return p


def pose(t, T):
    C = cut_times(T)
    obj = {'tray': (0., ty(t, T), FZ / 2)}
    for k in 'abc':
        c = cup_at(k, t, T)
        if c:
            obj[k] = c
    for n in '123':
        s = straw_at(n, t, T)
        if s:
            obj['s' + n] = s
    if not C['range'] <= t < C['check']:
        obj['wall'] = (0., WY, 0.)
    x, y, z, r, az, el = cam_of(t, T)
    focus = (x, min(0., y), 2.0) if el < 60 else (0., 0., 2.2)
    return {'objects': obj, 'cam': {'loc': orbit((x, y, z), r, az, el), 'to': (x, y, z), 'lens': 50, 'fstop': 6.3, 'focus': focus},
            'props': lights(t, T)}


# ------------------------------------------------------------------ what is written
WALL = {'o': [0, WY - .16, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
COUNTER = {'o': [0, 0, .006], 'u': [1, 0, 0], 'v': [0, 1, 0]}
NX = 1.50                                    # middle of "c לא נחשבת"
LX, Z1, Z2, Z3 = -1.05, 4.74, 4.08, 3.40      # the three lines of the last part


def writing(T):
    w, e = T.at, T.end
    C = cut_times(T)
    ink = dict(col='ink', plane=WALL)
    end_c, end_n, end_d = C['range'], e('not') + .40, C['ask']
    out = [
        dict(text='f', a=w('data', 19), b=end_c, pos=(-1.05, 3.45), size=.95, write=.3, **ink),
        # c does not count -> the red line through "not"
        dict(text='c', a=w('trap', 10) - .12, b=end_c, pos=(NX + 1.14, 3.45), size=.55, write=.1, **ink),
        dict(text='לא', a=w('trap', 10), b=end_c, pos=(NX + .58, 3.45), size=.55, write=.15, **ink),
        dict(text='נחשבת', a=w('trap', 11), b=end_c, pos=(NX - .56, 3.45), size=.55, write=.3, **ink),
        dict(stroke=[(NX + .22, 3.52), (NX + .94, 3.74)], a=w('but', 9), b=end_c, write=.35, w=.07, plane=WALL, col='red'),
        dict(text='הטווח B', a=w('range', 7), b=w('check', 0), pos=(0., 1.92), size=.56, write=.5, col='ink', plane=COUNTER),
        # the name, the source, the rule
        dict(text='פונקציה על', a=w('name', 8), b=end_n, pos=(0., 4.70), size=.86, write=.9, **ink),
        dict(text='מקור', a=w('source', 3), b=w('rule', 8), pos=(1.22, 3.22), size=.56, write=.4, **ink),
        dict(text='לפחות מקור אחד', a=w('rule', 8) + .04, b=end_n, pos=(0., 3.90), size=.58, write=.8, **ink),
        # the image, then the rule as a formula and the state of this tray
        dict(text='דמות', a=w('dmut', 5), b=w('tmuna', 0), pos=(-.55, 3.55), size=.66, write=.4, **ink),
        dict(text='{a,b}', a=w('tmuna', 7), b=w('im', 10), pos=(LX, Z3), size=.62, write=.5, **ink),
        dict(text='פונקציה על:', a=w('im', 2), b=end_d, pos=(LX, Z1), size=.58, write=.6, **ink),
        dict(text='Im(f)=B', a=w('im', 7), b=end_d, pos=(LX, Z2), size=.60, write=.7, **ink),
        dict(text='{a,b}≠{a,b,c}', a=w('im', 10), b=w('new', 4), pos=(LX, Z3), size=.55, write=.5, **ink),
        dict(text='{a,b}={a,b}', a=w('new', 4), b=end_d, pos=(LX, Z3), size=.55, write=.5, **ink),
        dict(stroke=[(LX - .34, Z3 - .27), (LX + .34, Z3 - .27)], a=w('flip', 8), b=end_d, write=.25, w=.07, plane=WALL, col='ink'),
        dict(stroke=[(LX - 1.22, Z2 - .17), (LX + 1.22, Z2 - .17)], a=e('flip') - .15, b=end_d, write=.35, w=.055, plane=WALL, col='ink'),
    ]
    return out


def solids(T):
    return {k: (.60, 2.25) for k in 'abc'}


# ------------------------------------------------------------------ sounds: the same events as the moves
def sounds(T):
    w = T.at
    C = cut_times(T)
    pan = lambda x: max(-.6, min(.6, x / 2.4))
    px = {'1': -1.3, '2': -1.3, '3': 0.}
    tune = {'1': 1.55, '2': 1.75, '3': 1.40}
    out = []
    knock = lambda n, t, g=.36: out.append(dict(kind='knock', t=t, gain=g, pan=pan(px[n]), pitch=tune[n]))
    for n, a, d, h in straw_hops(T):
        knock(n, a + d - .03, .18 + .22 * min(1., h))
    for n, land in drops(T):
        knock(n, land - .02, .38)
    for n, a in returns(T).items():
        knock(n, a + (.54 if n == '3' else .74), .34)
    for k, a, kind in bobs(T):
        if kind:
            out.append(dict(kind=kind, t=a + .30, gain=.17 if kind == 'tick' else .24, pan=pan(CUPX[k]), pitch=1.0))
    for k, a, d in shakes(T):
        out.append(dict(kind='tick', t=a + .03, gain=.07, pan=pan(CUPX[k]), pitch=.6))
    slides = [(w('trap', 7), .80, .5), (w('but', 2), .85, 0.), (w('but', 6), .70, .5), (w('tmuna', 2), .95, -.3), (w('new', 0), 1.3, .5),
              (w('ask', 0), .90, .5)]
    out += [dict(kind='slide', t=a, len=d, gain=.18, pan=p) for a, d, p in slides]
    out.append(dict(kind='thump', t=w('ask', 0) + 1.10, gain=.20, pan=.4, pitch=1.1))
    out += [dict(kind='air', t=t, len=.5, gain=.07, pan=0.) for t in (C['range'], C['check'], C['name'], C['dmut'], C['ask'])]
    out.append(dict(kind='air', t=w('check', 16) - .05, len=.6, gain=.08, pan=0.))
    out.append(dict(kind='air', t=w('check', 18), len=.6, gain=.08, pan=.3))
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=min(i['write'], .8), gain=.11, pan=0.))
    out.append(dict(kind='pencil', t=T.D - .90, len=.45, gain=.11, pan=0.))
    return out
