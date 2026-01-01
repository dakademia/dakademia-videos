"""6.99 unit summary on a peg board. A hole is an ordered pair (row, column); a peg in it says the pair is in the relation.
Natural pegs = the relation R (Dan trusts Noa, Noa trusts Gil). A blue peg = a pair that is added to show something; it flies in from the
edge of the picture, high above the standing pegs, and leaves the same way. A chalk ring = a possible pair with no peg.
Every move and every writing time comes from the words (T.at / T.end), never from typed numbers."""
import math

import numpy as np

from object_kit.core import hop, orbit, track

TOP, PITCH, PEG_H = .70, 1.5, 1.28
XC = -.55                                       # the middle of the board and of the panel
TH = math.radians(58)
V = (0., math.cos(TH), math.sin(TH))
NRM = (0., -math.sin(TH), math.cos(TH))
BACK = .5                                       # the question is written again this long before the end (object.json "back")

BOARD = {'o': [0., 0., TOP + .02], 'u': [1, 0, 0], 'v': [0, 1, 0]}
PANEL = {'o': [XC, 2.55 + .012 * NRM[1], TOP + .012 * NRM[2]], 'u': [1, 0, 0], 'v': list(V)}
BRIGHT, MID, DIM = 'cream', '#cfc4a6', '#a99c78'
TDIM = '#a89874'


def cell(i, j):
    return ((j - 2) * PITCH, (2 - i) * PITCH, TOP + .012)


def PX(x):
    """an x of the world as an x on the panel plane"""
    return x - XC


# ------------------------------------------------------------------ pegs
LEVEL = {'b1': TOP + 1.35, 'b2': TOP + 1.6, 'b3': TOP + 1.85}          # flight levels: a flying peg is above the head of every standing one
PARKY = {'b1': -12., 'b2': -14., 'b3': -16.}
PARKX = 15.
START_SIDE = {'b1': -1, 'b2': -1, 'b3': 1}
STAND = {'p12': cell(1, 2), 'p23': cell(2, 3)}


def park(n, side):
    return (side * PARKX, PARKY[n], LEVEL[n])


def enter_(n, t_land, to, fly=.5, drop=.3):
    """the peg touches down at t_land: it flies in from the edge of the picture and goes down"""
    x, y, _ = to
    t0 = t_land - fly - drop
    return [(t0, fly, (x, y, LEVEL[n]), 0), (t0 + fly, drop, to, 0)]


def exit_(n, t, at, side, rise=.3, fly=.5):
    x, y, _ = at
    return [(t, rise, (x, y, LEVEL[n]), 0), (t + rise, fly, park(n, side), 0)]


def landings(T):
    """name -> [(time it touches down, cell, time it starts to leave, side)]: the blue pegs, in order. One list for pegs, rings and sounds."""
    w = T.at
    return {
        'b1': [(w('c8', 8) + .12, (3, 1), w('v11', 0) + .12, -1),
               (w('f13', 1) + .08, (1, 1), w('f13', 8) - .02, -1),
               (w('s14', 3) + .10, (2, 1), w('s14', 8) - .03, -1)],
        'b2': [(w('h10', 5) + .10, (2, 1), w('v11', 0) + .20, -1),
               (w('f13', 2) + .30, (2, 2), w('f13', 8) + .05, -1),
               (w('s14', 4) + .14, (3, 2), w('s14', 8) + .04, -1)],
        'b3': [(w('f13', 4) + .14, (3, 3), w('f13', 8) + .12, 1),
               (w('w16', 10) + .12, (1, 3), w('t17', 11) - .02, 1)],
    }


def moves(T):
    M = {n: [] for n in ('p12', 'p23', 'b1', 'b2', 'b3')}
    for n, L in landings(T).items():
        for land, c, leave, side in L:
            M[n] += enter_(n, land, cell(*c)) + exit_(n, leave, cell(*c), side)
    return M


