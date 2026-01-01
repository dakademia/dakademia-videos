"""7.5: gift boxes with a blue ribbon. The words on the walls change when a box turns under its lid; the presents never move.
A ribbon between two lids is "equivalent", a tray is a cell. Every time is taken from the narration (T.at / T.end), never typed."""
import math
import re

from object_kit import core
from object_kit.core import clamp, go, hop, orbit, track

# ״ (U+05F4) is a Hebrew letter for the layout: the maths font has no glyph for it and draws an empty box
core.HEB = re.compile('[\u05d0-\u05ea\u05f3\u05f4]')

H, LH = .90, .20                       # box, lid
FL = .08                               # the floor of a tray
ROW = {'1': (-1.6, .4), '2': (0., .4), '3': (1.6, .4)}
TRAY_C = {'tw': (-.98, -1.2), 'tn': (1.65, -1.2)}
IN = {'1': ('tw', -1.72), '2': ('tw', -.24), '3': ('tn', 1.65)}
OFF = {'tw': (-9.5, -1.2, 0.), 'tn': (9.5, -1.2, 0.)}
L0 = 1.85                              # the length of the ribbon between two knots
NR = 18


def z0(i):
    return (ROW[i][0], ROW[i][1], 0.)


def plan(T):
    w, e, D = T.at, T.end, T.D
    P = {}
    # ---- where each box is carried (x, y, z of its foot): (start, seconds, goal, lift)
    up = .6
    P['move'] = {
        '1': [(w('but', 5) - .10, .75, (-1.72, -1.2, FL), .55), (w('list', 0) + .12, .70, z0('1'), .5),
              (w('class', 5), .75, (-1.6, .4, up), 0), (w('class', 5) + 1.15, .70, z0('1'), 0),
              (w('give', 3) - .55, .72, (-1.72, -1.2, FL), .5), (w('comments', 0) + .10, .72, z0('1'), .5)],
        '2': [(w('but', 5) + .02, .75, (-.24, -1.2, FL), .55), (w('list', 0) + .26, .70, z0('2'), .5),
              (w('class', 5) + .2, .75, (0., .4, up), 0), (w('class', 5) + 1.35, .70, z0('2'), 0),
              (w('two', 9) - .05, .60, (.26, .4, 0.), 0), (w('two', 17) + .10, .60, z0('2'), 0),
              (w('give', 3) - .43, .72, (-.24, -1.2, FL), .5), (w('comments', 0) + .20, .72, z0('2'), .5)],
        '3': [(w('but', 8) - .10, .75, (1.65, -1.2, FL), .55), (w('list', 0) + .40, .70, z0('3'), .5),
              (w('class', 9), .70, (1.6, .4, up), 0), (w('class', 9) + .90, .60, z0('3'), 0),
              (w('give', 3) - .30, .72, (1.65, -1.2, FL), .5), (w('comments', 0) + .30, .72, z0('3'), .5)],
    }
    # ---- turns under the lid: (start, seconds, angle). city 0, month -120, no word -240 (+120 = the same face, never used)
    CITY, MONTH, NONE = 0., -120., -240.
    s = lambda a, d, v: (a, d, v)
    P['spin'] = {i: [s(2.35 + .08 * k, .8, MONTH),
                     s(w('who', 4) - .05, .55, CITY), s(w('who', 6) - .06, .55, MONTH)] for k, i in enumerate('12')}
    P['spin']['3'] = [s(2.35 + .16, .8, MONTH), s(w('who', 8) - .06, .55, CITY), s(w('who', 10) - .06, .55, MONTH)]
    for k, i in enumerate('123'):
        P['spin'][i] += [s(w('trap', 3) - .05 + .05 * k, .45, CITY), s(w('trap', 6) - .06 + .05 * k, .45, MONTH),
                         s(w('but', 0) - .08 + .06 * k, .6, CITY), s(w('turn', 1) - .06 + .06 * k, .6, MONTH),
                         s(w('list', 0) + .02 + .06 * k, .6, CITY), s(w('same', 1) - .06 + .06 * k, .6, MONTH),
                         s(w('equiv', 5) - .06 + .06 * k, .6, CITY)]
    # ---- small lifts (box, time, height)
    hops = [('123'[k], .12 + .17 * k, .2) for k in range(3)]
    hops += [('123'[k], w('part', 1) + .26 * k, .26) for k in range(3)]
    hops += [('3', w('list', 11) + .02, .30), ('1', w('same', 9), .28), ('2', w('same', 9), .28), ('1', w('equal', 0), .32), ('2', w('equal', 0), .32), ('1', w('equal', 5), .30), ('2', w('equal', 5), .30),
             ('1', w('rule', 1), .34), ('2', w('rule', 1), .34), ('3', w('two', 17) + .0, .30),
             ('1', w('again', 4), .26), ('2', w('again', 4), .26), ('3', w('again', 5) + .15, .26),
             ('1', w('again', 12) + .03, .28), ('2', w('again', 12) + .33, .28), ('3', w('again', 12) + .63, .28),
             ('1', w('again', 12) + .95, .28), ('2', w('again', 12) + .95, .28)]
    P['hops'] = hops
    # ---- trays
    P['tray'] = {
        'tw': [(w('but', 2) - .25, 1.1, (*TRAY_C['tw'], 0.), 0), (w('list', 0) + 1.25, 1.2, OFF['tw'], 0),
               (w('rule', 2) - .2, 1.0, (*TRAY_C['tw'], 0.), 0), (w('comments', 0) + 1.05, 1.0, OFF['tw'], 0)],
        'tn': [(w('but', 2) - .15, 1.1, (*TRAY_C['tn'], 0.), 0), (w('list', 0) + 1.40, 1.2, OFF['tn'], 0),
               (w('rule', 2) - .05, 1.0, (*TRAY_C['tn'], 0.), 0), (w('comments', 0) + 1.20, 1.0, OFF['tn'], 0)],
    }
    P['rock'] = {'tw': [w('part', 11), w('rule', 2) + 1.05, w('rule', 10), w('class', 2), w('give', 11), w('again', 2)],
                 'tn': [w('part', 11) + .22, w('rule', 2) + 1.40, w('rule', 10) + .2, w('class', 2) + .2, w('give', 11) + .2]}
    # ---- the cloth ribbon between the bows of 1 and 2: slides in, is tied, slides out, comes back, goes
    P['dx'] = [(w('list', 8) - .5, 1.3, -9.5, 0.), (w('back', 1) - .1, 1.2, 0., -9.5), (w('back', 3) - .15, 1.1, -9.5, 0.), (w('comments', 0) - .05, .8, 0., -9.5)]
    P['dz'] = [(w('list', 10) - .5, .65, .45, 0.), (w('back', 1) - .25, .5, 0., .45), (w('back', 3) + .75, .6, .45, 0.), (w('comments', 0) - .2, .5, 0., .45)]
    P['wig'] = [w('rel', 0), w('again', 8), w('same', 9) + .05]
    P['sticker'] = [(w('comments', 5), .8, 180., 0.), (D - 1.0, .55, 0., 180.)]
    P['stz'] = [(w('comments', 5) - .5, .4, -1.3, 0.), (D - .45, .4, 0., -1.3)]
    return P


