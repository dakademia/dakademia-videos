"""8.1 what is a function: three brass darts, a birch board with the rings 10, 20 and 50. A dart is the pair: the number on its tail is x,
the ring its point is in is y. The motion is the proof: a dart has one point, so it lands in one ring; a ring may take two darts or none.
Every time is taken from the words (T.at), never typed. The board is the plane y = FY; the wall behind it is y = 0."""
import math

from object_kit import ink
from object_kit.core import clamp, ease, go, keys, soft

FY = -.5
YT = FY + .12                                  # y of a point that sits in the board
PI = math.pi
NAMES = ('d1', 'd2', 'd3')


def spot(a, r):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


R50, R20, R10 = .50, 1.0, 1.70                # where a point lands in each ring
SA1, SA2, SA3 = spot(215, R20), spot(330, .95), spot(113, R50)       # frame 0: darts 1 and 2 in ring 20, dart 3 in the middle
B1 = spot(265, .42)                            # dart 1 thrown again into ring 50
WALL = (.80, .12, -2.50)                       # dart 3 misses the board and sticks in the wall below it
ST = {'d1': (.05, -.03), 'd2': (-.06, .02), 'd3': (0., .05)}      # yaw, tilt of a dart that sits in the board
SEQ = {'d1': spot(120, R10), 'd2': spot(20, R20), 'd3': spot(250, R50)}
ONE = {'d1': spot(160, R20), 'd2': spot(60, R50), 'd3': spot(320, R10)}
ASK = {'d1': spot(150, R10), 'd2': spot(30, R10), 'd3': spot(90, R10)}


# ------------------------------------------------------------------ one dart
def tipv(th, ph):
    """Unit vector from the tail to the point of a dart posed (rx = th, rz = ph)."""
    return (-math.sin(th) * math.sin(ph), math.sin(th) * math.cos(ph), -math.cos(th))


def orient(v):
    n = math.sqrt(sum(c * c for c in v))
    vx, vy, vz = (c / n for c in v)
    return math.acos(max(-1., min(1., -vz))), math.atan2(-vx, vy)


def sit(P, st, y=YT):
    return (P[0], y, P[1], PI / 2 + st[1], 0., st[0])


def at(t0, pos, kind='at'):
    return dict(t0=t0, t1=t0, kind=kind, fn=lambda t: pos)


def gone(t0):
    return dict(t0=t0, t1=t0, kind='gone', fn=None)


def throw(t0, t1, pos, off=(0., -9., -4.8), rise=.45, accel=1.5, start=None):
    """A flight from outside the picture to `pos` (a posed place): a Hermite curve that ends exactly in the pose of a sitting dart."""
    x, y, z, th, _, ph = pos
    P = (x, y, z)
    S = start or (x + off[0], y + off[1], z + off[2])
    L = math.dist(S, P)
    d = tipv(th, ph)
    m0 = tuple(c * L * 1.1 for c in (0., 1., rise))
    n0 = math.sqrt(sum(c * c for c in m0))
    m0 = tuple(c / n0 * L * 1.1 for c in m0)
    m1 = tuple(c * L * .9 for c in d)

    def fn(t):
        u = clamp((t - t0) / (t1 - t0))
        e = u ** accel
        h00, h10, h01, h11 = 2 * e ** 3 - 3 * e ** 2 + 1, e ** 3 - 2 * e ** 2 + e, -2 * e ** 3 + 3 * e ** 2, e ** 3 - e ** 2
        p = tuple(h00 * a + h10 * b + h01 * c + h11 * q for a, b, c, q in zip(S, m0, P, m1))
        e2 = min(max(e, 1e-4), 1.)
        v = tuple((6 * e2 ** 2 - 6 * e2) * a + (3 * e2 ** 2 - 4 * e2 + 1) * b + (-6 * e2 ** 2 + 6 * e2) * c + (3 * e2 ** 2 - 2 * e2) * q
                  for a, b, c, q in zip(S, m0, P, m1))
        a, b = orient(v)
        return (*p, a, 0., b)
    return dict(t0=t0, t1=t1, kind='throw', fn=fn, S=S, pos=pos)


