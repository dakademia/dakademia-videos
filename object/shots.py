"""6.13: one woollen hat hops from head to head over three wooden dolls. Down is "higher than", up is "lower than"; down and up
lands on the same head, so the pair (Dan, Dan) is missing from the union. Every time is taken from the words (T.at / T.end)."""
import numpy as np

from object_kit import core
from object_kit.core import go, orbit, track

H = {'dan': 3.0, 'mid': 2.25, 'noa': 1.55}
BX = {'dan': 1.7, 'mid': 0., 'noa': -1.7}
SIT = .26                                                  # a hat sits this far below the top of the head
HAT_H = 1.05
STACK = .36                                                # the blue hat sits this much higher than the mustard one on the same head
OFF = (14., 0., 2.6)                                       # where the coloured hats wait, outside every picture
TABLE = (-1.3, -2.4, 0.)                                  # where the natural hat rests while the coloured ones work
LIFT = .62


def rest(n, k=0.):
    return (BX[n], 0., H[n] - SIT + k)


# ------------------------------------------------------------------ the board: x right, s up the board (a plane leaning back 8 degrees)
BO = (0., 2.551, 2.81)
BV = (0., .139, .990)
BOARD = {'o': list(BO), 'u': [1, 0, 0], 'v': list(BV)}


def doll_plane(n, z, r, deg=0.):
    """A tangent plane on the front of a doll, at height z, where the body has radius r, turned `deg` degrees about the doll's axis toward +x."""
    a = np.radians(deg)
    return {'o': [BX[n] + (r + .008) * np.sin(a), -(r + .008) * np.cos(a), z], 'u': [float(np.cos(a)), float(np.sin(a)), 0], 'v': [0, 0, 1]}


NAME_INK = '#3a1f10'


# ------------------------------------------------------------------ the camera: (look at x, y, z), distance, degrees aside, degrees up
def cam(to, r, az, el):
    return (*to, r, az, el)


W = cam((0., 1.0, 2.25), 14.6, 0., 20.)                      # front, wide: frame 0
B = cam((-.3, 1.0, 2.2), 14.4, 28., 13.)                      # low, from Dan's side
C = cam((0., 1.1, 2.1), 15.2, 0., 40.)                      # high, from above
C2 = cam((0., 1.1, 2.1), 14.8, 11., 37.)                     # high, from the other side (after the cut)


def cam_tuple(c, lens=50):
    to = c[:3]
    return (*orbit(to, *c[3:]), *to, lens)


def cut_time(T):
    return T.end('inter') + .45


def cuts(T):
    return [cut_time(T)]


def camera_at(t, T):
    w = T.at
    c = W
    c = go(t, w('trap', 0) - .4, w('trap', 0) + 1.5, c, B, core.soft)
    c = go(t, w('rule', 0) - .15, w('rule', 0) + 1.55, c, W, core.soft)
    c = go(t, w('inter', 0) - .6, w('inter', 0) + 1.3, c, C, core.soft)
    if t >= cut_time(T):
        c = C2
    c = go(t, w('comments', 3) + .6, T.D - 1.1, c, W, core.soft)
    return c


# ------------------------------------------------------------------ the hats
def natural(T):
    w = T.at
    j = lambda a, d, p, lift=LIFT: (a, d, p, lift)
    dan, mid, noa = rest('dan'), rest('mid'), rest('noa')
    return [j(.30, .75, dan, .55),
            j(w('down', 2) - .05, .5, mid), j(w('down', 3) + .05, .5, noa),
            j(w('up', 2) - .05, .5, mid), j(w('up', 3) - .02, .5, dan),
            j(w('turn', 2) - .07, .75, noa, .62), j(w('turn', 5) - .05, .75, dan, .62),
            j(w('self', 5) - .06, 1.0, dan, .30),
            j(w('rule', 7) - .06, .6, noa, .75), j(w('rule', 8) + .41, .7, dan, .75),
            j(w('num', 5) - .05, .7, dan, .5),
            j(T.end('num') + .06, .55, TABLE, .8),
            j(w('comments', 5) - .07, .75, dan, .9)]


