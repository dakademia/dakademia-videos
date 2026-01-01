"""7.8 עידון של חלוקות: one drawer, two dividers, four dice. Every time is taken from the words (T.at / T.end), never typed.
Cameras: A front 62 deg (the question, the dice), B straight down (cells), C low and close (the cut), D from the side (rows and columns)."""
import math

from object_kit.core import clamp, ease, hop, orbit

PI = math.pi
FLOOR, WALL, DH = .10, .72, .62
DZ = FLOOR + .35                           # centre of a die
ZS = FLOOR + DH / 2                        # centre of a divider that stands in the drawer
ZR = WALL + .05                            # centre of a divider that lies on the rim
HOV = 1.45                                 # a divider carried over the drawer
X = .85
HOLE, FACE = .55, .372                     # thread height; the thread starts 0.022 outside the face of a die
DIE_XY = {1: (-X, X), 2: (X, X), 3: (-X, -X), 4: (X, -X)}
HALVES = {'r12a': (1, (1, 0)), 'r12b': (2, (-1, 0)), 'r34a': (3, (1, 0)), 'r34b': (4, (-1, 0)),
          'c13a': (1, (0, -1)), 'c13b': (3, (0, 1)), 'c24a': (2, (0, -1)), 'c24b': (4, (0, 1))}
PAIRS = {'r12': ('r12a', 'r12b'), 'r34': ('r34a', 'r34b'), 'c13': ('c13a', 'c13b'), 'c24': ('c24a', 'c24b')}
IN = (0, 0, ZS, 0, 0, 0)
HOVER = (0, 0, HOV, 0, 0, 0)
REST = (0, 0, ZR, 0, PI / 2, 0)            # the along divider lies on its side across both rims
OUT_L, OUT_R = (-8, 0, HOV, 0, 0, 0), (8, 0, HOV, 0, 0, 0)


def fall(u):
    return u * u


# ------------------------------------------------------------------ one thing that is moved by hand, six numbers (place and turn)
class Mover:
    def __init__(self, start):
        self.start, self.p, self.segs = tuple(start), tuple(start), []

    def to(self, a, d, q, f=ease, pos=None, rot=None):
        """-> the time when the move is over"""
        if self.segs and a < self.segs[-1]['a'] + self.segs[-1]['d'] - 1e-6:
            raise ValueError(f'a move at {a:.2f} s starts before the last one is over ({self.segs[-1]["a"] + self.segs[-1]["d"]:.2f} s)')
        self.segs.append(dict(a=a, d=d, to=tuple(q), f=f, pos=pos, rot=rot, frm=self.p))
        self.p = tuple(q)
        return a + d

    def at(self, t):
        p = self.start
        for s in self.segs:
            if t < s['a']:
                return p
            if t >= s['a'] + s['d']:
                p = s['to']
                continue
            u = (t - s['a']) / s['d']
            win = lambda w: clamp((u - w[0]) / (w[1] - w[0])) if w else u
            pu, ru = s['f'](win(s['pos'])), s['f'](win(s['rot']))
            return tuple(x + (y - x) * (pu if i < 3 else ru) for i, (x, y) in enumerate(zip(p, s['to'])))
        return p


# ------------------------------------------------------------------ dividers
def c_out(m, a):
    m.to(a, .30, HOVER)
    return m.to(a + .32, .45, OUT_L)


def c_in(m, a):
    m.to(a, .50, HOVER)
    return m.to(a + .50, .30, IN, f=fall)                     # -> lands


def a_out(m, a):
    m.to(a, .32, HOVER)
    return m.to(a + .34, .50, OUT_R)


def a_in(m, a):
    m.to(a, .50, HOVER)
    return m.to(a + .50, .30, IN, f=fall)


def a_flip_in(m, a):                                           # from the rim: rises, turns on its side and falls into the groove
    m.to(a, .58, HOVER, rot=(.3, 1.))
    return m.to(a + .58, .30, IN, f=fall)


def a_to_rim(m, a):                                            # from standing: rises, turns and lies down on the rim
    m.to(a, .46, HOVER)
    return m.to(a + .48, .50, REST, rot=(0, .55), pos=(.25, 1.))


