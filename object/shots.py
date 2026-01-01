"""7.4 The wooden train. Dan is 1, Noa is 2, Omar is 3; the purple car is the team {1,2}, the yellow car the team {2,3} and later {3}.
Noa stands on the seam of the two cars: when the cars go their own ways she falls between them. Every time is taken from the words.

Passengers ride on a car (`('car', 'P', slot)`), on the seam (`'mid'`) or on the table (`('w', (x, y, z))`); an event moves one of them
from where it is to a new place with a short hop. Cars move with `track`. Chalk is writing on the table behind the rails."""
import math

from object_kit import ink
from object_kit.core import clamp, ease, go, hop, orbit, track

LC, LW = 1.6, 1.0
CAR_Z, DECK = .36, .44
PT, YT = -.815, .815                      # touching, a gap of .03
PS, YS = -1.175, 1.175                    # apart, a gap of .75
PA = -1.825                               # the purple car drives away
YOUT, WIN, WX = 5.4, 7.6, 2.505           # the yellow car out of the picture; the short car's place outside; where it stops
SLOT = (-.55, 0., .55)
STAND = (1.5, -1.95, .22)                   # Omar on the platform
FLOOR = .10                               # the bed of the track, where Noa lands
SOLID = (.225, 1.06)
CARS = {'P': PT, 'Y': YT, 'W': WIN}
RIDERS = ('p1', 'p2', 'p3')


def cutt(t):
    return round(t * 24) / 24


def moves(T):
    """car -> [(start, seconds, (x, y, z), lift)]"""
    w, e, D = T.at, T.end, T.D
    c = lambda x: (x, 0., CAR_Z)
    P, Y, W = [], [], []
    P += [(.05, .55, c(PT + .30), 0), (1.45, .7, c(PT), 0)]                    # hook: the train rolls up, stops with a click, rolls back
    Y += [(.05, .55, c(YT + .30), 0), (1.45, .7, c(YT), 0)]
    a = w('trap', 0) + .10                                                    # trap: the whole train rolls a little and back
    P += [(a, .75, c(PT - .5), 0), (a + 1.35, .75, c(PT), 0)]
    Y += [(a, .75, c(YT - .5), 0), (a + 1.35, .75, c(YT), 0)]
    a = w('but', 4) - .10                                                     # but: every car goes its own way, slowly
    P += [(a, 1.9, c(PS), 0)]
    Y += [(a, 1.9, c(YS), 0)]
    a = w('fix', 7) - .65                                                     # fix: touch, then apart again, smoothly
    P += [(a, 1.05, c(PT), 0), (w('fix', 12) + .0, 1.3, c(PS), 0)]
    Y += [(a, 1.05, c(YT), 0), (w('fix', 12) + .0, 1.3, c(YS), 0)]
    a = w('disj', 5) - .10                                                    # disj: back together
    P += [(a, 1.0, c(PT), 0), (w('zar', 5) - .10, 1.2, c(PS), 0)]
    Y += [(a, 1.0, c(YT), 0), (w('zar', 5) - .10, 1.2, c(YS), 0)]
    Y += [(w('out', 7) + .5, 1.2, c(YOUT), 0)]                                # out: Omar is on the platform, the yellow car leaves, the purple drives off
    P += [(w('out', 16) - .10, .9, c(PA), 0), (e('out') + .05, .9, c(PS), 0)]
    Y += [(w('union', 1) - .40, 1.1, c(YS), 0)]                               # union: the yellow car comes back
    W += [(w('empty', 0) + .45, 1.2, c(WX), 0), (e('empty') + .15, 1.1, c(WIN), 0)]     # empty: the short bare car comes in, stays, leaves in the pause
    Y += [(w('comments', 1) + .16, .85, c(YOUT), 0)]                          # comments: Omar goes over, the empty yellow car leaves the picture
    t = cut_end(T) - 1 / 48                                                   # the last cut: everything is where it was in frame 0
    P += [(t, .001, c(PT), 0)]
    Y += [(t, .001, c(YT), 0)]
    return {'P': (c(PT), P), 'Y': (c(YT), Y), 'W': (c(WIN), W)}


def cut_end(T):
    return cutt(T.D - .90)


