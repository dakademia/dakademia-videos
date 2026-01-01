"""8.4: the calculator remembers nothing, the tape remembers what was typed. Every time is taken from the words."""
import math

from object_kit import ink
from object_kit.core import clamp, ease, go, orbit

TH = math.atan(.885 / 1.81)
PHI = math.radians(55)
SLOT = (0., 3.05, 2.30)
V = (0., math.cos(PHI), math.sin(PHI))             # up along the tape
N = (0., -math.sin(PHI), math.cos(PHI))            # out of the tape, towards the reader
COLS, ROWS = (-1.8, 0., 1.8), (.20, -.95, -2.10, -3.25)
KEYS = {'7': (0, 0), '8': (1, 0), '9': (2, 0), '4': (0, 1), '5': (1, 1), '6': (2, 1), '1': (0, 2), '2': (1, 2), '3': (2, 2),
        'pm': (0, 3), '0': (1, 3), 'sq': (2, 3)}
KEYZ = 1.09
SEG = {'a': (0, .585), 'b': (.31, .2925), 'c': (.31, -.2925), 'd': (0, -.585), 'e': (-.31, -.2925), 'f': (-.31, .2925), 'g': (0, 0)}
DIGIT = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgecd', '7': 'abc', '8': 'abcdefg', '9': 'abcfgd'}
# the paper: where every line of the tape lies, from its upper edge
D1, D2, D3, D5, D4 = .75, 1.95, 3.45, 4.55, 5.65
H0 = 1.6                                           # a freshly printed line stands this high above the slot
L0 = .45                                           # the empty lip of frame 0
ROWD = {'r1': D1, 'r2': D2, 'r3': D3, 'r4': D4}


def up(t):
    """The first frame at or after t: what switches, switches there, and the writing with it."""
    return math.ceil(t * 24 - 1e-6) / 24


def face(x, s, lift):
    c, n = math.cos(TH), math.sin(TH)
    return (x, 1.855 + s * c - lift * n, 1.7425 + s * n + lift * c)


def tape(x, up, out=0.):
    return (x, SLOT[1] + up * V[1] + out * N[1], SLOT[2] + up * V[2] + out * N[2])


# ------------------------------------------------------------------ what happens, from the words
def plan(T):
    w, e, D = T.at, T.end, T.D
    P = {}
    P['pop'] = .28                                                     # x² lets go
    end = e('ask')
    P['final'] = end + .58                                              # and is pressed again, after the last word
    # (key, time): a real press, with a click
    P['press'] = [('3', w('func', 3) - .04), ('sq', w('func', 4) - .02), ('0', w('one', 0) + .02), ('sq', w('one', 1) + .08),
                  ('2', w('none', 3) - .02), ('sq', w('none', 4) - .08), ('3', end + .08), ('pm', end + .33)]
    wave = [('0', w('data', 2))] + [(str(i), w('data', 2) + .19 * i) for i in range(1, 10)] + [('pm', w('data', 8))]
    P['dip'] = wave
    P['quiver'] = [('sq', w('hook', 6)), ('sq', w('data', 9)), ('3', w('trap', 2)), ('sq', w('func', 10)),
                   ('0', w('allow', 4)), ('5', w('allow', 6)), ('3', w('many', 9)), ('pm', w('many', 9) + .06),
                   ('3', w('none', 6)), ('pm', w('never', 1))]
    # what the display shows, from when
    S = [(0., '9'), (w('func', 3) + .05, '3'), (w('func', 4) + .07, '9')]
    a, b = w('allow', 7), w('allow', 19)
    S += [(a + (b - a) * k / 14, str(k - 5)) for k in range(15)]
    S += [(w('range', 8), '5'), (w('range', 8) + .62, '9'), (w('one', 0) + .11, '0'), (w('none', 3) + .07, '2'), (w('none', 4) + .01, '4')]
    a = w('ask', 5) - .42                                               # 16 is there before "שש עשרה" is over, and stays
    S += [(a + .055 * k, str(5 + k)) for k in range(12)]
    a = w('ask', 7) + .12
    S += [(a + .07 * k, str(17 + k)) for k in range(4)]                  # 20 stays until the word is over
    S += [(end + .17, '3'), (end + .42, '-3'), (end + .67, '9')]
    P['show'] = S
    P['glow'] = [(P['pop'], .6, 1.1), (w('hook', 4), .7, 1.0), (w('trap', 8), .8, 1.2), (w('range', 0), .7, .9),
                 (w('many', 0), .7, .9)]
    # the tape: (from, to, length out)
    P['tape'] = [(w('but', 2) + .05, w('but', 4) + .1, D1 + H0), (w('func', 4) + .2, w('func', 7) - .1, D2 + H0),
                 (w('rule', 4), w('rule', 4) + .45, D2 + H0 + .3), (w('one', 1) + .2, w('one', 3) + .05, D3 + H0),
                 (w('none', 4) + .06, w('none', 5) + .15, D4 + H0)]
    P['rows'] = {'r1': P['tape'][0][0], 'r2': P['tape'][1][0], 'r3': P['tape'][3][0], 'r4': P['tape'][4][0]}
    P['tear'] = up(w('ask', 2))
    # the light that runs from key 3 to the display and back
    P['spark'] = [(w('trap', 4), .85, False), (w('trap', 12), .6, True)]
    return P