def blue_a(T):                                             # blue enters first (lower), mustard second (on top); both ride together
    w = T.at
    return [(w('inter', 0) + .12, .9, rest('dan'), 1.0), (w('inter', 4) - .07, .55, rest('mid'), LIFT), (w('inter', 5) - .05, .55, rest('noa'), LIFT)]


def mustard_a(T):
    w = T.at
    return [(w('inter', 0) - .10, .2, (OFF[0], OFF[1], OFF[2] + STACK), 0.), (w('inter', 0) + .12, .9, rest('dan', STACK), 1.0), (w('inter', 4) - .07, .55, rest('mid', STACK), LIFT), (w('inter', 5) - .05, .55, rest('noa', STACK), LIFT)]


def _exit(a, k=0., back=0.):                               # both leave together, one on the other; `back` = later start of the way home, out of the picture
    return [(a, .9, (-9., 0., .6 + k), .5), (a + back + 1.0, .4, (-9., 0., -3.), 0), (a + back + 1.5, 2.2, (OFF[0], 0., -3.), 0), (a + back + 3.8, 1.0, OFF, 0)]


def mustard_b(T):                                          # after the cut: mustard lifts off the top and lands on Noa, blue follows onto it; blue leaves first
    return [(T.at('keep', 6) - .06, .30, rest('dan', STACK + .8), 0.), (T.at('keep', 6) + .24, .50, rest('noa'), .6)] + _exit(T.at('comments', 0) + .12, 0., .33)


def blue_b(T):
    return [(T.at('keep', 7) - .05, .75, rest('noa', STACK), 1.25)] + _exit(T.at('comments', 0) + .12, STACK)


def pose(t, T):
    nat = track(t, rest('dan'), natural(T))
    if t < cut_time(T):
        m, b = track(t, OFF, mustard_a(T)), track(t, OFF, blue_a(T))
    else:
        m, b = track(t, rest('dan', STACK), mustard_b(T)), track(t, rest('dan'), blue_b(T))
    c = camera_at(t, T)
    return {'objects': {'dan': (BX['dan'], 0., 0.), 'mid': (BX['mid'], 0., 0.), 'noa': (BX['noa'], 0., 0.), 'hat': nat, 'hatm': m, 'hatb': b},
            'cam': {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 8., 'focus': (0., 0., 1.5)}}


# ------------------------------------------------------------------ chalk
def level_stroke(c, x0, x1, ref, n=9):
    """A chalk line on the board that shows level with the point `ref` as the camera `c` sees it."""
    cm = cam_tuple(c)
    y_ref = core.project(cm, ref)[1]
    pts = []
    for x in np.linspace(x0, x1, n):
        lo, hi = -2., 3.
        for _ in range(40):
            s = (lo + hi) / 2
            if core.project(cm, (x, BO[1] + BV[1] * s, BO[2] + BV[2] * s))[1] > y_ref:
                lo = s
            else:
                hi = s
        pts.append((float(x), (lo + hi) / 2))
    return pts