def a_to_rim_from_out(m, a):
    m.to(a, .50, HOVER)
    return m.to(a + .50, .50, REST, rot=(0, .55), pos=(.25, 1.))


def landing(m, k=-1):
    s = m.segs[k]
    return s['a'] + s['d']


def crossing(m, k, z):
    """The time at which the bottom edge of the divider reaches height z during its fall (move k)."""
    s = m.segs[k]
    lo, hi = s['a'], s['a'] + s['d']
    for _ in range(40):
        mid = (lo + hi) / 2
        if m.at(mid)[2] - DH / 2 > z:
            lo = mid
        else:
            hi = mid
    return hi


# ------------------------------------------------------------------ threads
def half_geometry(name):
    n, (dx, dy) = HALVES[name]
    cx, cy = DIE_XY[n]
    F = (cx + dx * FACE, cy + dy * FACE, HOLE)
    R = (F[0] - dx * .55, F[1] - dy * .55, HOLE)
    sg = dx if dx else -dy
    rot = lambda ang: (0, sg * ang, 0) if dx else (sg * ang, 0, 0)
    return F, R, rot


def thread(name, events, T):
    """events: [('ext', a, d) | ('cut', a) | ('ret', a, d)] in order -> Mover. A cut thread swings down at its hole, hangs, and is drawn back in."""
    F, R, rot = half_geometry(name)
    RO, RD, CB = rot(PI / 2), rot(PI), rot(PI - .3)
    m = Mover(R + RO)
    for ev in events:
        if ev[0] == 'ext':
            m.to(ev[1], ev[2], F + RO)
        elif ev[0] == 'cut':
            a = ev[1]
            m.to(a, .20, F + RD, f=fall)
            m.to(a + .20, .12, F + CB)
            m.to(a + .32, .16, F + RD)
        elif ev[0] == 'ret':
            m.to(ev[1], ev[2], R + RO)
    return m


# ------------------------------------------------------------------ dice
def die_track(n, slides):
    """slides: [(a, d, (x, y))] in order: a die that is pushed along the floor."""
    x, y = DIE_XY[n]
    m = Mover((x, y, DZ, 0, 0, 0))
    for a, d, (qx, qy) in slides:
        m.to(a, d, (qx, qy, DZ, 0, 0, 0))
    return m


_cache = {}


