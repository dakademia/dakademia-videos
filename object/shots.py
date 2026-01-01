"""7.6 equivalence classes: day-cups jump from an endless row into three stacks on a round tray. From the side the stacks never end; from straight
above there are exactly three rings. Every time comes from the narration (T.at / T.end), never typed as a number, except the small offsets."""
import math

from object_kit import core as _core
from object_kit.core import go, orbit, track, soft

_SUB = dict(zip('₀₁₂₃₄₅₆₇₈₉ₙ', '0123456789n'))
try:                                                  # the kit has no subscript glyphs: draw them as a smaller, lowered digit
    import skia
    from object_kit import ink as _ink

    _ink.SPECIAL.update(_SUB)

    def _layout(text, size):
        out = []
        for k, run in _core.runs(text):
            piece, cur = '', None
            for ch in run:
                sub, struck = ch in _SUB, ch == '≠'
                ch = _ink.SPECIAL.get(ch, ch)
                key = ('h' if _core.HEB.match(ch) else 'n', struck, sub)
                if key != cur or struck:
                    if piece:
                        out.append((cur, piece))
                    piece, cur = '', key
                piece += ch
            if piece:
                out.append((cur, piece))
        res, w = [], 0.
        for (fk, struck, sub), t in out:
            f = skia.Font(_ink.face(fk), (size if fk == 'h' else size * .97) * (.6 if sub else 1.))
            f.setSubpixel(True)
            res.append((f, t, struck, sub))
            w += f.measureText(t)
        return res, w

    def _text(c, s, x, y, size, col=_ink.INK, alpha=1., halo=None, u=1., halo_alpha=.85, align='c', middle=False):
        if alpha <= 0 or u <= 0 or not s:
            return 0.
        parts, w = _layout(s, size)
        if middle:
            y += size * .33
        x0 = x - w / 2 if align == 'c' else x - w if align == 'r' else x
        c.save()
        if u < 1:
            e = w + 40
            a, b = (x0 + w + 20 - e * u, x0 + w + 20) if _core.HEB.search(s) else (x0 - 20, x0 - 20 + e * u)
            c.clipRect(skia.Rect(a, y - size * 1.4, b, y + size * .9))
        for glow in ((1, 0) if halo is not None else (0,)):
            xx = x0
            for f, t, struck, sub in parts:
                yy = y + (size * .2 if sub else 0)
                p = skia.Paint(AntiAlias=True)
                if glow:
                    p.setColor(_ink.color(halo))
                    p.setAlphaf(halo_alpha * alpha)
                    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * .13))
                    for _ in range(2):
                        c.drawString(t, xx, yy + 2, f, p)
                else:
                    p.setColor(_ink.color(col))
                    p.setAlphaf(alpha)
                    c.drawString(t, xx, yy, f, p)
                tw = f.measureText(t)
                if struck and not glow:
                    p.setStrokeWidth(size * .06)
                    p.setStrokeCap(skia.Paint.kRound_Cap)
                    c.drawLine(xx + tw * .36, y - size * .02, xx + tw * .64, y - size * .48, p)
                xx += tw
        c.restore()
        return w

    _ink.layout, _ink.text = _layout, _text
except ImportError:
    pass

STEP, FLOOR = .342, .09                       # a nested cup stands STEP higher; the floor of the tray
TX = {'w': -1.15, 'b': 0., 'y': 1.15}         # white [0], blue [1], yellow [2], left to right
CLS = {1: 'b', 2: 'y', 0: 'w'}
FPS = 24
ROW_Y = 3.0
SIDE = {'w': (-3, 0, 3, 6, 9, 12, 15, 18), 'b': (-2, 1, 4, 7, 10, 13, 16), 'y': (-1, 2, 5, 8, 11, 14, 17)}
CUPS = list(range(-3, 19))
WALL_Y = 4.7

# cameras: (centre x, y, z, distance, degrees aside, degrees up, lens)
FA = (.2, 2.8, 1., 10., -42., 24., 50.)          # frame 0: the row, from the front left
FB = (0., 0., .9, 15.5, -8., 30., 50.)           # the tray from the front
LOW = (0., 0., .2, 3.4, 0., 0., 24.)             # from the rim of the tray, looking along the table: the stacks leave the picture
TOP = (0., 0., 1., 38., 0., 87., 120.)           # straight above, long lens: a stack is one ring
NEAR = (0., -.3, 1.6, 12.5, -5., 10., 50.)
OBL = (0., 0., 1.5, 13.5, -36., 24., 50.)
OBL2 = (.8, -1.1, 1.5, 15., -36., 24., 50.)