_cache = {}


def P_of(T):
    if id(T) not in _cache:
        _cache[id(T)] = plan(T)
    return _cache[id(T)]


def length(t, P):
    """How much tape is out of the slot."""
    if t >= P['tear']:
        return L0
    v = L0
    if .38 < t < 1.35:                                                  # the empty edge shivers and stops
        v += .16 * math.sin(2 * math.pi * 4.5 * (t - .38)) * math.exp(-3.2 * (t - .38)) * (1 - clamp((t - 1.1) / .25))
    for a, b, to in P['tape']:
        if t >= a:
            v = go(t, a, b, v, to)
    return v


def final_length(P):
    return D4 + H0


def press_depth(t, a):
    if t < a or t > a + .36:
        return 0.
    if t < a + .09:
        return .21 * ease((t - a) / .09)
    if t < a + .20:
        return .21
    return .21 * (1 - ease((t - a - .20) / .16))


def key_pose(k, t, P):
    i, j = KEYS[k]
    x, y, z = COLS[i], ROWS[j], KEYZ
    for n, a in P['press']:
        if n == k:
            z -= press_depth(t, a)
    for n, a in P['dip']:
        if n == k and 0 < (t - a) < .3:
            z -= .15 * math.sin(math.pi * (t - a) / .3)
    for n, a in P['quiver']:
        u = (t - a) / .62
        if n == k and 0 < u < 1:
            z -= .13 * abs(math.sin(3 * math.pi * u)) * (1 - .5 * u)
            x += .075 * math.sin(8 * math.pi * u) * (1 - u)
    if k == 'sq':                                                       # down in frame 0, up after the click, down again at the end
        if t < P['pop'] + .09:
            z -= .21 * (1 - ease((t - P['pop']) / .09))
        elif t < P['pop'] + .3:
            z += .05 * math.sin(math.pi * (t - P['pop'] - .09) / .21)
        if t >= P['final']:
            z -= .21 * ease((t - P['final']) / .09)
    return (x, y, z)


def shown(t, P):
    v = '9'
    for a, s in P['show']:
        if t >= a:
            v = s
    return v


def segments(value):
    """name -> pose of the lit segments."""
    out = {}
    neg, digits = value.startswith('-'), value.lstrip('-')
    for slot, ch, cx in zip('01', reversed(digits), (1.75, .72)):
        for s in DIGIT[ch]:
            dx, dy = SEG[s]
            out[f'd{slot}{s}'] = (*face(cx + dx, dy, .058), TH, 0, 0)
    if neg:
        out['minus'] = (*face(.72 if len(digits) == 1 else -.30, 0, .058), TH, 0, 0)
    return out


SPARK = [(2.80, -2.10, .95), (2.80, .75, .95), (2.80, .93, 1.33), (2.74, 1.45, 1.57), (2.70, 1.75, 1.72)]