def leave(t0, t1, pos, lateral=(0., 0., 2.6), dist=9.5):
    """The dart is pulled out along its own axis and goes away, towards the viewer."""
    x, y, z, th, _, ph = pos
    tail = tuple(-c for c in tipv(th, ph))

    def fn(t):
        u = clamp((t - t0) / (t1 - t0))
        e = u * u
        return (x + tail[0] * dist * e + lateral[0] * e, y + tail[1] * dist * e + lateral[1] * e, z + tail[2] * dist * e + lateral[2] * e, th, 0., ph)
    return dict(t0=t0, t1=t1, kind='leave', fn=fn, pos=pos)


def tug(t0, t1, pos, pull=.5):
    """Pulled out a little and pushed back in, on the same place."""
    x, y, z, th, _, ph = pos
    tail = tuple(-c for c in tipv(th, ph))

    def fn(t):
        d = pull * math.sin(PI * ease((t - t0) / (t1 - t0))) if t0 < t < t1 else 0.
        return (x + tail[0] * d, y + tail[1] * d, z + tail[2] * d, th, 0., ph)
    return dict(t0=t0, t1=t1, kind='tug', fn=fn, pos=pos)


def state(segs, t):
    """The pose of a dart at t, or None when it is not there. The segments are in order of time."""
    cur = None
    for s in segs:
        if s['t0'] <= t:
            cur = s
    if cur is None or cur['kind'] == 'gone':
        return None, False
    if t > cur['t1']:
        if cur['kind'] == 'leave':
            return None, False
        return cur['fn'](cur['t1']), cur['kind'] != 'throw' or True
    return cur['fn'](t), cur['kind'] in ('at',)


def wobble(t, evs):
    dp = dd = 0.
    for te, a in evs:
        tau = t - te
        if 0 <= tau < 1.7:
            env = a * math.exp(-tau / .42) * ease(tau / .04)
            s = 2 * PI * 3.3 * tau
            dp += env * math.sin(s)
            dd += env * .7 * math.sin(s + 1.1)
    return dp, dd


# ------------------------------------------------------------------ the story: what happens when
def cutsat(T):
    w = T.at
    return dict(but=w('but', 5), yes=w('yes', 0), xy=w('xy', 0), twice=w('twice', 0), graph=w('graph', 0), seq=w('seq', 4), ask=w('ask', 2), end=T.D - .9)


def landed(T):
    """Dart name -> landing time of every throw, to wobble and knock on."""
    return {}