def rocks(T):
    """(car, time, amplitude): a car sways like a toy on its wheels."""
    w = T.at
    return [('P', w('cars', 2), .07), ('Y', w('cars', 4) + .12, .07), ('P', w('trap', 8), .07), ('Y', w('trap', 8) + .35, .07),
            ('P', w('cell', 1), .07), ('Y', w('cell', 1) + .5, .07), ('P', w('def', 0), .07), ('Y', w('def', 0), .07)]


def hops(T):
    """(rider, time, height)"""
    w = T.at
    H = []
    H += [('p1', .70, .28), ('p2', .86, .28), ('p3', 1.02, .28)]
    H += [('p1', w('who', 0) + .05, .26), ('p2', w('who', 0) + .05, .26)]
    H += [('p2', w('who', 5) + .22, .26), ('p3', w('who', 5) + .22, .26)]
    H += [('p2', w('cars', 13), .30)]
    H += [(n, w('trap', 4) + .17 * i, .28) for i, n in enumerate(RIDERS)]
    H += [(n, w('name', 1), .28) for n in RIDERS]
    H += [(n, w('name', 5) + .36 * i, .28) for i, n in enumerate(RIDERS)]
    H += [(n, w('rule', 3) + .33 * i, .30) for i, n in enumerate(RIDERS)]
    H += [(n, w('disj', 1), .26) for n in RIDERS]
    H += [(n, w('out', 14), .26) for n in ('p1', 'p2')]
    return H


def events(T):
    """rider -> [(start, seconds, target, lift, easing)]; target is ('car', name, slot), ('mid',) or ('w', (x, y, z))."""
    w, e = T.at, T.end
    c = moves(T)
    car = lambda t: car_x('P', t, c), lambda t: car_x('Y', t, c)
    tf = fall_time(T)
    t_end = cut_end(T)
    I = lambda t, d, to, lift=.34: (t, d, to, lift, ease)
    jump_back = ('car', 'P', 1)
    ev = {
        'p1': [(t_end - 1 / 48, .001, ('car', 'P', 0), 0, ease)],
        'p2': [(tf, .34, ('w', (0., 0., FLOOR)), 0, lambda u: u * u),
               I(w('fix', 3), .55, jump_back, .55),
               I(w('disj', 8), .55, ('mid',), .5),
               I(w('zar', 2), .55, jump_back, .5),
               (t_end - 1 / 48, .001, ('mid',), 0, ease)],
        'p3': [I(w('out', 7), .55, ('w', STAND), .5),
               I(w('union', 3) + .35, .55, ('car', 'Y', 2), .5),
               I(w('comments', 1) - .35, .50, ('car', 'P', 2), .6),
               (t_end - 1 / 48, .001, ('car', 'Y', 2), 0, ease)],
    }
    return ev


INIT = {'p1': ('car', 'P', 0), 'p2': ('mid',), 'p3': ('car', 'Y', 2)}
_cache = {}


def car_x(name, t, mv):
    start, lst = mv[name]
    return track(t, start, lst)[0]


def fall_time(T):
    """The moment the gap under Noa is wider than she is."""
    mv = moves(T)
    a = T.at('but', 4) - .10
    for i in range(0, 2000):
        t = a + i * .002
        if car_x('Y', t, mv) - car_x('P', t, mv) - LC >= .50:
            return t
    raise ValueError('the cars never open wide enough for Noa to fall')


def target(spec, t, mv):
    k = spec[0]
    if k == 'car':
        return car_x(spec[1], t, mv) + SLOT[spec[2]], 0., DECK
    if k == 'mid':
        return (car_x('P', t, mv) + car_x('Y', t, mv)) / 2, 0., DECK
    return spec[1]


def roll(name, t, R):
    s = 0.
    for car, a, amp in R:
        u = (t - a) / .9
        if car == name and 0 < u < 1:
            s += amp * math.exp(-3.2 * u) * math.sin(2 * math.pi * 2.3 * u)
    return s


