"""7.10 full order. Every motion is a move of a bundle (ring, keys, tag), taken from a word of the narration.
Rules of the story: a bundle is "below or equal" another when its keys lie on twins in the other; a bundle that lies on another is carried
up (LZ) so that nothing enters anything. Dan (brass, a) and Noa (blue, b) never fit on each other; Omer has both keys."""
import math

from object_kit.core import clamp, ease, go, hop, orbit

TOP = .25
RX = -.4                                      # x of every ring
R = .42
DH, DR = 2.2, 1.9                           # Dan: home (frame 0) and rest after the first slide
NH, NR = -2.45, -2.15
LZO = .16                                     # a bundle that lies on Omer (his blue key lies on the brass)
LZ = .10                                      # a bundle that lies on another
A50 = math.radians(56)
A14 = math.radians(14)
GY = -3.05
EX, EY = 1.9, 2.0                             # the empty ring
XY, YY = 1.9, -1.7                            # the last two bundles
TAG = -.96                                    # the tag of a bundle, along its -x
PI = math.pi


# ------------------------------------------------------------------ moves
def trk(t, p0, moves, f=ease):
    """moves = [(a, d, value, lift)], in order; d == 0 jumps. value = tuple (any length). lift: carried up on the way (z = item 2)."""
    p = tuple(p0)
    for a, d, q, lift in moves:
        if t < a:
            return p
        if d <= 0 or t >= a + d:
            p = tuple(q)
            continue
        e = f(clamp((t - a) / d))
        r = tuple(x + (y - x) * e for x, y in zip(p, q))
        if lift:
            r = r[:2] + (r[2] + lift * math.sin(math.pi * e),) + r[3:]
        return r
    return p


def check(name, moves):
    free = -1e9
    for a, d, q, lift in moves:
        if a < free - 1e-6:
            raise ValueError(f'{name}: the move at {a:.2f} starts before the last one ended at {free:.2f}')
        free = a + d


def one(t, p0, moves):
    """A single number over time: moves = [(a, d, value)]."""
    return trk(t, (p0,), [(a, d, (v,), 0) for a, d, v in moves])[0]


def live(t, wins):
    return any(a <= t < b for a, b in wins)


_cache = {}