def plan(T):
    """-> (segments of each dart, wobbles of each dart [(time, amount)], the time the hole is there, glows)"""
    w, e, D = T.at, T.end, T.D
    c = cutsat(T)
    last = D - 1 / 24                                              # the last frame IS frame 0: dart 3 has landed by then
    seg = {n: [] for n in NAMES}
    wob = {n: [] for n in NAMES}
    P = {'d1': sit(SA1, ST['d1']), 'd2': sit(SA2, ST['d2']), 'd3': sit(SA3, ST['d3'])}

    def land(n, t0, t1, pos, **kw):
        seg[n].append(throw(t0, t1, pos, **kw))
        wob[n].append((t1, .11))

    # -- frame 0 ... the question, the data: all three are in the board; dart 3 has just landed, then 1 and 2 shiver
    for n in NAMES:
        seg[n].append(at(0., P[n]))
    wob['d3'].append((0., .075))
    wob['d1'].append((1.25, .08))
    wob['d2'].append((1.42, .08))
    wob['d1'] += [(w('data', 9), .08)]                              # "אחת"
    wob['d2'] += [(w('data', 10), .08)]                             # "ושתיים"
    wob['d3'] += [(w('data', 13), .08)]                             # "שלוש"
    wob['d1'] += [(w('trap', 2), .09)]                              # "לכל" "חץ": the three tails
    wob['d2'] += [(w('trap', 3), .09)]
    wob['d3'] += [(w('trap', 4), .09)]
    wob['d1'] += [(w('trap', 16), .12)]                             # "שניים": two darts in one ring knock together
    wob['d2'] += [(w('trap', 16) + .03, .12)]

    # -- "but": the board is empty from the other side, the darts come in one by one
    for n in NAMES:
        seg[n].append(gone(c['but']))
    land('d1', w('but', 9) - .78, w('but', 9), P['d1'], off=(-2.8, -8.6, -2.6))
    land('d2', w('but', 14) - .78, w('but', 14), P['d2'], off=(-2.8, -8.6, -2.6))
    land('d3', w('but', 16) + .08 - .78, w('but', 16) + .08, P['d3'], off=(-2.8, -8.6, -2.6))
    wob['d1'] += [(w('but', 18), .08)]
    wob['d2'] += [(w('but', 19), .08)]
    wob['d3'] += [(w('but', 20), .08)]

    # -- "yes": the same darts in the same places, seen from the first angle; two in one ring knock again
    for n in NAMES:
        seg[n].append(at(c['yes'], P[n]))
    wob['d1'] += [(w('yes', 10), .12), (w('yes', 10) + .50, .12)]      # "שניים": a double knock
    wob['d2'] += [(w('yes', 10) + .20, .12), (w('yes', 10) + .70, .12)]

    # -- the rule, from the front
    for n in NAMES:
        seg[n].append(at(c['xy'], P[n]))
    wob['d1'] += [(w('xy', 2), .08)]                                # "x"
    wob['d2'] += [(w('xy', 2) + .15, .08)]
    wob['d3'] += [(w('xy', 2) + .30, .08)]
    wob['d1'] += [(w('rel', 4), .08), (w('rel', 6), .08)]
    wob['d2'] += [(w('rel', 6) + .12, .08)]
    wob['d3'] += [(w('rel', 6) + .24, .08)]
    wob['d1'] += [(w('rule', 0) + .2, .07)]
    wob['d2'] += [(w('rule', 0) + .35, .07)]
    wob['d3'] += [(w('rule', 0) + .50, .07)]
    for i, n in enumerate(NAMES):                                   # "לכל x יש y": each dart is pulled a little and pushed back, in turn
        a = w('rule', 4) + .30 * i
        seg[n].append(tug(a, a + .62, P[n]))
        seg[n].append(at(a + .62, P[n], 'rest'))
        wob[n].append((a + .60, .07))
    wob['d1'] += [(w('f', 7), .10)]                                 # "f של חץ"
    # miss: dart 3 is pulled out, thrown again, goes under the board and sticks in the wall
    t3 = w('miss', 2)
    seg['d3'].append(leave(t3, t3 + .36, P['d3'], lateral=(-2., 0., 2.6)))
    wall = sit((WALL[0], WALL[2]), (.03, -.10), y=WALL[1])
    land('d3', w('miss', 3) + .05, w('miss', 3) + .65, wall, off=(2.4, -9., -3.2))
    wob['d3'][-1] = (w('miss', 3) + .65, .12)

    # -- twice: from above, all three in place; dart 1 is pulled out, its hole stays, it is thrown into ring 50
    for n in NAMES:
        seg[n].append(at(c['twice'], P[n]))
    t1 = w('twice', 4)
    seg['d1'].append(leave(t1, t1 + .6, P['d1'], lateral=(-2.6, 0., 2.2)))
    pb = sit(B1, (-.04, .03))
    land('d1', w('twice', 8) - .62, w('twice', 8) + .0, pb, off=(-2.6, -8.4, -2.4))
    hole_on, hole_off = t1 + .2, c['graph']

    # -- graph: dart 1 is back in ring 20 (a cut), the lines, the nine marks, the three that hold a dart
    for n in NAMES:
        seg[n].append(at(c['graph'], P[n]))
    for k, n in enumerate(NAMES):
        wob[n].append((w('graph', 13) + .14 * k, .08))             # "x"
        wob[n].append((w('graph', 14) + .14 * k - .10, .06))        # "y"
    # -- the sequence: the darts go, the board is empty from the low angle
    for k, n in enumerate(NAMES):
        a = w('seq', 0) + .5 * k
        seg[n].append(leave(a, a + .55, P[n], lateral=(-2.4 + 2.4 * k, 0., 2.8)))
    for k, n in enumerate(NAMES):
        seg[n].append(gone(c['seq']))
    # seq: dart 1 into ring 10, 2 into ring 20, 3 into ring 50, on "הרבה טבעות", "אז x", "מספר"
    tl = [w('seq', 7) + .15, w('seq', 11) + .3, w('seq', 12) + .55]
    pos = {n: sit(SEQ[n], (.05 * (i - 1), .04 * (1 - i))) for i, n in enumerate(NAMES)}
    for n, t in zip(NAMES, tl):
        land(n, t - .75, t, pos[n], off=(0., -9., -6.0))
    # they go again (on "לא החץ") and come back for "one": 20, 50, 10
    for k, n in enumerate(NAMES):
        a = w('seq', 14) + .08 + .45 * k
        seg[n].append(leave(a, a + .5, pos[n], lateral=(-2.6 + 2.6 * k, 0., 2.8)))
    one = {n: sit(ONE[n], (.04 * (1 - i), -.05 * (1 - i))) for i, n in enumerate(NAMES)}
    tl1 = [w('one', 4) + .12, w('one', 5) + .34, w('one', 6) + .32]
    for n, t in zip(NAMES, tl1):
        land(n, t - .62, t, one[n])
    # dom: it goes on, faster and faster: dart k again, from the dart that has been there longest
    cadence = [88.6, 89.75, 90.7, 91.45, 92.1, 92.65, 93.15, 93.6, 94.05, 94.5, 94.95, 95.4, 95.85, 96.3, 96.75]
    cad = [w('dom', 0) + 1.7 + (t - 88.6) * 1 for t in cadence]
    rot = [(a, r) for a, r in zip((20, 260, 140, 330, 70, 200, 100, 300, 170, 40, 230, 130, 350, 80, 210, 300, 150),
                                  (R10, R50, R20, R10, R20, R50, R10, R20, R50, R10, R20, R10, R50, R20, R10, R50, R20))]
    cur = dict(one)
    for k, t in enumerate(cad):
        n = NAMES[k % 3]
        fl = max(.40, .70 - .018 * k)
        pnew = sit(spot(*rot[k]), (.05 * math.sin(2.7 * k), .04 * math.cos(1.9 * k)))
        ta = t - fl - .08 - .42
        seg[n].append(leave(ta, ta + .42, cur[n], lateral=(-2.4 + 1.2 * (k % 5), 0., 2.8)))
        land(n, t - fl, t, pnew)
        cur[n] = pnew
    # sdra: one more, on "הזריקות"
    t = w('sdra', 9) + .30
    n = NAMES[len(cad) % 3]
    pnew = sit(spot(190, R20), (-.03, .03))
    ta = t - .70 - .08 - .42
    seg[n].append(leave(ta, ta + .42, cur[n], lateral=(-1.8, 0., 2.8)))
    land(n, t - .70, t, pnew)
    cur[n] = pnew

    # -- ask: the board is empty, the three darts go into the outer ring, 10; then frame 0 again
    for n in NAMES:
        seg[n].append(gone(c['ask']))
    asks = {n: sit(ASK[n], (.04 * (1 - i), .03)) for i, n in enumerate(NAMES)}
    for n, t in zip(NAMES, (w('ask', 3) + .08, w('ask', 4) + .08, w('ask', 5) + .10)):
        land(n, max(t - .55, c['ask'] + .02), t, asks[n], off=(0., -9., -4.8))
    for n in ('d1', 'd2'):
        seg[n].append(at(c['end'], P[n]))
    seg['d3'].append(gone(c['end']))
    land('d3', c['end'] + .05, last, P['d3'], off=(-.5, -8.2, -3.3), accel=1.25)
    wob['d3'][-1] = (last, .075)
    for n in NAMES:
        seg[n].sort(key=lambda s: (s['t0'], s['t1']))
        for a, b in zip(seg[n], seg[n][1:]):
            assert b['t0'] >= a['t1'] - 1e-6 or a['kind'] in ('at', 'gone', 'rest'), f'{n}: {b["kind"]} at {b["t0"]:.2f} starts before the {a["kind"]} that ends at {a["t1"]:.2f}'
    return seg, wob, (hole_on, hole_off)


