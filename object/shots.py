"""Lesson 7.12: a stone gate. Two pillars (מבוא, בדידה) carry a beam (אלגוריתמים); a course stands on the courses that come before it.
Pull a pillar and the beam falls, but the other pillar stays: neither is first. A base stone under everything (הכנה) is first: pull it and all falls.
Everything is placed on the words (T.at); the sounds are made from the same moves. x right, y away from the camera, z up."""
import math

from object_kit import core
from object_kit.core import clamp, ease, euler, go, orbit, soft

PX = 1.55                                   # pillar centres at x = -PX, +PX
PW, PD, PH = 1.5, 1.5, 2.6
BW, BD, BH = 4.8, 1.5, 1.15
SW, SD, SH = 5.8, 2.6, .7
FAR = 9.6                                   # a stone above the frame, waiting to be lowered
DEEP = math.asin(PH / 3.2)                  # the beam leaning on the pillar that stays, its far corner on the board: sin = PH / (BW/2 + .8)
_cache = {}


def acc(x):
    """A stone that falls: slow, then fast."""
    return clamp(x) ** 2


def lowering(x):
    """A stone that is lowered by a hand: quick, then it settles."""
    x = clamp(x)
    return 1 - (1 - x) ** 2.2


def K(T):
    """Every moment of the film, taken from the words."""
    if id(T) in _cache:
        return _cache[id(T)]
    w, e = T.at, T.end
    k = dict(
        C1=w('algo', 0) - .08, C3=w('same', 0) - .15, C4=w('rule', 0) - .10, C5=w('prep', 0) - .08, C6=w('prep', 9) - .04,
        C7=w('two', 2) - .12, C8=w('uniq', 6) - .05, C9=w('comments', 2) - .05,
        # hook: the pillar slides toward us, the beam creaks and leans, the beam rights itself, the pillar comes back
        h_out=.12, h_lean=w('hook', 5) - .04, h_back=w('hook', 5) + .38,
        # algo: the beam falls on the board behind, the pillars slide in from the sides
        beam_in=w('algo', 1) - .06, p1_in=w('algo', 7) - .05, p2_in=w('algo', 8) - .04,
        # before: the beam is lifted and set on the two pillars
        lift=w('before', 1) - .12,
        # pull: Mavo is pulled out to the left, the beam falls on Bdida's side
        pull1=w('pull', 3) - .04, fall1=w('pull', 7) - .08,
        # same: Bdida is pulled out to the right, the beam falls on Mavo
        pull2=w('same', 1) - .05, fall2=w('same', 5) - .12, rock=w('none', 0),
        # last: the beam is lowered on the pillars
        drop_beam=w('last', 3) - .08,
        # prep: the base slides in, the stones land, the base is pulled out, everything falls
        base_in=w('prep', 0) + .02, st_p1=w('prep', 3) - .02, st_p2=w('prep', 3) + .06, st_beam=w('prep', 3) + .34,
        base_out=w('prep', 5), crash=w('prep', 5) + .34,
        # two: a second identical base lands on the first
        b2=w('two', 2) - .02,
        # comments: the beam is lowered again
        end_beam=w('comments', 8),
    )
    for c in ('C1', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9'):          # a cut lies on a frame boundary: the frame it is counted on is the first of the new shot
        k[c] = math.ceil(k[c] * 24 - 1e-9) / 24 - 1e-6
    _cache[id(T)] = k
    return k


# ------------------------------------------------------------------ small geometry
def rot_about(pivot, origin, rx=0., ry=0., rz=0.):
    """A stone with its origin at `origin`, turned about the world point `pivot`: -> (x, y, z, rx, ry, rz)."""
    import numpy as np
    p, o = np.array(pivot, float), np.array(origin, float)
    q = p + euler(rx, ry, rz) @ (o - p)
    return (float(q[0]), float(q[1]), float(q[2]), rx, ry, rz)


def lean(t, a, d, side):
    """The beam falls on the pillar that stays: side +1 = the right one stays (the beam leans up to the right), -1 = the left one stays."""
    phi = DEEP * acc((t - a) / d)
    if t > a + d:                                               # a short settle after the knock
        phi -= .035 * math.exp(-(t - a - d) * 9) * math.sin((t - a - d) * 22)
    return rot_about((side * .8, 0., PH), (0., 0., PH), ry=-side * phi)


def stand(z0=0., drop=None):
    return {'p1': (-PX, 0., z0), 'p2': (PX, 0., z0)}


def topple(t, a, d, side, z_from):
    """A pillar falls over toward us when its base is pulled away: about its front bottom edge, which sinks to the board."""
    u = acc((t - a) / d)
    th = math.radians(82.) * u
    pz = z_from * (1 - u)
    return rot_about((side * PX, -PD / 2, pz), (side * PX, 0., pz), rx=th)


# ------------------------------------------------------------------ the poses
def hook(t, k):
    y1 = go(t, k['h_out'], k['h_out'] + .6, 0., -1.6) if t < k['h_back'] - .02 else go(t, k['h_back'], k['h_back'] + .55, -1.6, 0.)
    l = k['h_lean']
    tilt = go(t, l, l + .26, 0., -.034)
    if t > l + .26:
        tilt += .004 * math.sin((t - l) * 55) * math.exp(-(t - l - .26) * 7)
    if t > l + .30:
        tilt = go(t, l + .30, l + .54, tilt, 0.)
    return {'p1': (-PX, y1, 0.), 'p2': (PX, 0., 0.), 'beam': rot_about((2.3, 0., PH), (0., 0., PH), ry=tilt)}


def build_and_pull(t, k):
    """C1 .. C3: the board is empty, the beam falls, the pillars slide in, the beam is set on them; then Mavo is pulled and the beam falls."""
    o = {}
    x1 = go(t, k['p1_in'], k['p1_in'] + .5, -7., -PX)
    x1 = go(t, k['pull1'], k['pull1'] + .62, x1, -6.4) if t >= k['pull1'] else x1
    o['p1'] = (x1, 0., 0.)
    o['p2'] = (go(t, k['p2_in'], k['p2_in'] + .48, 7., PX), 0., 0.)
    # the beam
    if t < k['beam_in']:
        o['beam'] = (0., 2.3, FAR)
    elif t < k['lift']:
        o['beam'] = (0., 2.3, go(t, k['beam_in'], k['beam_in'] + .58, FAR, 0., acc))
    elif t < k['fall1']:
        a = k['lift']
        z = go(t, a, a + .38, 0., PH + .6)
        y = go(t, a + .44, a + .82, 2.3, 0.)
        z = go(t, a + .88, a + 1.13, z, PH, ease)
        o['beam'] = (0., y, z)
    else:
        o['beam'] = lean(t, k['fall1'], .5, +1)
    return o


def mirrored(t, k):
    """C3 .. C4: the gate stands again, seen from the other side; Bdida is pulled to the right and the beam falls on Mavo."""
    x2 = go(t, k['pull2'], k['pull2'] + .62, PX, 6.4)
    beam = (0., 0., PH) if t < k['fall2'] else lean(t, k['fall2'], .5, -1)
    if t >= k['rock']:                                          # the light is on the fallen beam: it rocks once on its corner
        u = t - k['rock']
        if 0 < u < .9:
            r = .02 * math.sin(u * 17) * math.exp(-u * 3.2)
            beam = rot_about((-.8, 0., PH), (0., 0., PH), ry=DEEP + r)
    return {'p1': (-PX, 0., 0.), 'p2': (x2, 0., 0.), 'beam': beam}


def rule(t, k):
    o = stand()
    if t >= k['drop_beam'] - .05:
        o['beam'] = (0., 0., go(t, k['drop_beam'], k['drop_beam'] + .62, FAR, PH, lowering))
    return o


def prep(t, k):
    """C5 .. C6: the empty place, the base slides in, the stones land on it, the base is pulled out, everything falls."""
    o = {}
    bx = go(t, k['base_in'], k['base_in'] + .85, -9.2, 0.)
    bx = go(t, k['base_out'], k['base_out'] + .55, bx, -9.2) if t >= k['base_out'] else bx
    o['base'] = (bx, 0., 0.)
    z = lambda a: go(t, a, a + .42, FAR + 1.5, SH, acc)
    if t < k['crash']:
        o['p1'] = (-PX, 0., z(k['st_p1']))
        o['p2'] = (PX, 0., z(k['st_p2']))
        o['beam'] = (0., 0., go(t, k['st_beam'], k['st_beam'] + .40, FAR + 1.5, SH + PH, acc))
    else:
        c = k['crash']
        o['p1'] = topple(t, c, .36, -1, SH)
        o['p2'] = topple(t, c + .05, .36, +1, SH)
        zz = go(t, c + .06, c + .40, SH + PH, 0., acc)
        o['beam'] = (0., .25 * clamp((t - c) / .4), zz, .10 * clamp((t - c - .1) / .3), 0., .06 * clamp((t - c - .1) / .3))
    return o


def on_base(t, k, z=0.):
    return {'base': (0., 0., 0.), 'p1': (-PX, 0., SH), 'p2': (PX, 0., SH), 'beam': (0., 0., SH + PH)}


def two(t, k):
    z = go(t, k['b2'], k['b2'] + .5, FAR + 1.5, SH, acc)
    return {'base': (0., 0., 0.), 'base2': (0., 0., z)}


def finish(t, k):
    o = stand()
    if t < k['end_beam']:
        o['beam'] = (0., 0., FAR)
    else:
        o['beam'] = (0., 0., go(t, k['end_beam'], k['end_beam'] + 1.12, FAR, PH, ease))
    return o


def pose_objects(t, T):
    k = K(T)
    if t < k['C1']:
        return hook(t, k)
    if t < k['C3']:
        return build_and_pull(t, k)
    if t < k['C4']:
        return mirrored(t, k)
    if t < k['C5']:
        return rule(t, k)
    if t < k['C6']:
        return prep(t, k)
    if t < k['C7']:
        return on_base(t, k)
    if t < k['C8']:
        return two(t, k)
    if t < k['C9']:
        return on_base(t, k)
    return finish(t, k)


# ------------------------------------------------------------------ the camera: (x, y, z of the point it looks at, distance, degrees aside, degrees up)
CAMS = {
    'A': (0., -.35, .05, 16.5, 4., 33.),         # frame 0 and the end
    'B': (0., .6, .9, 17., -10., 44.),           # the empty board, the pieces come in
    'C': (0., -.3, .7, 15.5, 8., 21.),            # low, at the feet of the pillars
    'C1': (0., -.4, .6, 15.5, -9., 16.),
    'W': (0., -.2, 1.35, 16.5, 4., 30.),          # all three stones together
    'D': (.2, -.3, 1.3, 15.0, -8., 27.),         # on Bdida
    'D2': (.1, -.3, 1.4, 15.2, -6., 26.),
    'S1': (.15, -.5, 1.2, 16.8, 25., 27.),         # the other side
    'S2': (0., 0., 1.5, 17., 14., 30.),
    'R': (0., -.2, 1.5, 16.5, 0., 34.),            # the two pillars alone, the empty places
    'A2': (0., -.2, 1.95, 18.5, 4., 26.),         # the gate on its base
    'Cb': (0., 0., .5, 16., 4., 20.),
    'Cbeam': (0., 0., 3.0, 17.5, 4., 16.),
    'T1': (0., 0., .9, 17.0, 0., 25.),           # the two bases
    'T2': (0., 0., .8, 17.0, 0., 9.),
}


def cam_at(t, T):
    k = K(T)
    w = T.at
    c = CAMS['A']
    for a, d, to in ((k['C1'] - .002, .001, 'B'),
                     (w('trap', 0) - .5, 1.0, 'C'), (w('trap', 4) - .1, 1.25, 'C1'),
                     (w('but', 7) - .15, 1.15, 'W'),
                     (w('pull', 7) - .5, 1.7, 'D'), (w('stays', 0) + .1, 1.3, 'D2'),
                     (k['C3'] - .002, .001, 'S1'), (w('none', 5) - .1, 1.2, 'S2'),
                     (k['C4'] - .002, .001, 'R'),
                     (k['C6'] - .002, .001, 'A2'), (w('ends', 7) - .85, .95, 'Cb'), (w('ends', 11) - 1.1, 1.0, 'Cbeam'),
                     (k['C7'] - .002, .001, 'T1'), (w('two', 14) - .1, .95, 'T2'), (w('uniq', 0) - .1, 1.15, 'T1'),
                     (k['C8'] - .002, .001, 'A2'),
                     (k['C9'] - .002, .001, 'A')):
        c = go(t, a, a + d, c, CAMS[to], soft)
    return c


def cam_pose(c):
    to = c[:3]
    return {'loc': orbit(to, c[3], c[4], c[5]), 'to': to, 'lens': 50, 'fstop': 5.6, 'focus': to}


def pose(t, T):
    return {'objects': pose_objects(t, T), 'cam': cam_pose(cam_at(t, T))}


def cuts(T):
    k = K(T)
    return [k[x] for x in ('C1', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9')]


# ------------------------------------------------------------------ writing
FLOOR = {'o': [0, 0, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}
FLOORT = {'o': [0, 0, .01], 'u': [1, 0, 0], 'v': [0, 1.7, 0]}          # the floor words are stretched in y: the low camera squashes them
TY = -1.95 / 1.7
FRONT = {'o': [0, -.78, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}                 # a vertical plane just before the gate


def face(name, y=-.77):
    """The front face of a stone, with the stone when it moves."""
    return {'o': [0, y, 0], 'u': [1, 0, 0], 'v': [0, 0, 1], 'on': name}


CHALK = '#e8e1c8'
RED = '#e0443a'


def bar(x0, x1, y):
    """A chalk bracket on the board before the feet of a place."""
    return [(x0, y + .22), (x0, y), (x1, y), (x1, y + .22)]


def strike(cx, cy, half=.85):
    return [(cx - half, cy - .05), (cx + half, cy + .42)]


def outline(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def writing(T):
    w, e, D = T.at, T.end, T.D
    k = K(T)
    out = []

    def chalk(text, plane, pos, size, a, b, wr=.4, col='cream', fade=.15):
        out.append(dict(text=text, plane=plane, pos=pos, size=size, a=a, b=b, write=wr, col=col, fade=fade))

    def line(pts, plane, a, b, wr=.4, col='cream', wd=.07, seed=1, fade=.15, **kw):
        out.append(dict(stroke=pts, plane=plane, a=a, b=b, write=wr, w=wd, col=col, seed=seed, fade=fade, **kw))

    # ---- algo: the beam's name is underlined; two brackets mark where the pillars will stand
    line([(-1.3, .5), (1.3, .5)], face('beam'), k['beam_in'] + .75, w('before', 1) + .95, .45, 'ink', .05, 3)
    line(bar(-2.25, -.85, -1.05), FLOOR, w('algo', 5), w('trap', 0) - .45, .3, 'cream', .06, 5)
    line(bar(.85, 2.25, -1.05), FLOOR, w('algo', 5) + .22, w('trap', 0) - .45, .3, 'cream', .06, 6)
    # ---- trap: "first?" before each pillar, no red
    for s, x in ((-1, -PX), (1, PX)):
        chalk('ראשון?', FLOORT, (x, TY), .5, w('trap', 12) + (.05 if s < 0 else .22), k['C4'], .38, fade=0.)
    # ---- name: each stone is underlined in turn
    for nm, a, y in (('p1', w('name', 4), 1.2), ('p2', w('name', 6), 1.2), ('beam', w('name', 9), .5)):
        line([(-.5, y), (.5, y)] if nm != 'beam' else [(-1.3, y), (1.3, y)], face(nm), a, a + .8, .3, 'ink', .05, 8, fade=.2)
    # ---- def: an arrow from the bottom of the gate to the top
    line([(0, .2), (0, 2.4), (-.25, 2.1), (0, 2.4), (.25, 2.1)], FRONT, w('def', 4), w('pull', 0) - .12, .95, 'cream', .08, 9, fade=.25)
    # ---- red strokes after the two pulls
    line(strike(-PX, TY), FLOORT, w('stays', 7), k['C4'], .3, RED, .1, 11, fade=0., chalk=True)
    line(strike(PX, TY), FLOORT, w('same', 9), k['C4'], .3, RED, .1, 12, fade=0., chalk=True)
    # ---- rule: the empty place under the pillars, and the empty place over them
    X0, X1, Y0, Y1 = -2.9, 2.9, -SD / 2, SD / 2
    seg = [outline(X0, X1, Y0, Y0)[:2]]                                         # the front edge
    sides = [[(X0, Y0), (X0, Y1), (-2.68, Y1)], [(X1, Y0), (X1, Y1), (2.68, Y1)], [(-.86, Y1), (.86, Y1)]]   # the sides, the back where the pillars do not hide it
    t0 = w('rule', 1) - .1
    for i, pts in enumerate(seg + sides):
        line(pts, FLOOR, t0 + .1 * i, k['C5'] if i == 3 else k['base_in'] + .8, .35, 'cream', .06, 20 + i, fade=0. if i == 3 else .2)
    line([(X0, Y1), (X1, Y1)], FLOOR, k['C5'], k['base_in'] + .8, 0., 'cream', .06, 24, fade=.2)
    chalk('ראשון', FLOOR, (0, Y0 + .17), .4, w('rule', 1) + .38, k['base_in'] + .8, .4, fade=.2)
    t1 = w('rule', 6) - .05
    line(outline(-2.4, 2.4, PH, PH + BH), FRONT, t1, k['drop_beam'] + .08, .6, 'cream', .06, 30, fade=.15)
    chalk('אחרון', FRONT, (0, PH + .32), .42, w('rule', 6) + .3, k['drop_beam'] + .08, .4, fade=.15)
    # ---- last: the word moves to the beam, where it stays until the base arrives
    chalk('אחרון', face('beam'), (0, .06), .5, k['drop_beam'] + .62, k['C5'], .35, 'ink', 0.)
    # ---- prep: first on the base
    chalk('ראשון', face('base', -SD / 2 - .02), (1.4, .2), .5, w('prep', 9), k['C7'], .35, 'ink', 0.)
    # ---- ends: the base and its word are underlined, then the beam gets its word again
    line([(-2.2, .08), (-.5, .08)], face('base', -SD / 2 - .02), w('ends', 3), w('ends', 6) + .6, .3, 'ink', .045, 13, fade=.2)
    chalk('אחרון', face('beam'), (0, .06), .5, w('ends', 11), k['C7'], .35, 'ink', 0.)
    # ---- two: the second base brings its own question
    chalk('ראשון?', face('base', -SD / 2 - .02), (1.4, .2), .5, k['C7'] + .1, k['C8'], .3, 'ink', 0.)
    chalk('ראשון?', face('base2', -SD / 2 - .02), (1.4, .2), .5, k['b2'] + .6, k['C8'], .3, 'ink', 0.)
    line(outline(-2.8, 2.8, .04, SH - .06), face('base2', -SD / 2 - .02), w('two', 9), w('two', 9) + .75, .3, 'ink', .05, 14, fade=.2)
    line(outline(-2.8, 2.8, .04, SH - .06), face('base', -SD / 2 - .02), w('two', 11) - .1, w('two', 11) + .85, .3, 'ink', .05, 15, fade=.2)
    line(strike(1.4, .17, .75), face('base2', -SD / 2 - .02), w('uniq', 5), k['C8'], .3, 'red', .06, 16, fade=0.)
    # ---- the card: first at the bottom, last at the top
    chalk('ראשון', face('base', -SD / 2 - .02), (1.4, .2), .5, k['C8'] + .05, k['C9'], .01, 'ink', 0.)
    line([(.5, .06), (2.3, .06)], face('base', -SD / 2 - .02), k['C8'] + .2, k['C9'], .35, 'ink', .07, 17, fade=0.)
    chalk('אחרון', face('beam'), (0, .06), .5, k['C8'] + .05, k['C9'], .01, 'ink', 0.)
    line([(-.7, .06), (.7, .06)], face('beam'), w('uniq', 10), k['C9'], .35, 'ink', .06, 18, fade=0.)
    return out


# ------------------------------------------------------------------ sounds
def sounds(T):
    k = K(T)
    w = T.at
    out = []

    def S(kind, t, gain=.2, pan=0., **kw):
        out.append(dict(kind=kind, t=t, gain=gain, pan=pan, **kw))

    # hook
    S('slide', k['h_out'], .2, -.3, len=.55)
    S('click', k['h_lean'] + .1, .12, 0., pitch=.7)
    S('click', k['h_lean'] + .3, .1, .1, pitch=.8)
    S('slide', k['h_back'], .2, -.3, len=.5)
    S('thump', k['h_back'] + .55, .14, -.3, pitch=.8)
    # building
    S('thump', k['beam_in'] + .58, .34, 0., pitch=.7)
    S('slide', k['p1_in'] + .02, .22, -.3, len=.45)
    S('thump', k['p1_in'] + .5, .2, -.3, pitch=.9)
    S('slide', k['p2_in'] + .02, .22, .3, len=.45)
    S('thump', k['p2_in'] + .48, .2, .3, pitch=.9)
    a = k['lift']
    S('slide', a, .16, 0., len=.38)
    S('slide', a + .44, .16, 0., len=.38)
    S('thump', a + 1.12, .3, 0., pitch=.8)
    # pull 1
    S('slide', k['pull1'], .26, -.4, len=.6)
    S('thump', k['fall1'] + .5, .42, -.1, pitch=.6)
    S('click', k['fall1'] + .6, .12, .2, pitch=.9)
    # pull 2
    S('slide', k['pull2'], .26, .4, len=.6)
    S('thump', k['fall2'] + .5, .42, .1, pitch=.6)
    S('click', k['fall2'] + .6, .12, -.2, pitch=.9)
    S('knock', k['rock'] + .05, .12, 0., pitch=.7)
    # last
    S('slide', k['drop_beam'], .14, 0., len=.55)
    S('thump', k['drop_beam'] + .62, .34, 0., pitch=.8)
    # prep
    S('slide', k['base_in'], .3, -.2, len=.85)
    S('thump', k['base_in'] + .85, .3, 0., pitch=.6)
    for key, tt, pan in (('st_p1', k['st_p1'], -.3), ('st_p2', k['st_p2'], .3), ('st_beam', k['st_beam'], 0.)):
        S('thump', tt + (.4 if key != 'st_beam' else .4), .3, pan, pitch=.85)
    S('slide', k['base_out'], .3, -.3, len=.55)
    S('thump', k['crash'] + .18, .5, -.3, pitch=.55)
    S('thump', k['crash'] + .25, .5, .3, pitch=.6)
    S('thump', k['crash'] + .42, .55, 0., pitch=.5)
    # two
    S('slide', k['b2'] + .05, .12, 0., len=.4)
    S('thump', k['b2'] + .5, .42, 0., pitch=.55)
    # the end
    S('slide', k['end_beam'], .14, 0., len=.9)
    S('thump', k['end_beam'] + 1.1, .32, 0., pitch=.8)
    for i in writing(T):
        if i.get('write') and i['write'] > .1:
            S('pencil', i['a'], .11, 0., len=min(i['write'], .9))
    return out


def solids(T):
    return {}
