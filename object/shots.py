"""Lesson 7.9: an abacus. Beads slide on three rods; the arrows of the relation are pencil on the maple board; the words are pencil on the wall.
Every time is taken from the narration (T.at, T.end). Rows: Y yellow (z 4.7), B blue (3.0), W white (1.3)."""
import math

from object_kit import core
from object_kit.core import ease, go, hop, orbit, track

ROWZ = {'Y': 4.7, 'B': 3.0, 'W': 1.3}
WALL_Y = 1.95


def xl(k):                              # bead k (0 = first) when the row is pushed to the left
    return -1.63 + .6 * k


def xr(k, n):                           # the same bead when n beads are pushed to the right, before the pocket
    return 2.41 - .6 * (n - 1 - k)


def xp(j):                              # j-th place in the pocket
    return 3.2 + .6 * j


PAIR = (-1.63, -1.03, -.13, .47, 1.37, 1.97)       # six yellow beads in three pairs
_cache = {}


def moves(T):
    """name -> (start, [(time, seconds, (x, y, z), lift)]), one chronological list for each bead; the sounds are made from the same lists."""
    w, e, D = T.at, T.end, T.D
    M = {}

    def add(n, t, d, x):
        M.setdefault(n, []).append((t, d, (x, 0., ROWZ[n[0]]), 0))
    start = {}
    for r, cnt in (('Y', 6), ('B', 5), ('W', 3)):
        for k in range(cnt):
            n = f'{r}{k + 1}'
            start[n] = (xl(k) if (r != 'Y' or k < 5) and (r != 'W' or k < 2) else xp(0), 0., ROWZ[r])
    # 1  hook: all beads slide right with a clatter and stop before the pocket
    for r, n5, off in (('Y', 5, 0.), ('B', 5, .05), ('W', 2, .10)):
        for k in range(n5):
            add(f'{r}{k + 1}', .12 + off + .055 * (n5 - 1 - k), .5, xr(k, n5))
    # 2  rows: they come back one bead after the other, on their words
    for r, n5, t0, gap in (('Y', 5, w('rows', 0), .17), ('B', 5, w('rows', 2), .17), ('W', 2, w('rows', 4), .24)):
        for k in range(n5):
            add(f'{r}{k + 1}', t0 + gap * k, .42, xl(k))
    # 7  fix: two blue beads go into the pocket
    t = w('fix', 1) - .02
    add('B5', t, .72, xp(1))
    add('B4', t + .30, .72, xp(0))
    # 8  num: they come out again on "two rows", and go back in on "no tie"
    t = w('num', 8) - .1
    add('B4', t, .7, xl(3))
    add('B5', t + .25, .7, xl(4))
    t = w('num', 21) - .38
    add('B5', t, .6, xp(1))
    add('B4', t + .24, .6, xp(0))
    # div: the sixth yellow bead comes out, the yellows open into pairs, the white pair walks under each pair
    t = w('div', 9)
    add('Y6', t, .55, xl(5))
    t = w('div', 11) - .05
    for i, n in enumerate(('Y6', 'Y5', 'Y4', 'Y3')):
        add(n, t + .12 * i, .45, PAIR[5 - i])
    t2 = w('div', 12) + .35
    add('W1', t2, .5, PAIR[2])
    add('W2', t2 + .06, .5, PAIR[3])
    t3 = w('div', 15) - .05
    add('W1', t3, .5, PAIR[4])
    add('W2', t3 + .06, .5, PAIR[5])
    # after div: back to 6, 3, 3
    t = w('comments', 0) - .25
    add('W1', t, .5, xl(0))
    add('W2', t + .08, .5, xl(1))
    for i, n in enumerate(('Y3', 'Y4', 'Y5', 'Y6')):
        add(n, t + .1 + .09 * i, .4, xl(2 + i))
    add('W3', w('comments', 3), .75, xl(2))
    # tail: 6, 3, 3 -> 5, 5, 2 (frame 0)
    t = D - .95
    add('B4', t, .5, xl(3))
    add('B5', t + .08, .5, xl(4))
    add('Y6', t + .16, .5, xp(0))
    add('W3', t + .24, .5, xp(0))
    return {n: (start[n], M.get(n, [])) for n in start}