def plan(T):
    """Everything that depends on the narration only."""
    if id(T) in _cache:
        return _cache[id(T)]
    w, e, D = T.at, T.end, T.D
    P = {}
    # ---------------- Dan
    P['D'] = ((RX, DH, 0, 0), [
        (.35, .7, (RX, DR, 0, 0), 0),
        (24.2, .85, (RX, NR, LZ, 0), .18), (27.3, .9, (RX, DR, 0, 0), .18),                  # on Noa and back
        (34.9, .55, (RX, DR - .45, 0, 0), 0), (38.4, .6, (RX, DR, 0, 0), 0),                  # a push toward Noa
        (41.4, .65, (RX, 0, LZO, A50), .22), (42.3, .6, (RX, DR, 0, 0), .22),                  # brass on Omer's brass
        (46.3, .65, (RX, 0, LZO, A50), .22), (47.45, .65, (RX, DR, 0, 0), .22),
        (51.3, 1.0, (RX + 7, DR, 0, 0), 0),                                                   # away, to the right
        (66.6, .8, (RX, DR, 0, 0), 0), (67.5, .5, (RX, 1.35, 0, 0), 0), (73.9, .5, (RX, DR, 0, 0), 0),
        (83.95, .65, (RX, 0, LZO, A50), .22), (85.0, .65, (RX, DR, 0, 0), .22),
        (90.4, .5, (RX, DR, 0, 0), .2),
        (94.6, 1.1, (RX, NR, LZ, 0), .55), (96.7, 1.1, (RX, DR, 0, 0), .55),
        (101.95, 1.0, (RX + 7, DR, 0, 0), 0), (103.0, 0, (RX + 7.2, DH, 0, 0), 0), (108.0, 1.0, (RX, DH, 0, 0), 0)])
    # ---------------- Noa
    P['N'] = ((RX, NH, 0, 0), [
        (.35, .7, (RX, NR, 0, 0), 0),
        (28.95, .9, (RX, DR, LZ, 0), .18), (31.0, .9, (RX, NR, 0, 0), .18),
        (42.2, .65, (RX, 0, LZO, -A50), .22), (43.15, .65, (RX, NR, 0, 0), .22),
        (51.6, 1.0, (RX + 7, NR, 0, 0), 0),
        (66.9, .9, (RX, NR, 0, 0), 0), (68.3, .5, (RX, -1.35, 0, 0), 0), (73.9, .5, (RX, NR, 0, 0), 0),
        (85.75, .65, (RX, 0, LZO, -A50), .22), (86.85, .65, (RX, NR, 0, 0), .22),
        (92.6, .5, (RX, NR, 0, 0), .2),
        (102.05, 1.0, (RX + 7, NR, 0, 0), 0), (103.1, 0, (RX - 7.2, NH, 0, 0), 0), (108.05, 1.0, (RX, NH, 0, 0), 0)])
    # ---------------- Omer, and later the bundle with brass and blue (X)
    P['O'] = ((RX + 7, 0, 0, 0), [
        (39.55, 1.0, (RX, 0, 0, 0), 0),
        (51.9, 1.0, (RX + 7, 0, 0, 0), 0),
        (74.6, 1.0, (RX, 0, 0, 0), 0),
        (102.0, 1.0, (RX + 7, 0, 0, 0), 0), (103.05, 0, (RX - 7.2, XY, 0, 0), 0),
        (103.1, 1.1, (RX, XY, 0, 0), 0), (107.9, 1.0, (RX - 7.2, XY, 0, 0), 0)])
    # ---------------- the empty ring and Y (blue and steel)
    P['E'] = ((EX, EY, 0, 0), [
        (101.2, 1.0, (EX + 7, EY, 0, 0), 0), (102.3, 0, (RX + 7.2, YY, 0, 0), 0), (104.15, 1.1, (RX, YY, 0, 0), 0),
        (107.9, 1.0, (RX + 7.2, YY, 0, 0), 0)])
    # ---------------- numbered tags in the groove
    xs = {'2': -1.45, '3': 0., '5': 1.45}
    n_in = {'2': 53.1, '3': 53.6, '5': 54.1}
    n_out = {'2': 66.3, '3': 66.45, '5': 66.6}
    push = {'2': [(63.6, .3, (xs['2'], GY + .5, 0, 0), 0), (64.2, .3, (xs['2'], GY, 0, 0), 0)],
            '3': [(56.1, .35, (xs['3'], GY + .5, 0, 0), 0), (57.3, .4, (xs['3'], GY, 0, 0), 0),
                  (64.6, .3, (xs['3'], GY + .5, 0, 0), 0), (65.3, .3, (xs['3'], GY, 0, 0), 0)],
            '5': [(56.55, .35, (xs['5'], GY + .5, 0, 0), 0), (57.35, .4, (xs['5'], GY, 0, 0), 0),
                  (63.8, .3, (xs['5'], GY + .5, 0, 0), 0), (64.2, .3, (xs['5'], GY, 0, 0), 0),
                  (64.75, .3, (xs['5'], GY + .5, 0, 0), 0), (65.3, .3, (xs['5'], GY, 0, 0), 0)]}
    for n in '235':
        pu = push[n]
        if n == '2':
            pu = [(63.6, .3, (xs['2'], GY + .5, 0, 0), 0), (64.3, .3, (xs['2'], GY, 0, 0), 0)]
        P['n' + n] = ((RX + 7.5, GY, 0, 0), [(n_in[n], .8, (xs[n], GY, 0, 0), 0)] + pu + [(n_out[n], .8, (RX + 7.5, GY, 0, 0), 0)])
    # keys: yaw on the ring
    K = {'k_d': (0., [(4.5, .35, .45), (4.85, .4, 0.), (w('say', 6), 1.76, -1.25), (14.6, .8, 0.)]),
         'k_n': (0., [(6.82, .35, -.45), (7.2, .4, 0.)]),
         'k_o1': (A50, [(102.0, 0, A14)]), 'k_o2': (-A50, [(102.0, 0, -A14)]),
         'k_y1': (A14, []), 'k_y2': (-A14, [])}
    # flips of a key (0 = lies on its back, pi = turned over: the letter is up)
    F = {'k_d': [(77.83, .6, PI), (97.9, .6, 0.)], 'k_n': [(77.95, .6, PI), (98.0, .6, 0.)],
         'k_o1': [(78.05, .6, PI), (98.1, .6, 0.)], 'k_o2': [(78.15, .6, PI), (98.2, .6, 0.)]}
    HK = {'k_d': [(w('trap', 2), .3, .22)], 'k_n': [(w('trap', 4), .3, .22)]}
    # tags: [(a, d, which, from, to)] which A = names, B = sets
    S = {'D': [(3.5, .6, 'A', 0, PI), (50.55, .55, 'A', PI, 0), (69.4, .55, 'A', 0, PI), (80.2, .35, 'A', PI, PI / 2),
               (80.55, .35, 'B', PI / 2, PI), (97.8, .6, 'B', PI, 0)],
         'N': [(w('two', 6), .6, 'A', 0, PI), (50.7, .55, 'A', PI, 0), (69.55, .55, 'A', 0, PI), (80.5, .35, 'A', PI, PI / 2),
               (80.85, .35, 'B', PI / 2, PI), (97.9, .6, 'B', PI, 0)],
         'O': [(40.7, .55, 'A', 0, PI), (50.85, .55, 'A', PI, 0), (75.75, .5, 'A', 0, PI), (80.35, .35, 'A', PI, PI / 2),
               (80.7, .35, 'B', PI / 2, PI), (98.0, .6, 'B', PI, 0)],
         'E': [(83.2, .55, 'B', 0, PI), (98.1, .6, 'B', PI, 0)]}
    # the tag of the empty ring slides in from the left
    TE = [(82.5, .6, 0.)]
    # camera
    cams = {'A': (0, -.55, .25, 12.8, 0, 78), 'B': (0, -.3, .25, 13.5, 8, 58), 'C': (-.1, .7, .25, 15.5, 8, 36),
            'D': (0, -1.3, .25, 10.8, 0, 46), 'E': (0, -.5, .25, 13.0, 0, 85)}
    sched = [(3.0, 1.3, 'B'), (22.4, 1.3, 'C'), (31.9, 1.3, 'B'), (38.5, 1.3, 'E'), (44.0, 1.2, 'B'), (52.0, 1.4, 'D'),
             (66.2, 1.3, 'E'), (100.2, 1.5, 'A')]
    for k, (s, mv) in P.items():
        check(k, mv)
    res = dict(P=P, K=K, F=F, HK=HK, S=S, TE=TE, cams=cams, sched=sched, xs=xs)
    _cache[id(T)] = res
    return res