def along(pts, u):
    d = [0.]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(a, b))
    s = u * d[-1]
    for (a, b), p, q in zip(zip(pts, pts[1:]), d, d[1:]):
        if s <= q + 1e-9:
            k = (s - p) / (q - p)
            return tuple(x + (y - x) * k for x, y in zip(a, b)), (b[1] - a[1], b[2] - a[2])
    return pts[-1], (0, 1)


# ------------------------------------------------------------------ the camera
def view(to, dist, az, el, lens=50, fstop=5.6):
    return {'loc': orbit(to, dist, az, el), 'to': to, 'lens': lens, 'fstop': fstop, 'focus': to}


def mix(a, b, u):
    m = lambda x, y: tuple(p + (q - p) * u for p, q in zip(x, y))
    return {'loc': m(a['loc'], b['loc']), 'to': m(a['to'], b['to']), 'lens': a['lens'], 'fstop': a['fstop'], 'focus': m(a['focus'], b['focus'])}


A = view((0., -.50, .55), 21.6, 0., 52.)                                  # wide, front and above
A2 = view((0., -.75, 1.00), 22.6, 9., 49.)                               # wide, a step aside, room for the tape
B = view((.20, -.30, 1.30), 21.8, -14., 43.)                           # keys and display from the left
A3 = view((0., .40, 2.43), 25.0, 9., 30.)                                # the whole tape and the whole calculator                             # keys and display from the left
B4 = view((.15, .40, 2.40), 25.0, -13., 30.)                           # the same side, when the tape is long: every line of it in the picture
D = view((.5, tape(0, 1.0)[1] + .48, tape(0, 1.0)[2] + 1.20), 19.0, -19., 29.)                                 # low, at the slot
C1 = view(tape(0, 1.90), 17.2, 0., 35.)                                  # straight at the tape, two lines
C2 = view(tape(0, 2.45), 17.8, 0., 35.)                                  # straight at the tape, all the lines
E = view((0., -1.80, 1.20), 17.5, 0., 70.)                               # the display and the keys, the tape above the frame
GAP = view((.90, -2.08, 1.25), 9.6, -4., 57.)                            # the narrow place between 2 and 3


def snap(t):
    """On a frame, so that the camera and the writing change together."""
    return round(t * 24) / 24


def shots(T):
    """(from, camera, name)"""
    w = lambda line, i=0: snap(T.at(line, i))
    return [(0., A, 'A'), (w('but', 0), D, 'D'), (w('but', 11), A, 'A'), (w('func', 2), B, 'B'), (w('image', 0), C1, 'C1'),
            (w('allow', 0), A2, 'A2'), (w('many', 6), E, 'E'), (w('one', 0), B, 'B'), (w('one', 2), C2, 'C2'),
            (snap(w('none', 3) - 2 / 24), B4, 'B'), (w('never', 0), B4, 'B'), (snap(w('never', 6) - 5 / 24), C2, 'C2'), (w('ask', 0), A3, 'A3'), (up(T.end('ask') + .02), A, 'A')]


def camera(t, T):
    c = None
    for a, v, name in shots(T):
        if t >= a:
            c = v
    a, b = T.at('none', 10), snap(T.at('never', 0))                           # one push towards the gap, and it stays until the cut
    if a <= t < b:
        c = mix(B4, GAP, ease((t - a) / .95))
    return c


def cuts(T):
    """The camera cuts, and every frame on which something switches instead of moving (a digit, a printed line, the tear): without this
    the shutter would smear the thing from where it hides to where it is."""
    out = [a for a, _, _ in shots(T)[1:]]
    was = pose(0., T)['objects']
    for f in range(1, int(round(T.D * 24))):
        now = pose(f / 24, T)['objects']
        if set(now) != set(was) or abs(now['strip'][2] - was['strip'][2]) > 1.5:
            out.append(f / 24)
        was = now
    return sorted(set(out))