def rider(name, t, mv, EV):
    cur = INIT[name]
    for a, d, to, lift, f in EV.get(name, []):
        if t < a:
            break
        if t >= a + d:
            cur = to
            continue
        u = (t - a) / d
        s, g = target(cur, a, mv), target(to, a + d, mv)
        q = ease(u) if f is ease else f(u)
        p = [x + (y - x) * q for x, y in zip(s, g)]
        p[2] += lift * math.sin(math.pi * u)
        return tuple(p), None
    return target(cur, t, mv), (cur[1] if cur[0] == 'car' else None)


def _state(T):
    k = id(T)
    if k not in _cache:
        _cache[k] = dict(mv=moves(T), ev=events(T), R=rocks(T), H=hops(T))
    return _cache[k]


# ------------------------------------------------------------------ the camera
A = (0., 1.0, .20, 13.0, 0., 58.)            # front, high: frame 0
B = (0., 0., .50, 11.5, -14., 30.)            # low and close: the fall
C = (0., 1.9, .30, 14.8, 0., 84.)            # straight from above
D = (0., -.2, .45, 14.2, -12., 38.)         # low, from the platform
E = (.5, 0., .30, 16.0, 10., 50.)          # wide diagonal: three cars
F = (0., .50, .45, 12.8, 14., 40.)           # the question: one car
LENS, FSTOP = 50, 6.3


def cam_c(t, T):
    e, w = T.end, T.at
    k = cut_dict(T)
    c = A
    for name, cam in (('B', B), ('A2', A), ('C', C)):
        if t >= k[name]:
            c = cam
    c = go(t, e('rule') + .15, w('disj', 0) - .15, c, A) if t >= k['C'] else c
    for name, cam in (('D', D), ('A3', A), ('E', E), ('F', F), ('A4', A)):
        if t >= k[name]:
            c = cam
    return c


def cut_dict(T):
    w, e = T.at, T.end
    return dict(B=cutt(w('but', 0) - .08), A2=cutt(w('twice', 0) - .12), C=cutt(w('name', 0) - .22), D=cutt(w('out', 0) - .24), A3=cutt(e('out') + .98),
                E=cutt(e('union') + .70), F=cutt(w('comments', 0) - .06), A4=cut_end(T))


def cut_list(T):
    return sorted(cut_dict(T).values())


def cuts(T):
    return cut_list(T)


def pose(t, T):
    S = _state(T)
    mv, EV, R, H = S['mv'], S['ev'], S['R'], S['H']
    obj = {}
    for name in ('P', 'Y', 'W'):
        x, y, z = track(t, mv[name][0], mv[name][1])
        obj[name] = (x, y, z, roll(name, t, R), 0., 0.)
    for name in RIDERS:
        p, car = rider(name, t, mv, EV)
        lift = sum(hop(t, a, .42, h) for n, a, h in H if n == name)
        obj[name] = (p[0], p[1], p[2] + lift, roll(car, t, R) if car else 0., 0., 0.)
    c = cam_c(t, T)
    cen = c[:3]
    return {'objects': obj, 'cam': {'loc': orbit(cen, *c[3:]), 'to': cen, 'lens': LENS, 'fstop': FSTOP, 'focus': cen}}


def solids(T):
    return {n: SOLID for n in RIDERS}