def hops(T):
    """(name, time, height): a short lift that lands with a knock."""
    w = T.at
    out = []
    for k in range(5):                                           # but: five yellow against five blue, bead against bead
        out += [(f'Y{k + 1}', w('but', 3) + .02 + .12 * k, .24), (f'B{k + 1}', w('but', 3) + .02 + .12 * k, .24)]
    out += [('W1', w('num', 21) + .75, .22), ('W2', w('num', 21) + .95, .22)]    # each white bead under its blue one
    out += [('W1', w('div', 11) + .12, .2)]
    return out


# ------------------------------------------------------------------ camera
CAMS = {                                                          # target x, y, z, distance, degrees aside, degrees up, lens, f-stop
    'A': (0., 0., 3.9, 28., 0., 4., 50., 8.),
    'B': (-1.9, 0., 3.1, 20., -18., 9., 50., 8.),
    'C': (.4, 0., 2.8, 20.5, -46., 5., 40., 8.),
    'D': (.3, 0., 3.5, 27.5, 9., 8., 50., 8.),
}


def cam_pose(c):
    to = c[:3]
    return {'loc': orbit(to, c[3], c[4], c[5]), 'to': to, 'lens': c[6], 'fstop': c[7], 'focus': to}


def cam_at(t, T):
    w = T.at
    c = CAMS['A']
    for a, d, k in ((w('but', 0) - .8, 1.2, 'B'), (w('rule', 0) - 1.15, 1.1, 'A'), (w('fix', 0) - .45, .95, 'C'), (w('fix', 5) - .85, .9, 'A'),
                    (w('num', 0) - .85, .85, 'D'), (w('comments', 0) - .5, .8, 'A')):
        c = go(t, a, a + d, c, CAMS[k], core.soft)
    return c


def pose(t, T):
    if id(T) not in _cache:
        _cache[id(T)] = moves(T), hops(T)
    M, HP = _cache[id(T)]
    obj = {}
    for name, (start, mv) in M.items():
        x, y, z = track(t, start, mv)
        obj[name] = (x, y, z + sum(hop(t, a, .30, h) for n, a, h in HP if n == name))
    return {'objects': obj, 'cam': cam_pose(cam_at(t, T))}