_cache = {}


def get(T):
    if id(T) not in _cache:
        _cache[id(T)] = plan(T)
    return _cache[id(T)]


# ------------------------------------------------------------------ the camera
# (look at x, y, z), distance, degrees aside, degrees up
CA0 = (0., -.5, -.15, 13.8, -10., 7.)
CA1 = (0., -.5, .15, 12.4, -10., 7.)
CA2 = (0., -.5, .20, 12.4, -10., 7.)
RING = (0., -.5, -.20, 11.0, -10., 7.)
B = (0., -.5, -.50, 10.4, 32., -5.)
BT = (-.85, -.5, -.85, 7.2, 32., -5.)
AN = (0., -.5, -.15, 10.0, -10., 7.)
CAP = (0., -.5, .10, 12.6, -10., 7.)
F2 = (0., -.5, -1.85, 12.3, -5., 2.)
F = (0., -.5, -1.85, 13.0, -5., 2.)
TOP = (0., -.5, -1.10, 11.4, 8., 34.)
G = (0., -.5, -1.85, 13.0, 0., 0.)
L = (0., -.5, -.98, 13.6, -12., -4.)
E = (0., -.5, .20, 12.0, 6., 3.)


def camera(t, T):
    w, c = T.at, cutsat(T)
    if t < c['but']:
        K = [(0, CA0), (w('data', 0), CA0), (w('data', -1) + .3, CA1), (w('trap', 10) - .3, CA1), (w('trap', 10) + 1.1, RING), (w('trap', 16) - .55, RING),
             (w('trap', 16) + .6, CA2), (c['but'], CA2)]
    elif t < c['yes']:
        K = [(c['but'], B), (w('but', 7), B), (w('but', 8) - .25, BT), (w('but', 9) + .6, BT), (w('but', 13) - .6, B), (c['yes'], B)]
    elif t < c['xy']:
        K = [(c['yes'], AN), (c['yes'] + 1.9, CA0), (w('yes', 9), CA0), (c['xy'] - .15, CAP)]
    elif t < c['twice']:
        K = [(c['xy'], F), (w('rel', 0), F), (w('miss', 0), F2), (c['twice'], F2)]
    elif t < c['graph']:
        K = [(c['twice'], TOP), (c['graph'], TOP)]
    elif t < c['seq']:
        K = [(c['graph'], G), (c['seq'], G)]
    elif t < c['ask']:
        K = [(c['seq'], L), (c['ask'], L)]
    elif t < c['end']:
        K = [(c['ask'], E), (c['end'], E)]
    else:
        K = [(c['end'], CA0), (T.D, CA0)]
    return keys(t, K, soft)