def pose(t, T):
    P = P_of(T)
    obj = {'k' + k: key_pose(k, t, P) for k in KEYS}
    obj.update(segments(shown(t, P)))
    L = length(t, P)
    rot = (PHI, 0, 0)
    obj['strip'] = (*tape(0, L), *rot)
    rows = {}
    if t < P['tear']:
        rows = {n: (*tape(0, L - d, .006), *rot) for n, d in ROWD.items() if t >= P['rows'][n]}
    elif t < P['tear'] + 1.0:                                            # torn off at the teeth, and up out of the picture
        u = clamp((t - P['tear']) / .85)
        up = final_length(P) + 13.0 * u * u * (2 - u)
        obj['torn'] = (*tape(0, up, .018), *rot)
        rows = {n: (*tape(0, up - d, .024), *rot) for n, d in ROWD.items()}
    obj.update(rows)
    for a, d, back in P['spark']:
        u = (t - a) / d
        if 0 < u < 1:
            q = ease(u)
            p, (dy, dz) = along(SPARK, 1 - q if back else q)
            obj['spark'] = (*p, math.atan2(dz, dy), 0, 0)
    glow = 1.
    for a, d, h in P['glow']:
        u = (t - a) / d
        if 0 < u < 1:
            glow += h * math.sin(math.pi * u) ** 2
    return {'objects': obj, 'cam': camera(t, T), 'props': {'glow': glow}}


# ------------------------------------------------------------------ writing and pen strokes
def on_tape(**k):
    return {'o': (0, 0, .03), 'u': (1, 0, 0), 'v': (0, 1, 0), 'on': 'strip', **k}


DESK = {'o': (0, 6.75, .012), 'u': (1, 0, 0), 'v': (0, 1, 0)}
AMBER_INK, BLUE_INK, MARK = '#8a4f00', '#163a9c', '#ffb41e'


def arc(x0, x1, y, peak, n=11):
    return [(x0 + (x1 - x0) * i / (n - 1), y + (peak - y) * math.sin(math.pi * i / (n - 1)) ** .8) for i in range(n)]


def head(tip, dx, dy, s=.17):
    """An arrow head at `tip`, coming in the direction (dx, dy)."""
    k = math.hypot(dx, dy)
    dx, dy = dx / k, dy / k
    a = (tip[0] - s * (dx * .87 - dy * .5), tip[1] - s * (dy * .87 + dx * .5))
    b = (tip[0] - s * (dx * .87 + dy * .5), tip[1] - s * (dy * .87 - dx * .5))
    return [a, tip, b]


def ring(x, y, rx, ry):
    return [(x + rx * math.cos(a), y + ry * math.sin(a)) for a in [1.9 + 6.5 * i / 30 for i in range(31)]]


def line(pts, a, b, write, col, w=.055, plane=None, seed=1, **k):
    return dict(stroke=pts, a=a, b=b, write=write, col=col, w=w, plane=plane or on_tape(), seed=seed, **k)


def arrow(pts, a, b, write, col, seed):
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    return [line(pts, a, b, write, col, seed=seed), line(head(pts[-1], x1 - x0, y1 - y0), a + write, b, .12 if write else 0, col, seed=seed + 1)]


def held(item, T):
    return [item]


def leaving(items, tear):
    """The strokes that are on the tape when it is torn go with it, whole, until it is out of the picture."""
    stay = [i for i in items if i.get('stroke') and i['plane'].get('on') == 'strip' and i['b'] == tear]
    for i in stay:
        i['fade'] = 0.                                                   # whole up to the last frame on the tape
    return [dict(i, plane=on_tape(on='torn'), a=tear, b=tear + 1.0, write=0) for i in stay]