def start(n):
    return STAND[n] if n in STAND else park(n, START_SIDE[n])


def hops(T):
    """(name, time, height): a short lift says "this one" without any arrow."""
    w = T.at
    out = [('p12', .15, .36)]                                                              # frame 0: the first peg jumps
    out += [('p12', w('e2', 3) - .03, .34), ('p23', w('e2', 7) - .03, .34)]               # each peg, on the second name of its pair
    out += [('p12', w('p3', 1) - .05, .30), ('p12', w('p3', 7) - .05, .30)]
    out += [('p12', w('r6', 3) - .03, .34), ('p23', w('r6', 5) - .03, .34)]
    out += [('p12', w('g7', 11) - .04, .36)]
    out += [('p23', w('h9', 2) - .03, .36), ('b1', w('h9', 7) - .03, .36)]
    out += [('p12', w('v11', 2) - .03, .34), ('p23', w('v11', 3) - .03, .34), ('p12', w('v11', 10) - .03, .34), ('p23', w('v11', 10) + .06, .34)]
    out += [('p12', w('m12', 9) - .03, .34), ('p23', w('m12', 9) + .05, .34)]
    out += [('p12', w('a15', 8) - .03, .34), ('p23', w('a15', 8) + .05, .34)]
    out += [('p12', w('w16', 6) - .03, .34), ('p23', w('w16', 6) + .22, .34), ('p12', w('w16', 13) - .03, .34), ('p23', w('w16', 13) + .06, .34), ('b3', w('w16', 16) - .03, .34)]
    out += [('p12', w('t17', 2) - .03, .34), ('p23', w('t17', 2) + .08, .34), ('b3', w('t17', 7) - .03, .34)]
    out += [('p12', w('z18', 2) - .03, .34), ('p23', w('z18', 2) + .05, .34)]
    return out


_cache = {}


def _tabs(T):
    if id(T) not in _cache:
        _cache.clear()
        _cache[id(T)] = moves(T), hops(T)
    return _cache[id(T)]


# ------------------------------------------------------------------ the camera: (look at x, y, z), distance, degrees aside, degrees up
def cam(to, r, az, el):
    return (*to, r, az, el)


A = cam((XC, .85, 1.15), 21.0, 0., 47.)           # front three-quarter: frame 0, the hook, the closing line
B = cam((XC, 1.0, 1.0), 21.0, 0., 72.)            # almost from above: the whole grid
C = cam((XC - .6, 1.3, 1.0), 23., 36., 58.)            # low from the side: the composition and the two steps
D = cam((XC, .3, 1.0), 20.0, 28., 52.)            # low along the main diagonal: the diagonal pegs


def cuts(T):
    w, e = T.at, T.end
    return [w('x5', 0) - .30, e('g7') + .80, e('h10') + .45, e('m12') + .55, e('f13') + .30, e('a15') + .45, e('t17') + .40]


def camera(t, T):
    seq = [A, B, C, B, D, B, C, A]
    return seq[sum(1 for c in cuts(T) if t >= c)]


def pose(t, T):
    M, HP = _tabs(T)
    obj = {}
    for n, mv in M.items():
        x, y, z = track(t, start(n), mv)
        obj[n] = (x, y, z + sum(hop(t, a, .40, h) for m, a, h in HP if m == n))
    c = camera(t, T)
    return {'objects': obj, 'cam': {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 9., 'focus': (0., 0., TOP)}}


# ------------------------------------------------------------------ writing
def ring_pts(c, open_arc=False, r=.62):
    """A chalk ring round a hole; open at the back when a peg stands in it (a peg hides the back of the ring)."""
    x, y, _ = cell(*c)
    a0, a1 = {0: (100., 472.), 1: (125., 415.), 2: (325., 575.), 3: (165., 435.)}[int(open_arc)]
    return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.radians(np.linspace(a0, a1, 26 if not open_arc else 22))]