# ------------------------------------------------------------------ chalk
BOARD = {'o': [0, 3.0, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}
SZ, SZS = .70, .54
VS, VT, VQ, VR, VN = .95, .17, -.70, -1.62, -4.05          # baselines: sets, cells, question, second row, names (on the table in front)
SETS, PART = '{1,2}, {2,3}', '{1,2}, {3}'


def wd(text, size):
    return ink.layout(text, size * 100)[1] / 100


def span(text, part, size, cx=0.):
    """x of the centre of `part` (first occurrence at or after the start) inside the centred text, in scene units."""
    k = text.index(part)
    tot = wd(text, size)
    a = wd(text[:k], size)
    return cx - tot / 2 + a + wd(part, size) / 2


def loop(cx, base, size, turns=1.12, tilt=0.):
    """A hand-drawn ring round one digit: x centre, baseline."""
    ax, ay = size * .46, size * .62
    cy = base + size * .34
    n = 44
    pts = []
    for i in range(n + 1):
        a = -math.pi * .55 + 2 * math.pi * turns * i / n
        g = 1 + .05 * i / n
        pts.append((cx + ax * g * math.cos(a) + tilt * math.sin(a), cy + ay * g * math.sin(a)))
    return pts


def writing(T):
    w, e, D = T.at, T.end, T.D
    ch = dict(plane=BOARD, col='cream')
    out = []
    t_sets_end = e('twice') + 1.5 + .12                                                    # the red rings are held 1.5 s after the line
    # the question of frame 0 and its pair row
    back = .84
    t_wipe = cut_dict(T)['B']
    out.append(dict(text=SETS, a=-1., b=t_wipe, size=SZ, pos=(0, VS), write=0., **ch))
    out.append(dict(text=SETS, a=w('twice', 0) + .08, b=t_sets_end, size=SZ, pos=(0, VS), write=.45, **ch))
    out.append(dict(text=SETS, a=D - back, b=D + 1., size=SZ, pos=(0, VS), write=.35, fade=.15, **ch))
    # who: the names, written on the table in front of each rider
    xs = (PT - .55, 0., YT + .55)
    for x, line, i, txt in ((xs[0], 'who', 0, 'דן'), (xs[1], 'who', 1, 'נועה'), (xs[2], 'who', 6, 'עומר')):
        out.append(dict(text=txt, a=w(line, i), b=w('trap', 0) - .08, size=.56, pos=(x, VT), write=.38, **ch))
    # trap: the tempting answer, then the red line through it
    out.append(dict(text='כן', a=w('trap', 2), b=t_wipe, size=.95, pos=(0, VQ), write=.35, **ch))
    out.append(dict(text='כן', a=w('twice', 0) + .08, b=t_sets_end, size=.95, pos=(0, VQ), write=.45, **ch))
    wk = wd('כן', .95)
    out.append(dict(stroke=[(-wk / 2 - .12, VQ - .08), (wk / 2 + .12, VQ + .85)], a=w('twice', 2), b=t_sets_end, write=.28, w=.085, plane=BOARD, col='red', chalk=True))
    # twice: a red ring round each 2 of {1,2}, {2,3}
    c1 = span(SETS, '2', SZ)
    k2 = SETS.index('2', SETS.index('2') + 1)
    c2 = -wd(SETS, SZ) / 2 + wd(SETS[:k2], SZ) + wd('2', SZ) / 2
    rings = lambda a0, b: [dict(stroke=loop(cx, VS, SZ, tilt=ti), a=a0 + dt, b=b, write=.38, w=.07, plane=BOARD, col='red', chalk=True, seed=sd)
                           for cx, dt, ti, sd in ((c1, 0., .02, 3), (c2, .42, -.02, 5))]
    out += rings(w('twice', 7), t_sets_end)
    # fix: the repaired split
    pa, pb = '{1,2}', '{3}'
    out.append(dict(text=PART, a=w('fix', 8), b=w('disj', 5) - .05, size=SZ, pos=(0, VS), write=.6, **ch))
    cx1, cx2 = span(PART, pa, SZ), span(PART, pb, SZ)
    for x in (cx1, cx2):                                                                   # cell: the word under each part
        out.append(dict(text='תא', a=w('cell', 8), b=w('rule', 6), size=SZS, pos=(x, VT), write=.30, **ch))
    out.append(dict(text='חלוקה של {1,2,3}', a=w('def', 4), b=w('rule', 6), size=SZ, pos=(0, VQ), write=.9, **ch))
    out.append(dict(text='בתא אחד בדיוק', a=w('rule', 6), b=w('disj', 0) - .06, size=SZ, pos=(0, VQ), write=.8, **ch))
    out.append(dict(text='אין תא ריק', a=w('rule', 9), b=w('disj', 0) - .06, size=SZ, pos=(0, VR), write=.55, **ch))
    # disj: the same two sets again, Noa on the seam, and her two rings
    t2 = w('disj', 5) + .45
    t2_end = e('disj') + 1.5 + .12
    out.append(dict(text=SETS, a=t2, b=t2_end + .12, size=SZ, pos=(0, VS), write=.6, **ch))
    out += rings(w('disj', 13), t2_end)
    # zar
    out.append(dict(text=PART, a=w('zar', 2), b=w('out', 7) - .06, size=SZ, pos=(0, VS), write=.5, **ch))
    out.append(dict(text='זרים', a=w('zar', 10), b=w('out', 7) - .06, size=SZS + .12, pos=(0, VQ), write=.4, **ch))
    # out: only the first team is left
    out.append(dict(text='{1,2}', a=w('out', 7), b=w('union', 2), size=SZ, pos=(0, VS), write=.4, **ch))
    # union: {1,2} ∪ {3} = {1,2,3}
    f1, f2 = '{1,2} ∪ {3}', '= {1,2,3}'
    W1 = wd(f1, SZ)
    x1, x2 = 0., 0.
    t_u = e('empty') - 5.0
    t_u = w('empty', 2)
    out.append(dict(text=f1, a=w('union', 2), b=t_u, size=SZ, pos=(x1, VS), write=.8, **ch))
    out.append(dict(text=f2, a=w('union', 5), b=t_u, size=SZ, pos=(x2, VT - .22), write=.6, **ch))
    cu = x1 - W1 / 2 + wd('{1,2} ', SZ) + wd('∪', SZ) / 2
    out.append(dict(stroke=[(cu - .30, VS - .20), (cu + .30, VS - .17)], a=w('union', 10), b=t_u, write=.3, w=.06, plane=BOARD, col='cream', chalk=True))
    # empty: {1,2}, {3}, ∅ and the rule again
    P3 = '{1,2}, {3}, ∅'
    t_p3 = e('empty') + 1.49
    out.append(dict(text=P3, a=w('empty', 2), b=t_p3, size=SZ, pos=(0, VS + .22), write=.6, **ch))
    cz = -wd(P3, SZ) / 2 + wd('{1,2}, {3}, ', SZ) + wd('∅', SZ) / 2
    out.append(dict(stroke=[(cz - .42, VS + .20), (cz + .42, VS + .84)], a=w('empty', 5), b=t_p3, write=.28, w=.085, plane=BOARD, col='red', chalk=True))
    out.append(dict(text='בתא אחד בדיוק', a=w('empty', 6), b=w('comments', 0) - .07, size=SZ, pos=(0, VT), write=.5, **ch))
    out.append(dict(text='אין תא ריק', a=w('empty', 7), b=w('comments', 0) - .07, size=SZ, pos=(0, VQ), write=.5, **ch))
    # comments: all three in one car
    out.append(dict(text='{1,2,3}', a=w('comments', 0) + .16, b=cut_end(T), size=SZ + .1, pos=(0, VS), write=.5, **ch))
    out.append(dict(text='חלוקה?', a=w('comments', 10), b=cut_end(T), size=SZS + .1, pos=(0, VT - .05), write=.4, **ch))
    return out


def sounds(T):
    out = []
    w = T.at
    mv = moves(T)
    for name, (start, lst) in mv.items():
        for a, d, q, lift in lst:
            if d < .01:
                continue
            pan = max(-.6, min(.6, q[0] / 4))
            out.append(dict(kind='slide', t=a, len=d, gain=.20, pan=pan))
    clacks = [.60, w('fix', 7) - .65 + 1.05, w('disj', 5) - .10 + 1.0, w('empty', 0) + .45 + 1.2]
    out += [dict(kind='clack', t=t - .03, gain=.32, pan=0.) for t in clacks]
    out += [dict(kind='knock', t=t + .04, gain=.20, pan=-.2, pitch=1.4) for _, t, _ in rocks(T)]
    S = _state(T)
    for n, a, h in S['H']:
        out.append(dict(kind='knock', t=a + .36, gain=.17, pan={'p1': -.4, 'p2': 0., 'p3': .4}[n], pitch=1.55))
    for n, evs in S['ev'].items():
        for a, d, to, lift, f in evs:
            if d < .01:
                continue
            out.append(dict(kind='thump' if n == 'p2' and f is not ease else 'knock', t=a + d - .05, gain=.30, pan=0., pitch=1.2))
    for i in writing(T):
        if i.get('write', 0) > .2:
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.12))
    out.append(dict(kind='pencil', t=T.D - back_s() - .0, len=.35, gain=.12))
    return out


def back_s():
    return .84
