"""7.13: pizza box, shoe box and carton. Everything is moved by hand (slides on the floor, one thing at a time), and every move starts on its word.
Boxes: pizza (-1.2, .9), shoe (2.15, .9), carton opening to the camera at y = 5.35, masking tape on the floor in front. Times come from T.at / T.end."""
import math

from object_kit.core import clamp, ease, go, orbit

D2R = math.pi / 180
X, Y, Z, YAW, RY, LID = range(6)
IDX = {'x': X, 'y': Y, 'z': Z, 'yaw': YAW, 'ry': RY, 'lid': LID}

PX, PY = -1.4, .9              # pizza home
SX, SY = 1.95, .9              # shoe home
CY = 5.35                      # carton home (its middle; the opening is 2.05 in front of it)
F = .02                        # a box on the floor
RIMZ = 1.14                    # top edge of the shoe box
STUCK = 21.5                   # the pizza lid resting on the shoe box inside the pizza box
HANG = 212                     # the shoe lid hanging open at its right side, almost on the floor
TAPE = dict(o=[-.9, -2.65, .03], u=[1, 0, 0], v=[0, 2, 0])          # v is stretched against the perspective, so the letters stay tall
FLAP = dict(o=[0, -.04, 0], u=[1, 0, 0], v=[0, 0, 1], on='flap')
WALL = dict(o=[0, 10.96, 6.75], u=[1, 0, 0], v=[0, 0, 1])
PIZZA_TOP = dict(o=[0, 0, .507], u=[1, 0, 0], v=[0, 2.8, 0], on='pizza')
PIZZA_IN = dict(o=[0, -.35, .075], u=[1, 0, 0], v=[0, 1, 0], on='pizza')
SHOE_FRONT = dict(o=[0, -1.66, .55], u=[1, 0, 0], v=[0, 0, 1], on='shoe')
TISSUE = dict(o=[0, .75, .37], u=[1, 0, 0], v=[0, 1, 0], on='shoe')


# ------------------------------------------------------------------ one actor = a start state and a list of moves, one after the other
class Actor:
    def __init__(self, name, start):
        self.name, self.start, self.segs, self.end = name, list(start), [], -1e9

    def _add(self, a, d, fn, f=ease, **meta):
        if a < self.end - 1e-6:
            raise ValueError(f'{self.name}: the move at {a:.2f} s starts before the last one ended at {self.end:.2f} s')
        self.segs.append(dict(a=a, d=d, fn=fn, f=f, **meta))
        self.end = a + d
        return self

    def to(self, a, d, f=ease, **kw):
        tgt = {IDX[k]: v for k, v in kw.items()}
        return self._add(a, d, lambda s, u: [v + (tgt[i] - v) * u if i in tgt else v for i, v in enumerate(s)], f, kind='slide' if ('x' in kw or 'y' in kw) else 'turn')

    def path(self, a, d, pts, f=ease, **kw):
        """Along the corners pts = [(x, y), ...] (the first one is where it is), while the other numbers change."""
        tgt = {IDX[k]: v for k, v in kw.items()}

        def fn(s, u):
            P = [(s[0], s[1])] + list(pts)
            L = [0.]
            for p, q in zip(P, P[1:]):
                L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
            k = u * L[-1]
            for i in range(1, len(P)):
                if k <= L[i] + 1e-9:
                    r = (k - L[i - 1]) / max(L[i] - L[i - 1], 1e-9)
                    x, y = P[i - 1][0] + (P[i][0] - P[i - 1][0]) * r, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * r
                    break
            else:
                x, y = P[-1]
            out = [v + (tgt[i] - v) * u if i in tgt else v for i, v in enumerate(s)]
            out[0], out[1] = x, y
            return out
        return self._add(a, d, fn, f, kind='slide')

    def hop(self, a, d, h):
        return self._add(a, d, lambda s, u: [v + h * math.sin(math.pi * u) if i == Z else v for i, v in enumerate(s)], ease, kind='hop')

    def custom(self, a, d, fn, kind='slide'):
        return self._add(a, d, fn, ease, kind=kind)

    def at(self, t):
        s = list(self.start)
        for g in self.segs:
            if t <= g['a']:
                return s
            u = clamp((t - g['a']) / g['d'])
            s = g['fn'](s, g['f'](u))
            if u < 1:
                return s
        return s

    def after(self, t):
        return self.at(t + 1e-6)


