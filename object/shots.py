"""8.5, the letter boxes: what moves, what the camera sees, what is written on the wall, and the sounds. Every time comes from the words."""
import math

import skia

from object_kit import ink
from object_kit.core import clamp, ease, go, orbit

X = {'a': -1.8, 'b': 0., 'c': 1.8}
HINGE_Y, LATCH_Y, LATCH_Z, UP = -.395, -.43, 1.19, .07
Y_IN, Z_FLOOR, PEEK, SHOWN = .175, .06, .91, 1.31       # envelope: depth from the hinge; bottom on the floor, peeking, digit out of the slot
OPEN = math.radians(150)
BOX_OF = {'1': ('a', -.32), '2': ('a', .32), '3': ('b', 0.)}


def beats(T):
    """Every move, once: the poses and the sounds are both read from it."""
    w = T.at
    d, z, c = {'a': [], 'b': [], 'c': []}, {'1': [], '2': [], '3': []}, {}
    # doors: (start, seconds, opens?)
    d['c'] += [(.22, .45, True), (1.25, .35, False)]                                  # hook: falls alone, empty, slams
    d['a'] += [(w('but', 7), .45, True)]                                              # "להוציא"
    d['c'] += [(w('zero', 7) + .50, .45, True)]                                       # after "כלום"
    d['a'] += [(w('always', 3), .55, False), (w('rule', 5), .45, True)]
    d['b'] += [(w('always', 10), .45, True)]                                          # "ותמיד"
    d['a'] += [(w('ask', 2) + .02, .33, False)]
    d['b'] += [(w('ask', 2) + .18, .33, False)]
    d['c'] += [(w('ask', 2) + .34, .33, False)]
    # envelopes: (start, seconds, height of the bottom)
    rise = w('data', 0) + .08
    for n in '123':
        z[n].append((rise, .55, SHOWN))
    z['1'].append((w('data', 3), .42, Z_FLOOR))
    z['2'].append((w('data', 4) - .02, .42, Z_FLOOR))
    z['3'].append((w('data', 7), .42, Z_FLOOR))
    for n, k in (('1', 0), ('2', .06)):
        z[n] += [(w('choose', 1) + .50 + k, .5, SHOWN), (w('choose', 5) + k, .42, Z_FLOOR)]
    z['1'] += [(w('but', 4), .45, SHOWN), (w('but', 5) + .22, .4, Z_FLOOR)]
    end = T.D - 1 / T.fps
    z['1'] += [(w('ask', 6) - .26, .46, SHOWN), (end - .36, .34, PEEK)]
    z['2'].append((end - .45, .40, PEEK))
    z['3'].append((end - .45, .40, PEEK))
    # knocks from inside, and swings of the empty open door: (time, box, degrees)
    c['knock'] = [(w('trap', 16) - .04, 'a', 7.5), (w('trap', 16) + .36, 'a', 7.5), (w('trap', 18) - .02, 'c', 7.5),
                  (w('ask', 7) + .12, 'a', 1.0)]
    c['swing'] = [(w('always', 15) - .05, 12.), (w('one', 7), 11.)]
    c['shake'] = [(w('ask', 7) + .10, .34)]
    c['squeeze'] = [w('but', 10) + 1.0, w('zero', 3), w('one', 5)]
    c['hop'] = [(w('source', 1), '1'), (w('source', 1) + .12, '2'), (w('source', 4) - .1, '1'), (w('source', 4), '2')]
    return d, z, c


_cache = {}


def _beats(T):
    if id(T) not in _cache:
        _cache[id(T)] = beats(T)
    return _cache[id(T)]


def _door(t, moves):
    """-> angle. It falls under its weight, bounces once, and is slammed shut."""
    th = 0.
    for a, d, opens in moves:
        if t < a:
            break
        u = (t - a) / d
        if opens:
            if u < 1:
                th = OPEN * u * u
            else:
                v = (t - a - d) / .30
                th = OPEN - math.radians(11) * math.sin(math.pi * v) if v < 1 else OPEN
        else:
            th = OPEN * (1 - clamp(u) ** 1.7) if u < 1 else 0.
    return th


