"""7.7 חשבון שאריות ב-Z_n: the dial turns by clicks (7 clicks = a whole turn, which disappears), the chain is pulled one link for every
multiplication (a straight line that never comes back). All times come from the words; the same list of moves makes the sounds.
Dial = clicks, unwrapped (the picture shows it modulo 7). Chain = links that have passed under the mark."""
import math
from bisect import bisect_right

from object_kit import ink
from object_kit.core import clamp, ease, go, orbit

PITCH, YC, DELTA = .4, 2.35, 360 / 7
DIAL_Z = .73
PL = {'o': [0, 0, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}                # chalk on the bench

# camera views: (look at x, y, z, distance, degrees aside, degrees up)
VA = (0., .9, 0., 12.6, 0., 58.)        # A front, high: the whole lock, the chain, chalk above
VB = (.1, 1.0, .15, 12.0, -10., 45.)    # B low, along the chain
VC = (0., .7, 0., 13.0, 0., 87.)       # C straight down
VD = (0., .8, .25, 11.4, 0., 55.)       # D close to the mark
CAMS = [(20.9, 22.1, VB), (24.7, 25.9, VA), (33.3, 34.6, VD), (46.3, 47.5, VA), (52.2, 53.5, VC), (64.2, 65.5, VA),
        (82.5, 83.8, VD), (93.0, 94.0, VB), (95.1, 96.4, VD), (101.5, 102.8, VA)]


def tw(text, size):
    """Width of a chalk text in scene units."""
    return ink.layout(text, 100 * size)[1] / 100


# ------------------------------------------------------------------ tracks
class Trk:
    """A number that moves in eased steps, one after the other (never two at once)."""

    def __init__(self, v=0.):
        self.t, self.seg, self.v0, self.cur, self.free = [], [], v, v, -1e9

    def to(self, t0, dur, v1, f=ease):
        if t0 < self.free - 1e-6:
            raise ValueError(f'a move at {t0:.2f} s starts before the last one ended at {self.free:.2f} s')
        self.t.append(t0)
        self.seg.append((t0, dur, self.cur, v1, f))
        self.cur, self.free = v1, t0 + dur

    def by(self, t0, dur, dv, f=ease):
        self.to(t0, dur, self.cur + dv, f)

    def val(self, t):
        i = bisect_right(self.t, t) - 1
        if i < 0:
            return self.v0
        a, d, x, y, f = self.seg[i]
        u = (t - a) / d
        return y if u >= 1 else x + (y - x) * f(max(0., u))


def peak(p):
    """A pull that speeds up until p of the way (in time) and then brakes: position(u), 0..1."""
    def f(u):
        u = clamp(u)
        return u * u / p if u <= p else p + (2 * (u - p) - (u * u - p * p)) / (1 - p)
    return f


_cache = {}


def plan(T):
    if id(T) in _cache:
        return _cache[id(T)]
    w, e, D = T.at, T.end, T.D
    S, A, G = Trk(0.), Trk(0.), Trk(0.)          # chain (links), dial (clicks), a tug of the chain that does not turn the dial
    snd = []

    def knock(t, g=.30):
        snd.append(dict(kind='clack', t=t, gain=g, pan=0., pitch=.5))

    def whoosh(t, d, g=.10):
        snd.append(dict(kind='air', t=t, len=d, gain=g, pan=0.))

    def click(t, d=.11):                          # one click, the middle of it at t + d / 2
        A.by(t, d, 1)
        snd.append(dict(kind='click', t=t + d * .5, gain=.17, pan=0., pitch=.72))

    def clicks(centres, d=.11):
        for c in centres:
            click(c - d / 2, d)

    def spin(t, d, n, close=True):
        A.by(t, d, n)
        whoosh(t, d)
        if close:
            knock(t + d - .03)

    def land(t):
        snd.append(dict(kind='clack', t=t, gain=.20, pan=.1, pitch=.78))

    def link(k, t, d):
        """Link k slides under the mark and the dial clicks 1, 2, 4, 1, 2, 4 ... times inside it."""
        if abs(S.cur - (k - 1)) > 1e-9:
            raise ValueError(f'link {k} comes after link {S.cur:g}')
        S.to(t, d, k)
        n = 1 << ((k - 1) % 3)
        sp = .6 * d / n
        cd = min(.11, sp * .9)
        for j in range(n):
            click(t + .2 * d + sp * j + (sp - cd) / 2, cd)
        snd.append(dict(kind='slide', t=t, len=d, gain=.05, pan=.1))
        land(t + d - .02)

    def fast(k, t0, t1, p, turns, home):
        """The chain flies to link k; the dial whirls `turns` turns and ends on `home` (mod 7)."""
        f = peak(p)
        S.to(t0, t1 - t0, k, f)
        dv = (home - A.cur) % 7 + 7 * turns
        A.to(t0, t1 - t0, A.cur + dv, f)
        whoosh(t0, t1 - t0, .16)
        last = -1.
        for i in range(int((t1 - t0) * 400)):
            t = t0 + i / 400
            if int(S.val(t)) != int(S.val(t - .0025)) and t - last > .045:
                snd.append(dict(kind='clack', t=t, gain=.07, pan=.1, pitch=.9))
                last = t
        knock(t1 - .02, .22)

    def rewind(t0, d, home, turns=1):
        """The chain is pulled back to its start, the dial turns back to `home` (mod 7)."""
        S.to(t0, d, 0.)
        A.by(t0, d, -((A.cur - home) % 7) - 7 * turns)
        whoosh(t0, d, .13)
        knock(t0 + d - .03, .22)

    # ---- hook: two turns, a knock, 0 again
    spin(.25, 1.65, 14)
    # ---- dial: 1, 2, 3 ... 6
    clicks([5.20, 5.64, 6.03, 6.42, 6.82, 7.20])
    # ---- turn: the seventh click is 0; a whole turn in one go
    clicks([w('turn', 3) + .1])
    spin(w('turn', 4) + .02, .85, 7)
    # ---- rem: a turn, then three clicks: 3
    spin(w('rem', 2) - .02, .70, 7)
    clicks([13.42, 13.58, 13.72])
    spin(16.85, .55, 4, close=False)                                  # on to 0
    click(w('pow', 5) + .02 - .055)                                   # one click: 1
    # ---- pow: the chain is pulled 27 links, faster and faster; the dial whirls and lands on 1
    fast(27, w('pow', 7), 24.30, .78, 8, 1)
    rewind(24.75, 1.0, 1, 2)
    # ---- trap: two links: 1, 2, 4
    link(1, 31.15, .80)
    link(2, 32.00, .90)
    # ---- but: back to the start, the dial on 1
    rewind(36.25, .8, 1, 0)
    # ---- seven: seven links: 2, 4, 1, 2, 4, 1, 2
    for k, t in enumerate([39.10, 39.95, 40.80, 41.65, 42.50, 43.35], 1):
        link(k, t, .70)
    link(7, 45.30, .90)
    # ---- add: the chain back, the dial to 0; a turn and three clicks, twice
    rewind(46.50, .90, 0, 0)
    t = w('add', 4) + .02
    spin(t, .30, 7)
    clicks([t + .30 + .08 + .13 * j for j in range(3)], .10)
    t = w('add', 6) + .02
    spin(t, .30, 7)
    clicks([t + .30 + .08 + .13 * j for j in range(3)], .10)
    # ---- mul: 0 again; two short turns on "again and again"; three turns and six clicks; a thousand clicks
    click(52.30)
    spin(w('mul', 11) - .04, .28, 7)
    spin(w('mul', 12), .28, 7)
    spin(w('k', 0) + .06, 1.10, 21)
    clicks([63.08, 63.26, 63.44, 63.62, 63.77, 63.92])
    spin(64.00, 1.30, 42)
    # ---- rule: a whole turn, back to 6; the chain is pulled tight without turning the dial
    spin(w('rule', 3) + .02, .70, 7)
    G.to(w('rule', 10) + .02, .45, .35)
    G.to(w('rule', 10) + .55, .45, 0.)
    snd.append(dict(kind='slide', t=w('rule', 10) + .02, len=.9, gain=.07, pan=.1))
    # ---- eqv: a turn on "dividing"
    spin(w('eqv', 5) + .02, .60, 7)
    # ---- sat: 0 on "seven"; a thousand clicks from Sunday: 6
    click(w('sat', 1) - .05)
    spin(w('sat', 7) + .10, 1.15, 34)
    # ---- cube: 6 -> 1 (two clicks), then 2, 4, 8 = 1
    clicks([83.30, 83.50])
    link(1, 85.05, .90)
    link(2, 86.00, 1.10)
    link(3, 87.15, 1.70)
    # ---- trip: three more links, then the chain flies (99 links), then the last one
    link(4, 90.95, .70)
    link(5, 91.70, .70)
    link(6, 92.45, .75)
    fast(99, 93.40, 97.30, .60, 8, 1)
    S.to(98.20, 1.95, 100.)
    land(100.13)
    click(100.245)
    # ---- comments: the chain is pulled back, the dial to 0
    rewind(102.95, 1.45, 0, 2)
    out = dict(S=S, A=A, G=G, snd=snd)
    _cache[id(T)] = out
    return out


def pose(t, T):
    P = plan(T)
    s, a, g = P['S'].val(t), P['A'].val(t), P['G'].val(t)
    m = a % 7
    if abs(m - round(m)) < 1e-9:
        m = float(round(m)) % 7
    c = VA
    for t0, t1, v in CAMS:
        c = go(t, t0, t1, c, v)
    return {'objects': {'dial': (0., 0., DIAL_Z, 0., 0., math.radians(m * DELTA)), 'chain': (PITCH * s + g, YC, 0.)},
            'cam': {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 8., 'focus': c[:3]}}


# ------------------------------------------------------------------ chalk
def writing(T):
    w, e, D = T.at, T.end, T.D
    out = []

    def ch(text, a, b, x, y, size, write=.3, col='cream', **kw):
        out.append(dict(text=text, a=a, b=b, write=write, size=size, col=col, plane=PL, pos=(x, y), **kw))

    BS, EY = 1.3, 4.55                                      # the question's 2 (frame 0): size, baseline
    BX = -(tw('2', BS) + .03 + tw('100', BS / 2)) / 2 + tw('2', BS) / 2

    def expo(exp, size=BS * .5):
        return BX + tw('2', BS) / 2 + .03 + tw(exp, size) / 2

    def row(items, x_left, y, s, a, b, tail=None, ta=None, tw_=.8, tf=.75):
        """base and exponent (and a tail text) written on one baseline from x_left."""
        base, exp = items
        ch(base, a, b, x_left + tw(base, s) / 2, y, s, .2)
        xe = x_left + tw(base, s) + .03 + tw(exp, s * .5) / 2
        ch(exp, a, b, xe, y + s * .45, s * .5, .2)
        if tail:
            x0 = x_left + tw(base, s) + .03 + tw(exp, s * .5) + .14
            ch(tail, ta or a, b, x0 + tw(tail, s * tf) / 2, y, s * tf, tw_)

    def span(base, exp, tail, s, tf=.75):
        return tw(base, s) + .03 + tw(exp, s * .5) + (.14 + tw(tail, s * tf) if tail else 0.)

    def centred(texts, size, gap=.14):
        wid = [tw(t, size) for t in texts]
        x, xs = -(sum(wid) + gap * (len(wid) - 1)) / 2, []
        for q in wid:
            xs.append(x + q / 2)
            x += q + gap
        return xs

    # ---- frame 0: the 2 and 100 (the question line is in object.json) and the small line under the lock; the same again at the very end
    q_end = w('dial', 3) - .25
    back = .42
    ch('2', -1., q_end, BX, EY, BS, 0.)
    for a, b, wr in ((-1., q_end, 0.), (D - back, D + 1., .28)):
        ch('100', a, b, expo('100'), EY + BS * .45, BS * .5, wr)
        ch('חשבון שאריות', a, b, 0., -1.72, .30, wr)
    # ---- dial, turn: the count, in chalk, in the empty part above the lock
    ch('קליק = ספרה', w('dial', 4), w('turn', 0) - .2, 0., 4.55, .62, .5)
    ch('7 קליקים = סיבוב', w('turn', 3), w('rem', 0) - .25, 0., 4.55, .56, .9)
    # ---- rem: 10 = 7 + 3, then the 3 once more
    ch('10 = 7 + 3', 11.45, 17.0, 0., 4.95, .62, 1.85)
    ch('3', w('rem', 8), 17.0, 0., 3.75, .9, .3)
    # ---- pow: 2, 100
    ch('2', w('pow', 1), w('but', 4), BX, EY, BS, .25)
    ch('100', w('pow', 3), w('trap', 10) + .02, expo('100'), EY + BS * .45, BS * .5, .3)
    # ---- trap: 100 = 98 + 2, the 100 becomes 2, 2 squared is 4
    ch('100 = 98 + 2', w('trap', 6), w('trap', 12) - .1, 0., 3.75, .55, 1.2)
    ch('2', w('trap', 11), w('but', 4), expo('2'), EY + BS * .45, BS * .5, .25)
    xr = expo('2') + tw('2', BS / 2) / 2 + .12
    ch('= 4', w('trap', 15), w('but', 4), xr + tw('= 4', BS * .8) / 2, EY, BS * .8, .5)
    xl, xe = BX - tw('2', BS) / 2 - .1, xr + tw('= 4', BS * .8) + .1
    out.append(dict(stroke=[(xl, EY - .2), (xe, EY + .75)], a=w('but', 0), b=w('but', 4), write=.35, w=.075, plane=PL, col='red', chalk=True))
    # ---- but: 100 multiplications
    ch('100 הכפלות', w('but', 4), w('seven', 8), 0., EY - .2, .6, .6)
    # ---- seven: 128 = 7 * 18 + 2
    ch('128 = 7·18 + 2', w('seven', 8), w('add', 0) - .2, 0., 3.8, .5, .85)
    # ---- add: 10 + 10, then 3 + 3 = 6
    ch('10 + 10', w('add', 4), 52.2, 0., 4.25, .7, 1.15)
    ch('3 + 3 = 6', w('add', 8), 52.2, 0., 3.65, .6, 1.0)
    # ---- mul: 10 . 10 . 10 and each 10 becomes a 3, = 27, 1000 -> 6 (straight from above)
    ms = .7
    X10 = centred(('10', '·10', '·10'), ms)
    X3 = centred(('3', '·3', '·3', '= 27'), ms)
    tx = (w('mul', 15) + .1, w('mul', 15) + .65, w('mul', 15) + 1.2)
    ten, three = ('10', '·10', '·10'), ('3', '·3', '·3')
    ta = (w('mul', 3), w('mul', 5), w('mul', 7))
    for i in range(3):
        ch(ten[i], ta[i], tx[i], X10[i], 3.65, ms, .25)
        ch(three[i], tx[i], 63.95, X3[i], 3.65, ms, .25)
    ch('= 27', w('k', 2), 63.95, X3[3], 3.65, ms, .3)
    ch('1000 → 6', 64.0, w('rule', 3) - .15, 0., 3.65, ms, .5)
    # ---- rule
    ch('מחברים או כופלים:', w('rule', 3), w('eqv', 4), 0., 4.9, .52, .9)
    ch('מחליפים', w('rule', 3) + .55, w('eqv', 4), 0., 4.35, .52, .5)
    ch('המעריך: לא', w('rule', 10), w('eqv', 4), 0., 3.8, .52, .6)
    # ---- eqv, sat: 1000 = 6 (mod 7); then the rule in letters; Saturday
    ch('1000 ≡ 6 (mod 7)', w('eqv', 7), w('eqv', 10) - .05, 0., 4.6, .46, 1.0)
    for k, (text, y) in enumerate((('a ≡ c, b ≡ d', 4.95), ('a + b ≡ c + d', 4.35), ('a·b ≡ c·d', 3.75))):
        ch(text, w('eqv', 10) - .02 + .2 * k, w('sat', 11) - .05, 0., y, .52, .4)
    ch('שבת', w('sat', 11), w('cube', 1) - .12, 0., 4.95, .7, .3)
    ch('1000 ≡ 6 (mod 7)', w('sat', 11) + .1, w('cube', 1) - .12, 0., 4.15, .5, .7)
    # ---- cube: 2^100 again, 8 = 7 + 1
    ch('2', w('cube', 1), w('cube', 7) - .03, BX, EY, BS, .25)
    ch('100', w('cube', 1), w('cube', 7) - .03, expo('100'), EY + BS * .45, BS * .5, .3)
    ch('8 = 7 + 1', w('cube', 7), w('trip', 2) - .03, 0., 4.6, .9, .6)
    # ---- trip: 2 cubed = 1 (mod 7)
    s = .68
    row(('2', '3'), -span('2', '3', '≡ 1 (mod 7)', s) / 2, 4.3, s, w('trip', 2), w('ans', 3) - .02, '≡ 1 (mod 7)', w('trip', 2) + .1, 1.0)
    # ---- ans: 99 = 3 * 33, then 2^100 = 2 (mod 7)
    ch('99 = 3·33', w('ans', 3), w('ans', 9) - .03, 0., 4.3, .8, .8)
    s = .78
    wtot = tw('2', s) + .03 + tw('100', s * .5) + .14 + tw('≡', s * .75) + .14 + tw('2', s) + .1 + tw('(mod 7)', s * .5)
    x0 = -wtot / 2
    row(('2', '100'), x0, 4.3, s, w('ans', 9), w('comments', 2) - .05, '≡', w('ans', 9) + .3, .25)
    x1 = x0 + tw('2', s) + .03 + tw('100', s * .5) + .14 + tw('≡', s * .75) + .14
    ch('2', w('ans', 13), w('comments', 2) - .05, x1 + tw('2', s) / 2, 4.3, s, .3)
    ch('(mod 7)', w('ans', 13), w('comments', 2) - .05, x1 + tw('2', s) + .1 + tw('(mod 7)', s * .5) / 2, 4.3, s * .5, .4)
    # ---- comments: only "the exponent: no" and 2^50, whole, from "after"; the question of frame 0 comes back
    ch('2', w('comments', 2), D + 1., BX, EY, BS, .3)
    ch('50', w('comments', 2) + .15, D - back - .02, expo('50'), EY + BS * .45, BS * .5, .3)
    ch('המעריך: לא', w('comments', 2) + .5, D - back - .02, 0., 3.8, .56, .5)
    return out


def sounds(T):
    out = [dict(s) for s in plan(T)['snd']]
    for i in writing(T):
        if i.get('write') and i['a'] > 0 and i['a'] < T.D - .3:
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.11, pan=0.))
    out.append(dict(kind='pencil', t=T.D - .42, len=.3, gain=.11, pan=0.))
    return out