def chain(t, start, segs):
    v = start
    for a, d, x, y in segs:
        if t >= a:
            v = go(t, a, a + d, x, y)
    return v


def spin_angle(t, moves):
    v = 0.
    for a, d, y in moves:
        if t >= a + d:
            v = y
        elif t >= a:
            return go(t, a, a + d, v, y)
    return v


def rock(t, starts, amp=.05):
    out = 0.
    for a in starts:
        u = t - a
        if 0 < u < 1.1:
            out += amp * math.sin(2 * math.pi * 1.9 * u) * math.exp(-5 * u)
    return out


def carried(t, i, P):
    """foot of box i: the track plus the lifts, its tray's rocking when it stands on one -> (x, y, z, phi)"""
    mv = P['move'][i]
    x, y, z = track(t, z0(i), mv)
    phi = 0.
    on = None
    for k, (a, d, g, lift) in enumerate(mv):
        end = a + d
        nxt = mv[k + 1][0] if k + 1 < len(mv) else 1e9
        if end <= t < nxt and abs(g[2] - FL) < 1e-6:
            on = IN[i]
    if on:
        phi = rock(t, P['rock'][on[0]])
        z += -(on[1] - TRAY_C[on[0]][0]) * math.sin(phi)
    z += sum(hop(t, a, .30, h) for n, a, h in P['hops'] if n == i)
    return x, y, z, phi


