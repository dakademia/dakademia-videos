"""Ten dark checkers: four piles (1, 2, 3, 4 high) leap onto a cork coaster and become one pile of ten; that pile opens as 1 2 3 4 and
as 4 3 2 1 and shuts again, the same ten checkers. Then a new message (four piles, new checkers) takes one light checker on each pile
and gives it back: one way only. Every time comes from the words (T.at / T.end), never typed."""
import math

from object_kit.core import clamp, ease, go, hop, keys, orbit, track

R, H = .52, .18
PT, CT = .03, .17
X = (-2.4, -.8, .8, 2.4)
CORK = (0., 3.5)
PILE = (0, 1, 1, 2, 2, 2, 3, 3, 3, 3)          # which pile of the password each checker starts in
LOC = (0, 0, 1, 0, 1, 2, 0, 1, 2, 3)           # its place inside that pile
G1234 = PILE                                   # the pile of ten opened as 1 2 3 4: groups of 1, 2, 3, 4 from the bottom
G4321 = (0, 0, 0, 0, 1, 1, 1, 2, 2, 3)        # ... and as 4 3 2 1
STEP = (-.58, -.19, .19, .58)                  # how far each group moves aside, like steps
FAR = 9.5                                      # off the right edge of the picture
FRONT = -8.5                                   # off the front edge

_ev = {}


def ev(T):
    if id(T) in _ev:
        return _ev[id(T)]
    w, e, D = T.at, T.end, T.D
    E = {}
    # --- the hook: four piles leap onto the cork, one after another, the last one hardest
    E['leap'] = [(.15 + .15 * i, .45) for i in range(4)]
    E['out'] = w('recap', 4)                                   # "וטביעת": the pile of ten slides out of the picture
    E['out_d'] = 1.05
    E['swap'] = E['out'] + E['out_d'] + .05                    # the pile is out: the message piles and the first piles are the same picture
    # --- opening and closing of the pile of ten
    E['split'] = [
        (G1234, w('act', 6), .5, [w('sum', 0), w('sum', 1), w('sum', 2), w('sum', 3)], [.30, .26, .20, .20]),
        (G4321, w('same', 0), .30, [w('same', 1), w('same', 2), w('same', 3), w('same', 4)], [.28, .20, .18, .20]),
    ]
    # --- the pile of ten leans and settles
    E['lean'] = [(10.2, (0, 0)), (w('goal', 4) + .7, (-.50, -.10)), (w('goal', 9), (-.50, -.10)), (w('goal', 9) + .4, (0, 0))]
    E['lean2'] = [(w('src', 8) - .1, (0, 0)), (w('src', 8) + .3, (-.58, 0)), (w('src', 9) + .25, (.58, 0)), (w('src', 10) + .3, (0, 0))]
    E['tremble'] = (w('goal', 4) + .7, w('goal', 9))
    E['wob'] = [(1.1, .8, .14), (w('keep', 3), .9, .20), (w('goal', 9) + .4, .8, .12), (w('src', 10) + .3, .8, .10), (w('src', 10) + 1.2, .6, .05)]
    E['tower_hop'] = (w('msg', 10) - .05, .32, .15)
    # --- the message: four piles slide in from the front edge
    E['b_in'] = [(w('change', 1) - .05 + .11 * i, .52) for i in range(4)]
    E['wave'] = w('recap', 1)
    # --- the light checkers
    E['l_in'] = [w('up', 3) - .05 + .14 * i for i in range(4)]
    E['l_out'] = [w('back', 0) + .55 + .29 * (3 - i) for i in range(4)]
    _ev[id(T)] = E
    return E


def a_start(k):
    return (X[PILE[k]], 0., PT + LOC[k] * H)


def stack(k, base_z=CT):
    return (CORK[0], CORK[1], base_z + k * H)


# ------------------------------------------------------------------ what moves
def a_moves(T, k):
    E = ev(T)
    a, d = E['leap'][PILE[k]]
    return [(a, d, stack(k), 1.55 + .15 * PILE[k]), (E['out'], E['out_d'], (FAR, CORK[1], PT + k * H), 0)]


def b_start(k):
    return (X[PILE[k]], FRONT, PT + LOC[k] * H)


def b_moves(T, k):
    a, d = ev(T)['b_in'][PILE[k]]
    return [(a, d, (X[PILE[k]], 0., PT + LOC[k] * H), 0)]


def l_moves(T, i):
    E = ev(T)
    zt = PT + (i + 1) * H
    ti, to = E['l_in'][i], E['l_out'][i]
    return [(ti, .40, (X[i], 0., 1.65), 0), (ti + .42, .22, (X[i], 0., zt), 0), (to, .22, (X[i], 0., 1.65), 0), (to + .24, .45, (FAR, 0., 1.65), 0)], (FAR + 1.3 * i, 0., 1.65)


