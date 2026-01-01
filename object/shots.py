"""One cube climbs the staircase. Every time comes from the words (T.at / T.end), never typed."""
import math

from object_kit.core import clamp, ease, go, hop, orbit

N, PER = 42, 7
RISE, TH, BASE_TOP = .24, .22, .22
ALPHA = 2 * math.pi / PER
PHI0 = -math.pi / 2
TOPZ = BASE_TOP + TH + 0.0                              # top of tread 0
RC = 1.02                                               # the cube's distance from the pole
BOARD_C = (0., -4.0, .34)
TILT = math.radians(19)
HIDE = .09                                               # a mark is this deep inside its tread when it is away
EPS = .008

V = (0., math.cos(TILT), math.sin(TILT))
SURF = (0., BOARD_C[1] - .07 * math.sin(TILT), BOARD_C[2] + .07 * math.cos(TILT))      # centre of the writing surface
BOARD = {'o': [round(SURF[i], 4) for i in range(3)], 'u': [1, 0, 0], 'v': [round(V[i], 4) for i in range(3)]}


def phi(s):
    return PHI0 + s * ALPHA


def tread_top(k):
    return BASE_TOP + TH + RISE * k


# ------------------------------------------------------------------ the cube
def cube_segs(T):
    w, e, D = T.at, T.end, T.D
    S = []
    hop_ = lambda a, d, k: S.append((a, d, 'hop', k, k + 1, .30))
    S.append((1.15, .42, 'hop', 0, 0, .34))                                  # one jump in place
    hop_(e('hook') + .02, .30, 0)                                            # counting slowly: 1, 2
    hop_(e('hook') + .36, .30, 1)
    t = w('week', 3) - .15                                                   # then one run up to step 7
    for k in range(2, 7):
        hop_(t, .5, k)
        t += .55
    S.append((w('ten', 0) - .05, .95, 'helix', 7, 0, 0))
    S.append((w('ten', 4) - .10, 1.45, 'helix', 0, 7, 0))
    t = w('wed', 4) - .05
    for k in range(7, 10):
        hop_(t, .42, k)
        t += .46
    S.append((w('loop', 0) + .1, 2.35, 'helix', 10, 0, 0))
    return S


def cube_state(t, S):
    sp = sz = 0.
    lift = 0.
    for a, d, kind, s0, s1, lf in S:
        if t < a:
            break
        u = clamp((t - a) / d)
        e = ease(u)
        s = s0 + (s1 - s0) * e
        if kind == 'drop':
            sp, sz, lift = s0, s, 0.
        else:
            sp = sz = s
            lift = lf * math.sin(math.pi * u) if kind == 'hop' else (.07 * abs(math.sin(math.pi * s)) if kind == 'helix' and 0 < u < 1 else 0.)
        if u >= 1:
            sp = sz = s1
            lift = 0.
    return sp, sz, lift


def cube_pose(t, S, M, DM):
    sp, sz, lift = cube_state(t, S)
    k0 = int(math.floor(sz + 1e-9))
    f = sz - k0
    g = lambda k: tread_extra(t, k) + mark_h(t, k, M, DM)
    extra = g(k0) * (1 - f) + g(k0 + 1) * f if f > 1e-9 else g(k0)
    return (RC * math.cos(phi(sp)), RC * math.sin(phi(sp)), tread_top(0) + RISE * sz + .17 + lift + extra, 0, 0, phi(sp))


# ------------------------------------------------------------------ marks that rise out of treads
def rise(t, a, back=None, d=.32):
    """0 = away (inside the tread), 1 = showing."""
    u = ease((t - a) / d)
    if back is not None:
        u = min(u, 1 - ease((t - back) / d))
    return u


def turn_only(t, T):
    """During "only" the staircase makes one full turn: every day passes the front once, in order."""
    a0, a1 = T.at('only', 0) + .1, T.end('only') - .35
    return -2 * math.pi * ease((t - a0) / (a1 - a0)) if t < a1 else 0.


