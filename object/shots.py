"""8.7 one-to-one function. Three football shirts hang on a rod. Calling a result makes its sources jump: "Cohen" lifts two shirts, "Levi" one,
a number that nobody wears lifts none. Every time is taken from the words; x right, y away from the camera, z up.
Shirts: k1, k2 (both Cohen) and lv (Levi); felt numbers p_k1 (7), p_k2 (10), p_lv (9)."""
import math

from object_kit.core import clamp, ease, euler, go, hop, orbit, soft, track

R = 3.9                                                       # the rod
REST = {'k1': -2.10, 'k2': 0., 'lv': 2.10}
YB = {'k1': -.275, 'k2': -.165, 'lv': -.275}
SH = ('k1', 'k2', 'lv')
PLATE_TOP = -1.40                                             # top edge of a felt number, on the shirt
SPREAD = {'k1': -1.55, 'k2': 1.55}                            # the two Cohens, once Levi has left
GONE = 6.4


def snap(t):
    return math.ceil(t * 24 - 1e-6) / 24


def glow(t, a, d, rise=.10, fall=.25):
    return clamp((t - a) / rise) * clamp((a + d - t) / fall) if a < t < a + d else 0.


def cut_times(T):
    w = T.at
    return {'but': snap(w('but', 0) - .12), 'source': snap(w('source', 0) - .12), 'why': snap(w('why', 0) - .12),
            'other': snap(w('other', 0) - .12), 'not': snap(w('not', 0) - .10), 'new': snap(w('new', 5) - .10),
            'yes': snap(w('yes', 0) - .12)}


def cuts(T):
    return list(cut_times(T).values())


# ------------------------------------------------------------------ what the shirts do
def hops(T):
    """(shirt, start, seconds, height): a jump on the rod, with a click when it lands."""
    w = T.at
    out = []

    def go_(names, a, gap=.06, h=.30, d=.42):
        out.extend((n, a + gap * i, d, h) for i, n in enumerate(names))

    go_(('k1', 'k2'), .10)                                    # the first half second
    go_(('k1', 'k2'), w('hook', 5))                           # "Cohen" shouted by the announcer
    go_(('lv',), w('trap', 7))                                # one name, one shirt
    go_(('k1', 'k2'), w('but', 5))                            # the name Cohen is on two shirts
    go_(('k1', 'k2'), w('source', 10))
    go_(('lv',), w('most', 5) - .15)
    go_(('lv',), w('rule', 8) - .15)
    go_(('lv',), w('same', 4) - .05)
    go_(('lv',), w('same', 4) + .70)                          # twice, with a pause between
    for i, n in enumerate(SH):                                # every number lifts its own shirt, alone
        go_((n,), w('yes', 1) + .32 * i)
    go_(('k2',), w('yes', 9) - .05)                           # "ten scored"
    return out


def nods(T):
    """(shirt, start, size): a short tilt in the plane of the rod, with a click (it is pointed at, it does not jump)."""
    w = T.at
    out = [(n, w('data', 3) + .29 * i, .10) for i, n in enumerate(SH)]
    out += [(n, w('data', 11) + .07 * i, .07) for i, n in enumerate(SH)]
    out += [(n, w('trap', 5) + .15 * i, -.07) for i, n in enumerate(SH)]
    return out


def plates(T):
    """name -> (shirt, rise start, rise seconds, stick time, peel start or None, peel seconds).
    A number comes up from below the picture, is pressed on, and at the very end peels off from the top edge and falls away."""
    w = T.at
    b = w('new', 5) + .20
    out = {}
    for i, n in enumerate(SH):
        out['p_' + n] = [n, b + .42 * i, .62, b + .42 * i + .62, None]
    out['p_lv'][4] = w('ask', 6) + .15
    out['p_k1'][4] = T.end('ask') + .05                       # after the last word
    out['p_k2'][4] = out['p_k1'][4]
    return out


def taps(T):
    """(shirt, time, size): a little swing after something presses on or peels off the shirt."""
    P = plates(T)
    out = [(v[0], v[3], .025) for v in P.values()]
    out += [('lv', P['p_lv'][4] + .05, .13)]
    return out