# ------------------------------------------------------------------ poses
WIN = {'D': [(-1, 52.6), (66.0, 1e9)], 'N': [(-1, 52.9), (66.3, 1e9)], 'O': [(39.0, 53.2), (74.0, 109.1)],
       'E': [(80.8, 102.4), (103.9, 109.1)], 'Y': [(103.9, 109.1)], 'n': [(52.8, 67.6)]}
RING = {'D': 'ring_d', 'N': 'ring_n', 'O': 'ring_o', 'E': 'ring_e'}
KEYS = {'D': ['k_d'], 'N': ['k_n'], 'O': ['k_o1', 'k_o2'], 'E': ['k_y1', 'k_y2']}
TAGS = {'D': ('tg_d', 'ts_d'), 'N': ('tg_n', 'ts_n'), 'O': ('tg_o', 'ts_o'), 'E': (None, 'ts_e')}


def tagstate(t, segs, rest):
    """-> (which, angle). Smooth (angle 0) is always the same piece (rest), so the end of the video is its start."""
    cur = (rest, 0.)
    for a, d, which, g0, g1 in segs:
        if t < a:
            break
        cur = (which, g1) if t >= a + d else (which, g0 + (g1 - g0) * ease((t - a) / d))
    which, g = cur
    return (rest if g == 0 else which), g


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ering(t, B):
    """The empty ring rolls in standing, spins like a coin and lies down: (x, y, z, rx, ry, rz) or None."""
    t0, ln = 80.92, 1.5
    u = (t - t0) / ln
    if not 0 <= u < 1:
        return None
    if u < .55:
        v = u / .55
        return (5.2 + (2.6 - 5.2) * (1 - (1 - v) ** 2), EY, TOP + R + .045, PI / 2, 0, 0)
    v = (u - .55) / .45
    th = (PI / 2) * (1 - v) ** 1.7 + .05 * math.sin(38 * v) * (1 - v)
    th = max(th, 0.)
    x = 2.6 + (EX - 2.6) * ease(v)
    return (x, EY, TOP + R * math.sin(th) + .045, th, 0, 2 * PI * 5 * (1 - (1 - v) ** 2))