def front_time(j, T):
    """When day j (its tread column) is in front during that turn."""
    a0, a1 = T.at('only', 0) + .1, T.end('only') - .35
    target = j / 7.
    lo, hi = 0., 1.
    for _ in range(40):
        mid = (lo + hi) / 2
        if ease(mid) < target:
            lo = mid
        else:
            hi = mid
    return a0 + lo * (a1 - a0)


def mark_list(T):
    w, e, D = T.at, T.end, T.D
    out = {}                                          # name -> (step, appears, goes)
    back = D - 2.7
    for i, k in enumerate(range(0, N, 7)):
        out['a%d' % k] = (k, w('far', 0) + .15 + .45 * i, w('wed', 7) - .1 + .1 * i)
    for i, k in enumerate(range(3, N, 7)):
        out['d%d' % k] = (k, w('wed', 8) + .22 * i, (w('recap', 1) - .05) if k == 3 else back + .1 * i)
    for j in range(1, 7):
        tj = front_time(j, T)
        for m in range(3):
            out['p%d_%d' % (j, m)] = (j + 7 * m, tj - .2 + .05 * m, tj + .5 + .05 * m)
    return out


def dims(T):
    w = T.at
    return {k: (k, w('recap', 1) + .11 * k, T.D - 2.55 + .08 * k) for k in range(8)}


PLATE, SLAB = .053, .040


def tread_extra(t, k):
    """How much tread k is lifted: the hook ripple, and the whole א column on "נאסוף"."""
    z = hop(t, .08 + .016 * k, .24, .13)
    if k % 7 == 0:
        z += hop(t, _T[0].at('group', 8), .5, .16)
    return z


_T = [None]


def mark_h(t, k, M, DM):
    """Height of what lies on top of tread k (plates, dim slabs) at time t."""
    h = 0.
    for name, (kk, a, b) in M.items():
        if kk == k:
            h = max(h, rise(t, a, b) * PLATE)
    if k in DM:
        h = max(h, rise(t, DM[k][1], DM[k][2]) * SLAB)
    return h


def marks_pose(t, T, M, DM):
    obj = {}
    for name, (k, a, b) in M.items():
        u = rise(t, a, b)
        z = tread_top(k) - HIDE + u * (HIDE + EPS + .02) + tread_extra(t, k)
        obj[name] = ((.85 * math.cos(phi(k)), .85 * math.sin(phi(k)), z, 0, 0, phi(k)))
    for k, (kk, a, b) in DM.items():
        u = rise(t, a, b)
        z = tread_top(k) - HIDE + u * (HIDE + EPS + .012) + tread_extra(t, k)
        obj['dim%d' % k] = (.85 * math.cos(phi(k)), .85 * math.sin(phi(k)), z, 0, 0, phi(k))
    return obj


# ------------------------------------------------------------------ camera
# (centre x, y, z, distance, degrees aside, degrees up)
FRONT = (0., -1.65, 0.40, 14.5, 4., 23.)
HIGH = (0., -1.65, 5.40, 14.5, 4., 23.)
RUN = (0., -1.65, 0.90, 14.5, 4., 23.)
TOP = (0., -2.55, 1.10, 17., 4., 58.)
TOP2 = (0., -2.55, 1.00, 15.8, 4., 66.)
LOW = (0., -1.65, 0.80, 14., 4., 17.)
LOW2 = (0., -1.65, 1.15, 14., 4., 18.)
QUART = (0., -2.40, 0.70, 15.5, 4., 40.)
TURN = -math.radians(360 * 3 / 7)                       # the turntable brings day 4 (ד) to the front


def cam_state(t, T):
    w, e, D = T.at, T.end, T.D
    c = FRONT
    for a, b, to in ((w('week', 3) - .25, e('week', 8) - .3, RUN),
                     (w('week', 9) - .1, w('far', 0) - .1, TOP),
                     (w('far', 0) + .05, w('far', 2) - .15, LOW),
                     (w('far', 3) + .05, w('far', 3) + .3, LOW),
                     (w('far', 3) + .15, w('msg', 3) - .3, LOW2),
                     (w('msg', 3) - .3, w('msg', 4) + .6, TOP),
                     (w('msg', 4) + .8, w('only', 0) - .1, TOP2),
                     (w('ten', 0) - .1, w('ten', 1) + .2, RUN),
                     (w('wed', 7) - .1, w('wed', 8) + .5, TOP),
                     (e('wed') + .15, w('recap', 1) + .5, QUART),
                     (D - 2.9, D - .6, FRONT)):
        c = go(t, a, b, c, to, ease)
    return c