def wob(t, a, d, amp):
    u = (t - a) / d
    return amp * math.exp(-3.2 * u) * math.sin(4 * math.pi * u) if 0 < u < 1 else 0.


def group_open(t, g, split):
    grouping, a, d, closes, cd = split
    return ease((t - a) / d) - ease((t - closes[g]) / cd[g])


def a_effect(t, k, E):
    """Sideways offsets and the hop of the pile of ten."""
    f = (k / 9.) ** 1.6                                         # the top moves most
    dx = dy = 0.
    for p in (keys(t, E['lean'], ease), keys(t, E['lean2'], ease)):
        dx += p[0] * f
        dy += p[1] * f
    a, b = E['tremble']
    if a < t < b:
        tr = math.sin(2 * math.pi * 1.25 * (t - a)) * .07 * ease((t - a) / .5) * ease((b - t) / .5)
        dx += tr * f
        dy += tr * .6 * f
    for a0, d, amp in E['wob']:
        dx += wob(t, a0, d, amp) * f
    for s in E['split']:
        g = s[0][k]
        dx += STEP[g] * group_open(t, g, s)
    z = hop(t, *E['tower_hop'])
    return dx, dy, z


def pose(t, T):
    E = ev(T)
    obj = {}
    if t >= E['swap']:
        for k in range(10):
            obj[f'a{k}'] = a_start(k)
    else:
        for k in range(10):
            x, y, z = track(t, a_start(k), a_moves(T, k))
            if E['leap'][3][0] + E['leap'][3][1] <= t < E['out']:
                dx, dy, dz = a_effect(t, k, E)
                x, y, z = x + dx, y + dy, z + dz
            elif t >= E['out']:
                pass
            obj[f'a{k}'] = (x, y, z)
        if t >= E['b_in'][0][0] - .1:
            for k in range(10):
                x, y, z = track(t, b_start(k), b_moves(T, k))
                obj[f'b{k}'] = (x, y, z + hop(t, E['wave'] + .12 * PILE[k], .42, .30))
    for i in range(4):
        mv, start = l_moves(T, i)
        if E['l_in'][i] - .1 <= t < E['l_out'][i] + .72:
            obj[f'l{i}'] = track(t, start, mv)
    return {'objects': obj, 'cam': camera(t, T)}


# ------------------------------------------------------------------ camera
# (centre x, y, z, distance, degrees aside, degrees up)
WIDE = (0., .75, .55, 19.6, 5., 52.)
NEAR = (0., 1.9, .85, 17.6, 8., 40.)
TOP = (0., .55, .30, 20.5, -22., 60.)


def camera(t, T):
    w, e, D = T.at, T.end, T.D
    c = WIDE
    for a, b, to in ((e('goal') + .15, w('act', 2) + .1, NEAR),
                     (w('enc', 0) + .1, w('change', 0) + .1, TOP),
                     (w('why', 0) - .1, w('recap', 0) - .25, WIDE)):
        c = go(t, a, b, c, to)
    return {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 8., 'focus': c[:3]}


def cuts(T):
    return [ev(T)['swap']]


# ------------------------------------------------------------------ writing
FLOOR = {'o': [0, 0, .031], 'u': [1, 0, 0], 'v': [0, 1, 0]}