def cam_pose(c):
    from object_kit.core import orbit
    return {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 8, 'focus': (0., FY, 0.)}


def cuts(T):
    c = cutsat(T)
    return [c[k] for k in ('but', 'yes', 'xy', 'twice', 'graph', 'seq', 'ask', 'end')]


# ------------------------------------------------------------------ glows of the rings
def glows(T):
    w = T.at
    return [('g10', w('data', 3), w('data', 3) + .65), ('g20', w('data', 4) - .05, w('data', 4) + .60), ('g50', w('data', 5) - .02, w('data', 5) + .85),
            ('g50', w('trap', 10), w('trap', 10) + .55), ('g20', w('trap', 10) + .45, w('trap', 10) + 1.0), ('g10', w('trap', 10) + 1.0, w('trap', 10) + 1.9),
            ('g10', w('yes', 12), w('yes', 12) + .95),
            ('g50', w('xy', 6), w('xy', 6) + 1.0), ('g20', w('xy', 6), w('xy', 6) + 1.0),
            ('g10', w('rule', 2) + .5, w('rule', 2) + 1.4), ('g20', w('rule', 2) + .5, w('rule', 2) + 1.4), ('g50', w('rule', 2) + .5, w('rule', 2) + 1.4),
            ('g20', w('f', 9), w('f', 9) + .9),
            ('g10', w('graph', 14), w('graph', 14) + .6), ('g20', w('graph', 14), w('graph', 14) + .6), ('g50', w('graph', 14), w('graph', 14) + .6)]


def glow_value(t, name, G):
    return .35 * max([min(clamp((t - a) / .15), clamp((b - t) / .15)) for n, a, b in G if n == name] + [0.])