def kicks(T):
    """Every swing of a shirt about the rod: (shirt, start, size)."""
    out = [(n, a + d, .035 * (1 if i % 2 else -1)) for i, (n, a, d, h) in enumerate(hops(T))]
    out += [(n, a, s) for n, a, s in nods(T)]
    out += taps(T)
    out += [('lv', .55, .04), ('k1', .80, .03), ('k2', .80, -.03), ('k1', T.at('data', 0) + .95, -.03),
            ('k2', T.at('data', 0) + .95, .03), ('lv', T.at('data', 0) + .95, -.035)]
    return out


def swing(t, a, s):
    dt = t - a
    if dt <= 0 or dt > 2.4:
        return 0.
    return s * ease(dt / .07) * math.exp(-dt / .5) * math.cos(2 * math.pi * 1.3 * dt) * clamp((2.4 - dt) / .4)


_cache = {}


def ev(T):
    if id(T) not in _cache:
        _cache.clear()
        _cache[id(T)] = dict(H=hops(T), K=kicks(T), P=plates(T), L=lights(T))
    return _cache[id(T)]


def shirt_x(n, t, T):
    x0 = REST[n]
    back = T.at('data', 0)
    if n == 'lv':
        mv = [(.55, .95, (GONE, 0., R), 0), (back, 1.05, (x0, 0., R), 0)]
    else:
        mv = [(.80, 1.0, (SPREAD[n], 0., R), 0), (back, 1.0, (x0, 0., R), 0)]
    return track(t, (x0, 0., R), mv)[0]


def shirt(n, t, T):
    e = ev(T)
    z = R + sum(hop(t, a, d, h) for m, a, d, h in e['H'] if m == n)
    ry = sum(swing(t, a, s) for m, a, s in e['K'] if m == n)
    return shirt_x(n, t, T), 0., z, 0., ry, 0.


def world(pose, local):
    r = euler(*pose[3:])
    return tuple(pose[i] + sum(r[i][j] * local[j] for j in range(3)) for i in range(3))


def plate(name, t, T):
    sh, ra, rd, stick, pa = ev(T)['P'][name]
    if t < ra:
        return None
    loc = (0., YB[sh] - .047, PLATE_TOP)
    if t < stick:
        end = shirt(sh, stick, T)
        tx, ty, tz = world(end, loc)
        u = ease((t - ra) / rd)
        f = clamp((u - .55) / .45)
        y = -1.3 + (ty + 1.3) * ease(f)
        z = (R - 11.8) + (tz - (R - 11.8)) * u
        return (tx, y, z, -.42 * (1 - ease(f)), end[4], 0.)
    s = shirt(sh, t, T)
    if pa is None or t < pa:
        return world(s, loc) + (0., s[4], 0.)
    hold = .40
    if t < pa + hold:
        u = ease((t - pa) / hold)
        return world(s, loc) + (-1.05 * u, s[4], 0.)
    s = shirt(sh, pa + hold, T)
    q = world(s, loc)
    dt = t - pa - hold
    z = q[2] - 34. * dt * dt
    if z < R - 9.0:
        return None
    return (q[0] + .25 * dt, q[1] - .7 * dt, z, -1.05 - 1.2 * dt, s[4], .5 * dt)