def behind(item, T, moves, cam_tuple_at, step=1 / 24.):
    """The stroke `item` lies on the board, the natural hat flies in front of it: while the hat covers part of it, only the free part is drawn."""
    x0, x1 = item['stroke'][0][0], item['stroke'][-1][0]
    s_at = lambda x: float(np.interp(x, [p[0] for p in item['stroke']], [p[1] for p in item['stroke']]))
    px = lambda cm, x: core.project(cm, (x, BO[1] + BV[1] * s_at(x), BO[2] + BV[2] * s_at(x)))
    ring = [(r * np.cos(a), r * np.sin(a), z) for r, z in ((.50, 0), (.59, .08), (.59, .2), (.50, .36), (.40, .55), (.20, .73), (.20, .91), (.14, 1.05), (0, 1.11))
            for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    out, run, f = [], item['a'], int(np.ceil(item['a'] / step))
    first = True
    while f * step < item['b']:
        t, hid = f * step, None
        for q in (-.5, 0., .5):                              # the shutter
            cm = cam_tuple_at(t + q * step)
            h = track(t + q * step, rest('dan'), moves)
            P = np.array([core.project(cm, np.add(h, p)) for p in ring])
            ly = px(cm, (x0 + x1) / 2)[1]
            near = P[np.abs(P[:, 1] - ly) < 26]
            if len(near) and P[:, 1].min() - 8 < ly < P[:, 1].max() + 8:
                a, b = near[:, 0].min() - 12, near[:, 0].max() + 12
                hid = (min(a, hid[0]), max(b, hid[1])) if hid else (a, b)
        cm = cam_tuple_at(t)
        xs = np.linspace(x0, x1, 41)
        free = [x for x in xs if not hid or not hid[0] < px(cm, x)[0] < hid[1]]
        if len(free) < len(xs):
            if run is not None:
                out.append({**item, 'a': run, 'b': t - step / 2, 'write': item['write'] if first else 0., 'fade': 0.})
                run, first = None, False
            for part in ([x for x in free if hid and px(cm, x)[0] <= hid[0]], [x for x in free if hid and px(cm, x)[0] >= hid[1]]):
                if len(part) > 4:
                    out.append({**item, 'stroke': [(float(x), s_at(x)) for x in part[::4] + part[-1:]], 'a': t - step / 2, 'b': t + step / 2, 'write': 0., 'fade': 0.})
        elif run is None:
            run = t - step / 2
        f += 1
    if run is not None:
        out.append({**item, 'a': run, 'write': item['write'] if first else 0., 'fade': item.get('fade', .12) if first else 0.})
    return out


def body_r(H, z):
    """Radius of a doll at height z (the same turning as scene.doll_profile)."""
    import math
    R, neck = .40, .20
    zn = H - R - math.sqrt(R * R - neck * neck)
    s = min(1., max(0., (z - .035) / (zn - .035)))
    return neck + (.58 - neck) * math.cos(math.pi / 2 * s) ** .85


def writing(T):
    w, D = T.at, T.D
    chalk = dict(plane=BOARD, col='cream')
    red = dict(plane=BOARD, col='red', chalk=True, w=.085)
    wh = dict(plane=BOARD, col='cream', chalk=True, w=.075)
    TOP, SYM = 2.1, .95
    rule0 = w('rule', 0) - .05
    out = []
    # the names, painted on the wood, until the rule, and again in the tail
    for n, text in (('dan', 'דן'), ('noa', 'נועה')):
        pl = doll_plane(n, .40, body_r(H[n], .40), 14. if n == 'noa' else 0.)
        sz = .34 if n == 'noa' else .38
        out.append(dict(text=text, plane=pl, col=NAME_INK, size=sz, a=-1., b=rule0, write=0., fade=.2))
        out.append(dict(text=text, plane=pl, col=NAME_INK, size=sz, a=D - .62, b=D + 1., write=.3))
    out.append(dict(text='גבוה יותר', a=w('down', 0), b=w('up', 0) - .05, size=.74, write=.5, pos=(0, TOP), **chalk))
    out.append(dict(text='נמוך יותר', a=w('up', 0), b=w('trap', 0) - .05, size=.74, write=.5, pos=(0, TOP), **chalk))
    out.append(dict(text='כן', a=w('trap', 3) - .35, b=rule0, size=1.0, write=.45, pos=(1.0, TOP - .1), **chalk))
    # the definition: the union sign, the arrow down (right), the arrow up (left)
    out.append(dict(text='∪', a=w('def', 0), b=w('inter', 2) + .40, size=1.3, write=.4, pos=(0, SYM - .1), **chalk))
    down = [(1.4, 1.75), (1.4, .67), (1.2, .93), (1.4, .67), (1.6, .93)]
    up = [(-1.4, .67), (-1.4, 1.75), (-1.6, 1.49), (-1.4, 1.75), (-1.2, 1.49)]
    out.append(dict(stroke=down, a=w('def', 5), b=w('num', 3), write=.45, seed=3, **wh))
    out.append(dict(stroke=up, a=w('def', 6), b=w('num', 2), write=.45, seed=4, **wh))
    out.append(dict(stroke=down, a=w('turn', 2), b=w('num', 3), write=.35, seed=7, **wh))      # the arrow is traced again as the hat goes that way
    out.append(dict(stroke=up, a=w('turn', 5), b=w('num', 2), write=.35, seed=8, **wh))
    # the chalk line level with the brim of Dan's hat, short, left of the hat: drawn for the low camera, then again for the front camera
    brim = (BX['dan'], 0., H['dan'] - SIT + .27)
    cam_at = lambda t: (*pose(t, T)['cam']['loc'], *pose(t, T)['cam']['to'], 50)
    out += behind(dict(stroke=level_stroke(B, -1.55, -.55, brim, 5), a=T.end('def') + .1, b=rule0, write=.5, seed=11, **wh), T, natural(T), cam_at)
    out += behind(dict(stroke=level_stroke(W, -1.55, -.55, brim, 5), a=w('rule', 0) + 1.6, b=w('inter', 0) - .12, write=.4, seed=12, **wh), T, natural(T), cam_at)
    # the missing pair
    out.append(dict(text='(דן,דן)', a=w('self', 0), b=w('rule', 3), size=.62, write=.5, pos=(-1.2, TOP), **chalk))
    out.append(dict(stroke=[(.45, TOP - .05), (1.55, TOP + .8)], a=w('self', 2), b=rule0, write=.3, seed=5, **red))
    out.append(dict(stroke=[(-2.4, TOP + .2), (-1.2, TOP + .27), (.0, TOP + .32)], a=w('self', 8), b=w('rule', 3), write=.3, seed=6, **red))
    # the rule
    out.append(dict(text='לא תמיד', a=w('rule', 1), b=w('num', 0) - .02, size=.6, write=.5, pos=(.95, TOP), **chalk))
    # numbers on the dolls, and the pair (2,2)
    for n, text in (('dan', '2'), ('noa', '1')):
        out.append(dict(text=text, plane=doll_plane(n, .36, body_r(H[n], .36)), col=NAME_INK, size=.55, a=w('num', 0), b=w('inter', 2) + .40, write=.3))
    out.append(dict(text='<', a=w('num', 2), b=w('inter', 2) + .40, size=1.2, write=.3, pos=(-1.4, SYM), **chalk))
    out.append(dict(text='>', a=w('num', 3), b=w('inter', 2) + .40, size=1.2, write=.3, pos=(1.4, SYM), **chalk))
    out.append(dict(text='(2,2)', a=w('num', 3) + .25, b=w('inter', 2) + .40, size=.70, write=.4, pos=(0, TOP), **chalk))
    out.append(dict(stroke=[(-1.0, TOP + .22), (0., TOP + .3), (1.0, TOP + .34)], a=w('num', 5) + .05, b=w('inter', 2) + .40, write=.3, seed=9, **red))
    # the intersection
    out.append(dict(text='∩', a=w('inter', 2) + .40, b=D - .62, size=1.3, write=.35, pos=(0, SYM - .1), **chalk))
    out.append(dict(text='שומר', a=w('keep', 1), b=w('comments', 0), size=.62, write=.4, pos=(-1.35, SYM - .05), **chalk))
    out.append(dict(text='∪ לא תמיד', a=w('keep', 4) - .55, b=w('comments', 0) + .2, size=.5, write=.6, pos=(.95, TOP), **chalk))
    out.append(dict(text='≤', a=w('comments', 3), b=D - .62, size=1.2, write=.3, pos=(-1.4, SYM), **chalk))
    out.append(dict(text='≥', a=w('comments', 4), b=D - .62, size=1.2, write=.3, pos=(1.4, SYM), **chalk))
    return out


def solids(T):
    return {n: (.58, H[n]) for n in H}


def sounds(T):
    out = []
    for mv in (natural(T), mustard_a(T), blue_a(T), mustard_b(T), blue_b(T)):
        for a, d, q, lift in mv:
            if q[2] < 0 or q[0] > 12:
                continue
            pan = max(-.6, min(.6, q[0] / 3))
            out.append(dict(kind='air', t=a, len=d, gain=.07, pan=pan))
            out.append(dict(kind='thump', t=a + d - .05, gain=.20, pan=pan, pitch=1.5))
            out.append(dict(kind='knock', t=a + d - .04, gain=.07, pan=pan, pitch=1.7))
    for i in writing(T):
        if 0 < i['a'] < T.D - .7 and i.get('write'):
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.12))
    out.append(dict(kind='pencil', t=T.D - .62, len=.35, gain=.12))
    return out
