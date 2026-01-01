"""8.14: what moves and how it is filmed. Every time is taken from a word of the narration. One action of the object in every sentence; the camera
follows it, flies once under the lifted cover, and stands still while the reason is shown."""
import math

from object_kit import core

# ---- geometry, the same block in scene.py and shots.py. s = distance down the slope, h = height above the rollers
SIN, COS, SE, YE, ZE = .2924, .9563, 11., -4., 1.75
TH = math.asin(SIN)
XI, XM = (-2.8, 0., 2.8), (-1.2, 0., 1.2)                       # the three suitcases: at the start of the table, at the mouth of the cover
XB, XE, CX = (-3., -1., 1., 3.05), (-2.7, 0., 2.45, 2.95), (-2.7, 0., 2.7)     # the four conveyors: start, end; the three carts
CART = (0, 1, 2, 2)                                             # the conveyor -> its cart: the last two share one
CY, FLOOR = -5.35, .62


def sm(a, b, x):
    x = max(0., min(1., (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def P(x, s, h=0.):
    return (x, YE + (SE - s) * COS - h * SIN, ZE + (SE - s) * SIN + h * COS)


def xs(i, b, s):
    """the middle of the way of suitcase i to conveyor b, at s"""
    x = XI[i] + (XM[i] - XI[i]) * sm(-3., 1., s)
    x += (XB[b] - x) * sm(2.3, 5.9, s)
    return x + (XE[b] - XB[b]) * sm(6.5, 10.6, s)
# ---- end of geometry

cl = lambda x: max(0., min(1., x))
lerp = lambda a, b, u: a + (b - a) * u
G = 26.


def eio(x):
    x = cl(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def glide(x):
    x = cl(x)
    return .5 * x * x * (3 - 2 * x) + .5 * eio(x)


EASE = dict(eio=eio, glide=glide, lin=cl, whip=lambda x: .35 * eio(x) + .65 * (1 - (1 - cl(x)) ** 3))


def fall(t, hit, h, bounce=(2.1, .9)):
    """the height of a thing that lands at `hit`: speeds up, lands, two small bounces"""
    if t < hit:
        return min(h, .5 * G * (hit - t) ** 2)
    s = t - hit
    for v in bounce:
        d = 2 * v / G
        if s < d:
            return v * s - .5 * G * s * s
        s -= d
    return 0.


def hop(t, hit, h=.5, d=.3):
    """a thing that stands hops once and lands at `hit`"""
    u = (t - hit + d) / d
    return 4 * h * u * (1 - u) if 0 < u < 1 else 0.


def up_down(t, a, b, r=.25):
    return eio((t - a) / r) * (1 - eio((t - b) / r))


END_U = 12.6                                            # the way of a suitcase: 0 to 11 on the rollers, then into the cart


def place(i, b, u, level=0, turn=0.):
    """where suitcase i is on its way to conveyor b"""
    s = min(u, SE)
    x = xs(i, b, s)
    yaw = math.atan2((xs(i, b, s + .02) - xs(i, b, s - .02)) / .04, COS)
    if u <= SE:
        return (*P(x, s, .37), TH, 0., yaw)
    v = cl((u - SE) / (END_U - SE))
    x0, y0, z0 = P(x, SE, .37)
    z1 = FLOOR + .37 + level * .74
    lift = .25 * math.sin(math.pi * v) if level else 0.
    return (lerp(x0, CX[CART[b]], v), lerp(y0, CY, v), lerp(z0, z1, v * v) + lift, TH * (1 - v) + .35 * math.sin(math.pi * v) + (.10 * v if level else 0.), 0., lerp(yaw, turn, v))


class Film:
    """everything that happens, from the times of the words"""

    def __init__(f, T):
        w, e, D = T.at, T.end, T.D - 1 / T.fps           # the last frame is frame 0
        f.T, f.D = T, D
        H = f.H = []                                      # landings: (time, strength, x / 3, kind)
        # ---- suitcases: (from, to, u from, u to, conveyor, kind, level, turn)
        mouth = (1.25, 1.12, .62)
        R = [[], [], []]
        for i in range(3):
            R[i].append((-.35, 2.75 + .1 * i, -2.75 - .45 * i, mouth[i], i, 'brake'))
        a = w('data', 4)
        for i in range(3):
            R[i].append((a + .05 + .12 * i, a + .62 + .12 * i, mouth[i], 4.1, i, 'run'))
        go = w('but', 1) + .05
        for i, hit in enumerate((w('but', 2) + .08, w('but', 3) + .30, w('but', 5) + .15)):
            R[i].append((go + .18 * i, hit, 4.1, END_U, i, 'land'))
        # the second set-up: dropped at the top again, two are led to one conveyor
        grid = lambda x: round(x * T.fps) / T.fps - 1e-4                 # a cut falls between two frames
        f.cut_flip = grid(w('flip', 1) - .06)
        for i in range(3):
            hit = f.cut_flip + .16 + .20 * i
            R[i].append((f.cut_flip, hit, .95, .95, i, 'drop'))
            H.append((hit, .5, 0, 'knock'))
        arm = f.arm1 = w('flip', 5) + .02
        R[0].append((arm + .12, w('flip', 7) + .25, .95, 7.9, 0, 'go'))
        R[1].append((arm + .16, w('flip', 7) + .42, .95, 6.48, 0, 'go'))
        hit = w('stuck', 7) + .06
        R[0].append((w('stuck', 1) + .1, hit, 7.9, END_U, 0, 'land'))
        R[1].append((w('stuck', 1) + .1, hit + .30, 6.48, END_U, 0, 'land', 1, .45))
        # the third set-up (no last conveyor, the arm is up): each has a way of its own
        b = w('func', 0) + .05
        for i in range(2):
            R[i].append((b + .36 * (1 - i), b + 1.5 - .34 * i, END_U, .95, 0, 'back', i, .45 * i))
        s = w('who', 0)
        for i, hit in enumerate((w('who', 3) + .05, w('who', 4) + .08, w('who', 5) + .12)):
            R[i].append((s + .10 * i, hit, .95, END_U, i, 'land'))
        b = w('rule', 0) + .05
        for i in range(3):
            R[i].append((b + .12 * i, b + 1.45 + .12 * i, END_U, .95, i, 'back'))
        # the reason: two on one conveyor reach one cart
        f.arm2 = w('why', 2) - .1
        hit = w('why', 8) + .05
        R[0].append((w('why', 5) - .25, hit, .95, END_U, 0, 'land'))
        R[1].append((w('why', 5) - .05, hit + .28, .95, END_U, 0, 'land', 1, .45))
        b = f.back2 = w('why', 13) - .05
        for i in range(2):
            R[i].append((b + .30 * (1 - i), b + 1.25 - .28 * i, END_U, .95, 0, 'back', i, .45 * i))
        R[2].append((w('why', 15) + .1, w('why', 18) + .22, .95, END_U, 2, 'land'))
        # no place stays empty
        R[0].append((w('ondef', 3) - .35, w('ondef', 3) + .75, .95, END_U, 0, 'land'))
        R[1].append((w('ondef', 9) - .55, w('ondef', 10) + .08, .95, END_U, 1, 'land'))
        # both clean
        c = f.cut_both = grid(w('both', 0) + .02)
        for i in range(3):
            hit = c + .18 + .13 * i
            R[i].append((c, hit, -.5, -.5, i, 'drop'))
            H.append((hit, .5, i - 1, 'knock'))
        for i, hit in enumerate((w('both', 8) - .05, w('both', 9) - .05, w('both', 10) - .02)):
            R[i].append((w('both', 3) - .55 + .08 * i, hit, -.5, END_U, i, 'land'))
        b = w('onto2', 0) + .1
        for i in range(3):
            R[i].append((b + .1 * i, b + 1.1 + .1 * i, END_U, 8.2, i, 'back'))
        hit = w('onto2', 9) + .16
        for i in range(3):
            R[i].append((hit - .75, hit, 8.2, END_U, i, 'land'))
        # home: back up under the open cover, to the start
        b = w('ask', 0) + .05
        for i in range(3):
            R[i].append((b + .1 * i, w('ask', 4) + .1 * i, END_U, -4.6 - .1 * i, i, 'back'))
            R[i].append((D - 1.1, D, -4.6 - .1 * i, None, i, 'run'))
        f.R = R
        f.back = [(g[0], g[1]) for g in R[0] if g[5] == 'back']
        for i in range(3):
            for g in R[i]:
                if g[5] == 'land':
                    H.append((g[1], 1. if len(g) < 7 else 1.15, CX[CART[g[4]]] / 3, 'thump'))
        # ---- the rest
        f.ghost = (w('trap', 6) + .02, w('trap', 9) + .02)          # two ideas of suitcases race and crash
        f.ghost_end = w('lift', 0) - .25
        H += [(f.ghost[1], 1.2, .8, 'thump'), (w('data', 2) + .32, .9, 0, 'thump')]
        f.hood_up, f.hood_down = w('lift', 0) + .05, w('ask', 5) - .25
        H += [(f.hood_down, 1.2, 0, 'thump'), (f.arm1, 1., -.2, 'thump'), (f.arm2, .8, -.2, 'thump')]
        f.d_out1 = w('flip', 8) + .05
        f.d_in1, f.d_out2, f.d_in2 = w('why', 14) + .45, w('both', 1) - .05, w('ask', 2) + .35
        H += [(f.d_in1, .7, .8, 'thump'), (f.d_in2, .8, .8, 'thump')]
        H.sort()
        f.K = [(grid(k[0]), *k[1:]) if k[4] == 'cut' else k for k in keys(f)]
        f.K[-1] = (D, *f.K[0][1:4], 'whip')

    # ------------------------------------------------------------ suitcases
    def u(f, i, t):
        """-> (u, conveyor, level, turn, height above its place)"""
        seg = None
        for g in f.R[i]:
            if t >= g[0]:
                seg = g
        a, b, u0, u1, bt, kind = seg[:6]
        lv, tn = (seg[6], seg[7]) if len(seg) > 6 else (0, 0.)
        if u1 is None:
            u1 = f.u(i, 0.)[0]
        x = cl((t - a) / (b - a))
        if kind == 'drop':
            return u1, bt, lv, tn, fall(t, b, 9.)
        if kind == 'brake':
            x = 1 - (1 - x) ** 2.3
        elif kind in ('run', 'land'):
            x = x * x * (1.45 - .45 * x) if kind == 'land' else x ** 1.5
        else:
            x = eio(x) * .5 + .5 * x * x * (3 - 2 * x)
        h = fall(t, b, 0.) * .8 if kind == 'land' and t >= b else 0.
        return lerp(u0, u1, x), bt, lv, tn, h

    def bag(f, i, t):
        u, b, lv, tn, h = f.u(i, t)
        x, y, z, rx, ry, rz = place(i, b, u, lv, tn)
        for c in (f.T.at('onto', 5) + .05, ):                       # the full carts hop together, and what is in them
            h += hop(t, c, .35)
        h += hop(t, f.T.at('rule', 3) + .1 + .16 * i, .32)           # each stands alone
        return (x, y, z + h, rx, ry, rz)

    def jolt(f, t):
        return sum(.10 * g * math.sin(58 * (t - h)) * (1 - (t - h) / .34) ** 2 for h, g, _, _ in f.H if 0 <= t - h < .34)

    def still(f, t):
        """no shaking of the camera in the diagram and in the reason"""
        w = f.T.at
        return max(up_down(t, w('func', 1), w('inj', 7), .3), up_down(t, w('rule', 0), w('ondef', 0) - .5, .3))

    # ------------------------------------------------------------ the camera
    def cam(f, t):
        K = f.K
        i = max(j for j, x in enumerate(K) if x[0] <= t + 1e-6)
        a, b = K[i], K[i + 1] if i + 1 < len(K) else None
        g = lambda q: q(t) if callable(q) else q
        p, q, ln = g(a[1]), g(a[2]), a[3]
        if b is None or b[4] == 'cut':
            u = .03 * (t - a[0])
            p = tuple(lerp(x, y, u) for x, y in zip(p, q))
        else:
            u = EASE[b[4]]((t - a[0]) / (b[0] - a[0]))
            p, q, ln = tuple(lerp(x, y, u) for x, y in zip(p, g(b[1]))), tuple(lerp(x, y, u) for x, y in zip(q, g(b[2]))), lerp(ln, b[3], u)
        z = f.jolt(t) * (1 - f.still(t)) * min(1., math.dist(p, q) / 9.)
        d = math.dist(p, q)
        return dict(loc=(p[0] + .3 * z, p[1], p[2] + z), to=(q[0], q[1], q[2] - .35 * z), lens=ln, fstop=max(.14, 2.2 / d), focus=q)


WIDE_T = P(0, 7.9, 0)


def wide(r=30.5, az=0., el=52., to=WIDE_T):
    return core.orbit(to, r, az, el)


def keys(f):
    w, e, D = f.T.at, f.T.end, f.D
    bag = lambda i, dx, ds, h: lambda t: (lambda u, b: P(xs(i, b, min(u, 11.6)) + dx, min(u, 11.6) + ds, h))(*f.u(i, t)[:2])
    meet = (2.7, -4.2, 1.6)
    row = (0., CY, 1.0)
    Q = P(0, 7.9, 0)
    top = core.orbit(Q, 31., 0., 74.)
    proof = core.orbit(Q, 31.5, 0., 61.)
    K = [
        (0., bag(0, 1.15, 3.9, 2.35), bag(0, 1.2, -.5, .2), 24, None),                                  # in front of the blue one, it comes at the lens
        (.62, P(-.5, 1.5, 2.0), P(-.75, -1.7, .2), 26, 'glide'),
        (.66, (1.3, -7.7, 3.0), meet, 30, 'cut'),                                                        # the place where two conveyors meet
        (1.52, (1.6, -7.1, 2.75), meet, 30, 'lin'),
        (1.56, P(-.2, -3.9, 3.7), P(-.5, .7, .2), 32, 'cut'),                                            # the mouth: a hair apart
        (3.10, P(-.55, -1.9, 3.1), P(-.6, 1.2, .25), 36, 'glide'),
        (3.14, wide(22., -7, 46), P(0, 7.0, 0), 50, 'cut'),
        (w('data', 1) + .1, wide(31., -4), WIDE_T, 50, 'whip'),
        (w('data', 4) + .1, wide(29.5, 2), WIDE_T, 50, 'glide'),
        (w('data', 6), P(.6, 9.6, 8.6), P(0, 4.5, 0), 34, 'glide'),
        (w('data', 9) + .1, (.4, -13.2, 5.6), (0, -4.6, 1.3), 36, 'eio'),                               # down to the carts
        (w('data', 10) + .55, (.9, -12.0, 4.9), (.7, -4.6, 1.3), 36, 'lin'),
        (w('trap', 0) - .2, P(.9, 5.5, 3.4), P(1.7, 8.9, 0), 28, 'cut'),
        (w('trap', 2) + .15, P(1.9, 8.0, 2.3), P(2.4, 11.4, 0), 28, 'eio'),                               # along the first conveyor
        (w('trap', 3) + .02, P(3.7, 5.6, 3.3), P(3.0, 8.8, 0), 28, 'whip'),                              # the second
        (w('trap', 6) - .06, P(3.4, 8.2, 2.3), P(2.8, 11.6, 0), 28, 'eio'),
        (w('trap', 6) - .02, (.6, -11.0, 5.4), (2.3, -2.9, 2.6), 32, 'cut'),                              # the crash, seen from the cart
        (w('trap', 9) - .05, (1.2, -9.6, 4.6), (2.6, -4.6, 1.9), 34, 'glide'),
        (w('but', 0) - .1, (1.5, -9.0, 4.2), (2.6, -4.7, 1.9), 36, 'lin'),
        (w('but', 1) + .05, (-.7, -14.8, 7.0), (.15, -4.0, 1.7), 30, 'whip'),                             # all the carts
        (w('but', 5) + .25, (-.4, -14.4, 6.7), (.2, -4.1, 1.7), 30, 'lin'),
        (w('but', 7) + .1, (1.7, -10.9, 4.9), (2.15, -4.9, 1.6), 32, 'eio'),                               # how? close to the one that should have crashed
        (w('lift', 0) - .1, (1.8, -10.6, 4.7), (2.2, -4.9, 1.6), 32, 'lin'),
        (w('lift', 0), P(.2, 6.8, 10.5), P(.1, 4.0, 0), 34, 'cut'),                                       # from above: the cover flies past the lens
        (w('lift', 2) + .42, P(.4, 6.4, 9.3), P(.2, 4.2, 0), 34, 'lin'),
        (w('lift', 2) + .46, P(1.1, .6, 2.7), P(2.1, 4.3, -.3), 26, 'cut'),                               # where the cover was, between the guides, and along the empty one
        (w('lift', 4) + .35, P(2.75, 4.5, 1.9), P(3.05, 7.7, -.4), 25, 'eio'),
        (w('lift', 6) + .2, P(2.95, 7.6, 1.5), P(2.8, 11.0, -.5), 25, 'eio'),
        (e('lift') + .2, P(2.8, 8.1, 1.6), P(2.7, 11.3, -.6), 25, 'lin'),
        (f.cut_flip, P(-.9, 7.2, 3.3), P(-.5, 1.6, .5), 30, 'cut'),                                       # low, they come at it
        (w('flip', 7), P(-1.3, 9.6, 3.0), P(-1.9, 5.0, .3), 30, 'glide'),
        (w('flip', 9) - .1, (-.5, -16.6, 11.6), P(0, 8.9, 0), 37, 'whip'),                                  # the last conveyor leaves; one cart for each
        (w('flip', 12) + .2, (-.7, -15.8, 11.0), P(-.2, 8.9, 0), 38, 'lin'),
        (w('flip', 14), P(-4.9, 9.9, 2.1), P(-3.0, 7.2, .35), 34, 'eio'),                                # will they part?
        (w('stuck', 0) - .08, P(-4.7, 9.6, 1.9), P(-3.0, 7.2, .35), 36, 'lin'),
        (w('stuck', 0) - .04, bag(1, 1.1, -3.3, 2.9), bag(0, 0., .5, .1), 30, 'cut'),
        (w('stuck', 1) + .25, bag(1, .75, -2.9, 2.1), bag(0, 0., .9, .1), 27, 'glide'),                 # behind them all the way
        (w('stuck', 7) - .25, bag(1, .55, -2.4, 2.1), bag(0, 0., 1.0, -.1), 27, 'lin'),
        (w('stuck', 7) + .45, P(-1.7, 8.6, 3.2), (-2.3, CY, 1.2), 30, 'glide'),
        (w('func', 0) - .14, P(-1.5, 8.8, 3.1), (-2.2, CY, 1.2), 31, 'lin'),
        (w('func', 0) - .1, (-3.2, -11.6, 6.6), (-2.0, -4.6, 1.4), 32, 'cut'),
        (w('func', 2), top, Q, 50, 'whip'),                                                   # from above it is a diagram, and the camera stands
        (w('inj', 0) - .25, top, Q, 50, 'lin'),
        (w('inj', 1) + .05, core.orbit(P(0, 7.5, 0), 30.5, 10., 51.), P(0, 7.5, 0), 48, 'eio'),            # lower and from the side, when the lights set out
        (w('who', 0) - .05, core.orbit(P(0, 7.5, 0), 30., 8., 51.), P(0, 7.5, 0), 48, 'lin'),
        (w('who', 2) + .15, core.orbit(P(0, 8.0, 0), 30.5, -7., 56.), P(0, 8.0, 0), 48, 'eio'),            # the other side, towards the carts
        (w('who', 9) - .2, core.orbit(P(0, 8.0, 0), 30., -5., 57.), P(0, 8.0, 0), 48, 'lin'),
        (w('who', 10) + .4, P(-.6, 11.0, 7.0), P(0, 6.2, 0), 34, 'eio'),                                  # the line between the two parts
        (w('rule', 0) - .15, P(.5, 10.6, 6.6), P(0, 6.1, 0), 34, 'lin'),
        (w('rule', 1) + .25, proof, Q, 50, 'whip'),                                             # the reason: it stands still
        (w('ondef', 0) - .75, proof, Q, 50, 'lin'),
        (w('ondef', 1) + .1, (-5.6, -10.6, 3.5), (-2.5, CY, 1.3), 34, 'whip'),                             # along the carts
        (w('ondef', 4), (-4.2, -10.2, 3.4), (-2.3, CY, 1.3), 34, 'lin'),
        (w('ondef', 5) + .1, (3.6, -10.2, 3.6), (2.4, CY, 1.2), 34, 'glide'),
        (w('ondef', 8), (.5, -8.9, 3.9), (0, CY, 1.1), 36, 'eio'),                                       # the empty one
        (e('ondef') + .25, (.3, -8.8, 3.8), (0, CY, 1.1), 36, 'lin'),
        (w('onto', 3), (-.6, -14.4, 6.2), (0, -4.2, 1.6), 31, 'whip'),
        (w('onto', 6), (-.4, -14.0, 6.6), (0, -4.0, 1.7), 31, 'lin'),
        (w('onto', 10) - .1, (.3, -15.6, 11.0), P(0, 9.0, 0), 36, 'eio'),                                 # back, to the lower part
        (e('onto') + .6, (.4, -15.4, 10.9), P(0, 9.0, 0), 36, 'lin'),
        (f.cut_both, P(-.2, -5.6, 3.9), P(-.7, 1.4, .2), 28, 'cut'),
        (w('both', 3) - .5, P(-.9, -4.9, 3.5), P(-1.1, 1.7, .2), 28, 'glide'),
        (w('both', 3) + .35, bag(0, .55, -3.4, 2.9), bag(0, .55, 1.6, 0), 26, 'glide'),                   # one take behind the blue one, from the start to its cart
        (w('both', 8) - .3, bag(0, .9, -3.0, 2.9), bag(0, .8, 1.5, -.2), 26, 'lin'),
        (w('both', 10) + .2, P(-.4, 7.9, 4.2), (-.1, CY, 1.0), 30, 'glide'),
        (w('onto2', 0) - .04, P(-.3, 7.8, 4.2), (-.1, CY, 1.0), 30, 'lin'),
        (w('onto2', 0), wide(22., 12, 44, P(0, 8.6, 0)), P(0, 8.6, 0), 46, 'cut'),
        (w('onto2', 2) + .1, wide(29, 5, 52), WIDE_T, 50, 'whip'),                  # all of it
        (w('onto2', 6), wide(29.5, 4, 52, P(0, 8.2, 0)), P(0, 8.2, 0), 50, 'lin'),
        (w('onto2', 8), (.3, -14.4, 7.0), (0, -3.9, 1.7), 30, 'eio'),                                      # down to the carts for the three landings
        (w('onto2', 9) + .5, (.2, -14.1, 6.8), (0, -4.1, 1.7), 30, 'lin'),
        (w('onto2', 11), wide(29., 2, 52, P(0, 8.6, 0)), P(0, 8.6, 0), 50, 'whip'),
        (w('ask', 1), wide(29., 1, 52, P(0, 8.6, 0)), P(0, 8.6, 0), 50, 'lin'),
        (w('ask', 5) - .3, wide(26.5, -6, 50, P(.4, 8.2, 0)), P(.4, 8.2, 0), 50, 'glide'),                    # one is empty; the cover lands
        (D - 1.05, wide(25.5, -5, 52, P(0, 7., 0)), P(0, 7., 0), 50, 'lin'),
        (D, None, None, 24, 'whip'),
    ]
    p0, q0 = K[0][1](0.), K[0][2](0.)
    K[0] = (0., p0, q0, 24, None)
    return K


# ------------------------------------------------------------------ what the kit asks for
_film = {}


def film(T):
    if id(T) not in _film:
        _film[id(T)] = Film(T)
    return _film[id(T)]


def cuts(T):
    return [k[0] for k in film(T).K if k[4] == 'cut']


def away(x, y, z):
    return (x, y, z)


def pose(t, T):
    f = film(T)
    w, e, D = T.at, T.end, f.D
    if t >= D - 1e-6:
        t = 0.
    o = {}
    for i in range(3):
        o['bag%d' % i] = f.bag(i, t)
    # the cover: hops at "covered", leaves past the lens, lands again at the end
    if t < f.hood_up:
        o['hood'] = (0, 0, hop(t, w('data', 2) + .32, .9, .42))
    elif t < [k[0] for k in f.K if k[4] == 'cut' and k[0] > f.hood_up][0]:       # past the lens, on and on, and gone at the cut
        u = (t - f.hood_up) / .75
        v = min(u, 1.)
        o['hood'] = (1.5 * u * u, -9. * u * u, 26 * u * u - .12 * math.sin(math.pi * cl(u * 4)), -.7 * v, .25 * v, 0)
    elif t > f.hood_down - 1.2:
        o['hood'] = (0, 0, fall(t, f.hood_down, 16.))
    # the guide that parts the two, and the arm that joins them
    join = [(f.arm1, w('func', 0) + .75), (f.arm2, f.back2 + .75)]
    o['sepA'], arm = (0, 0, 0), None
    for a, b in join:
        if a - .75 < t < b + .2:
            o['sepA'] = (0, 0, 12 * eio((t - a + .62) / .6) * (1 - eio((t - b + .42) / .5)))
            arm = (0, 0, fall(t, a, 9.) if t < b - .5 else 12 * eio((t - b + .5) / .55))
    if arm:
        o['arm'] = arm
    # the last conveyor
    x = 0.
    for a, b in ((f.d_out1, f.d_in1), (f.d_out2, f.d_in2)):
        if a <= t < b + .6:
            x = 15 * (cl((t - a) / .75) ** 2) * (1 - eio((t - b + .62) / .62)) if t < b else 0.
    o['beltD'] = (x, 0, 0)
    # carts
    for k in range(3):
        h = hop(t, w('data', 10) + .05 + .13 * k, .30) + hop(t, w('onto', 5) + .05, .35)
        if k == 2:
            s = t - f.ghost[1]
            h += fall(t, f.ghost[1], 0.) * .8 if s >= 0 else 0.
        h += hop(t, w('flip', 9 + 2 * 0) + .25 + .28 * k, .22)
        o['cart%d' % k] = (CX[k], CY, h)
    # the guess: two outlines race down the two conveyors and crash in the cart
    a, b = f.ghost
    if a <= t < f.ghost_end:
        u = lerp(6.4, END_U, cl((t - a) / (b - a)) ** 1.5)
        fade = 1.
        for k, c in enumerate((2, 3)):
            x, y, z, rx, ry, rz = place(2, c, u)
            v = eio((t - b) / .16) if t > b else 0.
            q = (CX[2] + (-.34, .36)[k], CY + (.12, -.14)[k], (1.75, 2.0)[k], (.30, -.42)[k], (.34, -.42)[k], (.5, -.35)[k])
            z += .9 * cl((u - 9.5) / 3.)
            m = tuple(lerp(g, h, v) for g, h in zip((x, y, z, rx, ry, rz), q))
            o['gh%d' % k] = (m[0], m[1], m[2] + .05 * math.sin(3.1 * (t - b)) * v, *m[3:])
        if t > b:
            for k in range(12):
                s, an = t - b, 2.4 * k
                v = 3.2 + .35 * (k * 7 % 5)
                if s < 2 * v / 9.8 + .1:
                    o['sp%d' % k] = (CX[2] + math.cos(an) * s * 1.9, CY + math.sin(an) * s * 1.6, 1.9 + v * s - 4.9 * s * s, 5 * s, 4 * s, 0)
    # a bar of light runs along what is being named
    runs = [(w('trap', 0), w('trap', 2) + .25, 2, 6.2, 11.), (w('trap', 3) - .05, w('trap', 5) + .1, 3, 6.2, 11.), (w('lift', 4), w('lift', 7) + .1, 3, 6.2, 11.),
            (w('why', 15), w('why', 17) - .05, 3, 6.3, 11.)]
    runs += [(w('onto', 6) + .05 + .05 * k, w('onto', 10) + .1, k, 11., 6.3) for k in range(3)]
    for n, (a, b, c, s0, s1) in enumerate(runs):
        if a <= t <= b:
            s = lerp(s0, s1, glide((t - a) / (b - a)))
            o['bar%d' % (c if n >= 4 else 3)] = (*P(xs(min(c, 2), c, s), s, .10), TH, 0, 0)
    # three points of light: each to a place of its own
    a = w('inj', 1) - .1
    u = cl((t - w('func', 8)) / (w('func', 12) + .1 - w('func', 8)))      # one way through both parts, one after the other
    if 0 < u < 1:
        s = lerp(.6, 11.2, glide(u))
        o['dot1'] = P(xs(1, 1, s), s, .75)
    for k in range(3):
        u = cl((t - a - .22 * k) / 1.7)
        if 0 < u < 1:
            s = lerp(.6, 11.2, glide(u))
            o['dot%d' % k] = P(xs(k, k, s), s, .75)
    # the red straps of the two that were joined
    if w('stuck', 0) <= t < w('func', 0) + .2:
        for k in range(2):
            o['red%d' % k] = o['bag%d' % k]
    # far behind: a second line, whole rounds
    for k in range(18):
        x = (k * 6. + 3. + (54. if k < 9 else -54.) * t / D * 2) % 54. - 27.
        o['far%d' % k] = (x, 19., 5.0 if k < 9 else 10.2)
    # light and turning
    p = {}
    B = lambda x: sum(min(x, b) - a for a, b in f.back if x > a)          # the conveyors run back while the suitcases ride back
    for k, n in zip('UABCD', (340, 346, 352, 346, 358)):
        p['spin' + k] = (n * math.pi * (t - 2 * B(t)) / (D - 2 * B(D)) + 1.5) % math.pi
    g = dict.fromkeys('UABCD', 0.)
    for n, k in enumerate('ABCD'):
        g[k] += up_down(t, w('data', 5) + .17 * n, w('data', 6) + .25, .15)
    g['C'] += up_down(t, w('trap', 0) + .1, w('trap', 5)) + .8 * up_down(t, w('lift', 2), e('lift') + .3)
    g['D'] += up_down(t, w('trap', 3), w('trap', 5) + .2)
    for n, k in enumerate('ABC'):
        g[k] += up_down(t, w('flip', 9) + .28 * n, w('flip', 12) + .5, .15) + up_down(t, w('onto2', 4) + .2 * n, w('onto2', 9) + .3, .15)
    # which of the two? the light goes from one to the other
    for n in range(4):
        a = w('who', 9) + .05 + .5 * n
        for k in ('U' if n % 2 == 0 else 'ABC'):
            g[k] += .9 * up_down(t, a, a + .36, .12)
    g['D'] += up_down(t, w('ask', 3) + .1, w('ask', 5) - .2, .15)
    g['U'] += up_down(t, w('rule', 2), w('why', 1))
    for k in 'CD':
        g[k] += up_down(t, w('why', 15), w('why', 20), .15)
    g['D'] += up_down(t, w('why', 20), e('why') + .4, .15)
    for k in 'ABCD':
        g[k] += .9 * up_down(t, w('onto', 9), e('onto') + .5)
    for k, v in g.items():
        p['glow' + k] = min(1.2, v)
    p['light'] = 1 - .55 * up_down(t, w('lift', 2) - .1, e('lift') + .25, .3)
    return {'objects': o, 'cam': f.cam(t), 'props': p}


SLOPE = {'o': list(P(0, 0, .42)), 'u': [1, 0, 0], 'v': [0, COS, SIN]}


def writing(T):
    w, e, D = T.at, T.end, T.D
    f = film(T)
    at = lambda x, s: dict(plane=SLOPE, pos=(x, -s), col='cream', chalk=True)
    cart = lambda k: {'o': [CX[k], CY - 1.0, 1.0], 'u': [1, 0, 0], 'v': [0, .5, .87]}
    out = [dict(stroke=[(-1.15, -.55), (1.15, .75)], a=w('but', 2), b=f.ghost_end, write=.3, w=.13, col='red', chalk=True,
                plane={'o': [CX[2], CY, 1.9], 'u': [1, 0, 0], 'v': [0, .45, .89]})]
    dive, back = w('who', 9) - .15, w('rule', 1) + .3                # the names of the two parts, in the place that fits each view
    for t0, t1, g, h in ((w('func', 1), dive, (-4.8, 3.6), (-4.65, 9.4)), (back, w('ondef', 0) - .7, (-5.0, 3.6), (-4.75, 9.4))):
        q = .35 if t0 == w('func', 1) else .18
        out += [dict(text='g', a=t0, b=t1, write=q, size=1.45, **at(*g)), dict(text='f', a=t0 + (.3 if q > .2 else 0), b=t1, write=q, size=1.45, **at(*h))]
    out += [dict(text=x, a=dive, b=back, screen=(112, y), size=170, col='cream') for x, y in (('g', 640), ('f', 1230))]
    # the questions that stay open: who is to blame, and what follows
    out += [dict(text='מי אשמה?', a=w('func', 2) + .1, b=w('func', 12) - .1, write=.5, screen=(540, 256), size=124, col='cream'),
            dict(text='חח"ע:', a=dive, b=w('rule', 2), write=.25, screen=(792, 262), size=112, col='cream'),
            dict(text='f∘g ⇒ ?', a=dive + .25, b=w('rule', 2), write=.4, screen=(405, 262), size=112, col='cream')]
    for i in range(3):                                     # one way from every place
        a = w('func', 4) + .12 * i
        line = [(xs(i, i, s), -s) for s in [.9 + .5 * k for k in range(21)]]
        out.append(dict(stroke=line, a=a, b=w('who', 0) - .1, write=.9, w=.13, seed=i + 1, plane=SLOPE, col='cream', chalk=True))
    out += [dict(text='f∘g', a=w('func', 12), b=dive, write=.4, size=.95, **at(4.84, 5.6)),
            dict(text='חח"ע', a=w('inj', 7), b=w('who', 0) - .1, write=.5, size=.9, **at(-4.95, 6.5)),
            dict(text='חח"ע', a=w('who', 7), b=dive + .0, write=.4, size=.9, **at(4.95, 6.9))]
    one = dict(text='חח"ע: f∘g ⇒ g', size=112, col='cream')
    out += [dict(a=w('rule', 2), b=e('why') + .25, write=1.1, screen=(540, 262), **one)]
    X = {'o': [CX[0], CY, 1.9], 'u': [1, 0, 0], 'v': [0, .45, .89]}
    out += [dict(stroke=[(-.85 * q, -.8), (.85 * q, .8)], a=w('why', 8) + .36 + .12 * (q < 0), b=f.back2, write=.14, w=.2, plane=X, col='red', chalk=True) for q in (1, -1)]
    out += [dict(text='על', a=w('ondef', 3), b=w('onto', 10), write=.4, screen=(540, 330), size=150, col='cream'),
            dict(text='על: f∘g ⇒ f', a=w('onto', 10), b=e('both'), write=.9, screen=(540, 262), size=112, col='cream'),
            dict(text='חח"ע: f,g ⇒ f∘g', a=w('both', 1), b=w('onto2', 10), write=1., screen=(540, 430), size=104, col='cream'),
            dict(text='על: f,g ⇒ f∘g', a=w('onto2', 1), b=w('ask', 5), write=.9, screen=(540, 262), size=112, col='cream'),
            dict(a=w('onto2', 10), b=w('ask', 5), write=.8, screen=(540, 430), **one)]
    return out


def sounds(T):
    w, D = T.at, T.D
    f = film(T)
    out = []
    for t, g, x, kind in f.H:
        out.append(dict(kind=kind, t=max(0., t - .01), gain=.30 * g, pan=max(-.5, min(.5, x * .5)), pitch=1.25 if kind == 'knock' else 1.))
        if kind == 'thump':
            out.append(dict(kind='clack', t=max(0., t), gain=.12 * g, pan=0))
    for i in range(3):
        for g in f.R[i]:
            if g[5] in ('land', 'go', 'run', 'back') and g[0] > 0 and g[1] - .1 > g[0]:
                out.append(dict(kind='slide', t=g[0], len=min(1.6, g[1] - g[0]), gain=.07, pan=(i - 1) * .3))
    for a in (f.d_out1, f.d_out2, f.d_in1 - .6, f.d_in2 - .6):
        out.append(dict(kind='slide', t=a, len=.6, gain=.16, pan=.4))
    out.append(dict(kind='air', t=f.hood_up, len=.8, gain=.12))
    for i in (x for x in writing(T) if x.get('write')):
        out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.08))
    return [s for s in out if s['t'] < D - .05]