def climb_up(xr, x0):
    """The pizza box gets onto the shoe box: first it leans on the top edge of the shoe box, then it climbs up along it and lies down on the opening."""
    phi0 = math.asin((RIMZ - F) / 3.8)

    def lean(u):
        phi = phi0 * u
        return [x0 * (1 - u) + (xr - 1.9 * math.cos(phi)) * u, None, F + 1.9 * math.sin(phi), None, -phi / D2R]

    def climb(u):
        s0 = 1.9 - 2.85 * u
        phi = phi0 * (1 - u)
        return [xr - s0 * math.cos(phi), None, RIMZ - s0 * math.sin(phi), None, -phi / D2R]
    return lean, climb


def merge(s, v):
    return [a if b is None else b for a, b in zip(s, v + [None] * (len(s) - len(v)))]


_cache = {}


def build(T):
    if id(T) in _cache:
        return _cache[id(T)]
    w, e = T.at, T.end
    snd = []

    def S(kind, t, gain=.25, pan=0., **kw):
        snd.append(dict(kind=kind, t=t, gain=gain, pan=pan, **kw))

    P = Actor('pizza', (PX, PY, F, 0, 0, 0))
    H = Actor('shoe', (SX, SY, F, 0, 0, 0))
    C = Actor('carton', (0, CY, 0, 0, 0, 0))             # x, y, -, -, -, the flap leaning back (degrees)
    # ---------------------------------------------------------------- hook: both lids pop up and slap shut
    P.to(.28, .20, lid=46).to(.50, .16, lid=0)
    H.to(.92, .20, lid=42).to(1.14, .16, lid=0)
    S('thump', .66, .34, -.3)
    S('thump', 1.30, .30, .3)
    # ---------------------------------------------------------------- trap: each box moves a little on its name; the shoe box runs into the pizza box
    P.hop(w('trap', 0) + .02, .34, .2)
    H.hop(w('trap', 1) + .04, .34, .2)
    C.hop(w('trap', 3) + .04, .38, .12)
    P.hop(w('trap', 6) + .02, .30, .14)
    H.to(w('trap', 8) + .05, .40, x=PX + 2.85)
    H.to(w('trap', 10) + .02, .45, x=SX)
    C.to(w('trap', 11) + .0, .40, y=5.05)
    C.to(w('trap', 12) + .75, .50, y=CY)
    for k, a in ((0, 0), (1, 1), (3, 3)):
        S('knock', w('trap', a) + .34, .22, (-.3, .3, 0)[k % 3], pitch=1.3 - .25 * (a == 3))
    S('knock', w('trap', 6) + .30, .18, -.3, pitch=1.4)
    S('thump', w('trap', 8) + .45, .40, .1)
    S('thump', w('trap', 11) + .40, .30, 0)
    # ---------------------------------------------------------------- but: the pizza box lies on the shoe box like a roof, then the shoe box goes inside it and the lid stays open
    t0 = w('but', 0) + .02
    H.to(t0, .45, x=1.4)
    P.to(t0 + .05, .42, x=-1.6)
    H.to(t0 + .47, .55, lid=HANG)
    S('slide', t0, .2, 0, len=.45)
    S('paper', t0 + .47, .22, .3, len=.55)
    xr = 1.4 - .95
    lean, climb = climb_up(xr, -1.6)
    tl = w('but', 2) + .02
    P.custom(tl, .30, lambda s, u: merge(s, lean(u)))
    P.custom(tl + .32, .62, lambda s, u: merge(s, climb(u)))
    S('thump', tl + .30, .30, -.1)
    S('slide', tl + .32, .22, 0, len=.62)
    S('thump', tl + .94, .26, .1)
    td = tl + 1.2
    P.custom(td, .50, lambda s, u: merge(s, climb(1 - u)))
    P.custom(td + .52, .26, lambda s, u: merge(s, lean(1 - u)))
    S('slide', td, .2, 0, len=.5)
    S('thump', td + .78, .26, -.3)
    P.to(td + .85, .42, lid=95)
    S('knock', td + 1.2, .2, -.3, pitch=.8)
    # the shoe box goes round to the front, turns a quarter and slides in under the lid
    H.to(td + .5, .38, lid=0)                          # the shoe lid shuts once the pizza box is off the shoe box
    S('paper', td + .5, .2, .3, len=.4)
    ts = td + .9
    H.path(ts, .45, [(1.4, -3.1)])                       # straight forward first, lid shut, no turning next to the pizza box
    H.path(ts + .45, .7, [(-1.6, -3.1)], yaw=90)
    H.path(ts + 1.15, .5, [(-1.6, PY - .9)])
    S('slide', ts, .26, -.2, len=1.65)
    S('thump', ts + 1.65, .34, -.4)
    tc = ts + 1.75
    P.to(tc, .38, lid=STUCK)
    S('thump', tc + .38, .36, -.3)
    # the carton comes forward, reaches the pizza box and pushes both boxes ahead of it, stops, and goes back
    tk = tc + .44
    C.to(tk, .6, y=4.5)
    P.custom(tk, .6, lambda s, u: [s[0], min(s[1], CY + (4.5 - CY) * u - 2.05 - 1.9)] + s[2:])
    H.custom(tk, .6, lambda s, u: [s[0], s[1] + min(0., CY + (4.5 - CY) * u - 3.95 - PY)] + s[2:])
    S('slide', tk, .22, 0, len=.6, pitch=.8)
    S('thump', tk + .35, .36, 0)
    tk2 = tk + .75
    C.to(tk2, .5, y=CY)
    P.to(tk2 + .25, .35, y=PY)
    H.to(tk2 + .25, .35, y=PY - .9)
    S('slide', tk2, .22, 0, len=.55, pitch=.8)
    # everything back to the places: the shoe box out of the pizza box and round, the lids closed
    tx = w('but', 14) - .05
    assert tx >= tk2 + .6, (tx, tk2)
    H.path(tx, .72, [(-1.6, -3.1)])
    H.path(tx + .78, .85, [(SX, -3.1)], yaw=0)
    H.path(tx + 1.68, .60, [(SX, SY)])
    S('slide', tx, .24, -.3, len=.72)
    S('slide', tx + .78, .2, 0, len=.85)
    S('slide', tx + 1.68, .22, .3, len=.6)
    S('thump', tx + 2.28, .26, .3)
    P.to(tx + 1.75, .40, lid=0)
    S('thump', tx + 2.15, .36, -.3)
    # ---------------------------------------------------------------- small: the pizza box goes into the carton and out, then the shoe box
    tp = w('small', 1) - .3
    P.path(tp, 1.3, [(-.98, PY), (-.98, CY)])
    S('slide', tp, .26, -.1, len=1.3)
    tq = w('small', 6) - .05
    P.path(tq, 1.2, [(-.98, PY), (PX, PY)])
    S('slide', tq, .26, -.1, len=1.2)
    C.to(w('small', 7) + .05, .5, y=4.95)
    S('thump', w('small', 7) + .55, .3, 0)
    # ---------------------------------------------------------------- member: the shoe box goes into the carton and comes out
    tm = w('member', 2) - .1
    H.path(tm, .85, [(1.9, SY), (1.9, CY - .15)])
    H.path(tm + 1.1, .85, [(1.9, SY), (SX, SY)])
    S('slide', tm, .26, .2, len=.85)
    S('slide', tm + 1.1, .26, .2, len=.85)
    # ---------------------------------------------------------------- rule: the carton steps back, the pizza box opens and is pushed against the shoe box
    C.to(w('rule', 0) + .2, .6, y=CY)
    C.to(w('rule', 0) + .9, .9, lid=16)
    P.to(w('rule', 5) - .15, .6, lid=95)
    S('knock', w('rule', 5) + .45, .2, -.3, pitch=.8)
    P.to(w('rule', 9) - .05, .45, x=SX - 2.85)
    S('thump', w('rule', 9) + .4, .34, .1)
    # ---------------------------------------------------------------- both: the shoe box lid opens
    H.to(w('both', 6) - .02, .6, lid=100)
    S('paper', w('both', 6), .2, .3, len=.5)
    # ---------------------------------------------------------------- first: lids shut, boxes apart; both try the tape and stay in front of it
    C.to(w('first', 0) - .4, .9, lid=0)
    t1 = w('first', 0) + .02
    P.to(t1, .55, lid=0)
    H.to(t1 + .05, .55, lid=0)
    S('thump', t1 + .55, .30, -.3)
    S('thump', t1 + .60, .26, .3)
    P.to(t1 + .85, .5, x=PX)
    S('slide', t1 + .85, .2, -.2, len=.5)
    P.to(w('first', 5) - .06, .42, y=-.1)
    P.to(w('first', 5) + .40, .38, y=PY)
    H.to(w('first', 6) + .00, .36, y=-.35)
    H.to(w('first', 6) + .40, .34, y=SY)
    S('slide', w('first', 5) - .06, .22, -.2, len=.42)
    S('slide', w('first', 6) + .0, .22, .2, len=.36)
    S('thump', w('first', 5) + .36, .26, -.2)
    S('thump', w('first', 6) + .34, .26, .2)
    # ---------------------------------------------------------------- always: the shoe box goes into the carton and out, the carton comes forward
    ta = w('always', 4) - .18
    H.path(ta, .55, [(1.9, SY), (1.9, CY)])
    H.path(ta + .62, .55, [(1.9, SY), (SX, SY)])
    S('slide', ta, .24, .2, len=.55)
    S('slide', ta + .62, .24, .2, len=.55)
    ta2 = w('always', 7) - .25
    C.to(ta2, .55, y=4.45)
    P.custom(ta2, .55, lambda s, u: [s[0], min(s[1], CY + (4.45 - CY) * u - 2.05 - 1.9)] + s[2:])
    H.custom(ta2, .55, lambda s, u: [s[0], min(s[1], CY + (4.45 - CY) * u - 2.05 - 1.66)] + s[2:])
    C.to(w('always', 8) + .15, .5, y=CY)
    P.to(w('always', 8) + .5, .4, y=PY)
    H.to(w('always', 8) + .5, .4, y=SY)
    S('slide', ta2, .22, 0, len=.55, pitch=.8)
    S('thump', ta2 + .4, .32, 0)
    # ---------------------------------------------------------------- total: without the pizza box, the shoe box goes into the carton and comes out
    P.path(w('total', 0) + .02, 1.0, [(-4.0, PY - .3), (-9.5, -.1)])
    S('slide', w('total', 0) + .02, .3, -.4, len=1.0)
    tt = w('total', 4) - .25
    H.path(tt, .85, [(.9, SY), (.9, CY)])
    H.path(w('total', 6) + .0, .85, [(.9, SY)])
    S('slide', tt, .26, 0, len=.85)
    S('slide', w('total', 6), .26, 0, len=.85)
    # ---------------------------------------------------------------- cmp: the shoe box goes to the carton and faces it
    H.path(w('cmp', 3) - .1, .75, [(.9, 1.15)])
    S('slide', w('cmp', 3) - .1, .24, 0, len=.75)
    S('thump', w('cmp', 3) + .65, .26, 0)
    C.hop(w('cmp', 6) + .0, .36, .12)
    H.hop(w('cmp', 7) + .0, .34, .16)
    S('knock', w('cmp', 6) + .36, .2, 0, pitch=.9)
    S('knock', w('cmp', 7) + .34, .2, 0, pitch=1.3)
    # ---------------------------------------------------------------- same: the carton tries, the shoe box goes into it and out, and sits on the tape
    C.to(w('same', 1) - .2, .5, y=4.5)
    H.custom(w('same', 1) - .2, .5, lambda s, u: [s[0], min(s[1], CY + (4.5 - CY) * u - 2.05 - 1.66)] + s[2:])
    C.to(w('same', 3) - .1, .5, y=CY)
    S('slide', w('same', 1) - .2, .22, 0, len=.5, pitch=.8)
    S('thump', w('same', 1) + .25, .32, 0)
    ts2 = w('same', 9) - .45
    H.path(ts2, .62, [(.9, CY - .9)])
    H.path(ts2 + .70, 1.55, [(-.05, -2.5)])
    S('slide', ts2, .24, 0, len=.62)
    S('slide', ts2 + .70, .26, 0, len=1.55)
    S('thump', ts2 + 2.25, .30, 0)
    # ---------------------------------------------------------------- back: the pizza box comes in from the left and pushes the shoe box off the tape
    tb = w('back', 0) - .15
    P.path(tb, 1.5, [(-2.95, -.1)])
    S('slide', tb, .28, -.3, len=1.5)
    S('thump', tb + 1.5, .28, -.3)
    tpu = w('back', 5) - .35
    P.to(tpu, .62, x=-.9)
    H.to(tpu, .62, x=SX)
    S('slide', tpu, .26, 0, len=.62)
    P.to(w('back', 8) - .30, .30, x=SX - 3.1)
    P.to(w('back', 9) + .02, .30, x=SX - 2.85)
    S('thump', w('back', 9) + .32, .34, 0)
    # ---------------------------------------------------------------- fin: the boxes go home, one is pushed forward
    tf = e('back') + .12
    P.path(tf, .8, [(PX, PY)])
    H.path(tf + .05, .8, [(SX, SY)])
    S('slide', tf, .24, -.3, len=.8)
    S('slide', tf + .05, .24, .3, len=.8)
    P.to(w('fin', 8) - .05, .38, y=.3)
    S('thump', w('fin', 8) + .33, .3, -.3)
    # ---------------------------------------------------------------- walk: the carton moves up, the shoe box goes in
    C.to(w('walk', 0) + .05, .6, y=5.0)
    S('slide', w('walk', 0) + .05, .2, 0, len=.6, pitch=.8)
    tw = w('walk', 5) - .55
    H.path(tw, 1.2, [(1.9, SY), (1.9, 5.0)])
    S('slide', tw, .26, .2, len=1.2)
    # ---------------------------------------------------------------- stop: the lid opens, only tissue paper
    H.hop(w('stop', 2), .34, .1)
    H.hop(w('stop', 6), .34, .1)
    S('knock', w('stop', 2) + .34, .18, .2, pitch=1.2)
    S('knock', w('stop', 6) + .34, .18, .2, pitch=1.2)
    H.to(w('stop', 9) - .1, .65, lid=85)
    S('paper', w('stop', 9) - .1, .26, 0, len=.55)
    # ---------------------------------------------------------------- max: the shoe box comes out, the carton comes forward alone
    tmx = w('max', 3) - .5
    H.path(tmx, 1.2, [(1.9, SY), (SX, SY)])
    S('slide', tmx, .26, .2, len=1.2)
    C.to(w('max', 10) + .0, .5, y=4.95)
    S('slide', w('max', 10), .22, 0, len=.5, pitch=.8)
    S('thump', w('max', 10) + .5, .32, 0)
    P.to(w('max', 10) + .8, .6, y=PY)
    S('slide', w('max', 10) + .8, .2, -.3, len=.6)
    # ---------------------------------------------------------------- ask: the lid closes, the carton slides out and comes back
    H.to(w('ask', 1) + .1, .5, lid=0)
    S('thump', w('ask', 1) + .6, .3, .3)
    C.to(w('ask', 2) - .05, .85, x=9.6)
    S('slide', w('ask', 2) - .05, .26, .4, len=.85, pitch=.8)
    C.to(T.D - 1.3, .75, x=0, y=CY)
    S('slide', T.D - 1.3, .26, .3, len=.75, pitch=.8)
    S('thump', T.D - .55, .2, 0)
    _cache[id(T)] = (P, H, C), snd
    return _cache[id(T)]


