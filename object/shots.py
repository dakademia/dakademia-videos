"""7.2: 19 ≡ 12 (mod 7). The motion is the proof: the days between two dates jump into an empty row of seven, and if they fill it
with no hole, the difference is a whole number of weeks. Times are always taken from the words (T.at), never typed.
Days 1-28 sit in a 7-wide calendar, Sunday on the right: day d is in column (d-1)%7 and row (d-1)//7, so 5, 12 and 19 are one above the other."""
import math

from object_kit.core import clamp, ease, go, hop, orbit

TOP, SOCK = .16, .012
CZ = TOP + SOCK + .1
DAYS = range(1, 29)
Y1, Y2, Y3 = 4.6, 3.8, 2.95                        # baselines of the three writing lines on the paper (plane units)
PAPER = {'o': [0, 0, 0], 'u': [1, 0, 0], 'v': [0, 1, 0]}


def home(d):
    return 1.44 - .48 * ((d - 1) % 7), 1.2 - .48 * ((d - 1) // 7), CZ


def slot(row, k):
    return 1.44 - .48 * k, 1.2 - .48 * row, CZ


def _build(T):
    w, e = T.at, T.end
    M = {f'd{d}': [] for d in DAYS}                 # name -> [(start, seconds, to, lift)]
    H = []                                          # (name, time, height, seconds): a lift on the spot

    def mv(d, a, dur, to, lift=.65):
        M[f'd{d}'].append((a, dur, to, lift))

    def hops(ds, a, step=0., h=.22, dur=.30):
        for i, d in enumerate(ds):
            H.append((f'd{d}', a + step * i, h, dur))

    row = lambda r: [r * 7 + c + 1 for c in range(7)]
    # --- the question: 12 jumps, then 19 under it
    H += [('d12', w('hook', 0) + .1, .24, .3), ('d19', w('hook', 1) - .25, .24, .3)]
    # --- world: a wave over 13..19, then 12 and 19 together
    hops((5, 12, 19), w('world', 0), .22, .22)
    hops(range(13, 20), w('world', 3), .14, .2)
    hops((12, 19), w('world', 8) - .1, 0, .27)
    # --- name: two rows, then the 5 left over after the whole weeks
    hops(row(0), w('name', 1), .05, .2)
    hops(row(1), w('name', 1) + .6, .05, .2)
    hops(range(15, 20), w('name', 7), .1, .2)
    # --- eqv
    hops((5, 12, 19), w('eqv', 3), .2, .26)
    # --- how
    H += [('d12', w('how', 5) - .1, .3, .5), ('d19', w('how', 5) + .04, .3, .5)]
    # --- trap: 19 = 7 + 7 + 5
    hops(row(0), w('trap', 7), .035, .22)
    hops(row(1), w('trap', 7) + .45, .035, .22)
    hops(range(15, 20), w('trap', 9), .1, .22)
    # --- but: 12 = 7 + 5
    hops(row(0), w('but', 4) - .05, .035, .22)
    hops(range(8, 13), w('but', 6), .06, .22)
    hops((12, 19), w('but', 9), 0, .27)
    # --- diff: 13..19 land one by one in the first empty row, a knock each, the last one closes the row
    land = [w('diff', 5) - .5 + .54 * k for k in range(7)]       # 33.6 ... 36.84, the last on "שלמה"
    land = [33.6 + .54 * k for k in range(7)]
    for k, d in enumerate(range(13, 20)):
        mv(d, land[k] - .45, .45, slot(4, k), .65)
    hops(range(13, 20), w('diff', 16) - .04, .07, .18)
    # --- rule
    hops((12, 19), w('rule', 0), 0, .27)
    hops(range(13, 20), w('rule', 7) - .04, .07, .18)
    # --- gen: 13 goes back and leaves a hole; then 14..19 go home
    mv(13, w('rule', 8) + .12, .5, home(13), .6)
    for i, d in enumerate(range(14, 20)):
        mv(d, w('gen', 5) + .1 * i, .5, home(d), .6)
    # --- rel
    hops((12, 19), w('rel', 2), 0, .26)
    hops((12, 19), w('rel', 5), 0, .26)
    hops((5, 12, 19), w('rel', 9), .2, .26)
    hops((5, 12, 19), w('rel', 13), .2, .26)
    # --- refl: each date lands exactly on its own place
    hops((12, 5, 19), w('refl', 3), .4, .24)
    hops((5, 12, 19), w('refl', 14), 0, .22)
    # --- sym: 13..19 go down fast and come back in the opposite order
    for k, d in enumerate(range(13, 20)):
        mv(d, w('sym', 2) + .02 + .13 * k, .38, slot(4, k), .65)
    for j, d in enumerate(range(19, 12, -1)):
        mv(d, w('sym', 7) + .02 + .13 * j, .38, home(d), .65)
    hops((12, 19), w('sym', 13), 0, .26)
    H += [('d19', w('sym', 17), .26, .3), ('d12', w('sym', 17) + .45, .26, .3)]
    hops((12, 19), w('sym', 19), 0, .26)
    # --- trans: 6..12 fill one empty row, 13..19 the next
    hops((5,), w('trans', 4), 0, .24)
    hops((12,), w('trans', 5), 0, .24)
    for k, d in enumerate(range(6, 13)):
        mv(d, w('trans', 6) + .13 * k, .45, slot(4, k), .65)
    hops((19,), w('trans', 9) - .2, 0, .24)
    for k, d in enumerate(range(13, 20)):
        mv(d, w('trans', 10) + .13 * k, .45, slot(5, k), .7)
    hops((5, 12, 19), w('trans', 13) + .14, 0, .26)
    hops((5, 12, 19), w('trans', 16), 0, .26)
    hops(range(6, 13), w('trans', 17) + .06, .07, .18)
    hops(range(13, 20), w('trans', 17) + .6, .07, .18)
    # --- eq: back home in two waves
    for i, d in enumerate(range(13, 20)):
        mv(d, w('eq', 0) + .1 + .12 * i, .5, home(d), .7)
    for i, d in enumerate(range(6, 13)):
        mv(d, w('eq', 0) + 1.2 + .12 * i, .5, home(d), .65)
    hops((5, 12, 19), w('eq', 5) + .1, .15, .24)
    # --- sign
    H += [('d19', w('sign', 1), .22, .3), ('d12', w('sign', 3) - .1, .22, .3)]
    for v in M.values():
        v.sort()
    return M, H


def track(t, start, moves):
    """Carried by hand, one move after the other: it rises at once (so it clears the cubes it crosses), travels eased, and settles at the end."""
    p, free = tuple(start), -1e9
    for a, d, q, lift in moves:
        if a < free - 1e-6:
            raise ValueError(f'the move at {a:.2f} s starts before the last one ended at {free:.2f} s')
        free = a + d
        if t >= a:
            u = clamp((t - a) / d)
            e = ease(u)
            p = tuple(x + (y - x) * e for x, y in zip(p, q))
            if 0 < u < 1:
                p = p[0], p[1], p[2] + lift * math.sin(math.pi * u) ** .8
    return p


_c = {}


def cache(T):
    if id(T) not in _c:
        _c.clear()
        _c[id(T)] = _build(T)
    return _c[id(T)]


# camera: (looks at x, y, z) from: distance, degrees aside, degrees up
CAM_A = (0., 1.0, 0., 14.5, 0., 55.)               # front, 55 degrees up: most of the lesson
CAM_B = (0., .1, .2, 13., 0., 36.)                 # low and close to the empty row
CAM_C = (0., .2, 0., 13.5, 0., 88.)               # straight down
CAM_D = (-.5, 1.0, 0., 17.5, 16., 50.)              # three quarters


def cam_at(t, T):
    w = T.at
    c = CAM_A
    for a, d, to in ((w('diff', 3) - .7, 1.1, CAM_B), (w('diff', 8) - .6, 1.1, CAM_A),
                     (w('sym', 0) - .7, 1.3, CAM_D), (w('trans', 0) - .7, 1.3, CAM_C),
                     (w('eq', 5) + .3, 1.4, CAM_A)):
        c = go(t, a, a + d, c, to)
    return c


def pose(t, T):
    M, H = cache(T)
    obj = {}
    for name, mv in M.items():
        d = int(name[1:])
        x, y, z = track(t, home(d), mv)
        lift = sum(hop(t, a, dur, h) for n, a, h, dur in H if n == name)
        obj[name] = (x, y, z + lift)
    c = cam_at(t, T)
    return {'objects': obj, 'cam': {'loc': orbit(c[:3], *c[3:]), 'to': c[:3], 'lens': 50, 'fstop': 5.6, 'focus': (c[0], c[1], TOP)}}


# ------------------------------------------------------------------ writing, always on the paper, never on the cubes
def tx(text, a, b, size, y, x=0., write=.6, col='ink'):
    return dict(text=text, a=a, b=b, size=size, write=write, col=col, plane=PAPER, pos=(x, y))


def bar(a, y, write=.3, w=.115, x0=-.45, x1=.45):
    return dict(stroke=[(x0, y), (x1, y)], a=a, b=END[0], write=write, w=w, plane=PAPER, col='ink')


END = [0.]


def writing(T):
    w, e, D = T.at, T.end, T.D
    END[0] = D + 1
    out = []
    P = out.append
    S1, S2 = 1.15, .8                                 # the big sign and the small "(mod n)" under it
    # frame 0: the sign (the question itself is in object.json); it stays until the trap and comes back at the tail
    f_gone = w('trap', 7) - .4
    P(tx('19 ≡ 12', -1, f_gone, S1, Y1, write=0.))
    P(tx('(mod 7)', -1, f_gone, S2, Y2, write=0.))
    # name: a pen line under (mod 7) on "מודולו"
    P(dict(stroke=[(-1.5, Y2 - .2), (1.5, Y2 - .22)], a=w('name', 13), b=f_gone, write=.6, w=.07, plane=PAPER, col='ink'))
    # eqv: the word on the paper, and a line under it
    P(tx('שקולים', w('eqv', 6) - .1, f_gone, .9, Y3, write=.65))
    P(dict(stroke=[(-1.3, Y3 - .2), (1.3, Y3 - .22)], a=w('eqv', 7) + .05, b=f_gone, write=.4, w=.07, plane=PAPER, col='ink'))
    # trap: 19 = 7 + 7 + 5, and "no"
    t0 = f_gone + .2
    gone = w('diff', 3) - .15
    P(tx('19 = 7 + 7 + 5', t0, gone, .68, Y1 - .05, write=2.0))
    P(tx('לא', w('trap', 15), gone, 1.0, Y3, write=.3))
    # but: the red stroke across "no" (only now), and 12 = 7 + 5 under 19 = ...
    P(dict(stroke=[(-.75, Y3 - .05), (.75, Y3 + .62)], a=w('but', 0), b=gone, write=.25, w=.1, plane=PAPER, col='red'))
    P(tx('12 = 7 + 5', w('but', 6), gone, .68, Y2 - .05, write=1.0))
    # diff: 19 - 12 = 7
    P(tx('19 − 12 = 7', w('diff', 7) - .25, w('rule', 0) + .5, .85, Y1, write=.9))
    # rule: the sign, and "the difference is divisible by 7"
    gen0 = w('rule', 8) + .2
    P(tx('19 ≡ 12', w('rule', 2) - .1, w('gen', 5) + .05, S1, Y1, write=.8))
    P(tx('(mod 7)', w('rule', 3), w('gen', 5) + .05, S2, Y2, write=.7))
    P(tx('ההפרש מתחלק ב-7', w('rule', 5), gen0 + .15, .62, Y3, write=1.3))
    # gen: the case that is not (only on screen), then a ≡ b (mod n)
    P(tx('19 − 13 = 6', gen0 + .1, w('gen', 7) - .1, .8, Y3, x=-.4, write=.7))
    P(tx('לא', gen0 + .8, w('gen', 7) - .1, .6, Y3, x=2.2, write=.3))
    rel_end = e('rel') + .3
    P(tx('a ≡ b', w('gen', 5) + .15, rel_end, S1, Y1, write=.6))
    P(tx('(mod n)', w('gen', 6) , rel_end, S2, Y2, write=.6))
    P(tx('ההפרש מתחלק ב-n', w('gen', 7), rel_end, .62, Y3, write=1.3))
    # refl, sym, trans
    P(tx('12 − 12 = 0', w('refl', 5), w('sym', 0) - .1, .85, Y1, write=1.0))
    P(tx('12 − 19 = −7', w('sym', 5), w('trans', 0) - .3, .62, Y1, x=-.15, write=1.4))
    P(tx('19 − 5 = 7 + 7', w('trans', 11), w('eq', 5) + .3, .68, Y2, write=1.3))
    # sign: 19, 12, then = as two bars, the third bar makes it ≡, then (mod 7) and the rule again
    s0, s1 = w('comments', 2) - .15, w('comments', 2) - .15
    P(tx('19', w('sign', 1), s0, S1, Y1, x=-1.42, write=.35))
    P(tx('12', w('sign', 3) - .1, s0, S1, Y1, x=1.42, write=.35))
    for a, y in ((w('sign', 6), Y1 + .19), (w('sign', 6) + .25, Y1 + .39), (w('sign', 8) - .5, Y1 + .59)):
        P(dict(stroke=[(-.45, y), (.45, y + .01)], a=a, b=s0, write=.25, w=.115, plane=PAPER, col='ink'))
    P(tx('(mod 7)', w('sign', 9), s0, S2, Y2, write=1.5))
    P(tx('ההפרש מתחלק ב-7', w('sign', 9), s0, .62, Y3, write=1.2))
    # comments: 30 ≡ 2 (mod 7), then frame 0 comes back
    back = D - .6
    P(tx('30 ≡ 2', w('comments', 2) - .14, back - .02, S1, Y1, write=.45))
    P(tx('(mod 7)', w('comments', 2) + .3, back - .02, S2, Y2, write=.5))
    P(tx('19 ≡ 12', back, D + 1, S1, Y1, write=.35))
    P(tx('(mod 7)', back, D + 1, S2, Y2, write=.35))
    return out


def solids(T):
    return {n: (.22, .2) for n in cache(T)[0]}


def sounds(T):
    M, H = cache(T)
    out = []
    for name, mv in M.items():
        for a, dur, q, lift in mv:
            out.append(dict(kind='knock', t=a + dur - .03, gain=.30, pan=max(-.6, min(.6, q[0] / 3)), pitch=1.15))
    for n, a, h, dur in H:
        out.append(dict(kind='knock', t=a + dur * .9, gain=.14, pan=-.2 if int(n[1:]) % 7 > 3 else .2, pitch=1.5))
    for it in writing(T):
        if it['a'] > 0:
            out.append(dict(kind='pencil', t=it['a'], len=max(it.get('write', .3), .2), gain=.11))
    return out