def ring_items(T):
    """Every ring is a list of stretches (from, to, colour, open at the back, seconds of writing); each one dissolves into the next."""
    w, D = T.at, T.D
    QB = D - BACK
    rows = {1: w('n4', 8), 2: w('n4', 9), 3: w('n4', 10)}
    X5 = w('x5', 1) - .04
    L = landings(T)
    seven = [(1, 1), (1, 3), (2, 1), (2, 2), (3, 1), (3, 2), (3, 3)]
    R = {(i, j): [] for i in (1, 2, 3) for j in (1, 2, 3)}
    pegged = {(1, 2): w('r6', 3), (2, 3): w('r6', 5)}
    # n4: nine rings, row after row; x5: bright; r6: the two with a peg go on the pair's word, the seven others go dim
    for (i, j), S in R.items():
        a = rows[i] + .09 * (j - 1)
        if (i, j) in pegged:
            S += [(a, X5, MID, True, .28), (X5, pegged[(i, j)], BRIGHT, True, 0)]
        else:
            S += [(a, X5, MID, False, .28), (X5, w('r6', 1) + .10, BRIGHT, False, 0), (w('r6', 1) - .02, w('c8', 0) - .10, DIM, False, 0)]
    c1 = cuts(T)[0]
    R[(1, 3)] = [(a, c1, col, 2, wr) for (a, b, col, o, wr) in R[(1, 3)][:1]] + [(c1 - .05, X5, MID, False, 0)] + R[(1, 3)][1:]
    # m12: "חסרים": the seven empty holes ring again
    for k, c in enumerate(seven):
        R[c].append((w('m12', 11) + .07 * k, None, BRIGHT, False, .28))
    # f13: the diagonal rings stay (with a blue peg in them they are open at the back); the other four go
    for c in [(1, 3), (2, 1), (3, 1), (3, 2)]:
        a, _, col, o, wr = R[c][-1]
        R[c][-1] = (a, w('f13', 0) + .20, col if c != (1, 3) else col, (2 if c == (1, 3) else o), wr)
    for n, c in (('b1', (1, 1)), ('b2', (2, 2)), ('b3', (3, 3))):
        land, _, leave, _ = next(x for x in L[n] if x[1] == c)
        a, _, col, o, wr = R[c][-1]
        R[c][-1] = (a, land - .40, col, o, wr)
        R[c][-1] = (R[c][-1][0], land - .95, R[c][-1][2], R[c][-1][3], R[c][-1][4])
        if c == (1, 1):                                                      # the named missing pair keeps its ring
            R[c] += [(land + .08, leave - .05, BRIGHT, 3, .25), (leave + .85, w('s14', 0), BRIGHT, False, .25)]
        else:                                                                # the others go with their peg
            R[c] += [(land + .08, leave - .05, BRIGHT, 3, .25)]
    # s14: after the blue pegs left, a ring round (Noa, Dan); a15: and round (Gil, Noa); until the two steps
    R[(2, 1)].append((w('s14', 10), w('w16', 0) - .10, BRIGHT, False, .28))
    R[(3, 2)].append((w('a15', 3), w('w16', 0) - .10, BRIGHT, False, .28))
    # t17: "דן וגיל": a ring round (Dan, Gil); z18: the other six come back, "חסר"
    c7 = cuts(T)[6]
    R[(1, 3)] += [(w('t17', 15), c7, BRIGHT, False, .30), (c7 - .05, QB, BRIGHT, 2, 0)]
    for k, c in enumerate([(1, 1), (2, 1), (2, 2), (3, 1), (3, 2), (3, 3)]):
        R[c].append((w('z18', 4) + .07 * k, QB, BRIGHT, False, .28))
    out = []
    for n, (c, segs) in enumerate(R.items()):
        for k, (a, b, col, opn, wr) in enumerate(segs):
            b = QB if b is None else b
            if k + 1 < len(segs) and segs[k + 1][0] < b:
                b = max(b, segs[k + 1][0] + .10)
            if b > a + .05:
                out.append(dict(stroke=ring_pts(c, opn), plane=BOARD, col=col, chalk=True, w=.06, seed=30 + n, a=a, b=b, write=wr, fade=.12))
    return out