# ---------------------------------------------------------------- the camera: still, one move for a reason, still again
CAMS = {                                  # centre it looks at, distance, degrees to the side, degrees up, lens, f-stop
    'A': ((-.2, 2.3, 1.9), 24., 0, 18, 50, 8.),
    'B': ((.25, .9, 1.0), 23., 0, 11, 50, 7.),
    'C': ((0, 2.2, 2.4), 22., 0, 50, 50, 8.),
    'B2': ((.3, 2.8, 1.8), 22., 0, 12, 50, 7.),
    'A2': ((-.2, 2.3, 1.9), 28., 0, 18, 50, 8.),
}


def cam_of(name):
    c, r, az, el, lens, fs = CAMS[name]
    return (*orbit(c, r, az, el), *c, lens, fs)


# inside the carton: loc, looks at
CAMS_D = ((1.5, 2.3, 3.7), (1.5, 5.3, .5), 18, 6.)


def camera(t, T):
    w = T.at
    A, B, C_, B2, A2 = (cam_of(n) for n in ('A', 'B', 'C', 'B2', 'A2'))
    (dl, dt, dlens, dfs) = CAMS_D
    Dc = (*dl, *dt, dlens, dfs)
    Dc2 = (1.3, 2.9, 3.4, 1.5, 5.3, .5, dlens, dfs)
    c = A
    for a, d, to in ((4.15, 1.4, B), (15.75, 1.5, A), (w('rule', 0) - .05, 1.7, C_), (w('first', 0) - .7, 1.1, A), (w('cmp', 0) - .35, 1.3, B2),
                     (w('same', 9) - .6, 1.2, A), (w('fin', 9) - .1, 1.3, A2), (w('walk', 7) - .05, 1.5, Dc), (w('walk', 7) + 1.5, w('stop', 9) - .1 - w('walk', 7) - 1.5, Dc2), (w('max', 0) + .6, 1.9, A)):
        c = go(t, a, a + d, c, to)
    return c