# ------------------------------------------------------------------ light
def lights(T):
    """[(prop, start, seconds, strength)]: a light that passes over a name (nm_), a tag (dk_) or a number (pl_)."""
    w = T.at
    L = []

    def on(prop, names, a, d=.5, gap=0., k=1.):
        for i, n in enumerate(names):
            L.append((prop + n, a + gap * i, d, k))

    for i, n in enumerate(SH):                                # data: the light runs over the names, a tilt on each
        L.append(('nm_' + n, w('data', 3) + .29 * i, .55, 1.))
    on('dk_', SH, w('data', 8), .5, .30)                      # from the tags ...
    on('nm_', SH, w('data', 9), .5, .30)                      # ... down to the names
    on('dk_', SH, w('data', 11), 1.0)                         # "a function": everything together
    on('nm_', SH, w('data', 11), 1.0)
    on('nm_', SH, w('trap', 5) - .10, .42, .15)               # "the other way round": back from the names ...
    on('dk_', SH, w('trap', 5) + .28, .42, .15)               # ... to the tags
    on('nm_', ('k1', 'k2'), w('but', 2), 1.2)
    on('nm_', ('k1', 'k2'), w('but', 5), .9)
    L.append(('nm_k1', w('source', 1), .6, 1.))
    L.append(('nm_k2', w('source', 1) + .5, .6, 1.))
    on('nm_', ('k1', 'k2'), w('source', 8), .7)
    L.append(('nm_lv', w('most', 4) - .05, 1.0, 1.))
    on('nm_', SH, w('range', 0), .5, .21)
    on('nm_', SH, w('range', 8), 1.2)
    on('nm_', SH, w('member', 0) + .05, .33, .25)
    L.append(('nm_k2', w('other', 7), .6, 1.))
    L.append(('nm_lv', w('other', 9), 3.6, 1.))
    on('nm_', ('k1', 'k2'), w('not', 2), .9)
    L.append(('dk_k1', w('not', 4), .55, 1.))
    L.append(('dk_k2', w('not', 5), .55, 1.))
    for i, n in enumerate(SH):
        L.append(('pl_' + n, w('yes', 1) + .32 * i, .6, 1.))
    L.append(('pl_k2', w('yes', 9) - .05, .8, 1.))
    on('pl_', SH, w('zero', 4), .42, .24)
    L.append(('pl_k1', w('ask', 6), .5, 1.))
    L.append(('pl_k2', w('ask', 8), .5, 1.))
    on('nm_', SH, w('ask', 12), .5, .30)
    L.append(('pl_k1', w('ask', 14), .7, 1.))
    L.append(('pl_k2', w('ask', 14), .7, 1.))
    return L


def props(t, T):
    p = {'off': 0.}                                           # never empty: apply() runs only then
    for name, a, d, k in ev(T)['L']:
        v = k * glow(t, a, d)
        if v > .001:
            p[name] = round(max(p.get(name, 0.), v), 2)
    return p


# ------------------------------------------------------------------ the camera: looks at (x, y, z), distance, degrees aside, degrees up
WIDE = (0., 0., R - .61, 20.3, 0., 6.)
HOOKN = (0., 0., R - .34, 15.0, 0., 5.)
NEAR_L = (-.35, 0., R - .36, 17.0, 0., 5.)
NEAR_R = (.35, 0., R - .36, 17.0, 0., 5.)
DATA = (0., 0., R - 1.35, 18.2, 0., 5.)
PUSH = (0., 0., R - .95, 17.5, 0., 5.)
CLOSE_L = (-1.05, 0., R - .70, 13.5, 0., 5.)
CLOSE_N = (0., 0., R - .70, 17.2, 0., 5.)
SIDE = (0., 0., R - 1.0, 18.5, 50., -2.)
DIAG = (0., 0., R - 1.2, 21.0, 32., 14.)


def cam_of(t, T):
    C, w = cut_times(T), T.at
    if t >= C['yes']:
        return WIDE
    if t >= C['new']:
        return DIAG
    if t >= C['not']:
        return CLOSE_N
    if t >= C['other']:
        return NEAR_R
    if t >= C['why']:
        return go(t, w('rule', 0), w('rule', 8), WIDE, PUSH, soft)
    if t >= C['source']:
        return CLOSE_L
    if t >= C['but']:
        return SIDE
    c = go(t, .70, 2.0, WIDE, HOOKN, soft)
    return go(t, w('data', 0), w('data', 0) + 1.25, c, DATA, soft)


def pose(t, T):
    obj = {}
    for n in SH:
        obj[n] = shirt(n, t, T)
    for n in ev(T)['P']:
        q = plate(n, t, T)
        if q:
            obj[n] = q
    x, y, z, d, az, el = cam_of(t, T)
    return {'objects': obj, 'cam': {'loc': orbit((x, y, z), d, az, el), 'to': (x, y, z), 'lens': 50, 'fstop': 5.6, 'focus': (x, y, z)},
            'props': props(t, T)}