def _latch(t, moves):
    """-> how far the latch is up (0-1): it jumps just before the door falls and drops after the door is shut."""
    up = 0.
    for a, d, opens in moves:
        if opens:
            up = go(t, a - .14, a - .02, up, 1.) if t >= a - .14 else up
        else:
            if t >= a - .10:
                up = go(t, a - .10, a, up, 1.)
            if t >= a + d:
                up = go(t, a + d, a + d + .10, 1., 0.)
    return up


def _angle(t, T, k):
    d, _, c = _beats(T)
    th = _door(t, d[k])
    for a, box, deg in c['knock']:
        u = (t - a) / .30
        if box == k and 0 < u < 1:
            th += math.radians(deg) * math.sin(math.pi * u) * abs(math.cos(math.pi * 2 * u))
    if k == 'c':
        for a, deg in c['swing']:
            u = t - a
            if 0 < u < 1.5:
                th += math.radians(deg) * math.sin(2 * math.pi * 1.35 * u) * math.exp(-u / .55) * clamp((1.5 - u) / .3)
    return th


def _smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def _height(t, moves):
    h = PEEK
    for a, d, to in moves:
        if t < a:
            break
        f = (lambda u: clamp(u) ** 2) if to == Z_FLOOR else ease          # falls; rises softly
        h = go(t, a, a + d, h, to, f)
    return h


def _envelope(t, T, n):
    _, z, c = _beats(T)
    k, dx = BOX_OF[n]
    th = _angle(t, T, k)
    s = _smooth((math.degrees(th) - 40) / 105)                          # gravity: it settles on the door and slides to the lip
    y = Y_IN - (Y_IN - .069) * s
    h = _height(t, z[n]) + .12 * s
    if k == 'a':
        for a in c['squeeze']:
            u = (t - a) / .55
            if 0 < u < 1:
                dx = dx * (1 - .10 * math.sin(math.pi * u) ** 2 * (1 if u < .5 else abs(math.cos(3 * math.pi * u))))
    for a, who in c['hop']:
        u = (t - a) / .38
        if who == n and 0 < u < 1:
            y += .20 * 4 * u * (1 - u)
    return (X[k] + dx, HINGE_Y + y * math.cos(th) - h * math.sin(th), y * math.sin(th) + h * math.cos(th), th, 0., 0.)


# ------------------------------------------------------------------ the pointer light: (from, to, point) on the wall, a box or a door
def lights(T):
    w = T.at
    wall = lambda x, z: (x, .35, z)
    door = lambda k: (X[k], -.8, -.55)
    out = [(w('data', 8) - .02, w('data', 9) + .35, (X['c'], -.4, 1.2)),
           (w('func', 10), w('func', 11) + .1, wall(-1.72, 3.8)), (w('func', 12), w('func', 13), wall(-1.72, 2.95)),
           (w('func', 13) + .1, w('func', 15) - .1, wall(.5, 3.8)),
           (w('func', 19), w('func', 19) + .30, wall(-2.4, 3.8)), (w('func', 19) + .30, w('func', 20) + .25, wall(-.2, 3.8)),
           (w('left', 1), w('left', 3) - .1, wall(-1.52, 3.82)), (w('left', 7), w('left', 7) + .8, wall(.5, 3.82)),
           (w('trap', 6), w('trap', 7), (0, -.4, 1.2)), (w('trap', 7), w('trap', 7) + .6, (0, -.4, 2.0)),
           (w('trap', 8), w('trap', 10), (X['b'], -.4, 1.1)),
           (w('trap', 15), T.end('trap', 16), (X['a'], -.45, 1.0)), (w('trap', 17), w('trap', 18) + .5, (X['c'], -.45, 1.0)),
           (w('pre', 2), w('pre', 5), (X['a'], -.6, .4)), (w('pre', 9), w('pre', 10), (X['a'], -.8, -.55)), (w('pre', 10) + .05, w('pre', 11) + .2, (X['c'], -.8, -.55)),
           (w('always', 5), w('always', 5) + .40, (X['a'], -.4, 1.1)), (w('always', 5) + .40, w('always', 5) + .80, (X['b'], -.4, 1.1)),
           (w('always', 5) + .80, w('always', 5) + 1.30, (X['c'], -.4, 1.1)),
           (w('always', 17), w('always', 18), door('b')), (w('always', 18), w('always', 18) + .55, door('c')),
           (w('rule', 1), w('rule', 3), door('b')), (w('rule', 3), w('rule', 4), door('c')),
           (w('similar', 0) + .1, w('similar', 1), wall(.5, 3.45)), (w('similar', 1), w('similar', 3) + .2, wall(-1.1, 3.45)),
           (w('inv', 0), w('inv', 1) + .1, door('a')), (w('inv', 1) + .1, w('inv', 3), door('c')), (w('inv', 3), w('inv', 6), door('b')),
           (w('one', 9), w('one', 11) - .1, wall(0, 3.45)),
           (w('one', 12), w('one', 12) + .30, door('a')), (w('one', 12) + .30, w('one', 12) + .60, door('b')),
           (w('one', 12) + .60, w('one', 12) + .95, door('c'))]
    return out