def writing(T):
    w, e, D = T.at, T.end, T.D
    ink = dict(plane=FLOOR, col='dark')
    rec, swap = w('recap', 4), ev(T)['swap']
    q_off, q_on = e('goal') + .15, D - .85                      # the question (object.json) goes at "goal" and comes back at the end
    under = lambda y, h: [(-h, y), (0, y - .035), (h, y + .012)]
    marker = dict(plane=FLOOR, col='dark', w=.075)
    return [
        dict(stroke=under(-1.77, 1.95), a=-1., b=q_off, write=0., seed=3, **marker),
        dict(stroke=under(-2.6, 1.78), a=-1., b=q_off, write=0., seed=4, **marker),
        dict(stroke=under(-1.77, 1.95), a=q_on, b=D + 1., write=.35, seed=3, **marker),
        dict(stroke=under(-2.6, 1.78), a=q_on, b=D + 1., write=.35, seed=4, **marker),
        dict(text='טביעה', a=w('sign', 4), b=rec, size=.64, write=.5, pos=(-2.15, 3.3), **ink),
        dict(text='1  2  3  4', a=w('act', 2), b=w('same', 0), size=.62, write=.5, pos=(0, 1.3), **ink),
        dict(text='10', a=w('sum', 5), b=w('msg', 2), size=.62, write=.3, pos=(2.15, 3.3), **ink),
        dict(text='4  3  2  1', a=w('same', 0), b=w('src', 3), size=.62, write=.5, pos=(0, 1.3), **ink),
        dict(text='1  2  3  4', a=w('src', 3), b=w('msg', 2), size=.56, write=.5, pos=(-1.95, 1.3), **ink),
        dict(text='4  3  2  1', a=w('src', 3), b=w('msg', 2), size=.56, write=.5, pos=(1.95, 1.3), **ink),
        dict(text='?', a=w('src', 9), b=w('msg', 2), size=.7, write=.25, pos=(0, 1.28), **ink),
        dict(text='מקור אחד בדיוק', a=w('msg', 4), b=w('change', 1), size=.6, write=1.0, pos=(0, 1.3), **ink),
        dict(text='1  2  3  4', a=w('change', 2) + .2, b=w('up', 3), size=.62, write=.5, pos=(0, -2.6), **ink),
        dict(text='2  3  4  5', a=w('up', 3), b=w('back', 5), size=.62, write=.4, pos=(0, -2.6), **ink),
        dict(text='1  2  3  4', a=w('back', 5), b=rec, size=.62, write=.5, pos=(0, -2.6), **ink),
        dict(text='מקור אחד בדיוק', a=e('why') + .05, b=rec, size=.6, write=.6, pos=(0, -1.55), **ink),
    ]


def solids(T):
    return {n: (R, H) for n in [f'a{k}' for k in range(10)] + [f'b{k}' for k in range(10)] + [f'l{i}' for i in range(4)]}


# ------------------------------------------------------------------ sounds (from the same lists as the moves)
def sounds(T):
    E = ev(T)
    out = []
    for i, (a, d) in enumerate(E['leap']):
        out.append(dict(kind='knock', t=a + d - .04, gain=.26 + .10 * i if i < 3 else .52, pan=(X[i]) / 6, pitch=1.0 + .12 * i))
        out.append(dict(kind='slide', t=a, len=d * .6, gain=.08, pan=X[i] / 6))
    for a, d, amp in E['wob']:
        out.append(dict(kind='knock', t=a + .05, gain=.14, pan=0., pitch=1.5))
        out.append(dict(kind='knock', t=a + .30, gain=.08, pan=0., pitch=1.7))
    a, d, h = E['tower_hop']
    out.append(dict(kind='knock', t=a + d, gain=.24, pan=0., pitch=1.2))
    s = E['split'][0]
    out.append(dict(kind='clack', t=s[1] + .2, gain=.16, pan=0., pitch=1.1))
    for sp in E['split']:
        for tc, dc in zip(sp[3], sp[4]):
            out.append(dict(kind='knock', t=tc + dc - .03, gain=.15, pan=0., pitch=1.35))
    out.append(dict(kind='clack', t=E['split'][1][1] + .15, gain=.16, pan=0., pitch=1.2))
    out.append(dict(kind='slide', t=E['lean'][1][0] - .6, len=.6, gain=.06, pan=0.))
    out.append(dict(kind='knock', t=E['lean'][3][0] - .1, gain=.20, pan=0., pitch=1.1))
    out.append(dict(kind='knock', t=E['lean2'][1][0], gain=.10, pan=-.2, pitch=1.4))
    out.append(dict(kind='knock', t=E['lean2'][2][0], gain=.10, pan=.2, pitch=1.4))
    for a, d in E['b_in']:
        out.append(dict(kind='slide', t=a, len=d, gain=.16, pan=0.))
        out.append(dict(kind='knock', t=a + d - .03, gain=.20, pan=0., pitch=1.3))
    for i in range(4):
        ti, to = E['l_in'][i], E['l_out'][i]
        out.append(dict(kind='slide', t=ti, len=.4, gain=.10, pan=(X[i]) / 6))
        out.append(dict(kind='click', t=ti + .42 + .19, gain=.30, pan=X[i] / 6))
        out.append(dict(kind='click', t=to, gain=.14, pan=X[i] / 6))
        out.append(dict(kind='slide', t=to + .24, len=.45, gain=.10, pan=X[i] / 6))
    for i in range(4):
        out.append(dict(kind='knock', t=E['wave'] + .12 * i + .38, gain=.18, pan=X[i] / 6, pitch=1.4))
    out.append(dict(kind='slide', t=E['out'], len=E['out_d'], gain=.14, pan=.3))
    for it in writing(T):
        if it['a'] > 0 and it['b'] <= T.D and it['write']:
            out.append(dict(kind='pencil', t=it['a'], len=max(.2, it['write']), gain=.12))
    out.append(dict(kind='pencil', t=T.D - .85, len=.4, gain=.12))
    return out