def pose(t, T):
    seg, wob, (h0, h1) = get(T)
    obj = {}
    for n in NAMES:
        s, _ = state(seg[n], t)
        if s is None:
            continue
        kind = [x for x in seg[n] if x['t0'] <= t][-1]
        x, y, z, th, ry, ph = s
        if kind['kind'] != 'leave' and not (kind['kind'] == 'throw' and t < kind['t1']):
            dp, dd = wobble(t, wob[n])
            ph, th = ph + dp, th + dd
        obj[n] = (x, y, z, th, ry, ph)
    if h0 <= t < h1:
        obj['hole'] = (SA1[0], FY - .006, SA1[1], PI / 2, 0., 0.)
    G = glows(T)
    return {'objects': obj, 'cam': cam_pose(camera(t, T)),
            'props': {k: round(glow_value(t, k, G), 3) for k in ('g10', 'g20', 'g50')}}


# ------------------------------------------------------------------ writing
WALLP = {'o': [0, -.02, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}                 # chalk on the wall
BOARDP = {'o': [0, FY - .010, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}           # ink on the board
SP = ink.layout(' ', 100)[1] / 100


def em(text):
    return ink.layout(text, 100)[1] / 100


def row(tokens, pitch, size):
    """A row of chalk whose tokens sit over the same columns in every row: -> (text, centres of the columns, end of every token / width)."""
    s, x = '', 0.
    ends, centres = [], []
    for i, tok in enumerate(tokens):
        want = (i + .5) * pitch - em(tok) / 2
        n = max(1 if i else 0, round((want - x) / SP))
        s += ' ' * n + tok
        x += n * SP + em(tok)
        centres.append(x - em(tok) / 2)
        ends.append(x)
    W = x
    return s, [(c - W / 2) * size for c in centres], [e / W for e in ends]


def circle(cx, cz, r, n=26):
    return [(cx + r * math.cos(2 * PI * k / n + .6), cz + r * math.sin(2 * PI * k / n + .6)) for k in range(n + 1)]


def lit_offset(x, z, n):
    """Where the picture of the dart sits against its point, in plane units: the circle is drawn around the whole dart as the camera sees it."""
    from object_kit.core import project, euler
    o = sit((x, z), ST[n])
    cam = cam_pose(G)
    from object_kit.core import norm_pose
    c = tuple(cam['loc']) + tuple(cam['to']) + (50., 8.) + tuple(cam['focus'])
    tip = (x, YT, z)
    d = tipv(o[3], o[5])
    tail = tuple(a - b * 1.2 for a, b in zip(tip, d))
    (u0, v0), (u1, v1) = project(c, (x, FY, z)), project(c, tail)
    (ux, vx), (uz, vz) = project(c, (x + 1, FY, z)), project(c, (x, FY, z + 1))
    return ((u1 - u0) / 2 / (ux - u0), (v1 - v0) / 2 / (vz - v0))


def ray(a, r0, r1):
    return [(r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a))), (r1 * math.cos(math.radians(a)), r1 * math.sin(math.radians(a)))]


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0 - .02)]


ROWS_SIZE, ROWS_PITCH = .44, 2.25
XROW_Z, YROW_Z = -2.55, -3.12