CAM = {'A0': (0., 1.5, .5, 15.8, 0., 38.), 'A1': (0., .9, .4, 17.2, 0., 38.), 'B': (0., .5, .6, 16.4, 0., 27.),
       'C': (0., .7, .5, 17.3, 0., 86.), 'D': (-.3, .7, .6, 13.6, 28., 33.)}


def camera(t, T):
    w = T.at
    steps = [(w('but', 0) + .1, 1.4, 'A1'), (w('turn', 0) - .5, .95, 'B'), (w('turn', 6) - .5, 1.1, 'A1'), (w('turn', 9) + .35, 1.25, 'C'),
             (w('list', 0) - .6, 1.3, 'A0'), (w('equal', 5) + 1.0, 2.6, 'C'), (w('class', 4), 1.4, 'D'),
             (w('give', 0) - 1.1, 1.2, 'A1'), (w('comments', 3) + .4, 1.2, 'A0')]
    c, cur = CAM['A0'], CAM['A0']
    for a, d, to in steps:
        if t >= a:
            c = go(t, a, a + d, cur, CAM[to])
        cur = CAM[to]
    return c


_cache = {}


def getplan(T):
    if id(T) not in _cache:
        _cache[id(T)] = plan(T)
    return _cache[id(T)]


def knot(pos, phi=0.):
    return (pos[0], pos[1] + .28, pos[2] + H + LH + .075)


def ribbon(t, P, T, box):
    """18 points of the cloth ribbon and whether it is on the table"""
    dx = chain(t, -9.5, P['dx'])
    dz = chain(t, .45, P['dz'])
    k1, k2 = knot(box['1']), knot(box['2'])
    d = math.dist(k1, k2)
    hump = .16 * clamp((L0 - d) / .35)
    wig = sum(.10 * math.sin(2 * math.pi * 3.2 * (t - a)) * math.exp(-4 * (t - a)) for a in P['wig'] if 0 < t - a < 1.6)
    pts = []
    for n in range(NR):
        u = n / (NR - 1)
        s = math.sin(math.pi * u)
        p = [k1[c] + (k2[c] - k1[c]) * u for c in range(3)]
        p[0] += dx
        p[2] += dz * (.35 + .65 * s) + (hump + wig) * s
        pts.append(p)
    return pts, dx > -9.2


def pose(t, T):
    P = getplan(T)
    obj, box = {}, {}
    for i in '123':
        x, y, z, phi = carried(t, i, P)
        box[i] = (x, y, z)
        th = math.radians(spin_angle(t, P['spin'][i]))
        obj['b' + i] = (x, y, z, 0., phi, th)
        obj['l' + i] = (x + H * math.sin(phi), y, z + H * math.cos(phi), 0., phi, 0.)
    for name in ('tw', 'tn'):
        x, y, z = track(t, OFF[name], P['tray'][name])
        obj[name] = (x, y, z, 0., rock(t, P['rock'][name]), 0.)
    psi = chain(t, 180., P['sticker'])
    obj['stk'] = (obj['b2'][0], obj['b2'][1], obj['b2'][2] + chain(t, -1.3, P['stz']), 0., obj['b2'][4], math.radians(psi))
    pts, vis = ribbon(t, P, T, box)
    props = {'rv': 1. if vis else 0.}
    for n, p in enumerate(pts):
        for c, v in zip('xyz', p):
            props[f'r{n}{c}'] = v
    c = camera(t, T)
    to = c[:3]
    return {'objects': obj, 'props': props,
            'cam': {'loc': orbit(to, c[3], c[4], c[5]), 'to': to, 'lens': 50, 'fstop': 8., 'focus': to}}