def plan(T):
    if id(T) in _cache:
        return _cache[id(T)]
    w, e, D = T.at, T.end, T.D
    P = {}
    knocks = []                                      # (time, strength): the drawer rattles
    cross, along = Mover(IN), Mover(REST)

    # --- dividers
    t = 0.12
    a_flip_in(along, t)
    knocks.append((landing(along), 1.))
    a_to_rim(along, 1.45)
    t = w('ask', 0) + .12
    a_flip_in(along, t)
    knocks.append((landing(along), 1.))
    a_out(along, w('but', 4))
    a_in(along, w('four', 0))
    land4 = landing(along)
    cut_a1 = crossing(along, -1, HOLE)
    knocks.append((land4, 1.))
    a_out(along, w('fine', 2))
    a_in(along, w('fine', 6) + .05)
    knocks.append((landing(along), 1.))
    a_out(along, w('eq', 6))
    c_out(cross, w('eq', 12))
    a_in(along, w('eq', 13))
    knocks.append((landing(along), 1.))
    a_out(along, w('cap', 0) + .05)
    c_in(cross, w('both', 0))
    knocks.append((landing(cross), 1.))
    cut_c2 = crossing(cross, -1, HOLE)
    a_in(along, w('both', 3))
    knocks.append((landing(along), 1.))
    cut_a2 = crossing(along, -1, HOLE)
    a_out(along, w('cup', 0))
    c_out(cross, w('cup', 0) + .86)
    tc = e('comments', 2) + .05                       # nothing moves in until the word "מחיצות" has been said
    cross.to(tc, .22, HOVER)
    cross.to(tc + .22, .20, IN, f=fall)
    knocks.append((landing(cross), .8))
    along.to(tc + .20, .26, HOVER)
    along.to(tc + .48, D - .04 - tc - .48, REST, rot=(0, .55), pos=(.25, 1.))
    P['cross'], P['along'] = cross, along

    # --- threads
    ev = {n: [] for n in HALVES}
    both = lambda pair, *x: [ev[h].append(x) for h in PAIRS[pair]]
    both('r12', 'ext', w('but', 12), .30)
    both('r34', 'ext', w('but', 18), .30)
    for p in ('r12', 'r34'):
        both(p, 'cut', cut_a1)
        both(p, 'ret', cut_a1 + .75, .32)
        both(p, 'ext', w('eq', 11), .30)
        both(p, 'ret', w('eq', 12) + .08, .30)
        both(p, 'ext', w('cap', 6), .30)
        both(p, 'ret', w('cap', 7), .30)
        both(p, 'ext', w('both', 2) + .05, .30)
        both(p, 'cut', cut_a2)
        both(p, 'ret', cut_a2 + .75, .32)
    for p in ('c13', 'c24'):
        both(p, 'ext', w('eq', 13), .30)
        both(p, 'ret', w('cap', 0) + .05, .30)
        both(p, 'ext', w('cap', 9), .30)
        both(p, 'cut', cut_c2)
        both(p, 'ret', cut_c2 + .75, .32)
    # the square, for the union: blue on "row", yellow on "column"; ended when the comment question begins
    for p in ('r12', 'r34'):
        both(p, 'ext', w('cup', 4), .32)
        both(p, 'ret', w('comments', 0) + .12, .35)
    for p in ('c13', 'c24'):
        both(p, 'ext', w('cup', 7), .32)
        both(p, 'ret', w('comments', 0) + .12, .35)
    for n in HALVES:
        P[n] = thread(n, ev[n], T)

    # --- dice
    sl = {n: [] for n in DIE_XY}
    touch = []                                       # (time, kind): where two bodies meet
    for a, (p, q) in ((w('rel', 3) - .45, (1, 2)), (w('rel', 3) + .55, (3, 4))):
        for n, qx in ((p, -.356), (q, .356)):
            x, y = DIE_XY[n]
            sl[n] += [(a, .38, (qx, y)), (a + .47, .38, (x, y))]
        touch.append((a + .38, 'clack'))
    for a in (w('inc', 7) - .3, w('inc', 12) - .1):
        sl[1] += [(a, .32, (-.412, X)), (a + .36, .36, (-X, X))]
        touch.append((a + .32, 'thump'))
    for n in DIE_XY:
        P['d%d' % n] = die_track(n, sl[n])
    hops = []                                        # (die, time, height)
    each = lambda t0, h, gap=.10, order=(1, 2, 3, 4): [hops.append((n, t0 + gap * i, h)) for i, n in enumerate(order)]
    for n, t0 in zip((1, 2, 3, 4), (w('set', 3), w('set', 4), w('set', 6), w('set', 7))):
        hops.append((n, t0, .26))
    hops.append((1, w('rel', 9), .24))
    each(w('ask', 3), .22)
    each(w('trap', 0), .26, .11)
    each(w('but', 8), .22, .16)
    each(w('four', 5), .22, .12)
    each(w('four', 7), .18, .08)
    each(w('no', 8), .20, .08)
    each(w('inc', 17) - .05, .20, .08)
    each(w('rule', 8), .20, .08)
    each(w('both', 8), .20, .09)
    hops += [(1, w('common', 4), .22), (2, w('common', 4), .22), (3, w('common', 4) + .22, .22), (4, w('common', 4) + .22, .22)]      # rows
    hops += [(1, w('common', 6), .22), (3, w('common', 6), .22), (2, w('common', 6) + .22, .22), (4, w('common', 6) + .22, .22)]      # columns
    each(w('uni', 5), .20, .09)
    hops += [(1, w('uni', 9), .30), (4, w('uni', 10), .30), (2, w('uni', 14), .30)]
    for n in DIE_XY:
        P['hop%d' % n] = [(a, h) for k, a, h in hops if k == n]
    plucks = [('r12', w('cup', 8)), ('c24', w('cup', 10)), ('r12', w('no', 6)), ('c24', w('no', 6) + .1), ('c13', w('no', 6) + .2), ('r34', w('no', 6) + .3),
              ('r12', w('no', 10)), ('r34', w('no', 10) + .08), ('c13', w('no', 10) + .16), ('c24', w('no', 10) + .24)]
    P['plucks'] = plucks
    P['knocks'] = knocks
    P['touch'] = touch
    P['cuts'] = dict(a1=cut_a1, c2=cut_c2, a2=cut_a2)
    _cache[id(T)] = P
    return P