# ------------------------------------------------------------------ writing
BOARD = {'o': [0, -.145, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}          # the maple board: pencil on its face, x and z are the scene's
WALL = {'o': [0, WALL_Y, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
RODS = {'o': [0, 0, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}                # the plane of the rods, for the numbers at the end of the rows
DOT = {'Y': (-2.95, 4.7), 'B': (-2.95, 3.0), 'W': (-2.95, 1.3)}
GHOST = '#8b8b92'


def bez(p0, c, p1, n=24):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1])
            for u in (i / n for i in range(n + 1))]


def head(pts, L=.17, ang=28.):
    (x0, z0), (x1, z1) = pts[-4], pts[-1]
    n = math.hypot(x1 - x0, z1 - z0)
    bx, bz = (x0 - x1) / n, (z0 - z1) / n
    out = []
    for s in (1, -1):
        a = math.radians(ang) * s
        out.append((x1 + L * (bx * math.cos(a) - bz * math.sin(a)), z1 + L * (bx * math.sin(a) + bz * math.cos(a))))
    return pts + [out[0], pts[-1], out[1]]


def arrow(p0, c, p1, L=.17):
    return head(bez(p0, c, p1), L)


def loop(c, r, a0, a1, L=.14):
    n = 30
    pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return head(pts, L)


ARROWS = {
    'WB': arrow((-2.97, 1.58), (-3.50, 2.15), (-2.97, 2.72)),
    'BY': arrow((-2.97, 3.28), (-3.50, 3.85), (-2.97, 4.42)),
    'WY': arrow((-3.10, 1.52), (-4.40, 3.00), (-3.10, 4.45)),
    'YB': arrow((-2.78, 4.48), (-2.24, 3.86), (-2.78, 3.24)),
    'sY': loop((-2.50, 4.95), .22, 215, 515),
    'sB': loop((-2.50, 2.75), .22, 150, -150),
    'sW': loop((-2.50, 1.30), .22, 180, 480),
}


def sh(pts, dx, dz):
    return [(x + dx, z + dz) for x, z in pts]


def _wall_ink(col, plane):
    """The wall is dark plaster, so what is written on it is light chalk-pencil; on the board it is dark pencil."""
    if plane is BOARD:
        return col, {}
    return ('cream' if col == 'ink' else col), ({'chalk': True} if col == 'red' else {})


def ink_stroke(pts, a, b, write=0., w=.045, col='ink', seed=1, plane=BOARD, fade=.12):
    col, extra = _wall_ink(col, plane)
    return dict(stroke=pts, a=a, b=b, write=write, w=w, col=col, seed=seed, plane=plane, fade=fade, **extra)


def says(text, x, z, size, a, b, write=.5, col='ink', plane=WALL, fade=.12):
    col, extra = _wall_ink(col, plane)
    return dict(text=text, plane=plane, pos=(x, z), size=size, a=a, b=b, write=write, col=col, fade=fade, **extra)


def red_pieces(pts, a, write, b, shakes, seed, fade_out=.35):
    """A red arrow that is written on `a` and trembles in the windows `shakes` = [(from, to)]: short pieces with other seeds."""
    out, t = [], a
    for k, (s0, s1) in enumerate(shakes):
        out.append(ink_stroke(pts, t, s0, write if k == 0 else 0., .05, 'red', seed, fade=0.))
        n = max(1, int(round((s1 - s0) / .09)))
        for i in range(n):
            q = 1 if i % 2 else -1
            out.append(ink_stroke(sh(pts, .035 * q, .02 * -q), s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n, 0., .055, 'red', seed + 3 + i, fade=0.))
        t = s1
    if shakes:                                 # steady after the last shake, then an overlapping piece that fades away
        out.append(ink_stroke(pts, t, b - fade_out, 0., .05, 'red', seed, fade=0.))
        out.append(ink_stroke(pts, b - 2 * fade_out, b, 0., .05, 'red', seed, fade=fade_out))
    else:
        out.append(ink_stroke(pts, t, b, write, .05, 'red', seed, fade=fade_out))
    return out


# the wall, in scene units (x right, z up). The camera sees it above the abacus; A: x -4.1..4.1, z 6.0..11.2 is inside the safe rectangle
XS = -2.95                                      # "yes, order" lives above the board
ZS = 6.2
RULE_X = .55


def writing(T):
    w, e, D = T.at, T.end, T.D
    out = []
    # ---- arrows on the board: written in pencil, one by one
    out.append(ink_stroke(ARROWS['WB'], w('arrow', 1), w('comments', 0) - .1 + .0, .5, seed=11, fade=.4))
    out[-1]['b'] = w('div', 11) + .3
    out.append(ink_stroke(ARROWS['WY'], w('arrow', 4) - .1, w('comments', 0) - .05, .62, seed=12, fade=.4))
    out.append(ink_stroke(ARROWS['BY'], w('arrow', 6) + .1, w('but', 10) + .3, .5, seed=13, fade=.25))
    out.append(ink_stroke(ARROWS['BY'], w('fix', 7) - .25, w('comments', 0) - .05, 0., seed=13, fade=.4))
    out.append(says('יחס', -3.22, 5.2, .5, w('arrow', 13), w('trap', 0) + .9, .3, plane=BOARD))
    # the thickening of the arrows, drawn first so that the red ones lie over them
    thick = lambda key, a, d, seed, wd=.095, col='ink': ink_stroke(ARROWS[key], a, a + d, .35, wd, col, seed, fade=.4)
    out += [thick('WB', w('trans', 2), 2.1, 11), thick('BY', w('trans', 4), 2.0, 13, .1, 'red'), thick('WY', w('trans', 13), 2.4, 12),
            thick('WB', w('strict', 9) + .05, 1.9, 11), thick('BY', w('strict', 9) + .35, 1.9, 13), thick('WY', w('strict', 9) + .7, 1.9, 12),
            thick('WY', w('div', 12) - .1, 1.7, 12)]
    # the tie: the missing arrow, then red
    out.append(ink_stroke(ARROWS['YB'], w('but', 7), w('but', 10) + .3, .7, seed=14, fade=.25))
    shakes1 = [(w('anti', 2) + .02, w('anti', 2) + .62)]
    shakes2 = [(w('anti', 2) + .02, w('anti', 2) + .62), (w('anti', 9) + .05, w('anti', 9) + .6), (w('rule', 10) - .02, w('rule', 10) + .62)]
    out += red_pieces(ARROWS['YB'], w('but', 10) + .0, .3, w('fix', 5) + .35, shakes2, 14)
    out += red_pieces(ARROWS['BY'], w('but', 10) + .12, .3, w('fix', 7) - .1, shakes2, 13, .4)
    # the wall: "yes, order" and the red bar over it
    out.append(says('כן, סדר', XS, ZS, .72, w('trap', 2), e('no') + .05, .6))
    out[-1]['fade'] = .35
    out.append(ink_stroke([(XS - 1.05, ZS + .20), (XS + .15, ZS + .34), (XS + 1.05, ZS + .30)], w('but', 10) + .45, e('no') + .05, .35, .075, 'red', 21, WALL, .35))
    # anti: the formula
    out.append(says('a ≤ b, b ≤ a ⇒ a = b', -1.6, 7.75, .52, w('anti', 3) + .15, w('refl', 10) + .45, 1.8))
    # refl: a loop closes beside every dot; the word
    for k, key in enumerate(('sY', 'sB', 'sW')):
        out.append(ink_stroke(ARROWS[key], w('refl', 4) + .28 * k, w('strict', 1) + .3 * k, .3, seed=31 + k, fade=.3))
    out.append(says('רפלקסיבי', -.2, 6.8, .7, w('refl', 10), w('trans', 2), .55))
    out.append(says('טרנזיטיבי', -.2, 6.8, .7, w('trans', 17) + .02, w('rule', 0) - .1, .6))
    # rule: the name, the three words, each with its picture, shaking on "breaks"
    X = RULE_X
    t_end = e('no') + .1
    out.append(says('סדר חלקי', X, 10.05, 1.2, w('rule', 0), t_end, .8, fade=.35))
    for word, z, i0 in (('רפלקסיבי', 9.0, 4), ('אנטי-סימטרי', 8.1, 5), ('וטרנזיטיבי', 7.2, 6)):
        out.append(says(word, X, z, .78, w('rule', i0), t_end, .6, fade=.35))
    a0 = w('rule', 4) + .25
    out.append(ink_stroke(loop((3.25, 9.3), .27, 215, 515, .15), a0, t_end, .4, .06, 'ink', 41, WALL, .35))
    a1 = w('rule', 5) + .3
    out.append(ink_stroke(arrow((2.85, 8.62), (3.3, 8.74), (3.75, 8.62), .15), a1, t_end, .3, .055, 'ink', 42, WALL, .35))
    out.append(ink_stroke(arrow((3.75, 8.32), (3.3, 8.2), (2.85, 8.32), .15), a1 + .2, t_end, .3, .055, 'ink', 43, WALL, .35))
    out.append(ink_stroke([(3.0, 8.0), (3.6, 8.95)], a1 + .55, t_end, .25, .06, 'ink', 44, WALL, .35))
    a2 = w('rule', 6) + .3
    out.append(ink_stroke(arrow((2.85, 7.5), (3.3, 7.58), (3.75, 7.5), .16), a2, t_end, .45, .06, 'ink', 45, WALL, .35))
    # fix: the numbers at the end of the rows, the name
    for n, xx, key in (('5', 1.52, 'Y'), ('3', .35, 'B'), ('2', -.25, 'W')):
        out.append(says(n, xx, ROWZ[key] + .1, .75, w('fix', 5) + .55 + .2 * 'YBW'.index(key), w('defs', 0) - .1, .15, plane=RODS))
    out.append(says('סדר חלקי', RULE_X, 9.0, .95, w('fix', 7), w('defs', 8) - .1, .7))
    out.append(ink_stroke([(RULE_X - 1.5, 8.82), (RULE_X - .3, 8.78), (RULE_X + 1.5, 8.84)], w('defs', 3), w('defs', 8) - .1, .6, .06, 'ink', 71, WALL, .12))
    # defs: < and the line under it, which is taken away; "the strong version"
    zl = 8.7
    out.append(says('<', -2.2, zl, 1.2, w('defs', 8), w('num', 5), .5, fade=.3))
    out.append(ink_stroke([(-2.68, zl - .27), (-1.72, zl - .27)], w('defs', 8) + .15, w('defs', 10) + .3, .4, .07, 'ink', 51, WALL, .3))
    out.append(says('הגרסה החזקה', 1.0, zl + .1, .6, w('defs', 10) + .05, w('strict', 6) + .05, .8))
    # strict: the subset sign with a short stroke through its bar
    out.append(says('⊆', -2.2, 7.3, 1.2, w('strict', 6), w('add', 1), .6, fade=.3))
    out.append(ink_stroke([(-2.32, 6.9), (-2.06, 7.24)], w('strict', 6) + .55, w('add', 1), .2, .07, 'ink', 52, WALL, .3))
    # diff: the empty places blink, the name
    for k, key in enumerate(('sY', 'sB', 'sW')):
        for j, (s0, s1) in enumerate(((.0, .2), (.32, .54))):
            out.append(ink_stroke(ARROWS[key], w('diff', 8) + s0, w('diff', 8) + s1, 0., .04, GHOST, 61 + k, BOARD, 0.))
    out.append(says('יחס הזהות', 1.0, 7.4, .62, w('diff', 10), w('num', 0) - .4, .8))
    # add: the loops come back, the line under < is written again
    for k, key in enumerate(('sY', 'sB', 'sW')):
        out.append(ink_stroke(ARROWS[key], w('add', 1) + .25 * k, w('comments', 0) - .05, .3, seed=31 + k, fade=.4))
    out.append(ink_stroke([(-2.68, zl - .27), (-1.72, zl - .27)], w('add', 9), w('num', 5), .3, .07, 'ink', 51, WALL, .3))
    # num: the two rows of five are tied again: the pencil arrow comes back, and goes when the two blue beads leave
    out.append(ink_stroke(ARROWS['YB'], w('num', 8) + .6, w('num', 21), .5, seed=14, fade=.3))
    # num: 5 <= 5, then the subsets
    out.append(says('5 ≤ 5', .2, 8.0, .9, w('num', 17), w('num', 22) + .47, .4))
    out.append(says('{1,2} ⊆ {1,2,3}', -.7, 8.7, .78, w('num', 22) + .52, w('div', 11) - .07, .7))
    out.append(says('P(A)', 3.3, 8.75, .5, w('num', 22) + 1.2, w('div', 11) - .07, .35))
    out.append(says('גם זה סדר חלקי', -.7, 7.55, .72, w('div', 0), w('div', 11) - .07, .8))
    # div: 2 | 6 in the natural numbers
    out.append(says('2 ∣ 6', -1.2, 8.4, 1.1, w('div', 11), w('comments', 0) - .1, .5))
    out.append(says('טבעיים', 1.7, 8.4, .62, w('div', 12) + .05, w('comments', 0) - .1, .45))
    # comments: the three words of the rule come back for a moment
    for word, z, i0 in (('רפלקסיבי', 9.0, 0), ('אנטי-סימטרי', 8.1, 1), ('וטרנזיטיבי', 7.2, 2)):
        out.append(says(word, RULE_X, z, .78, w('comments', 0) + .3 + .35 * i0, w('comments', 6), .45, fade=.25))
    # comments: the arrow is "divides"
    out.append(says('מחלק', 0., 8.4, 1.0, w('comments', 7), D - .62, .5))
    return out


def sounds(T):
    out = []
    pitch = {'Y': 1.25, 'B': 1.0, 'W': 1.55}
    for name, (start, mv) in moves(T).items():
        for a, d, q, lift in mv:
            pan = max(-.6, min(.6, q[0] / 5))
            out.append(dict(kind='slide', t=a, len=d, gain=.07, pan=pan))
            out.append(dict(kind='thump' if q[0] > 2.9 else 'clack', t=a + d - .04, gain=.20, pan=pan, pitch=pitch[name[0]]))
    out += [dict(kind='knock', t=a + .27, gain=.14, pan=-.2, pitch=1.5) for n, a, _ in hops(T)]
    for i in writing(T):
        if i.get('write') and i.get('col') != GHOST and i['write'] > .1:
            out.append(dict(kind='pencil', t=i['a'], len=min(i['write'], 1.0), gain=.11, pan=0.))
        if i.get('fade', 0) >= .3 and i['b'] < T.D - 1:
            out.append(dict(kind='paper', t=i['b'] - i['fade'], gain=.07, pan=0.))
    out.append(dict(kind='pencil', t=T.D - .52, len=.35, gain=.11))
    return out