PAPER = {'o': [0, 0, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}
PENCIL = 'cream'
TOP = 4.0                                                    # the pencil line on the paper, behind the presents


def writing(T):
    w, D = T.at, T.D
    pen = dict(plane=PAPER, col=PENCIL)
    out = []
    for i, (name, x) in enumerate((('דן', -1.6), ('נועה', 0.), ('עומר', 1.6))):
        out.append(dict(text=name, a=(w('who', 2), w('who', 3), w('who', 7))[i], b=T.end('who') + .2, size=.62, write=.35, pos=(x, -1.65), **pen))
    out.append(dict(text='כן', a=w('trap', 1), b=w('part', 0), size=1.6, write=.35, pos=(0, TOP), **pen))
    out.append(dict(stroke=[(-1.0, TOP + .05), (1.0, TOP + 1.3)], a=T.end('turn') - .2, b=w('part', 0), write=.3, w=.12, plane=PAPER, col='red', chalk=True))
    out.append(dict(text='{{1,2},{3}}', a=w('part', 7), b=w('rel', 8), size=.95, write=.55, pos=(0, TOP), **pen))
    out.append(dict(text='יחס', a=w('rel', 8), b=w('equiv', 9), size=1.3, write=.35, pos=(0, TOP), **pen))
    out.append(dict(text='יחס שקילות', a=w('equiv', 9), b=w('rule', 6), size=1.05, write=.6, pos=(0, TOP), **pen))
    out.append(dict(text='שקולים: באותו תא', a=w('rule', 6), b=w('class', 4), size=.85, write=1.0, pos=(0, TOP), **pen))
    out.append(dict(text='מחלקה', a=w('class', 4), b=w('give', 10), size=1.0, write=.45, pos=(-.9, 5.3), **pen))
    out.append(dict(text='{{1,2},{3}}', a=w('give', 10), b=w('back', 6), size=.95, write=.55, pos=(0, TOP), **pen))
    out.append(dict(text='שקולים: באותו תא', a=w('back', 6), b=w('again', 0) - .1, size=.85, write=.8, pos=(0, TOP), **pen))
    for k, line in enumerate(('{(1,1), (2,2),', '(3,3), (1,2),', '(2,1)}')):
        out.append(dict(text=line, a=w('again', 12) + .45 * k, b=w('comments', 3), size=.95, write=.5, pos=(0, TOP + 1.25 - 1.25 * k), **pen))
    out.append(dict(text='עדיין אותו יחס?', a=w('comments', 6) + .03, b=D - .56, size=.85, write=.55, pos=(0, TOP), **pen))
    return out


def solids(T):
    return {'b1': (.65, 1.1), 'b2': (.65, 1.1), 'b3': (.65, 1.1)}


def sounds(T):
    P, out = getplan(T), []
    w = T.at
    for i in '123':
        pan = {'1': -.4, '2': 0., '3': .4}[i]
        prev = z0(i)
        for a, d, g, lift in P['move'][i]:
            if abs(g[2] - prev[2]) > 1e-6:
                if g[2] < prev[2]:
                    out.append(dict(kind='clack' if abs(g[2] - FL) < 1e-6 else 'thump', t=a + d - .05, gain=.30, pan=pan, pitch=.8 if g[2] > 0 else 1.1))
                else:
                    out.append(dict(kind='air', t=a, len=d, gain=.06, pan=pan))
            else:
                out.append(dict(kind='slide', t=a, len=d, gain=.18, pan=pan))
            prev = g
        for n, a, h in P['hops']:
            if n == i:
                out.append(dict(kind='thump', t=a + .27, gain=.20, pan=pan, pitch=1.3))
        for a, d, v in P['spin'][i]:
            out.append(dict(kind='air', t=a, len=d, gain=.07, pan=pan))
    for name, mv in P['tray'].items():
        for a, d, g, lift in mv:
            out.append(dict(kind='slide', t=a, len=d, gain=.30, pan=-.5 if name == 'tw' else .5))
    for a, d, x, y in P['dx']:
        out.append(dict(kind='paper', t=a, len=d, gain=.22, pan=-.2))
    out.append(dict(kind='paper', t=P['sticker'][0][0], len=.8, gain=.2, pan=0.))
    out.append(dict(kind='paper', t=P['sticker'][1][0], len=.55, gain=.2, pan=0.))
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.13))
    out.append(dict(kind='pencil', t=T.D - .55, len=.35, gain=.13))
    return [s for s in out if 0 <= s['t'] <= T.D]