def shake(t, knocks):
    """The drawer rattles after a divider lands: a short, quickly dying sway."""
    sx = sz = 0.
    for a, k in knocks:
        u = t - a
        if 0 < u < 1.0:
            env = math.exp(-u / .085)
            sx += k * .032 * env * math.sin(2 * PI * 6.5 * u)
            sz += k * .016 * env * abs(math.sin(2 * PI * 6.5 * u))
    return sx, sz


# ------------------------------------------------------------------ cameras
A = dict(c=(0, .5, .3), r=14.0, az=0, el=62)
B = dict(c=(0, .45, .3), r=13.3, az=0, el=88)
C = dict(c=(0, -.15, .45), r=12.6, az=0, el=48)
C2 = dict(c=(0, -.15, .45), r=11.8, az=0, el=48)
Dd = dict(c=(0, .9, .3), r=15.5, az=14, el=52)


def shots(T):
    w = T.at
    return [(0, A), (w('rel', 13) + .5, A),
            (w('ask', 0) - .20, B), (w('trap', 6) + .10, A), (w('but', 19) + .24, C), (w('four', 7) + .52, B),
            (w('eq', 0) + 1.05, Dd), (w('common', 9) + .24, B), (w('no', 10) + .33, A)]


def cuts(T):
    return [t for t, _ in shots(T)][2:]


def camera(t, T):
    cur = A
    for a, c in shots(T):
        if t >= a:
            cur = c
    if cur is C:                                          # the close one drifts in a little
        a = w4 = T.at('four', 0) - .29
        cur = {**C, 'r': C['r'] + (C2['r'] - C['r']) * ease((t - a) / 4.4)}
    loc = orbit(cur['c'], cur['r'], cur['az'], cur['el'])
    return {'loc': loc, 'to': cur['c'], 'lens': 50, 'fstop': 6.3, 'focus': (cur['c'][0], cur['c'][1], .3)}


def pose(t, T):
    P = plan(T)
    sx, sz = shake(t, P['knocks'])
    obj = {'drawer': (0, 0, 0)}
    for n in ('cross', 'along'):
        obj[n] = P[n].at(t)
    for n in DIE_XY:
        p = P['d%d' % n].at(t)
        obj['d%d' % n] = (p[0], p[1], p[2] + sum(hop(t, a, .30, h) for a, h in P['hop%d' % n]), 0, 0, 0)
    pl = {h: sum(hop(t, a, .38, .09) for p, a in P['plucks'] if h in PAIRS[p]) for h in HALVES}
    for h in HALVES:
        p = P[h].at(t)
        dn = HALVES[h][0]
        dp = P['d%d' % dn].at(t)
        obj[h] = (p[0] + dp[0] - DIE_XY[dn][0], p[1] + dp[1] - DIE_XY[dn][1], p[2] + pl[h], p[3], p[4], p[5])
    obj = {k: (v[0] + sx, v[1], v[2] + sz, *v[3:]) for k, v in obj.items()}
    return {'objects': obj, 'cam': camera(t, T)}