def turn(t, T):
    """The turntable: the whole staircase turns about the pole (angle in radians)."""
    w, e, D = T.at, T.end, T.D
    return turn_only(t, T) + go(t, D - 2.9, D - .5, go(t, w('wed', 7) - .1, w('wed', 8) + .9, 0., TURN), 0.)


def spin(p, a):
    x, y, z = p[:3]
    ca, sa = math.cos(a), math.sin(a)
    rz = (p[5] if len(p) > 5 else 0.) + a
    return (x * ca - y * sa, x * sa + y * ca, z, 0, 0, rz)


def pose(t, T):
    S = _cache(T)
    cs = cam_state(t, T)
    cz = cs[2]
    _T[0] = T
    obj = {'cube': cube_pose(t, S[0], S[1], S[2])}
    obj.update(marks_pose(t, T, S[1], S[2]))
    for k in range(N):
        obj['t%d' % k] = (.85 * math.cos(phi(k)), .85 * math.sin(phi(k)), BASE_TOP + TH / 2 + RISE * k, 0, 0, phi(k))
    for i in range(PER):
        r = 2.0
        obj['tile%d' % i] = (r * math.cos(phi(i)), r * math.sin(phi(i)), BASE_TOP + .035, 0, 0, phi(i) + math.pi / 2)
    for k in range(N):                                      # first second: a ripple climbs the endless staircase
        x, y, z = obj['t%d' % k][:3]
        obj['t%d' % k] = (x, y, z + tread_extra(t, k), 0, 0, phi(k))
    a = turn(t, T)
    obj = {k: spin(v, a) for k, v in obj.items()}
    return {'objects': obj, 'cam': {'loc': orbit(cs[:3], *cs[3:]), 'to': cs[:3], 'lens': 70, 'fstop': 8., 'focus': cs[:3]}}


_c = {}


def _cache(T):
    if id(T) not in _c:
        _c[id(T)] = (cube_segs(T), mark_list(T), dims(T))
    return _c[id(T)]


def cuts(T):
    return []


# ------------------------------------------------------------------ chalk
def writing(T):
    w, e, D = T.at, T.end, T.D
    ch = dict(plane=BOARD, col='cream')
    return [dict(text='700', a=w('far', 2), b=w('msg', 4), size=1.0, write=.6, pos=(0, -.18), **ch),
            dict(text='7 קבוצות', a=w('msg', 4), b=w('ten', 1), size=.62, write=.75, pos=(0, -.14), **ch),
            dict(text='10 = 7 + 3', a=w('ten', 1), b=e('wed') + 1.6, size=.62, write=.9, pos=(0, -.14), **ch),
            dict(text='7 קבוצות', a=w('recap', 7), b=D - 1.15, size=.62, write=.7, pos=(0, -.14), **ch)]


def solids(T):
    return {}


def sounds(T):
    out = []
    for a, d, kind, s0, s1, lf in cube_segs(T):
        if kind == 'hop':
            out.append(dict(kind='knock', t=a + d - .05, gain=.30, pan=0., pitch=1.3))
        elif kind == 'drop':
            out.append(dict(kind='slide', t=a, len=d, gain=.22, pan=0.))
        else:
            n = abs(int(s1 - s0))
            for i in range(n):
                out.append(dict(kind='knock', t=a + d * (i + .6) / n, gain=.2, pan=0., pitch=1.4))
    for name, (k, a, b) in mark_list(T).items():
        out.append(dict(kind='click', t=a + .2, gain=.12, pan=0.))
    for k, (kk, a, b) in dims(T).items():
        out.append(dict(kind='thump', t=a + .2, gain=.08, pan=0.))
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.13))
    out.append(dict(kind='pencil', t=T.D - 1.15, len=.5, gain=.13))
    return out