def writing(T):
    w, e, D = T.at, T.end, T.D
    c = cutsat(T)
    out = []
    chalk = dict(plane=WALLP, col='cream')
    ink_ = dict(plane=BOARDP, col='ink')

    # the answer of the trap, written where the question stood, and crossed out
    out.append(dict(text='לא', a=w('trap', 16), b=c['but'] - .08, size=.95, write=.30, pos=(0, 2.4), **chalk))
    out.append(dict(stroke=[(-.72, 2.36), (.72, 3.08)], a=w('but', 0) - .02, b=c['but'] - .08, write=.28, w=.10, plane=WALLP, col='red', chalk=True, seed=3))
    out.append(dict(text='כן', a=w('yes', 9), b=c['xy'] - .08, size=1.3, write=.35, pos=(0, 2.30), **chalk))
    out.append(dict(text='x', a=w('xy', 2), b=w('rel', 4) - .1, size=.64, write=.3, pos=(-.85, -2.85), **chalk))
    out.append(dict(text='y', a=w('xy', 6), b=w('rel', 4) - .1, size=.64, write=.3, pos=(.85, -2.85), **chalk))

    # pairs, the relation, the rule
    out.append(dict(text='(1,20)  (2,20)  (3,50)', a=w('rel', 4) - .05, b=w('rule', 9), size=.40, write=2.3, pos=(0, -2.85), **chalk))
    out.append(dict(text='f:A→B', a=w('rule', 0), b=w('miss', 3), size=.64, write=.8, pos=(0, -3.55), **chalk))
    out.append(dict(text='∃!y', a=w('rule', 9) + .03, b=w('f', 0) + 1.0, size=.64, write=.5, pos=(0, -2.85), **chalk))
    out.append(dict(text='f(1)=20', a=w('f', 5), b=w('miss', 3), size=.64, write=.8, pos=(0, -2.85), **chalk))
    # a dart that misses: x without y
    out.append(dict(text='f(3)=?', a=w('miss', 6), b=c['twice'] - .08, size=.64, write=.6, pos=(-1.15, -2.85), **chalk))
    out.append(dict(stroke=[(-2.15, -2.92), (-.15, -2.42)], a=w('miss', 9) - .02, b=c['twice'] - .08, write=.28, w=.10, plane=WALLP, col='red', chalk=True, seed=4))
    # one x with two y
    cream = dict(plane=WALLP, col='cream')
    out.append(dict(text='(1,20)', a=w('twice', 6), b=c['graph'] - .08, size=.46, write=.5, pos=(-1.15, -2.85), **cream))
    out.append(dict(text='(1,50)', a=w('twice', 8), b=c['graph'] - .08, size=.46, write=.5, pos=(1.15, -2.85), **cream))
    out.append(dict(stroke=[(-1.85, -2.82), (-.45, -2.62)], a=w('twice', 11) - .02, b=c['graph'] - .08, write=.28, w=.07, plane=WALLP, col='red', chalk=True, seed=5))
    out.append(dict(stroke=[(.45, -2.82), (1.85, -2.62)], a=w('twice', 12) - .02, b=c['graph'] - .08, write=.28, w=.07, plane=WALLP, col='red', chalk=True, seed=6))

    # the graph: a line for every dart, nine marks, three of them with a dart in
    rays = (('d1', 215, R20), ('d2', 330, .95), ('d3', 113, R50))
    gone_t = w('seq', 0) - .12
    dimc = '#b99d7c'                                                  # the same ink, thinner: what is not a pair is dimmed
    dim_at = w('graph', 10)
    ringsr = (R50, R20, R10)
    for k, (n, ang, rd) in enumerate(rays):
        a = w('graph', 2) + .25 * k
        for lo, hi in ((0., rd - .27), (rd + .45, 1.93)):
            if hi - lo > .12:
                out.append(dict(stroke=ray(ang, lo, hi), a=a, b=dim_at, write=.45, w=.032, seed=10 + k, **ink_))
                out.append(dict(stroke=ray(ang, lo, hi), a=dim_at - .25, b=gone_t, write=0., w=.028, seed=10 + k, plane=BOARDP, col=dimc))
    marks = []
    for k, (n, ang, rd) in enumerate(rays):
        for r in ringsr:
            if abs(r - rd) > .06:
                marks.append(spot(ang, r))
    for i, (x, z) in enumerate(marks):
        out.append(dict(stroke=circle(x, z, .10, 16), a=w('graph', 5) + .07 * i, b=dim_at, write=.2, w=.035, seed=20 + i, **ink_))
        out.append(dict(stroke=circle(x, z, .10, 16), a=dim_at - .25, b=gone_t, write=0., w=.028, seed=20 + i, plane=BOARDP, col=dimc))
    for i, (n, ang, rd) in enumerate(rays):
        x, z = spot(ang, rd)
        dx, dz = lit_offset(x, z, n)
        out.append(dict(stroke=circle(x + dx, z + dz, .50, 30), a=w('graph', 10) + .15 * i, b=gone_t, write=.4, w=.05, seed=40 + i, **ink_))
    out.append(dict(text='f ⊆A×B', a=w('graph', 7), b=c['seq'] - .06, size=.64, write=.9, pos=(0, -2.85), **chalk))

    # the sequence: x is the number of the throw. Slots, then the values, then the numbers above them
    ytxt, ycx, yend = row(['20', '50', '10', '…'], ROWS_PITCH, ROWS_SIZE)
    xtxt, xcx, xend = row(['0', '1', '2', '…'], ROWS_PITCH, ROWS_SIZE)
    rows_end = e('sdra') + .10
    for i in range(3):
        out.append(dict(stroke=[(ycx[i] - .36, YROW_Z - .14), (ycx[i] + .36, YROW_Z - .10)], a=w('seq', 12) + .12 * i, b=rows_end, write=.18, w=.05, seed=60 + i, **chalk))
    tt = [w('one', 4) + .20, w('one', 5) + .40, w('one', 6) + .42, w('one', 7) + .2]
    wr = (tt[3] - tt[0]) / (yend[3] - yend[0])
    out.append(dict(text=ytxt, a=tt[0] - yend[0] * wr, b=rows_end, size=ROWS_SIZE, write=wr, pos=(0, YROW_Z), **chalk))
    out.append(dict(stroke=rect(xcx[0] - .55, XROW_Z - .10, xcx[3] + .55, XROW_Z + .35), a=w('dom', 1), b=rows_end, write=.7, w=.04, seed=70, **chalk))
    tx_ = [w('dom', 11) + .20, w('dom', 12) + .22, w('dom', 13) + .20, w('dom', 14) + .15]
    wr = (tx_[3] - tx_[0]) / (xend[3] - xend[0])
    out.append(dict(text=xtxt, a=tx_[0] - xend[0] * wr, b=rows_end, size=ROWS_SIZE, write=wr, pos=(0, XROW_Z), **chalk))
    out.append(dict(text='N', a=w('dom', 8), b=rows_end, size=.60, write=.3, pos=(xcx[0] - .87, XROW_Z - .02), **chalk))
    out.append(dict(stroke=rect(ycx[0] - .55, YROW_Z - .14, ycx[3] + .55, YROW_Z + .34), a=w('sdra', 7), b=rows_end, write=.5, w=.04, seed=71, **chalk))
    # the rule again, over the board, and the question again at the end (object.json)
    out.append(dict(text='f:A→B', a=rows_end + .05, b=w('ask', 6) - .02, size=.60, write=.5, pos=(-1.2, 2.40), **chalk))
    out.append(dict(text='∃!y', a=rows_end + .25, b=w('ask', 6) - .02, size=.60, write=.45, pos=(1.25, 2.40), **chalk))
    return out