# ------------------------------------------------------------------ what is written
WALL = {'o': [0, .93, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
ZW, ZF, ZS = R + 2.6, R + 1.45, R + 2.05                      # heights: the word, the formula and the numbers, the small words
WX = -.35                                                     # middle of "חד-חד-ערכית"
FX = 0.                                                       # middle of the big formula
FS = .45                                                      # its size
# widths, measured at size 100 in the kit's font: the whole formula f(x  )=f(x  ) ⇒ x  =x  is 1002; the empty places for 1, 2, 1, 2:
GAPS = (160, 474, 784, 978)
FULL = 1002.


def sub(digit, gx, z0, s, a, write, b, w_):
    """A small 1 or 2 drawn with the pen under the x (no glyph for them), centred on gx."""
    k, gx, z0 = 1.8, gx - .05 * s, z0 - .03 * s
    if digit == 1:
        pts = [(gx - .12 * k * s, z0 + .0 * k * s), (gx, z0 + .085 * k * s), (gx, z0 - .19 * k * s)]
    else:
        pts = [(gx - .085 * k * s, z0 + .03 * k * s), (gx - .04 * k * s, z0 + .085 * k * s), (gx + .03 * k * s, z0 + .085 * k * s),
               (gx + .08 * k * s, z0 + .03 * k * s), (gx + .06 * k * s, z0 - .05 * k * s), (gx - .085 * k * s, z0 - .19 * k * s),
               (gx + .09 * k * s, z0 - .19 * k * s)]
    return dict(stroke=pts, a=a, b=b, write=write, w=(.08 if digit == 1 else .10) * s, plane=WALL, col='ink', seed=int(gx * 100) % 97 + digit)


def formula(a, write, b, cx, z0, s):
    """f(x1)=f(x2) ⇒ x1=x2 as one line of writing with the subscripts drawn by hand."""
    text = 'f(x  )=f(x  ) ⇒ x  =x  '
    left = cx - FULL / 200 * s
    items = [dict(text=text, a=a, b=b, pos=(cx, z0), size=s, write=write, col='ink', plane=WALL)]
    for i, g in enumerate(GAPS):
        items.append(sub(1 + i % 2, left + g / 100 * s, z0, s, a + write * (g / FULL) - .03, .16, b, 0))
    return items


def writing(T):
    w, e, D = T.at, T.end, T.D
    ink = dict(col='ink', plane=WALL)
    lift = w('rule', 2)
    out = []
    # the trap: one name per shirt, so it looks one to one. The red line comes after "but", never before.
    out.append(dict(text='פונקציה', a=w('data', 11), b=w('trap', 9), pos=(0., ZS), size=.70, write=.6, **ink))
    out.append(dict(text='אחד מול אחד', a=w('trap', 9) + .06, b=e('but'), pos=(0., ZS), size=.62, write=.9, **ink))
    out.append(dict(stroke=[(-1.75, ZS + .12), (1.75, ZS + .28)], a=w('but', 5) + .05, b=e('but'), write=.30, w=.085, plane=WALL, col='red'))
    # source, the name that nobody wears
    out.append(dict(text='מקור', a=w('source', 5), b=w('why', 6) - .05, pos=(-.35, ZS), size=.80, write=.45, **ink))
    blinks = [w('why', 10), w('most', 7), w('range', 5), w('range', 8), w('member', 2) + .25]
    a0 = w('why', 6)
    for i, t in enumerate(blinks + [lift]):
        out.append(dict(text='פרץ', a=a0, b=t, pos=(0., ZS), size=.80, write=.5 if i == 0 else 0., fade=.05, **ink))
        a0 = t + .18
    # data and new: what goes to what
    def arrow(a, b):
        return [dict(stroke=[(.40, ZS + .26), (-.50, ZS + .26)], a=a, b=b, write=.4, w=.07, plane=WALL, col='ink'),
                dict(stroke=[(-.25, ZS + .42), (-.50, ZS + .26), (-.25, ZS + .10)], a=a + .3, b=b, write=.2, w=.07, plane=WALL, col='ink')]
    bd = w('data', 11) - .05
    out.append(dict(text='חולצה', a=w('data', 1), b=bd, pos=(1.6, ZS), size=.70, write=.5, **ink))
    out.append(dict(text='שם', a=w('data', 3), b=bd, pos=(-1.5, ZS), size=.70, write=.4, **ink))
    out += arrow(w('data', 8), bd)
    bn = w('new', 8) - .05
    out.append(dict(text='חולצה', a=w('new', 4), b=bn, pos=(1.6, ZS), size=.70, write=.4, **ink))
    out.append(dict(text='מספר', a=w('new', 5), b=bn, pos=(-1.5, ZS), size=.70, write=.4, **ink))
    out += arrow(w('new', 5) + .3, bn)
    # the rule
    out.append(dict(text='חד-חד-ערכית', a=lift, b=w('new', 0) - .05, pos=(WX, ZW), size=.56, write=.9, **ink))
    # the same result from two different sources: the formula, whole, then with the numbers of the shirts
    a = w('same', 6)
    out += formula(a, 3.0, w('not', 6), 0., ZF, .42)
    out.append(dict(text='לא', a=w('not', 8), b=w('new', 0) - .05, pos=(1.47, ZW), size=.56, write=.3, **ink))
    a = w('not', 6)
    out.append(dict(text='f(1)=f(2), 1≠2', a=a, b=w('new', 0) - .05, pos=(WX, ZF), size=FS, write=.8, **ink))
    # the new function
    out.append(dict(text='פונקציה חדשה', a=w('new', 8), b=w('yes', 7), pos=(0., ZS), size=.62, write=.6, **ink))
    out.append(dict(text='חד-חד-ערכית', a=w('yes', 7), b=w('ask', 6), pos=(0., ZW), size=.56, write=.9, **ink))
    out.append(dict(text='10', a=w('yes', 9), b=w('zero', 7), pos=(0., ZF), size=.90, write=.25, **ink))
    out.append(dict(text='23', a=w('zero', 7), b=w('zero', 13), pos=(0., ZF), size=.90, write=.30, **ink))
    out += formula(w('zero', 13), 1.4, w('ask', 6), FX, ZF, .58)
    out.append(dict(text='7  10  ?', a=w('ask', 6), b=e('ask'), pos=(0., ZF), size=.90, write=.5, **ink))
    return out


# ------------------------------------------------------------------ sounds: the same events as the moves
def sounds(T):
    w = T.at
    C = cut_times(T)
    pan = lambda x: max(-.6, min(.6, x / 4.))
    out = []
    e = ev(T)
    for n, a, d, h in e['H']:
        out.append(dict(kind='click', t=a + .03, gain=.11, pan=pan(REST[n]), pitch=.55))
        out.append(dict(kind='click', t=a + d - .02, gain=.30, pan=pan(REST[n]), pitch=.62))
    for n, a, s in nods(T):
        out.append(dict(kind='click', t=a + .03, gain=.24, pan=pan(REST[n]), pitch=.72))
    for n in ('lv',):
        out.append(dict(kind='slide', t=.55, len=.95, gain=.20, pan=.5))
        out.append(dict(kind='slide', t=w('data', 0), len=1.05, gain=.20, pan=.5))
    for n in ('k1', 'k2'):
        out.append(dict(kind='slide', t=.80, len=1.0, gain=.14, pan=pan(REST[n])))
        out.append(dict(kind='slide', t=w('data', 0), len=1.0, gain=.14, pan=pan(REST[n])))
    for prop, a, d, k in e['L']:
        if prop.startswith('dk_'):
            out.append(dict(kind='coin', t=a + .02, len=.9, gain=.09, pan=pan(REST[prop[3:]]), pitch=1.0 + .12 * SH.index(prop[3:])))
    for n, (sh, ra, rd, stick, pa) in e['P'].items():
        out.append(dict(kind='air', t=ra + .05, len=.55, gain=.08, pan=pan(REST[sh])))
        out.append(dict(kind='thump', t=stick - .02, gain=.34, pan=pan(REST[sh]), pitch=1.3))
        if pa:
            out.append(dict(kind='paper', t=pa, len=.42, gain=.22, pan=pan(REST[sh])))
            out.append(dict(kind='air', t=pa + .45, len=.5, gain=.07, pan=pan(REST[sh])))
    out += [dict(kind='air', t=t, len=.5, gain=.07, pan=0.) for t in C.values()]
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=min(max(i.get('write', 0), .15), .9), gain=.11, pan=0.))
    out.append(dict(kind='pencil', t=T.D - .52, len=.33, gain=.11, pan=0.))
    return out