def pose(t, T):
    p = plan(T)
    obj = {}
    state = {}
    for k in 'DNOE':
        s, mv = p['P'][k]
        state[k] = trk(t, s, mv)
    # ---- bundles
    for k in 'DNOE':
        if not live(t, WIN[k]):
            continue
        x, y, z, rz = state[k]
        ca, sa = math.cos(rz), math.sin(rz)
        ring = RING[k]
        if k == 'E':
            er = ering(t, state[k])
            if t < 82.35 and er is None:
                continue
            if er is not None:
                obj[ring] = er
            else:
                obj[ring] = (x, y, TOP + .045 + z, 0, 0, rz)
        else:
            obj[ring] = (x, y, TOP + .045 + z, 0, 0, rz)
        if k == 'E' and t < 82.35:
            continue
        # tag
        which, g = tagstate(t, p['S'][k], TAGS[k][0] or TAGS[k][1])
        name = TAGS[k][0] if which == 'A' else TAGS[k][1]
        dx = 0.
        if k == 'E':
            dx = one(t, 6., p['TE'])
        if k == 'E' and t < 102.5:
            tx, ty, trz = x, y - .86 + dx, 0.
        else:
            tx, ty, trz = x + ca * (TAG + dx), y + sa * (TAG + dx), rz
        obj[name] = (tx, ty, TOP + .031 + z + .30 * math.sin(g), g, 0, trz)
        # keys
        for i, kn in enumerate(KEYS[k]):
            if k == 'E' and not live(t, WIN['Y']):
                continue
            yaw0, ymv = p['K'][kn]
            yaw = one(t, yaw0, ymv)
            f = one(t, 0., p['F'].get(kn, []))
            kz = TOP + .042 - .012 * smooth(f / PI) + .38 * math.sin(f)
            kz += sum(hop(t, a, d, h) for a, d, h in p['HK'].get(kn, []))
            if kn in ('k_o2', 'k_y2'):
                kz += .07                       # the second key lies on the first one
            if kn == 'k_y2' or kn == 'k_y1':
                kz += .0
            obj[kn] = (x, y, kz + z, f, 0, rz + yaw)
    # ---- numbered tags
    if live(t, WIN['n']):
        for n in '235':
            s, mv = p['P']['n' + n]
            x, y, z, _ = trk(t, s, mv)
            obj['n' + n] = (x, y, TOP + .025 + z, 0, 0, 0)
    # ---- camera
    c = p['cams']['A']
    for a, d, to in p['sched']:
        c = go(t, a, a + d, c, p['cams'][to])
    return {'objects': obj, 'cam': {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 8., 'focus': c[:3]}}


def cuts(T):
    return []


# ------------------------------------------------------------------ what is written
CH = {'o': [0, 0, TOP + .012], 'u': [1, 0, 0], 'v': [0, 1, 0]}
LIP = {'o': [0, -3.25, TOP + .012], 'u': [1, 0, 0], 'v': [0, 1, 0]}