# ------------------------------------------------------------------ sound: from the same lists as the motion
def sounds(T):
    seg, wob, _ = get(T)
    out = []
    for n, ss in seg.items():
        for s in ss:
            if s['kind'] == 'throw':
                pan = max(-.6, min(.6, s['pos'][0] / 3))
                out.append(dict(kind='air', t=s['t0'], len=s['t1'] - s['t0'], gain=.10, pan=pan))
                out.append(dict(kind='thump' if s['pos'][1] > 0 else 'knock', t=s['t1'] - .02, gain=.34, pan=pan, pitch=1.5 if s['pos'][1] < 0 else .9))
            elif s['kind'] == 'leave':
                out.append(dict(kind='slide', t=s['t0'], len=s['t1'] - s['t0'], gain=.20, pan=max(-.6, min(.6, s['pos'][0] / 3))))
            elif s['kind'] == 'tug':
                out.append(dict(kind='slide', t=s['t0'], len=s['t1'] - s['t0'], gain=.14, pan=0.))
                out.append(dict(kind='knock', t=s['t1'] - .05, gain=.26, pan=0., pitch=1.5))
        for te, a in wob[n]:
            if te > .05:
                out.append(dict(kind='knock', t=te + .02, gain=.10 + .5 * a, pan={'d1': -.3, 'd2': .3, 'd3': 0.}[n], pitch=1.75))
    for i in writing(T):
        if i.get('write', 0) > .05:
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.12))
    out.append(dict(kind='pencil', t=T.D - 1.4, len=.35, gain=.12))
    return [s for s in out if 0 <= s['t'] <= T.D]