def _props(t, T):
    L, p = 0., (0., 0., 0.)
    for a, b, q in lights(T):
        if a <= t < b + .14:
            v = min(clamp((t - a) / .14), clamp((b + .14 - t) / .14))
            if v > L:
                L, p = v, q
    return {'L': round(L, 4), 'lx': p[0] if L else 0., 'ly': p[1] if L else 0., 'lz': p[2] if L else 0.}


# ------------------------------------------------------------------ camera: it stands still, and moves or cuts for a reason
#       target               distance, degrees aside, degrees up
WIDE = ((0., 0., 1.10), 16.4, 0., 4.)
TOP = ((0., 0., 1.80), 16.3, 0., 35.)
LOW = ((0., -.1, 1.30), 16.6, -21., -9.)
NEAR_A = ((-1.62, -.3, .56), 11.4, -10., 9.)
NEAR_C = ((1.62, -.3, .56), 11.4, 10., 9.)


def cuts(T):
    return [T.at('choose', 1) + .33, T.at('trap', 4) - .28, T.at('but', 10) + .20, T.at('pre', 0) + .07]


def camera(t, T):
    a, b, c, d = cuts(T)
    if t < a:
        v = WIDE
    elif t < b:
        v = TOP
    elif t < c:
        v = LOW
    elif t < d:
        g = T.at('zero', 4) + .66
        u = (g, g + .90)
        v = tuple(go(t, *u, x, y) for x, y in zip(NEAR_A, NEAR_C))
    else:
        v = WIDE
    to, r, az, el = v
    return {'loc': orbit(to, r, az, el), 'to': to, 'lens': 50, 'fstop': 7.1, 'focus': (to[0], -.4, to[2])}


def pose(t, T):
    d, _, c = _beats(T)
    obj = {}
    for k, x in X.items():
        th = _angle(t, T, k)
        obj['door_' + k] = (x, HINGE_Y, 0., th, 0., 0.)
        up = _latch(t, d[k]) * UP
        if k == 'a':
            for a, dur in c['shake']:
                u = (t - a) / dur
                if 0 < u < 1:
                    up += .035 * abs(math.sin(5 * math.pi * u)) * (1 - u)
        push = 1.2 * math.sin(th) if th < math.radians(8) and up < .045 else 0.   # a rattling door pushes its latch
        obj['latch_' + k] = (x, LATCH_Y - push, LATCH_Z + up)
    for n in '123':
        obj['e' + n] = _envelope(t, T, n)
    return {'objects': obj, 'cam': camera(t, T), 'props': _props(t, T)}


