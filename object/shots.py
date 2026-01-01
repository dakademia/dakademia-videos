"""Example: {1,2,2,3} and {3,2,1}. The motion is the proof: the second 2 lands on the first, the order falls into place,
and every disc of one board finds its partner on the other. Times are always taken from the words, never typed."""
from object_kit.core import go, hop, orbit, track

TOP, H = .16, .15
YA, YB = .95, -.95
X = {'1': -1.45, '2': 0., '3': 1.45}                       # where each number lives once the order is gone


def moves(T):
    """name -> (start, [moves]); the same list makes the sounds."""
    w, e, D = T.at, T.end, T.D
    a = lambda n, k=0: (X[n], YA, TOP + H * k)
    b = lambda n: (X[n], YB, TOP)
    a0 = {'a1': (-1.65, YA, TOP), 'a2': (-.55, YA, TOP), 'a2x': (.55, YA, TOP), 'a3': (1.65, YA, TOP)}
    b0 = {'b3': (-1.45, YB, TOP), 'b2': (0., YB, TOP), 'b1': (1.45, YB, TOP)}
    order, twice = w('msg', 8) - .05, w('msg', 9) - .05
    back = w('break', 0) - .55
    home = D - 1.75
    out = w('break', 2) - .05
    return {
        'a1': (a0['a1'], [(twice + .10, .55, a('1'), 0), (home - .75, .6, a0['a1'], 0)]),
        'a2': (a0['a2'], [(twice + .10, .55, a('2'), 0), (home - .75, .6, a0['a2'], 0)]),
        'a2x': (a0['a2x'], [(twice + .05, .75, a('2', 1), .34), (home - .75, .6, a0['a2x'], .3)]),
        'a3': (a0['a3'], [(twice + .10, .55, a('3'), 0), (home - .75, .6, a0['a3'], 0)]),
        'b1': (b0['b1'], [(order, .62, b('1'), .75), (w('answer', 4) - .05, .5, a('1', 1), .5), (back, .5, b('1'), .4), (home + .75, .6, b0['b1'], .75)]),
        'b2': (b0['b2'], [(w('answer', 5) - .10, .5, a('2', 2), .5), (back + .05, .5, b('2'), .4)]),
        'b3': (b0['b3'], [(order, .62, b('3'), .38), (w('answer', 6) - .05, .5, a('3', 1), .5), (back + .1, .45, b('3'), .4),
                          (out, .7, (4.6, YB, TOP), 0), (home, .7, b('3'), 0), (home + .75, .6, b0['b3'], .38)]),
    }


def hops(T):
    """(name, time, height): a short lift says "this one" without any arrow."""
    w = T.at
    out = [('a' + n, .12 + .16 * i, .20) for i, n in enumerate(('1', '2', '2x', '3'))] + [(n, .92 + .16 * i, .20) for i, n in enumerate(('b3', 'b2', 'b1'))]
    out += [('a' + n, w('trap', 1) + .17 * i, .24) for i, n in enumerate(('1', '2', '2x', '3'))]
    out += [(n, w('trap', 4) + .14 * i, .24) for i, n in enumerate(('b3', 'b2', 'b1'))]
    out += [(n, w('tempt', 0) + .10 * i, .16) for i, n in enumerate(('a1', 'a2', 'a2x', 'a3', 'b3', 'b2', 'b1'))]
    for n, k in (('1', 3), ('2', 5), ('3', 6)):
        out += [('a' + n, w('msg', k), .28), ('b' + n, w('msg', k), .28)]
    for k in (1, 3):                                       # the double 2 lifts off its twin, with what lies on it, and lands on the same place
        out += [(n, w('dup', k), .42) for n in ('a2x', 'b2')]
    return out + [('a3', w('break', 3) + .05, .30), ('a3', w('break', 5) + .02, .22)]


_cache = {}


def pose(t, T):
    if id(T) not in _cache:
        _cache[id(T)] = moves(T), hops(T)
    M, HP = _cache[id(T)]
    obj = {}
    for name, (start, mv) in M.items():
        x, y, z = track(t, start, mv)
        obj[name] = (x, y, z + sum(hop(t, a, .30, h) for n, a, h in HP if n == name))
    # the camera stands still, moves once for a reason, and stands still again: still frames are not rendered twice
    wide, side = (0., .62, 0., 14.6, 6., 63.), (0., .45, 0., 14.0, -5., 60.)          # looks at x, y, z from: distance, degrees aside, degrees up
    near, last = (0., .80, .1, 13.8, 8., 54.), (0., .55, 0., 13.9, 3., 61.)
    c = wide
    for a, d, to in ((T.at('trap') - .1, 1.6, side), (T.at('answer') - .2, 1.8, near), (T.at('break') - .5, 1.2, last), (T.D - 1.7, 1.45, wide)):
        c = go(t, a, a + d, c, to)
    return {'objects': obj, 'cam': {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 5.6, 'focus': (0, .4, TOP)}}


BOARD = {'o': [0, 2.75, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}          # chalk on the table, above the boards


def writing(T):
    w, e = T.at, T.end
    chalk = dict(plane=BOARD, col='cream')
    no = w('turn', 0) + .1
    return [dict(text='4 ≠ 3', a=w('trap', 4), b=w('msg', 0), size=1.05, write=.45, **chalk),
            dict(stroke=[(-1.25, -.12), (1.25, .68)], a=no, b=w('msg', 0), write=.28, w=.09, plane=BOARD, col='red', chalk=True),
            dict(text='{1,2,3} = {1,2,3}', a=w('answer', 4) - .05, b=w('break', 0), size=.58, write=w('answer', 7) + .3 - w('answer', 4), **chalk),
            dict(text='{1,2,3} ≠ {1,2}', a=w('break', 3), b=w('comments', 0), size=.58, write=.9, **chalk),
            dict(text='{2,2,2} = {2} ?', a=w('comments', 2), b=T.D - .75, size=.70, write=1.0, **chalk)]


def solids(T):
    """radius and height of the round bodies: --check then refuses two discs in the same place."""
    return {n: (.44, .15) for n in moves(T)}


def sounds(T):
    out = []
    for name, (start, mv) in moves(T).items():
        p = start
        for a, d, q, lift in mv:
            pan = max(-.6, min(.6, q[0] / 3))
            if not lift:
                out.append(dict(kind='slide', t=a, len=d, gain=.22, pan=pan))
            else:
                out.append(dict(kind='knock', t=a + d - .06, gain=.34, pan=pan, pitch=1.35))
            p = q
    out += [dict(kind='knock', t=a + .27, gain=.16, pan=-.3 if n[0] == 'a' else .3, pitch=1.6) for n, a, _ in hops(T)]
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.13))
    out.append(dict(kind='pencil', t=T.D - .55, len=.35, gain=.13))
    return out