def q(t):
    return round(t * FPS) / FPS


def row(k):
    return (-1.3 + 1.15 * (k - 1), ROW_Y, 0.)


def slot(cls, i):
    return (TX[cls], 0., FLOOR + STEP * i)


class Obj:
    def __init__(s, start):
        s.start = s.cur = tuple(start)
        s.m, s.end = [], -1e9

    def go(s, a, d, p, lift=0.):
        if a < s.end - 1e-6:
            raise ValueError(f'a move at {a:.2f} s starts before the last one ended at {s.end:.2f} s')
        s.m.append((a, d, tuple(p), lift))
        s.cur, s.end = tuple(p), a + d


def plan(T):
    w, e, D = T.at, T.end, T.D
    cup = {n: Obj(row(n) if n > 0 else (-7.2, -1.3, 0.)) for n in CUPS}
    ding, glint = [], []                      # (t, pan, pitch, gain, kind) and (cup, t, seconds)
    tow = {'b': [], 'y': [], 'w': []}

    def tick(t, x, kind='click', gain=.30, pitch=1.4):
        ding.append(dict(kind=kind, t=t, gain=gain, pan=max(-.7, min(.7, x / 3.5)), pitch=pitch))

    def fly(n, t_land, cls):
        o, dest = cup[n], slot(cls, len(tow[cls]))
        dist = math.hypot(dest[0] - o.cur[0], dest[1] - o.cur[1])
        d = .55 + .04 * dist
        o.go(t_land - d - .22, d, (dest[0], dest[1], dest[2] + 1.05), .3 * dist + .5)        # over the stack, then straight down into it
        o.go(t_land - .22, .22, dest)
        tow[cls].append(n)
        tick(t_land, dest[0], pitch=1.25 + .05 * (n % 7))

    def tmove(cls, a, d, dz=(0, 0, 0), lift=0.):
        for n in tow[cls]:
            c = cup[n].cur
            cup[n].go(a, d, (c[0] + dz[0], c[1] + dz[1], c[2] + dz[2]), lift)

    def insert(cls, n, t_lift, t_in, t_down, lift=1.7):
        tmove(cls, t_lift, .5, (0, 0, lift))
        cup[n].go(t_in, .8, slot(cls, 0), .5)
        tow[cls].insert(0, n)
        for i, m in enumerate(tow[cls]):
            if m != n:
                cup[m].go(t_down, .6, slot(cls, i))
        tick(t_down + .6, TX[cls], pitch=1.1, gain=.38)

    # ---- hook: a wave of jumps runs along the row, from cup 1 out of the picture
    for k in range(1, 15):
        a = .2 + .125 * (k - 1)
        cup[k].go(a, .34, row(k), .22)
        tick(a + .34, row(k)[0] - 2, pitch=1.6 - .03 * k, gain=.26 - .01 * k)
    # ---- ask: every day a cup is put down: a slower wave, then cup 1 rocks on "puts"
    for k in range(1, 9):
        a = w('ask', 0) + .22 * (k - 1)
        cup[k].go(a, .4, row(k), .3)
        tick(a + .4, row(k)[0] - 2, pitch=1.5 - .03 * k, gain=.22)
    cup[1].go(w('ask', 4) + .6, .45, row(1), .45)
    tick(w('ask', 4) + 1.05, -2, pitch=1.3, gain=.3)
    # ---- who: one cup for each partner, then "again Dan"
    fly(1, w('who', 2) + .35, 'b')
    fly(2, w('who', 3) + .35, 'y')
    fly(3, w('who', 4) + .35, 'w')
    cup[4].go(w('who', 6) - .1, .45, row(4), .3)
    tick(w('who', 6) + .35, row(4)[0] - 2, pitch=1.5)
    for i, n in enumerate((1, 2, 3, 4)):
        glint.append((n, w('who', 7) + .12 * i, .5))
    glint.append((1, w('who', 15), .6))
    fly(4, w('who', 16) + .35, 'b')
    fly(7, w('who', 17) + .4, 'b')
    # ---- trap, from the rim of the tray: the stacks keep growing out of the picture
    for n, t in ((5, 18.95), (8, 19.2), (6, 19.45), (9, 19.7)):
        fly(n, t, CLS[n % 3])
    for n in range(10, 19):
        fly(n, 19.95 + .2 * (n - 10), CLS[n % 3])
    # ---- but: a whole stack moves as one body, each in turn
    for cls, a in (('b', w('but', 3)), ('y', w('but', 7) - .05), ('w', w('but', 8) + .05)):
        tmove(cls, a, .5, (0, -.55, 0))
        tmove(cls, a + .55, .5, (0, .55, 0))
        tick(a + 1.05, TX[cls], 'knock', .34, .8)
    # ---- three: one ring each, a small hop in turn
    for i, cls in enumerate(('w', 'b', 'y')):
        a = w('three', 6) + .4 * i
        tmove(cls, a, .45, (0, 0, 0), .35)
        tick(a + .45, TX[cls], pitch=1.2)
    # ---- cls: the blue stack opens like a concertina and closes with a knock
    blue = list(tow['b'])
    for i, n in enumerate(blue):
        c = cup[n].cur
        cup[n].go(w('cls', 1), .6, (c[0], c[1], c[2] + .45 * i))
    for i, n in enumerate(blue):
        cup[n].go(w('cls', 5), .45, slot('b', i))
    tick(w('cls', 5) + .45, 0, 'knock', .4, .9)
    # ---- set, rule, index: the rings move in turn
    tmove('b', w('set', 6), .5, (0, 0, 0), .4)
    tick(w('set', 6) + .5, 0)
    for base, line, k in ((0, 'rule', 5), (0, 'index', 3)):
        for i, cls in enumerate(('w', 'b', 'y')):
            a = w(line, k) + .42 * i
            tmove(cls, a, .45, (0, 0, 0), .35)
            tick(a + .45, TX[cls], pitch=1.25 + .1 * i)
    # ---- turn: cups 1 and 4 shine
    for r0 in (w('turn', 0) + .15, w('turn', 3) - .1):
        for i, cls in enumerate(('w', 'b', 'y')):
            tmove(cls, r0 + .4 * i, .45, (0, 0, 0), .3)
            tick(r0 + .4 * i + .45, TX[cls], pitch=1.2 + .1 * i, gain=.26)
    glint += [(1, w('turn', 10), .7), (4, w('turn', 10) + .45, .7), (7, w('turn', 12), .7)]
    for i, cls in enumerate(('w', 'b', 'y')):
        tmove(cls, w('ints', 3) + .42 * i, .45, (0, 0, 0), .3)
        tick(w('ints', 3) + .42 * i + .45, TX[cls], pitch=1.2 + .1 * i, gain=.26)
    # ---- ints: the whole numbers. 0 comes in from the left edge, the white stack lifts as one, 0 slides under it, the stack sets down
    cup[0].go(w('ints', 8) + .0, .9, (-3., -1.3, 0.))
    insert('w', 0, w('ints', 9) - .3, w('ints', 9) + .3, w('ints', 10) + .55)
    cup[-1].start = cup[-1].cur = (6.5, -1.6, 0.)
    insert('y', -1, w('ints', 13) - .1, w('ints', 13) + .25, w('ints', 15) + .1)
    glint.append((4, w('cycle', 0), .7))
    cup[-2].start = cup[-2].cur = (1.2, -7.0, 0.)
    insert('b', -2, w('cycle', 5) - .1, w('cycle', 5) + .3, w('cycle', 8) + .1)
    cup[-3].start = cup[-3].cur = (-7.2, -1.0, 0.)
    insert('w', -3, w('cycle', 6) + .2, w('cycle', 6) + .65, w('cycle', 9) + .1)
    final = {c: tuple(v) for c, v in tow.items()}
    sway = [('w', w('cycle', 9) + .55), ('b', w('cycle', 9) + .7), ('y', w('cycle', 9) + .85),
            ('w', w('z3', 8)), ('b', w('z3', 9)), ('y', w('z3', 10))]
    glint += [(0, w('z3', 8), .7), (1, w('z3', 9), .7), (2, w('z3', 10), .7)]
    # ---- phase 2 of the cups that come back: 1 to 9 on the returning tray, 10 to 18 in the row again
    ph2 = {n: Obj(slot(CLS[n % 3], (n - 1) // 3)) for n in range(1, 10)}          # they ride the returning tray, and leave with it
    mc = Obj((7., -3.1, 0.))
    mc.go(w('comments', 4) - .1, .8, (1.1, -3.1, 0.))
    tick(w('comments', 4) + .7, 2.5, 'coin', .3, 1.0)
    mc.go(sched(T)['cut'] - .65, .5, (7., -3.1, 0.))
    # ---- z7: seven metal stacks on the second tray
    ring = [(0., 0.)] + [(1.1 * math.cos(math.radians(90 + 60 * k)), 1.1 * math.sin(math.radians(90 + 60 * k))) for k in range(6)]
    st = [Obj((x, y, FLOOR)) for x, y in ring]
    def seq(a, gap):
        for i, s in enumerate(st):
            s.go(a + gap * i, .45, s.cur, .4)
            tick(a + gap * i + .45, ring[i][0], 'coin', .22, 1.0 + .06 * i)

    def one(a):
        st[0].go(a, .45, st[0].cur, .4)
        tick(a + .45, 0, 'coin', .24, 1.0)
    seq(w('z7', 10), .17)
    one(w('nrule', 8) - .1)
    seq(w('nrule', 10), .09)
    one(w('zn', 4) - .1)
    seq(w('zn', 7), .12)
    return dict(cup=cup, ph2=ph2, mc=mc, st=st, ding=ding, glint=glint, sway=sway, final=final)


_cache = {}


def get(T):
    if id(T) not in _cache:
        _cache[id(T)] = plan(T)
    return _cache[id(T)]


# ---- the two trays: when they are there and where
def sched(T):
    w = T.at
    X0, R0 = w('z7', 6) - .25, w('comments', 0)
    cut = q(T.D - .45)
    return dict(X0=X0, gone=X0 + .8, E0=X0 + .25, R0=R0, back=R0 + .35, cut=cut)


def t1_window(T):
    S = sched(T)
    return [(5.4, S['gone'] + .1), (S['back'], S['cut'])]


def tray1(t, T):
    S = sched(T)
    c = (0., -11.)
    c = go(t, 5.5, 6.8, c, (0., 0.))
    c = go(t, S['X0'], S['X0'] + .65, c, (-10., 0.))
    c = go(t, S['back'], S['back'] + .8, c, (0., 0.))
    return go(t, S['cut'] - .65, S['cut'] - .1, c, (0., -11.))


def tray2(t, T):
    S = sched(T)
    c = go(t, S['E0'], S['E0'] + .7, (10., 0.), (0., 0.))
    return go(t, S['R0'], S['R0'] + .8, c, (10., 0.))


def present(t, T, kind):
    S = sched(T)
    if kind == 1:
        return any(a <= t <= b for a, b in t1_window(T))
    return S['E0'] - .05 <= t <= S['R0'] + .85


def camera(t, T):
    w = T.at
    c = FA
    steps = [('move', w('ask', 9) - .3, w('ask', 9) + 2.0, FB),
             ('cut', q(w('trap', 0) - .1), LOW),
             ('cut', q(w('three', 0)), TOP),
             ('cut', q(w('cls', 0) - .1), NEAR),
             ('move', w('set', 2) - .05, w('set', 2) + .95, TOP),
             ('move', w('turn', 9) - .1, w('turn', 9) + .55, OBL),
             ('move', w('cycle', 12) - .1, w('cycle', 12) + .9, OBL2),
             ('cut', q(w('z3', 0)), FB),
             ('move', w('z3', 0) + .3, w('z3', 8) - .2, (0., 0., .9, 14.3, -8., 30., 50.)),
             ('cut', q(w('z7', 0)), TOP),
             ('move', w('nrule', 0), w('nrule', 13) + .5, (0., 0., 1., 35., 0., 87., 120.)),
             ('cut', q(w('comments', 0)), FB),
             ('cut', sched(T)['cut'], FA)]
    for s in steps:
        if s[0] == 'cut':
            if t >= s[1]:
                c = s[2]
        else:
            c = go(t, s[1], s[2], c, s[3], soft)
    return c


def cam_dict(c):
    ctr = c[:3]
    loc = orbit(ctr, c[3], c[4], c[5])
    return {'loc': loc, 'to': ctr, 'lens': c[6], 'fstop': 5.6, 'focus': ctr}


def cuts(T):
    w = T.at
    return [q(w('trap', 0) - .1), q(w('three', 0)), q(w('cls', 0) - .1), q(w('z3', 0)), q(w('z7', 0)), q(w('comments', 0)), sched(T)['cut']]


def pulse(t, a, d):
    u = (t - a) / d
    return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.


def sway_angle(t, t0, dur=1.1):
    u = t - t0
    return .05 * math.sin(2 * math.pi * 2.6 * u) * math.exp(-3.2 * u / dur) if 0 <= u <= dur else 0.


def pose(t, T):
    P, w, D = get(T), T.at, T.D
    obj = {}
    off1 = tray1(t, T)
    S = sched(T)
    on_exit = S['X0'] <= t <= S['gone']
    gone_a, back_a, cut = S['gone'], S['back'], S['cut']
    for n in CUPS:
        if t < gone_a:
            if n <= 0 and t < P['cup'][n].m[0][0] - .5:
                continue
            o = P['cup'][n]
            x, y, z = track(t, o.start, o.m)
            if on_exit:
                x, y = x + off1[0], y + off1[1]
        elif t >= cut and n > 0:
            x, y, z = row(n)
        elif back_a <= t < cut and 1 <= n <= 9:
            x, y, z = P['ph2'][n].start
            x, y = x + off1[0], y + off1[1]
        else:
            continue
        rx = ry = 0.
        if t < gone_a:
            for cls, t0 in P['sway']:
                if n in P['final'][cls] and 0 <= t - t0 <= 1.1:
                    th, h = sway_angle(t, t0), z - FLOOR
                    x, z, ry = x + h * math.sin(th), FLOOR + h * math.cos(th), th
        obj[f'c{n}'] = (x, y, z, rx, ry, 0.)
    if present(t, T, 1):
        obj['tray1'] = (off1[0], off1[1], 0.)
    if present(t, T, 2):
        o2 = tray2(t, T)
        obj['tray2'] = (o2[0], o2[1], 0.)
        for i, s in enumerate(P['st']):
            x, y, z = track(t, s.start, s.m)
            obj[f's{i}'] = (x + o2[0], y + o2[1], z)
    if w('comments', 4) - .2 <= t < cut:
        x, y, z = track(t, P['mc'].start, P['mc'].m)
        obj['mc'] = (x, y, z)
    GS = (.1, .5, .2)
    props = {f'g{n}': sum(pulse(t, a, d) * GS[m % 3] for m, a, d in P['glint'] if m == n) for n in range(5)}
    return {'objects': obj, 'cam': cam_dict(camera(t, T)), 'props': props}


# ---- the writing: chalk on the table, on the wall, and a few words on the picture
def table(az=0.):
    a = math.radians(az)
    return {'o': [0, 0, .012], 'u': [math.cos(a), math.sin(a), 0], 'v': [-math.sin(a), math.cos(a), 0]}


def screen_plane(c, dist=6.):
    """A plane facing the camera, so that a stroke can be placed in pixels: returns (plane, function pixel -> plane unit)."""
    cam = cam_dict(c)
    loc, to = [float(v) for v in cam['loc']], [float(v) for v in cam['to']]
    d = [b - a for a, b in zip(loc, to)]
    n = math.sqrt(sum(v * v for v in d))
    d = [v / n for v in d]
    r = [d[1], -d[0], 0.]
    m = math.hypot(r[0], r[1])
    r = [v / m for v in r]
    u = [r[1] * d[2] - r[2] * d[1], r[2] * d[0] - r[0] * d[2], r[0] * d[1] - r[1] * d[0]]
    k = c[6] / 36. * 1920
    plane = {'o': [loc[i] + d[i] * dist for i in range(3)], 'u': r, 'v': u}
    return plane, lambda px, py: ((px - 540) * dist / k, -(py - 960) * dist / k)


def writing(T):
    w, e, D = T.at, T.end, T.D
    tb = table()
    wall = {'o': [0, WALL_Y - .01, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
    ch = dict(col='cream')
    plane, px = screen_plane(LOW)
    inf_b = q(w('three', 0)) - .1
    circle = [(2.45 * math.sin(math.radians(a)), 2.45 * math.cos(math.radians(a))) for a in range(0, 372, 12)]
    out = []
    for cls, name in (('b', 'דן'), ('y', 'נועה'), ('w', 'עומר')):
        i = {'b': 2, 'y': 3, 'w': 4}[cls]
        out.append(dict(text=name, plane=tb, pos=(TX[cls], -2.8), a=w('who', i), b=q(w('trap', 0) - .1) - .1, size=.5, write=.4, **ch))
    out.append(dict(text='אינסוף', screen=(540, 1330), a=w('trap', 7), b=inf_b, size=160, write=.5, col='cream'))
    out.append(dict(stroke=[px(285, 1330), px(800, 1215)], w=.1, plane=plane, a=w('but', 0), b=inf_b, write=.3, col='#ff3b30', chalk=True))
    out.append(dict(text='3', plane=tb, pos=(2.62, -.35), a=w('three', 4), b=q(w('cls', 0) - .1) - .1, size=1.0, write=.3, **ch))
    out.append(dict(text='מחלקת שקילות', plane=wall, pos=(0, 4.6), a=w('cls', 7), b=w('set', 2) - .15, size=.5, write=.6, **ch))
    out.append(dict(stroke=circle, w=.05, plane=tb, a=w('set', 4), b=w('index', 0), write=1.0, col='cream', chalk=True))
    out.append(dict(text='קבוצת המנה', plane=tb, pos=(0, 3.15), a=w('rule', 1), b=w('turn', 9) - .15, size=.6, write=.8, **ch))
    out.append(dict(text='כל מחלקה: איבר אחד', plane=tb, pos=(0, -3.4), a=w('rule', 5), b=w('index', 2), size=.5, write=1.0, **ch))
    out.append(dict(text='A/E', plane=tb, pos=(-2.35, 3.15), a=w('index', 2), b=w('turn', 9) - .15, size=.6, write=.4, **ch))
    out.append(dict(text='האינדקס: 3', plane=tb, pos=(0, 4.3), a=w('index', 5), b=w('turn', 9) - .15, size=.6, write=.5, **ch))
    out.append(dict(text='4 − 1 = 3', plane=wall, pos=(5.0, 3.4), a=w('turn', 10) + .1, b=w('ints', 17), size=.75, write=.7, **ch))
    out.append(dict(text='3 − 0 = 3', plane=wall, pos=(5.0, 3.4), a=w('ints', 17), b=w('cycle', 5), size=.75, write=.7, **ch))
    for cls, k, lab in (('w', 8, '[0]'), ('b', 9, '[1]'), ('y', 10, '[2]')):
        out.append(dict(text=lab, plane=tb, pos=(TX[cls], -2.85), a=w('z3', k) - .1, b=q(w('z7', 0)) - .1, size=.5, write=.3, **ch))
    out.append(dict(text='Z₃ = {[0],[1],[2]}', plane=wall, pos=(1.2, 3.55), a=w('z3', 5), b=q(w('z7', 0)) - .1, size=.62, write=w('z3', 10) + .5 - w('z3', 5), **ch))
    out.append(dict(text='Z₇ = {[0],…,[6]}', plane=tb, pos=(0, 3.3), a=w('z7', 13), b=w('zn', 4), size=.5, write=1.0, **ch))
    out.append(dict(text='Zₙ = {[0],…,[n−1]}', plane=tb, pos=(0, 3.3), a=w('zn', 4), b=w('comments', 0) - .05, size=.42, write=1.2, **ch))
    out.append(dict(text='n מחלקות', plane=tb, pos=(0, 4.0), a=w('zn', 5), b=w('comments', 0) - .05, size=.6, write=.5, **ch))
    out.append(dict(text='כל מחלקה: איבר אחד', plane=wall, pos=(1.6, 3.45), a=w('comments', 4), b=D - 1.0, size=.55, write=.9, **ch))
    return out


def solids(T):
    s = {f'c{n}': (.48, .33) for n in CUPS}
    s.update({f's{i}': (.48, 1.68) for i in range(7)})
    s['mc'] = (.48, .33)
    return s


def sounds(T):
    P, w = get(T), T.at
    out = [dict(s) for s in P['ding']]
    out.append(dict(kind='slide', t=5.5, len=1.3, gain=.28, pan=0.))
    out.append(dict(kind='knock', t=6.75, gain=.42, pan=0., pitch=.7))
    S = sched(T)
    out.append(dict(kind='slide', t=S['X0'], len=.65, gain=.26, pan=-.4))
    out.append(dict(kind='slide', t=S['E0'], len=.7, gain=.26, pan=.4))
    out.append(dict(kind='knock', t=S['E0'] + .7, gain=.4, pan=0., pitch=.7))
    out.append(dict(kind='slide', t=S['R0'], len=.8, gain=.24, pan=.4))
    out.append(dict(kind='slide', t=S['back'], len=.8, gain=.26, pan=-.4))
    out.append(dict(kind='knock', t=S['back'] + .8, gain=.4, pan=0., pitch=.7))
    out.append(dict(kind='slide', t=S['cut'] - .65, len=.55, gain=.24, pan=0.))
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=min(i['write'], 1.2), gain=.12))
    out.append(dict(kind='pencil', t=T.D - .9, len=.6, gain=.12))
    return [s for s in out if 0 <= s['t'] <= T.D]