def writing(T):
    w, e, D = T.at, T.end, T.D
    P = P_of(T)
    tear = P['tear']
    out = []

    # the tempting answer on the desk, and the red line on the one word that is wrong
    text = 'רק 3'
    size = 1.38
    parts, width = ink.layout(text, 100)
    x = -width / 2
    for f, s, _ in parts:                                               # where the Hebrew word lies, in units from the middle
        tw = f.measureText(s)
        if any('\u05d0' <= ch <= '\u05ea' for ch in s):
            heb = (x / 100 * size, (x + tw) / 100 * size)
        x += tw
    trap = dict(text=text, plane=DESK, size=size, col='ink')
    size2, py = .86, -(D1 + 1.08)
    gone = snap(w('func', 2))
    out += [dict(trap, a=w('trap', 2), b=snap(w('but', 0)), write=.45, fade=0.),
            dict(trap, a=snap(w('but', 11)), b=gone, fade=0., plane=on_tape(), pos=(0, py), size=size2)]
    k = size2 / size
    out.append(line([(heb[0] * k - .06, py + .18), (heb[1] * k + .03, py + .30)], w('but', 11) + .08, gone, .25, 'red', .10, seed=7, chalk=True, fade=0.))

    # forward: one line, from 3 to 9
    fwd = arc(-.85, .95, -D2 - .38, -D2 - .66)
    for it in arrow(fwd, w('image', 2), tear, .75, AMBER_INK, 11):
        out += held(it, T)
    out += held(dict(text='דמות', plane=on_tape(), pos=(2.17, -D2 - .06), size=.50, col=AMBER_INK, a=w('image', 2) + .35, b=e('rule') + .3, write=.4), T)
    out += held(dict(text='f(3)=9', plane=on_tape(), pos=(.05, -D2 - 1.12), size=.56, col='ink', a=w('fx', 7), b=snap(w('allow', 0)), write=e('fx') - w('fx', 7), fade=0.), T)

    mark = lambda pts, a, b, wd, seed: held(line(pts, a, b, .35, MARK, wd, seed=seed), T)
    out += mark([(.62, -D2 - .04), (1.28, -D2 + .02)], w('image', 3), w('names', 0), .44, 19)                # "nine is the image
    out += held(line(ring(-.85, -D2 + .02, .34, .40), w('image', 7) - .15, w('names', 0), .3, BLUE_INK, .045, seed=20), T)   # of three"
    out += mark([(x, y) for x, y in fwd], w('names', 2), w('names', 4) - .1, .17, 21)                         # the function
    out += held(line(ring(-.85, -D2 + .02, .34, .40), w('names', 4), e('names') + .2, .4, BLUE_INK, .045, seed=22), T)   # x
    out += mark(fwd, w('fx', 0), w('fx', 3) + .6, .17, 23)
    out += mark([(.62, -D2 - .04), (1.28, -D2 + .02)], w('fx', 4), w('fx', 7) - .05, .44, 24)                 # the image
    out += held(line(ring(-.85, -D2 + .02, .34, .40), w('source', 0), w('source', 3), .4, BLUE_INK, .045, seed=25), T)
    out += mark([(.62, -D2 - .04), (1.28, -D2 + .02)], w('source', 2), w('source', 4) - .05, .44, 26)

    # backward: from 9 to every number that gives it
    back2 = arc(.95, -.85, -D2 + .38, -D2 + .62)
    back1 = arc(.95, -1.0, -D1 + .38, -D1 + .62)
    for it in arrow(back2, w('source', 4), tear, .6, BLUE_INK, 31) + arrow(back1, w('source', 10), tear, .6, BLUE_INK, 33):
        out += held(it, T)
    out += held(dict(text='מקור', plane=on_tape(), pos=(-2.17, -(D1 + D2) / 2 - .10), size=.50, col=BLUE_INK, a=w('source', 4) + .15, b=snap(w('many', 6)), write=.4), T)
    out += mark(fwd, w('fwd', 4), e('fwd') + .4, .17, 35)
    for d, s in ((D1, 36), (D2, 37)):                                   # the two sources of 9
        out += held(line(ring(-1.02 if d == D1 else -.85, -d + .02, .72 if d == D1 else .34, .40), w('many', 3) + (0 if d == D2 else .22), w('many', 6), .3, BLUE_INK, .045, seed=s), T)

    # one source
    for it in arrow(arc(.95, -.85, -D3 + .38, -D3 + .62), w('one', 3), tear, .55, BLUE_INK, 41):
        out += held(it, T)
    # no source: a 5 that no line of the tape gives, and a line that ends in empty paper
    five = [(.16, .23), (.04, .235), (-.10, .23), (-.11, .13), (-.125, .02), (-.05, .06), (.04, .065), (.12, .03), (.165, -.05),
            (.165, -.12), (.12, -.19), (.03, -.23), (-.07, -.225), (-.15, -.17)]
    out.append(line([(.95 + x, -D5 + y) for x, y in five], w('none', 0), tear, .4, 'ink', .062, seed=63))
    empty = arc(.95, -.85, -D5 + .47, -D5 + .70)
    for it in arrow(empty, w('none', 1), tear, .8, BLUE_INK, 51):
        out += held(it, T)
    out.append(line(empty, w('never', 13), tear, .55, BLUE_INK, .085, seed=51))                       # gone over once more, harder
    out += held(line([(-1.40, -D1 - .40), (1.15, -D1 - .36)], w('never', 7) - .1, w('never', 9), .35, BLUE_INK, .075, seed=61), T)   # the pen taps (−3)²=9
    out += held(line(ring(.95, -D5 + .02, .40, .42), w('never', 9), tear, .4, BLUE_INK, .055, seed=62), T)

    # the allowed numbers, written on the display itself
    disp = {'o': face(0, 0, .075), 'u': (1, 0, 0), 'v': (0, math.cos(TH), math.sin(TH))}
    out.append(dict(text='טווח', plane=disp, pos=(-1.40, -.22), size=.78, col='#ffc04a', chalk=True, a=w('range', 4), b=e('rule') + .3, write=.5))
    return out + leaving(out, tear)