def writing(T):
    w, D = T.at, T.D
    cr = dict(plane=CH, col='cream')
    out = [dict(text='סדר מלא', a=-1., b=3.0, size=.3, write=0., plane=LIP, col='cream', fade=.15),
           dict(text='סדר מלא', a=D - .55, b=D + 1., size=.3, write=.35, plane=LIP, col='cream', fade=.15),
           # the trap: one against one
           dict(text='1 ≤ 1', a=w('trap', 5), b=24.0, size=.95, write=.5, pos=(0, -.1), **cr),
           dict(stroke=[(-1.0, -.72), (1.0, -.72)], a=w('but', 3), b=24.0, write=.35, w=.09, plane=CH, col='cream', chalk=True),
           dict(stroke=[(-1.3, -.55), (1.3, .35)], a=w('but', 8) - .1, b=24.0, write=.3, w=.1, plane=CH, col='red', chalk=True),
           # they cannot be compared
           dict(text='לא ניתנים', a=w('cmp', 10), b=39.8, size=.5, write=.5, pos=(0, .3), **cr),
           dict(text='להשוואה', a=w('cmp', 10) + .35, b=39.8, size=.5, write=.5, pos=(0, -.3), **cr),
           # numbers
           dict(text='2 ≤ 3 ≤ 5', a=w('nums', 12), b=60.55, size=.8, write=.7, pos=(0, -2.0), **cr),
           # the rule
           dict(text='סדר מלא:', a=w('rule', 1), b=w('one', 3) - .12, size=.46, write=.6, pos=(0, .45), **cr),
           dict(text='כל שניים', a=w('rule', 5), b=w('one', 3) - .12, size=.46, write=.5, pos=(0, -.05), **cr),
           dict(text='ניתנים להשוואה', a=w('rule', 8), b=w('one', 3) - .12, size=.46, write=.7, pos=(0, -.55), **cr)]
    # a line round the two of them
    pts = []
    for k in range(48):
        a = 2 * PI * k / 47
        c, s = math.cos(a), math.sin(a)
        pts.append((-.1 + 2.3 * math.copysign(abs(c) ** .5, c), 2.35 * math.copysign(abs(s) ** .5, s)))
    out.append(dict(stroke=pts, a=w('one', 7), b=74.45, write=.8, w=.08, plane=CH, col='cream', chalk=True))
    out += [dict(text='A={a,b}', a=w('all', 9), b=w('incl', 7), size=.55, write=.5, pos=(-1.0, 3.0), **cr),
            dict(text='P(A)', a=w('all', 12), b=w('incl', 7), size=.55, write=.4, pos=(1.45, 3.0), **cr),
            dict(text='{a} ⊆ {a,b}', a=w('incl', 7), b=w('pair', 9), size=.55, write=.5, pos=(0, 3.0), **cr),
            dict(text='⊆ על P(A): לא מלא', a=w('pair', 10), b=w('ask', 1), size=.5, write=.7, pos=(0, 3.0), **cr),
            # the rule again, and the two new bundles
            dict(text='סדר מלא:', a=w('ask', 1), b=107.9, size=.42, write=.5, pos=(0, 3.3), **cr),
            dict(text='כל שניים ניתנים להשוואה', a=w('ask', 1) + .5, b=107.9, size=.42, write=.9, pos=(0, 2.82), **cr),
            dict(text='{a,b}, {b,c}', a=w('ask', 6), b=107.9, size=.55, write=.6, pos=(0, -3.2), **cr)]
    return out


def solids(T):
    return {'ring_d': (.47, .09), 'ring_n': (.47, .09), 'ring_o': (.47, .09)}


# ------------------------------------------------------------------ sounds, from the same moves
def sounds(T):
    p = plan(T)
    out = []
    for k, (s, mv) in p['P'].items():
        for a, d, q, lift in mv:
            if d <= 0:
                continue
            pan = max(-.6, min(.6, q[0] / 3))
            out.append(dict(kind='slide', t=a, len=d, gain=.2, pan=pan))
            if lift or q[2]:
                out.append(dict(kind='click', t=a + d - .04, gain=.22, pan=pan, pitch=.8))
            elif d >= .5 and abs(q[0]) < 3:
                out.append(dict(kind='knock', t=a + d - .05, gain=.18, pan=pan, pitch=1.6))
    out.append(dict(kind='clack', t=1.0, gain=.3, pitch=1.0))
    for k, segs in p['S'].items():
        for a, d, which, g0, g1 in segs:
            out.append(dict(kind='tick', t=a + d * .5, gain=.2, pan=0., pitch=1.0))
    for kn, fl in p['F'].items():
        for a, d, v in fl:
            out.append(dict(kind='clack', t=a + d - .05, gain=.2, pitch=1.3))
    for kn, hp in p['HK'].items():
        for a, d, h in hp:
            out.append(dict(kind='click', t=a + .25, gain=.2, pitch=1.2))
    for a, d, v in p['K']['k_d'][1][:2] + p['K']['k_n'][1]:
        out.append(dict(kind='tick', t=a + d, gain=.14, pitch=1.4))
    for i in range(10):                              # the empty ring spins like a coin: faster and faster
        t = 82.0 + 0.4 * (1 - (1 - i / 10) ** 1.8)
        out.append(dict(kind='coin', t=t, gain=.1 + .02 * i, pitch=1.0 + .03 * i, len=.5))
    out.append(dict(kind='thump', t=82.45, gain=.2))
    for i in w_items(T):
        out.append(dict(kind='pencil', t=i['a'], len=max(.2, i['write']), gain=.12))
    return out


def w_items(T):
    return [i for i in writing(T) if i.get('write') and i['a'] > 0]