def txt(text, a, b, size, col='cream', y=1.45, plane=PANEL, x=0., write=.5, fade=.12):
    return dict(text=text, plane=plane, pos=(x, y), size=size, col=col, chalk=True, a=a, b=b, write=write, fade=fade)


def line(pts, a, b, plane=BOARD, write=.5, w=.065, seed=5, col='cream'):
    return dict(stroke=pts, plane=plane, col=col, chalk=True, w=w, seed=seed, a=a, b=b, write=write, fade=.12)


# the way from an initial on the panel, down to the board, beside the hole of row 1 column 2 (a peg in front would hide the middle)
COL2_PANEL = [(PX(.46), .55), (PX(.46), .02)]
COL2_BOARD = [(.46, 2.55), (.46, 1.52)]


def writing(T):
    w, e, D = T.at, T.end, T.D
    out = []
    QB = D - BACK
    # the initials: a chalk ring round each, on the word of its name
    for k, t in enumerate((w('e2', 0), w('e2', 3), w('e2', 7))):
        x = PX((k - 1) * PITCH)
        pts = [(x + .56 * math.cos(a), .62 + .44 * math.sin(a)) for a in np.radians(np.linspace(325, 575, 20))]
        out.append(line(pts, t, QB, PANEL, .3, .045, 60 + k))
    # p3: the ordered pair. A line from the slat "דן" to the hole, and one from the initial "נ" to the same hole
    b = w('p3', 8) + .35
    out.append(line([(-2.28, 1.5), (-.50, 1.5)], w('p3', 1), b, write=.48, seed=7))
    out.append(line(COL2_PANEL, w('p3', 2) - .05, b, PANEL, write=.2, seed=8))
    out.append(line(COL2_BOARD, w('p3', 2) + .12, b, write=.35, seed=9))
    PAIR = '(דן, נועה)'
    out.append(txt(PAIR, w('p3', 2) - .10, w('n4', 0) - .05, .80, y=1.5, write=.55))
    out.append(txt(PAIR, w('n4', 0) - .15, w('n4', 8) - .05, .80, TDIM, y=1.5, write=0.))
    # n4: 3 times 3 = 9, written on "שלוש פעמים"; x5: A x A on "מכפלה"; and the three friends are A
    out.append(txt('3 · 3 = 9', w('n4', 8) - .05 + .12, w('x5', 4) - .06, 1.0, y=1.45, write=.6))
    out.append(txt('A × A', w('x5', 4) - .06, w('r6', 11) - .05, 1.15, y=1.4, write=.5))
    out.append(txt('A', w('x5', 5), w('r6', 0) - .02, .60, plane=BOARD, x=-2.95, y=2.0, write=.3))
    # r6: R subset of A x A on "יחס"; dim in g7, c8
    out.append(txt('R ⊆ A × A', w('r6', 11) - .05, w('g7', 0) - .02, .95, y=1.4, write=.7))
    out.append(txt('R ⊆ A × A', w('g7', 0) - .12, w('c8', 6), .95, TDIM, y=1.4, write=0.))
    # g7: a step: the line from the slat "דן" through the peg to the initial "נ"
    out.append(line([(-2.28, 1.5), (-.50, 1.5)], w('g7', 0) + .1, w('c8', 0) - .10, write=.7, seed=7))
    out.append(line(COL2_BOARD[::-1], w('g7', 4), w('c8', 0) - .10, write=.5, seed=9))
    out.append(line(COL2_PANEL[::-1], w('g7', 5) + .15, w('c8', 0) - .10, PANEL, write=.25, seed=8))
    # h9: trust step from Noa to Gil (R), then the recommendation step from Gil to Dan (S); two small labels
    out.append(line([(1.5, -.48), (1.5, -1.5)], w('h9', 3), w('h10', 5), write=.55, seed=11))
    out.append(line([(1.5, -1.5), (-.95, -1.5)], w('h9', 5), w('h10', 5), write=.95, seed=12))
    out.append(txt('R', w('h9', 2), w('h10', 6), .62, plane=BOARD, x=2.3, y=-.15, write=.25))
    out.append(txt('S', w('h9', 7), w('h10', 6), .62, plane=BOARD, x=-1.5, y=-2.42, write=.25))
    # h10: the composition S∘R
    out.append(txt('S∘R', w('h10', 6), w('v11', 0) + .5, 1.3, y=1.45, write=.45))
    out.append(txt('S∘R', w('v11', 0) + .5, w('m12', 2), 1.3, TDIM, y=1.45, write=0.))
    # m12: the message
    out.append(txt('יחס: קבוצת זוגות', w('m12', 2), cuts(T)[3] - .10, .86, y=1.45, write=.8))
    # f13..t17: one property at a time, in the notation of the board
    out.append(txt('(a,a) ∈ R', w('f13', 6) - .05, w('s14', 6), 1.05, y=1.85, write=.7))
    out.append(txt('(a,b) ∈ R ⇒ (b,a) ∈ R', w('s14', 6) - .05, w('a15', 10), .60, y=1.85, write=.9))
    f3 = '(a,b),(b,a) ∈ R ⇒ a = b'
    out.append(txt(f3, w('a15', 10) - .05, cuts(T)[5] - .02, .60, y=1.85, write=1.0))
    out.append(txt(f3, cuts(T)[5] - .12, w('t17', 9), .50, TDIM, y=1.85, write=0.))
    out.append(txt('(a,b),(b,c) ∈ R ⇒ (a,c) ∈ R', w('t17', 9) - .05, w('z18', 5), .44, y=1.85, write=1.0))
    # w16: two steps through the diagonal hole (Noa, Noa)
    out.append(line([(.0, 1.0), (.0, .0), (1.0, .0)], w('w16', 5), w('t17', 11), write=.8, seed=13))
    # a15: a short line from each peg to its mirror hole
    out.append(line([(-.42, 1.08), (-1.08, .42)], w('a15', 2), w('w16', 0) - .10, write=.3, seed=14))
    out.append(line([(1.08, -.42), (.42, -1.08)], w('a15', 4), w('w16', 0) - .10, write=.3, seed=15))
    # z18: the message again, and where the rest is
    out.append(txt('יחס: קבוצת זוגות', w('z18', 5) + .20, QB, .86, y=1.85, write=.7))
    out.append(txt('בתיאור', w('z18', 9) - .25, QB, .6, y=1.22, write=.3))
    return out + ring_items(T)


def solids(T):
    return {n: (.33, PEG_H) for n in _tabs(T)[0]}


def sounds(T):
    out = []
    M, HP = _tabs(T)
    for n, mv in M.items():
        for a, d, q, lift in mv:
            pan = max(-.6, min(.6, q[0] / 4))
            if abs(q[0]) > 9:
                out.append(dict(kind='air', t=a, len=d, gain=.07, pan=pan))
            elif q[2] < TOP + .1:
                out.append(dict(kind='knock', t=a + d - .05, gain=.34, pan=pan, pitch=1.3))
    for n, a, h in HP:
        out.append(dict(kind='knock', t=a + .40 - .05, gain=.22, pan=0., pitch=1.6))
    for i in writing(T):
        if i.get('write') and 0 < i['a'] < T.D - .5:
            out.append(dict(kind='pencil', t=i['a'], len=max(.2, i['write']), gain=.11))
    out.append(dict(kind='pencil', t=T.D - BACK, len=.35, gain=.11))
    return out