def sounds(T):
    P = P_of(T)
    w, D, e_ask = T.at, T.D, T.end('ask')
    out = []
    pan = lambda k: COLS[KEYS[k][0]] / 5

    def click(k, t, g=1.):
        out.append(dict(kind='clack', t=t + .06, gain=.14 * g, pan=pan(k), pitch=1.1))
        out.append(dict(kind='knock', t=t + .08, gain=.15 * g, pan=pan(k), pitch=1.5))
    out.append(dict(kind='clack', t=P['pop'], gain=.18, pan=.36, pitch=1.25))
    out.append(dict(kind='paper', t=.40, len=.6, gain=.10))
    for k, a in P['press']:
        click(k, a)
    click('sq', P['final'], 1.1)
    for k, a in P['dip']:
        if k == '4':                                                    # one key is heard reaching the bottom: on a sharp "s" of the voice,
            out.append(dict(kind='knock', t=a + .175, gain=.4, pan=0., pitch=1.5))     # where it also holds the true peak of the mix under -1 dB
        else:
            out.append(dict(kind='tick', t=a + .14, gain=.07, pan=pan(k), pitch=.8))
    for k, a in P['quiver']:
        out.append(dict(kind='tick', t=a + .08, gain=.16, pan=pan(k), pitch=1.0))
        out.append(dict(kind='tick', t=a + .25, gain=.11, pan=pan(k), pitch=1.15))
    for a, s in P['show'][3:]:
        if a < e_ask and not any(abs(a - p) < .25 for _, p in P['press']):
            out.append(dict(kind='tick', t=a, gain=.12, pan=.2, pitch=1.7))
    for a, b, _ in P['tape']:
        out.append(dict(kind='slide', t=a, len=b - a, gain=.16, pan=0., pitch=.55))                  # the motor
        out.append(dict(kind='paper', t=a, len=b - a, gain=.13, pan=0.))
    out.append(dict(kind='paper', t=P['tear'], len=.55, gain=.26))
    out.append(dict(kind='tick', t=P['tear'], gain=.15, pitch=.7))
    out.append(dict(kind='slide', t=D - .2, len=.5, gain=.12, pitch=.55))                            # the motor, over the seam
    for a, d, _ in P['spark']:
        out.append(dict(kind='air', t=a, len=d, gain=.07, pan=.4, pitch=2.0))
    for i in writing(T):
        if i.get('write'):
            out.append(dict(kind='pencil', t=i['a'], len=max(.14, i['write']), gain=.11))
    out.append(dict(kind='pencil', t=D - .52, len=.35, gain=.11))
    return out