def pose(t, T):
    (P, H, C), _ = build(T)
    p, s, c = P.at(t), H.at(t), C.at(t)
    cm = camera(t, T)
    obj = {
        'pizza': (p[X], p[Y], p[Z], 0., p[RY] * D2R, p[YAW] * D2R),
        'pizzaLid': (0., 1.9, .45, -p[LID] * D2R, 0., 0.),
        'shoe': (s[X], s[Y], s[Z], 0., 0., s[YAW] * D2R),
        'shoeLid': (.95, 0., 1.1, 0., s[LID] * D2R, 0.),
        'carton': (c[X], c[Y], 0., 0., 0., 0.),
        'flap': (c[X], c[Y] - 2.05, 4.3, -c[5] * D2R, 0., 0.),
    }
    return {'objects': obj, 'cam': {'loc': cm[0:3], 'to': cm[3:6], 'lens': cm[6], 'fstop': cm[7], 'focus': cm[3:6]}}


# ---------------------------------------------------------------- what is written
def writing(T):
    w, e, D = T.at, T.end, T.D
    ink = dict(col='dark')
    out = []

    def add(text, a, b, plane, size, write=.6, pos=(0, 0), col='dark', **kw):
        out.append(dict(text=text, a=a, b=b, plane=plane, size=size, write=write, pos=pos, col=col, **kw))

    wall_up = dict(WALL)
    add('מינימלי ומקסימלי', -1., e('hook'), wall_up, .62, 0., (0, 0))
    add('מינימלי ומקסימלי', D - .78, D + 1, wall_up, .62, .3, (0, 0))
    # the trap: written on the pizza lid by hand, then crossed out in red
    tdn = w('but', 2) + .02 + 1.2
    add('הקטנה מכולן', w('trap', 5), tdn + .6, PIZZA_TOP, .5, .75, (0, -.04))
    out.append(dict(stroke=[(-1.5, -.13), (1.5, .16)], a=w('but', 2) + .55, b=tdn + .6, write=.3, w=.10, plane=PIZZA_TOP, col='red', seed=3))
    # small / member: the definition on the flap, the sign under it
    add('קטן = נכנס לתוך', w('small', 4), w('rule', 3), FLAP, .5, .9, (0, 1.2))
    add('נעליים < קרטון', w('member', 3), w('rule', 0), FLAP, .46, .7, (0, .55))
    # rule: the rule replaces the definition on the flap; both boxes get the word on their floor
    add('מינימלי: אין קטן ממנו', w('rule', 3), w('total', 0) - .1, FLAP, .5, 1.1, (0, 1.2))
    add('מינימלי', w('both', 4), w('first', 0) + .05, PIZZA_IN, .52, .6, (0, 0))
    add('מינימלי', w('both', 8), w('first', 0) + .05, TISSUE, .34, .6, (0, -.9))
    # first: the tape says what the first one is
    add('ראשון: קטן מכולם', w('first', 0) + .24, w('total', 0) - .1, TAPE, .42, 1.4, (0, -.08))
    add('ראשון', w('total', 0) - .1, w('fin', 2), TAPE, .42, 0., (-.8, -.08))
    # total: full order; cmp: the shoe box wears the word; same: the two words are one
    add('סדר מלא', w('total', 12), w('back', 0) - .1, FLAP, .5, .7, (0, .55))
    add('מינימלי', w('cmp', 2), w('fin', 2), SHOE_FRONT, .36, .5, (0, .1), col='cream')
    add('מינימלי = ראשון', w('same', 12), w('back', 0) - .1, FLAP, .5, .8, (0, 1.2))
    # fin / stop / max
    add('קבוצה סופית לא ריקה', w('fin', 6), w('walk', 7), FLAP, .5, 1.0, (0, 1.2))
    for i, line in enumerate(('מינימלי:', 'אין קטן', 'ממנו')):
        add(line, w('stop', 11), e('max', 2) + .4, TISSUE, .32, .45, (0, 0), col='dark', row=i, gap=1.15)
    add('מקסימלי: אין גדול ממנו', w('max', 4), w('ask', 2) - .12, FLAP, .5, 1.1, (0, 1.2))
        # the question to the comments
    add('מה מקסימלי?', w('ask', 1), D - .8, wall_up, .62, .5, (0, 0))
    return out


def sounds(T):
    _, snd = build(T)
    out = [dict(s) for s in snd]
    for i in writing(T):
        if i['a'] > 0.3 and i['b'] <= T.D + 1:
            out.append(dict(kind='pencil', t=i['a'], len=min(i.get('write', .5), .8), gain=.12))
    return out


def cuts(T):
    return []