# ------------------------------------------------------------------ chalk
TABLE = {'o': [0, 0, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}
BLUE, YELLOW = '#58a6ff', '#ffd23a'


def small(d, x, y, h=.2):
    """A hand-drawn subscript 1 or 2 (the font has no subscripts): [(x, y)] strokes, y up."""
    g = {'1': [(.05, .72), (.3, 1.), (.3, 0.)], '2': [(.0, .78), (.12, .96), (.34, 1.), (.52, .9), (.54, .7), (.0, 0.), (.58, 0.)]}[d]
    return [(x + h * px, y + h * py) for px, py in g]


def writing(T):
    w, e, D = T.at, T.end, T.D
    P = dict(plane=TABLE)
    out = []

    def say(text, a, b, x, y, size, col='cream', write=None):
        write = write if write is not None else .5
        c = dict(text=text, a=a, b=b, pos=(x, y), size=size, write=write, **P)
        c['col'] = col
        if col != 'cream':
            c['chalk'] = True
        out.append(c)

    def line(pts, a, b, w_=.05, col='cream', write=.3, seed=1):
        out.append(dict(stroke=pts, a=a, b=b, w=w_, write=write, col=col, chalk=True, seed=seed, **P))

    back = .2
    # the title under the question of frame 0, and again at the end (the question itself comes from object.json)
    say('עידון של חלוקות', -1., 1.38, 0, 2.72, .5, write=0.)
    say('עידון של חלוקות', D - back, D + 1., 0, 2.72, .5, write=min(.35, back * .7))
    out[-2]['fade'] = out[-1]['fade'] = .15
    say('2 תאים', w('set', 10), w('rel', 3), 0, 3.5, .8, write=.5)
    say('זוג', w('rel', 3), w('rel', 13) - .1, 0, 3.5, .9, write=.4)
    say('עידון', w('fine', 4), w('inc', 2), 0, 3.7, 1.0, write=.5)
    say('2 → 4 תאים', w('fine', 6), w('inc', 2), 0, 2.95, .6, write=.6)
    # rel: the relation
    say('היחס "באותו תא"', w('rel', 13), w('ask', 5) - .08, 0, 3.9, .62, write=.9)
    # ask: the exercise
    say('היחס גדל או קטן?', w('ask', 5), w('trap', 0), 0, 3.9, .58, write=1.0)
    # trap: counting cells
    say('2 → 4 תאים', w('trap', 0) + .05, w('but', 4), 0, 3.75, .8, write=.8)
    say('גדל', w('trap', 2) - .1, w('but', 8) - .3, 0, 3.25, 1.0, write=.35)
    line([(-.85, 3.15), (.85, 3.65)], w('but', 0) + .25, w('but', 8) - .3, .07, 'red', .25, 3)       # the red stroke only after "but"
    # but: eight pairs, then four
    say('(1,1),(2,2),(3,3),(4,4)', w('but', 10), w('four', 7) + .45, 0, 4.75, .44, write=1.3)
    say('(1,2),(2,1)', w('but', 12), cut_t(T) - .24, -1.25, 3.95, .44, write=.7)
    say('(3,4),(4,3)', w('but', 18), cut_t(T) - .24, 1.25, 3.95, .44, write=.7)
    say('8 זוגות', w('but', 19), w('four', 5), 0, 3.05, .7, write=.5)
    say('4 זוגות', w('four', 5), w('fine', 0) + .7, 0, 3.05, .7, write=.5)
    # inc: fine and coarse
    say('גסה: {1,2},{3,4}', w('inc', 4), w('rule', 2), 0, 4.15, .40, write=1.0)
    say('עדינה: {1},{2},{3},{4}', w('inc', 2), w('rule', 2), 0, 3.5, .40, write=1.4)
    # rule: more cells, fewer pairs; E1 is contained in E2
    say('יותר תאים', w('rule', 2), w('eq', 0) - .08, 0, 3.95, .8, write=.7)
    say('פחות זוגות', w('rule', 4), w('eq', 0) - .08, 0, 3.2, .8, write=.8)
    say('E ⊆ E', w('rule', 8), w('eq', 0) + 1.0, 0, 2.55, .72, write=.8)
    for x, dg in ((-.50, '1'), (.97, '2')):
        line(small(dg, x - .02, 2.43, .22), w('rule', 8) + .85, w('eq', 0) + 1.0, .035, 'cream', .25, 5 + int(dg))
    say('העדינה', w('rule', 8) + .3, w('eq', 0) + 1.0, -.72, 2.07, .36, write=.5)
    say('הגסה', w('rule', 11), w('eq', 0) + 1.0, .72, 2.07, .36, write=.4)
    # eq: rows and columns
    say('אותה שורה', w('eq', 11), w('cap', 0) - .08, .85, 3.9, .55, BLUE, write=.7)
    say('אותו טור', w('eq', 13), w('cap', 0) - .08, -1.35, 3.9, .55, YELLOW, write=.6)
    # cap: the intersection
    say('שורה', w('cap', 0), w('both', 10), 1.05, 4.0, .75, BLUE, write=.4)
    say('∩', w('cap', 0) + .35, w('both', 10), -.11, 4.0, .75, write=.2)
    say('טור', w('cap', 0) + .55, w('both', 10), -1.05, 4.0, .75, YELLOW, write=.3)
    # both: the intersection is "the same cell"
    say('{1},{2},{3},{4}', w('both', 10), w('cup', 3), 0, 3.3, .5, write=1.2)
    say('החלוקה העדינה המשותפת', w('common', 7), w('cup', 3), 0, 2.75, .42, write=1.4)
    # cup: the union
    say('שורה', w('cup', 3), w('uni', 9) - .08, 1.05, 4.0, .75, BLUE, write=.4)
    say('∪', w('cup', 3) + .3, w('uni', 9) - .08, -.11, 4.0, .75, write=.2)
    say('טור', w('cup', 3) + .5, w('uni', 9) - .08, -1.05, 4.0, .75, YELLOW, write=.3)
    say('(1,2),(2,4)', w('cup', 8), w('comments', 0), 0, 3.3, .5, write=1.4)
    # no: the diagonal is not in it
    dots = [(-.85 + 1.7 * k / 13, .85 - 1.7 * k / 13) for k in range(14)]
    for k in range(0, 14, 2):
        out.append(dict(stroke=[dots[k], dots[k + 1]], a=w('no', 2) + .05 * k, b=w('comments', 0), w=.05, write=.12, col='red', chalk=True, seed=k,
                        plane={'o': [0, 0, .81], 'u': [1, 0, 0], 'v': [0, 1, 0]}))
    say('(1,4)', w('no', 3), w('comments', 0), 0, 2.65, .5, write=.35)
    line([(-.6, 2.62), (.6, 3.05)], w('no', 4) + .25, w('comments', 0), .06, 'red', .25, 11)
    # comments: the rule again, then the new question; the question of frame 0 comes back at the end
    say('יותר תאים', w('comments', 0) + .1, w('comments', 3), 0, 4.2, .8, write=.6)
    say('פחות זוגות', w('comments', 0) + .3, w('comments', 3), 0, 3.4, .8, write=.6)
    say('כמה זוגות?', w('comments', 3), D - back, 0, 3.0, .8, write=.3)
    return out


def cut_t(T):
    return plan(T)['cuts']['a1']


def solids(T):
    return {f'd{n}': (.345, .70) for n in DIE_XY}


def sounds(T):
    w, D = T.at, T.D
    P = plan(T)
    out = []
    for t, k in P['knocks']:
        out.append(dict(kind='knock', t=t, gain=.42 * k, pan=0, pitch=.75))
    for t, kind in P['touch']:
        out.append(dict(kind=kind, t=t, gain=.34, pan=-.3, pitch=1.1))
    for n in ('cross', 'along'):
        for s in P[n].segs:
            if abs(s['to'][0]) > 5 or abs(s['frm'][0]) > 5:
                out.append(dict(kind='slide', t=s['a'], len=s['d'], gain=.16, pan=.5 if n == 'along' else -.5))
    for h in HALVES:
        for s in P[h].segs:
            if s['frm'][:3] != s['to'][:3] and s['f'] is ease and h in ('r12a', 'c13a', 'r34b', 'c24b'):
                out.append(dict(kind='paper', t=s['a'], len=s['d'], gain=.12, pan=.2))
    for t in (P['cuts']['a1'], P['cuts']['c2'], P['cuts']['a2']):
        out += [dict(kind='tick', t=t, gain=.3, pan=-.25), dict(kind='tick', t=t + .02, gain=.28, pan=.25)]
    for k, ((_, a), _) in enumerate(zip(P['plucks'], range(len(P['plucks'])))):
        out.append(dict(kind='click', t=a + .1, gain=.14, pan=0))
    for n in DIE_XY:
        for a, h in P['hop%d' % n]:
            out.append(dict(kind='knock', t=a + .29, gain=.10, pan=max(-.6, min(.6, DIE_XY[n][0] / 2)), pitch=1.5))
    for i in writing(T):
        if i.get('write') and i['a'] > 0:
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.12))
    return out