# ------------------------------------------------------------------ writing
def plane(y=.35):
    return {'o': [0, y, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}


WIDTH = {'f': .34, 'f   [{a}]=?': 4.74, 'f   [{a}]': 3.34, 'f   [{a}]={1,2}': 6.76, 'f   [{c}]=∅': 4.73}     # text width for size 1
F_Z, NAME_Z, LOW_Z, HIGH_Z = 4.35, 3.20, 2.36, 5.36
NAME_S, LOW_S, HINT_S = .84, .68, .52


def text(s, x, z, size, a, b, write=.0, **kw):
    return dict(text=s, plane=plane(), pos=(x, z), size=size, col='ink', a=a, b=b, write=write, **kw)


def line(pts, a, b, w=.05, write=.0, col='ink', y=.35, **kw):
    return dict(stroke=[(round(x, 3), round(z, 3)) for x, z in pts], plane=plane(y), w=w, a=a, b=b, write=write, col=col, **kw)


def minus_one(x0, z, s, a, b, write=.0, **kw):
    """The raised −1 after an f whose left edge is x0: the fonts have no such sign, so it is written with the pen."""
    p = lambda pts: [(x0 + x * s, z + y * s) for x, y in pts]
    st = dict(w=.058 * s, **kw)
    return [line(p([(.45, .54), (.66, .54)]), a, b, write=write, **st),
            line(p([(.75, .70), (.85, .80), (.85, .42)]), a + write * .5, b, write=write, **st),
            line(p([(.76, .41), (.94, .41)]), a + write, b, write=write * .5, **st)]


_edges = {}


def edges(s):
    """The outlines of the letters of s at size 1, centred, baseline 0 -> [[(x, z), ...], ...]"""
    if s not in _edges:
        parts, w = ink.layout(s, 100)
        x, out = -w / 2, []
        for font, run, _ in parts:
            glyphs = font.textToGlyphs(run)
            for g, adv in zip(glyphs, font.getWidths(glyphs)):
                path = font.getPath(g)
                if path is not None:
                    m = skia.PathMeasure(path, False)
                    while True:
                        n = m.getLength()
                        if n > 1:
                            pts = [m.getPosTan(n * i / 60)[0] for i in range(61)]
                            out.append([((x + q.x()) / 100, -q.y() / 100) for q in pts])
                        if not m.nextContour():
                            break
                x += adv
        _edges[s] = out
    return _edges[s]


def bold(s, x, z, size, a, b, write=.0, **kw):
    return [line([(x + px * size, z + pz * size) for px, pz in c], a, b, w=.022 * size, write=write, **kw) for c in edges(s)]


def formula(s, x, z, size, a, b, write=.0, **kw):
    """A formula with f⁻¹, centred on x. One word on screen."""
    x0 = x - WIDTH[s] * size / 2
    out = [text(s, x, z, size, a, b, write, **kw)] + minus_one(x0, z, size, a + write * .15 if write else a, b, write * .25, **kw)
    return out + (bold(s, x, z, size, a, b, **kw) if size >= 1 else [])


def sliding(s, x_from, x_to, z, size, a, b, fps, sign=True):
    """The writing moves: one item per frame."""
    out, n = [], max(1, int(round((b - a) * fps)))
    for i in range(n):
        x = x_from + (x_to - x_from) * ease((i + 1) / n)
        t0, t1 = a + i * (b - a) / n, a + (i + 1) * (b - a) / n
        out.append(text(s, x, z, size, t0, t1, fade=0.))
        if sign:
            out += minus_one(x - WIDTH[s] * size / 2, z, size, t0, t1, fade=0.)
        out += bold(s, x, z, size, t0, t1, fade=0.)
    return out


def arrow(angle, a, b, write=.0, **kw):
    """A pen arrow above the middle slot; angle 0 = into the box, pi = out of it."""
    cz = 2.68
    rot = lambda x, z: (x * math.cos(angle) - z * math.sin(angle), cz + x * math.sin(angle) + z * math.cos(angle))
    return [line([rot(0, .55), rot(0, -.55)], a, b, .09, write * .6, y=-.22, **kw),
            line([rot(-.32, -.20), rot(0, -.58), rot(.32, -.20)], a + write * .6, b, .09, write * .4, y=-.22, **kw)]


def loop(cx, cz, rx, rz, start=.25, turn=1.0, n=200):
    """A hand-drawn closed line, squarish like the box it goes round; start and turn in full turns."""
    out = []
    for i in range(n + 1):
        t = 2 * math.pi * (start + turn * i / n)
        c, q = math.cos(t), math.sin(t)
        out.append((cx + rx * math.copysign(abs(c) ** .42, c), cz + rz * math.copysign(abs(q) ** .42, q)))
    return out


def long_line(pts, a, b, w, write, parts, **kw):
    """A long pen line in overlapping pieces: the pen routine samples each stroke 90 times, too coarse for a whole loop."""
    p = [pts[0]]
    for u, v in zip(pts, pts[1:]):
        k = max(1, int(math.dist(u, v) / .03))
        p += [(u[0] + (v[0] - u[0]) * (i + 1) / k, u[1] + (v[1] - u[1]) * (i + 1) / k) for i in range(k)]
    n, lap = len(p), max(4, len(p) // (parts * 12))
    return [line(p[max(0, n * i // parts - lap):min(n, n * (i + 1) // parts + lap)], a + write * i / parts, b, w, write / parts, seed=i + 1, **kw)
            for i in range(parts)]


def writing(T):
    w, e, D, fps = T.at, T.end, T.D, T.fps
    c1, c2, c3, c4 = cuts(T)
    gone = T.when('data:0+1.05')
    end = D + 1
    out = []
    # frame 0: the question (object.json) and what stands under it
    out += minus_one(-WIDTH['f   [{a}]=?'] / 2, F_Z, 1.0, -1, gone)
    out += bold('f   [{a}]=?', 0, F_Z, 1.0, -1, gone)
    out.append(text('תמונה הפוכה', 0, NAME_Z, NAME_S, -1, gone))
    out.append(text('יש פה מלכודת', 0, LOW_Z, HINT_S, -1, w('data', 0) - .04))
    # 2: the function
    off = c1 - .05
    out.append(text('f(1)=a', -1.72, 3.65, .60, w('func', 0), off, .5))
    out.append(text('f(2)=a', -1.72, 2.80, .60, w('func', 0) + .8, off, .5))
    out.append(text('f(3)=b', .50, 3.65, .60, w('func', 0) + 1.6, off, .5))
    # 9: the image
    cut_left = w('trap', 4) - .50
    out += long_line(loop(X['a'], 1.08, .88, 1.24), w('image', 0), cut_left, .055, .65, 4, y=-.42)
    out.append(text('תמונה', X['a'], 2.66, .76, w('image', 3), cut_left, .45))
    out.append(text('f[{1,2}]={a}', -.85, 3.62, .62, w('left', 0), cut_left, .8))
    # 3: from letter to box, and back?
    turn, turned = w('trap', 5) - .02, w('trap', 5) + .43
    out += arrow(0, w('trap', 2), turn, .45)
    n = int(round((turned - turn) * fps))
    for i in range(n):
        out += arrow(math.pi * ease((i + 1) / n), turn + i * (turned - turn) / n, turn + (i + 1) * (turned - turn) / n, fade=0.)
    out += arrow(math.pi, turned, w('trap', 12) - .08)
    out.append(text('אין תשובה', 0, 3.75, 1.0, w('trap', 13), c3, .45))
    out.append(line([(-2.15, 3.82), (2.15, 4.30)], w('but', 7) + .20, c3, .11, .28, col='red'))
    # 4, 5: all of them together
    a_on = c3 + .05
    a_off = w('zero', 4) + .86
    out += long_line(loop(X['a'], -.62, .86, .59), a_on, a_off + .1, .05, .55, 3, y=-.72)
    out += formula('f   [{a}]={1,2}', -1.35, 2.45, .46, a_on, a_off, .8)
    # 6: the empty box
    out += formula('f   [{c}]=∅', 1.50, 2.45, .54, w('zero', 8) + .24, w('source', 4) + .50, .65)
    # 7: the inverse image
    gone7 = w('source', 4) + .50
    out.append(text('תמונה הפוכה', 0, 4.35, .86, c4 + .02, w('source', 0) - .10, .45))
    out += formula('f   [{a}]={1,2}', -1.05, 3.20, .54, w('pre', 0) + .45, gone7, .6)
    # one line: round a, over b, round c
    both = loop(X['a'], .36, .86, 1.62) + [(-1.25, 2.04), (-.5, 2.22), (.5, 2.22), (1.25, 2.04)] + loop(X['c'], .36, .86, 1.62)
    out += long_line(both, w('pre', 6), gone7, .055, 1.2, 8, y=-.5)
    out.append(text('מקור', -.28, -.66, .54, w('source', 3), w('always', 3), .35))
    # 7: the rule
    off = w('inv', 0) - .05
    out.append(text('תמונה הפוכה', 0, NAME_Z, NAME_S, w('rule', 9), off, .4))
    out.append(text('= כל המקורות', 0, LOW_Z, LOW_S, w('rule', 9) + .35, off, .45))
    # 8: the other thing, and the sign
    erase = w('one', 8)
    out.append(text('פונקציה הופכית', 0, HIGH_Z, .80, w('inv', 10), erase, .6))
    out.append(text('תמונה הפוכה', 0, NAME_Z, NAME_S, w('sign', 0), end, .55))
    big = -WIDTH['f'] / 2                                    # left edge of a lone f in the middle
    out.append(text('f', 0, F_Z, 1.0, w('sign', 3), erase, .3))
    out += bold('f', 0, F_Z, 1.0, w('sign', 3) + .25, erase)
    out += minus_one(big, F_Z, 1.0, w('sign', 5), erase, .25)
    full = -WIDTH['f   [{a}]'] / 2
    asked = -WIDTH['f   [{a}]=?'] / 2
    move = (erase, erase + .45)
    out += sliding('f', 0, full + WIDTH['f'] / 2, F_Z, 1.0, *move, fps)
    swap, slide2 = D - .58, (D - 1.05, D - .58)
    out += formula('f   [{a}]', 0, F_Z, 1.0, move[1], slide2[0], fade=0.)
    out += sliding('f   [{a}]', 0, asked - full, F_Z, 1.0, *slide2, fps)
    out.append(text('= כל המקורות', 0, LOW_Z, LOW_S, w('one', 12), w('ask', 2) - .10, .25))
    # 10: frame 0 again
    out += formula('f   [{a}]=?', 0, F_Z, 1.0, swap, end, fade=0.)
    out.append(text('יש פה מלכודת', 0, LOW_Z, HINT_S, D - .56, end, .28))
    return out


# ------------------------------------------------------------------ sounds of tin and paper
def sounds(T):
    d, z, c = _beats(T)
    out = []
    pan = {'a': -.35, 'b': 0., 'c': .35}
    for k, moves in d.items():
        for a, dur, opens in moves:
            if opens:
                out += [dict(kind='click', t=a - .12, gain=.14, pan=pan[k], pitch=.8),
                        dict(kind='clack', t=a + dur - .03, gain=.34, pan=pan[k], pitch=.62),
                        dict(kind='coin', t=a + dur - .02, gain=.13 if k != 'c' else .17, pan=pan[k], pitch=.46 if k != 'c' else .38),
                        dict(kind='tick', t=a + dur + .28, gain=.16, pan=pan[k])]
            else:
                out += [dict(kind='thump', t=a + dur - .03, gain=.34, pan=pan[k], pitch=1.2),
                        dict(kind='coin', t=a + dur - .01, gain=.08, pan=pan[k], pitch=.6),
                        dict(kind='click', t=a + dur + .06, gain=.12, pan=pan[k], pitch=.7)]
    for n, moves in z.items():
        k = BOX_OF[n][0]
        for a, dur, to in moves:
            out.append(dict(kind='paper', t=a, len=dur, gain=.16, pan=pan[k]))
            if to == Z_FLOOR:
                out.append(dict(kind='knock', t=a + dur - .03, gain=.24, pan=pan[k], pitch=1.25))
    for a, k, deg in c['knock']:
        out.append(dict(kind='knock', t=a + .04, gain=min(.34, .10 + .07 * deg), pan=pan[k], pitch=.85 if k == 'a' else .55))
    for a, _ in c['swing']:
        out.append(dict(kind='air', t=a, len=.6, gain=.12, pan=.35))
        out.append(dict(kind='coin', t=a + .05, gain=.05, pan=.35, pitch=.42))
    for a, dur in c['shake']:
        out += [dict(kind='click', t=a + i * dur / 3, gain=.13, pan=-.35, pitch=.65) for i in range(3)]
    out += [dict(kind='tick', t=a + .18, gain=.14, pan=-.3) for a in c['squeeze']]
    out += [dict(kind='tick', t=a + .34, gain=.12, pan=-.3) for a, _ in c['hop']]
    for i in writing(T):                                                   # the pen, once for what is really written
        if i.get('write', 0) >= .25 and 0 <= i['a'] < T.D - .3:
            if not any(s['kind'] == 'pencil' and abs(s['t'] - i['a']) < .35 for s in out):
                out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.12))
    return [s for s in out if 0 <= s['t'] <= T.D]
