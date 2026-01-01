"""8.2 domain, range, image. A stainless elevator panel with four round buttons (and a smooth place where a fifth would be), and three blue
name plates (Dan, Noa, Omer). A plate slides up the wall, taps a button, the button sinks and lights amber. The lit buttons ARE the image;
the whole panel is the range. Every time is taken from the words (T.at / T.end); x right, y away from the camera, z up."""
import math

from object_kit.core import clamp, ease, orbit, soft

PI2 = math.pi / 2
BX = {1: -1.12, 2: -.56, 3: 0., 4: .56, 5: 1.12}            # the buttons, left to right; 5 is the smooth place
BZ = 2.2                                                      # height of the buttons
FACE = -.20                                                   # y of a button face at rest
SINK = .10                                                    # how far a pressed button goes in
PLY, PLH, PLW = .08, .40, .54                                 # plate thickness, height, width
AMB, WHT = 1.0, .12                                           # lit = clear amber; the white pointing light only brightens a grey face
PLATES = ('pd', 'pn', 'po')                                   # Dan, Noa, Omer
ROW = {'pd': (-.9, -.04, 1.0), 'pn': (0., -.04, 1.0), 'po': (.9, -.04, 1.0)}
PARK = {'pd': (0., -.12, 1.44), 'pn': (0., -.12, 2.96), 'po': (.56, -.12, 1.44)}
WALL = {'o': [0, 0, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
PANEL = {'o': [0, -.07, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}


def snap(t):
    """The first frame that is at or after t, as a time: a cut falls exactly between two frames."""
    return math.ceil(t * 24 - 1e-6) / 24


def hov(k, yh=-.40, z=BZ):
    return BX[k], yh, z


# ------------------------------------------------------------------ the plates
def fly(segs, t0, t1, q, lift=0.):
    segs.append((t0, t1 - t0, q, lift))


def tap(segs, tc, k, yh=-.40, d1=.22, z=BZ, pushed=-.14):
    """The plate is in front of the button, goes in on tc, pushes it and comes back out. The button follows the plate's back."""
    x = BX[k]
    segs += [(tc - d1, d1, (x, pushed - .10, z), 0.), (tc, .10, (x, pushed, z), 0.), (tc + .10, .32, (x, -.40, z), 0.)]


def plate_y_in_tap(t, tc, yh=-.40, d1=.22, pushed=-.14):
    """The y of the plate in a tap (same easing as in track): the button sinks as far as the plate's back pushes it."""
    if t < tc - d1 or t > tc + .42:
        return None
    if t < tc:
        return yh + (pushed - .10 - yh) * ease((t - (tc - d1)) / d1)
    if t < tc + .10:
        return pushed - .10 + .10 * ease((t - tc) / .10)
    return pushed + (-.40 - pushed) * ease((t - tc - .10) / .32)


def at_path(t, start, segs):
    p = start
    for a, d, q, lift in segs:
        if t < a:
            break
        e = ease((t - a) / d)
        if t >= a + d:
            p = q
            continue
        x, y, z = (p[i] + (q[i] - p[i]) * e for i in range(3))
        return x, y - lift * math.sin(math.pi * e), z
    return p


def bump(t, a, d):
    u = (t - a) / d
    return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.


_cache = {}


def events(T):
    """Everything that happens, as lists: plate paths, taps, knocks (a parked plate hops towards its button), light on and off, light pulses."""
    if id(T) in _cache:
        return _cache[id(T)]
    w, e = T.at, T.end
    S = {n: [] for n in PLATES}
    taps = []                                                 # (time, button, y of the hover): where a plate pushes a button
    knocks = []                                               # (time, plate, button or None)
    pulses = []                                               # (button, time, seconds, amber amount) a lit button glows stronger
    whites = []                                               # (button, time, seconds, amount) a white light passes over it

    def press(n, tc, k, yh=-.40, d1=.22):
        tap(S[n], tc, k, yh, d1)
        taps.append((tc, k, yh, d1))
        pulses.append((k, tc + .02, .45, .55))

    # hook: Dan climbs the wall, taps 3 on "לחצו"
    fly(S['pd'], .45, 1.72, hov(3))
    press('pd', w('hook', 5), 3)
    fly(S['pd'], w('hook', 5) + .42, 2.95, PARK['pd'])
    # data: Dan again on his name, Noa taps 3 on "שלוש", Omer taps 4 on "ארבע"
    knocks.append((w('data', 3) + .02, 'pd', 3))
    fly(S['pn'], 5.40, 5.62, (0., -.32, 1.0))
    fly(S['pn'], 5.62, w('data', 10) - .22, hov(3))
    press('pn', w('data', 10), 3)
    fly(S['pn'], w('data', 10) + .42, 7.55, PARK['pn'])
    fly(S['po'], 6.80, w('data', 13) - .22, hov(4))
    press('po', w('data', 13), 4)
    fly(S['po'], w('data', 13) + .42, 8.55, PARK['po'])
    # func: each plate knocks its own button
    knocks += [(w('func', 0) + .30, 'pd', 3), (w('func', 0) + .56, 'pn', 3), (w('func', 0) + .82, 'po', 4)]
    # val: Dan, a light runs to 3, and on "ערך" 3 sinks again, brighter
    knocks.append((w('val', 3) + .02, 'pd', 3))
    whites.append((3, w('val', 3) + .30, .55, .8))
    knocks.append((w('val', 12) - .02, 'pd', 3))
    pulses.append((3, w('val', 12) + .02, .7, 1.0))
    # AB: on "השכנים" the plates knock one after the other, on "מאחת עד ארבע" a white light runs over the buttons
    knocks += [(w('AB', 7) + .05, 'pd', 3), (w('AB', 7) + .22, 'pn', 3), (w('AB', 7) + .39, 'po', 4)]
    whites += [(k, w('AB', 11) + .20 * (k - 1), .42, .9) for k in (1, 2, 3, 4)]
    # arrow: on "שכן" the plates lift, on "כפתור" the light runs over the buttons again
    knocks += [(w('arrow', 7) + .02 + .14 * i, n, None) for i, n in enumerate(PLATES)]
    whites += [(k, w('arrow', 9) + .02 + .16 * (k - 1), .40, .8) for k in (1, 2, 3, 4)]
    # but: the unlit buttons light white for a moment (they were never pressed)
    whites += [(1, w('but', 2) + .02, .5, .8), (2, w('but', 3) + .02, .5, .8)]
    # before: "why are they in B?" light on 1 and 2; "the board": all four; "before": the lights go out, the plates go home
    whites += [(1, w('before', 1) + .02, .5, .8), (2, w('before', 1) + .22, .5, .8)]
    whites += [(k, w('before', 9) + .05 + .12 * (k - 1), .5, .8) for k in (1, 2, 3, 4)]
    off1 = w('before', 13) + .04
    fly(S['pd'], off1 + .10, off1 + 1.05, ROW['pd'], .10)
    fly(S['pn'], off1 + .30, off1 + 1.30, ROW['pn'], .50)
    fly(S['po'], off1 + .50, off1 + 1.50, ROW['po'], .10)
    # range: the light runs over the whole board on "כל הערכים"
    whites += [(k, w('range', 3) + .05 + .13 * (k - 1), .5, .8) for k in (1, 2, 3, 4)]
    # image: the plates climb again, 3, 3, 4, one after the other, quickly
    tdan, tnoa, tom = w('image', 1) + .04, 55.45, 55.75
    fly(S['pd'], 52.95, tdan - .22, hov(3))
    press('pd', tdan, 3)
    fly(S['pd'], tdan + .42, 55.25, PARK['pd'])
    fly(S['pn'], 53.25, 54.20, (0., -.55, 1.30))
    fly(S['pn'], 54.85, tnoa - .32, hov(3, -.55))
    press('pn', tnoa, 3, -.55, .32)
    fly(S['pn'], tnoa + .42, 56.45, PARK['pn'])
    fly(S['po'], 53.55, tom - .22, hov(4))
    press('po', tom, 4)
    fly(S['po'], tom + .42, 56.80, PARK['po'])
    # rule: the light covers the whole board, then only 3 and 4, and on "בפועל" both sink again
    whites += [(k, w('rule', 5) + .02 + .12 * (k - 1), .45, .8) for k in (1, 2, 3, 4)]
    whites += [(3, w('rule', 6) + .0, .5, .9), (4, w('rule', 6) + .12, .5, .9)]
    knocks += [(w('rule', 11) + .0, None, 3), (w('rule', 11) + .0, None, 4)]
    pulses += [(3, w('rule', 11) + .02, .6, 1.0), (4, w('rule', 11) + .02, .6, 1.0)]
    # ans: on "שלוש" and "ארבע" each button glows stronger
    knocks += [(w('ans', 6) - .04, None, 3), (w('ans', 7) - .04, None, 4)]
    pulses += [(3, w('ans', 6) + .0, .7, 1.1), (4, w('ans', 7) + .0, .7, 1.1)]
    # five: Omer climbs to where 5 would be, taps the smooth metal twice, nothing sinks, he goes back to 4
    fly(S['po'], w('five', 1), w('five', 9) - .45, hov(5, -.40), .45)
    tk = w('five', 9) + .16
    S['po'] += [(tk - .22, .22, (BX[5], -.20, BZ), 0.), (tk, .10, (BX[5], -.10, BZ), 0.), (tk + .10, .20, (BX[5], -.40, BZ), 0.),
                (tk + .40, .16, (BX[5], -.20, BZ), 0.), (tk + .56, .10, (BX[5], -.10, BZ), 0.), (tk + .66, .20, (BX[5], -.40, BZ), 0.)]
    fly(S['po'], tk + .95, tk + 1.85, PARK['po'], .45)
    # inc: white light on 1 and 2 on "אחת ושתיים"
    whites += [(1, w('inc', 10) + .0, .55, .9), (2, w('inc', 11) + .0, .55, .9)]
    # dom: on "השכנים" the plates knock; yaad: the light runs over the whole board
    knocks += [(w('dom', 1) + .02, 'pd', 3), (w('dom', 1) + .20, 'pn', 3), (w('dom', 1) + .38, 'po', 4)]
    whites += [(k, w('yaad', 1) + .02 + .14 * (k - 1), .5, .8) for k in (1, 2, 3, 4)]
    # ask: the lift arrives, the lights go out, the plates come down next to 1 and stop without pressing, then home
    off2 = w('ask', 0) + .12
    fly(S['pd'], w('ask', 4) - .15, 94.85, (BX[1], -.12, 1.44), 0.)
    fly(S['pn'], w('ask', 4) - .15, 94.85, (BX[1], -.12, 2.96), 0.)
    fly(S['po'], w('ask', 4) - .15, 94.85, (BX[2], -.12, 1.44), 0.)
    fly(S['pd'], 95.70, T.D - .15, ROW['pd'], .10)
    fly(S['pn'], 95.70, T.D - .15, ROW['pn'], .50)
    fly(S['po'], 95.70, T.D - .15, ROW['po'], .12)
    on = {3: [(w('hook', 5) + .04, off1), (tdan + .04, off2)], 4: [(w('data', 13) + .04, off1), (tom + .04, off2)]}
    # the order of the segments of each plate must be in time
    for n, segs in S.items():
        for (a, d, q, l), (b, d2, q2, l2) in zip(segs, segs[1:]):
            if b < a + d - 1e-6:
                raise ValueError(f'{n}: a move at {b:.2f} starts before the one at {a:.2f} ends ({a + d:.2f})')
    out = dict(S=S, taps=taps, knocks=knocks, pulses=pulses, whites=whites, on=on, off1=off1, off2=off2)
    _cache[id(T)] = out
    return out


def lit(k, t, on):
    """1 while the button is lit (a short rise and fall, like a lamp)."""
    return max([clamp((t - a) / .07) * clamp((b - t) / .07) for a, b in on.get(k, [])] + [0.])


def button_dip(k, t, E):
    d = 0.
    for tc, kk, yh, d1 in E['taps']:
        if kk == k:
            y = plate_y_in_tap(t, tc, yh, d1)
            if y is not None:
                d = max(d, y + .24)
    for tk, n, kk in E['knocks']:
        if kk == k:
            d = max(d, .07 * bump(t, tk, .24))
    return max(0., min(SINK, d))


def pulse(t, a, dur):
    u = (t - a) / dur
    return math.sin(math.pi * clamp(u)) if 0 < u < 1 else 0.


# ------------------------------------------------------------------ the camera
# (x, z of the point it looks at, distance, degrees to the side, degrees up)
W1 = (0., 1.85, 9.0, 4., 3.)
C_FUNC = (-.25, 1.95, 6.9, -11., 5.)
C_VAL = (-.1, 1.75, 5.4, 15., 6.)
C_VAL2 = (-.05, 1.8, 5.1, 10., 5.)
C_AB = (0., 2.45, 8.2, -7., 6.)
C_AB2 = (0., 2.45, 7.9, -3., 5.)
C_TRAP = (0., 2.40, 7.6, 0., 2.)
C_TRAP2 = (0., 2.45, 7.3, 2., 2.)
C_BUT0 = (-.1, 2.4, 7.3, 13., -17.)
C_BUT1 = (.1, 2.25, 6.9, 6., -3.)
C_WIDE = (0., 2.2, 8.9, -13., 9.)
C_WIDE2 = (0., 2.25, 8.0, -6., 7.)
C_IMG = (.1, 2.1, 7.4, 30., 12.)
C_IMG2 = (.1, 2.1, 7.0, 19., 9.)
C_ANS = (.2, 2.35, 6.9, 2., 2.)
C_ANS2 = (.2, 2.35, 6.5, 1., 1.5)
C_FIVE = (.75, 1.95, 5.3, -16., 8.)
C_FIVE2 = (.7, 1.95, 5.0, -13., 7.)
W3 = (0., 2.0, 8.6, -6., 4.)
W3b = (0., 1.95, 8.8, -2., 3.5)


def camsegs(T):
    w = T.at
    c = lambda line, i=0, off=0.: snap(w(line, i) + off)
    return [(0., 11.4, W1, W1, soft),
            (11.4, 12.7, W1, C_FUNC, ease),
            (12.7, 13.8, C_FUNC, C_VAL, ease),
            (13.8, 18.7, C_VAL, C_VAL2, soft),
            (18.7, 19.9, C_VAL2, C_AB, ease),
            (19.9, 30.4, C_AB, C_AB2, soft),
            (30.4, 31.5, C_AB2, C_TRAP, ease),
            (31.5, c('but', 2), C_TRAP, C_TRAP2, soft),
            (c('but', 2), 39.6, C_BUT0, C_BUT0, soft),                    # cut: the low angle
            (39.6, c('before', 9), C_BUT0, C_BUT1, soft),
            (c('before', 9), c('image', 0), C_WIDE, C_WIDE2, soft),        # cut: wide
            (c('image', 0), c('ans', 0), C_IMG, C_IMG2, soft),             # cut: diagonal
            (c('ans', 0), c('five', 9), C_ANS, C_ANS2, soft),              # cut: close, nearly front
            (c('five', 9), 75.4, C_FIVE, C_FIVE2, soft),                   # cut: the top right
            (75.4, 77.2, C_FIVE2, W3, ease),
            (77.2, 91.2, W3, W3b, soft),
            (91.2, 96.0, W3b, W1, ease),
            (96.0, 1e9, W1, W1, soft)]


def cam_of(t, T):
    for a, b, p, q, f in camsegs(T):
        if t < b:
            u = f(clamp((t - a) / (b - a)))
            return tuple(x + (y - x) * u for x, y in zip(p, q))
    return W1


def cuts(T):
    w = T.at
    return [snap(w('but', 2)), snap(w('before', 9)), snap(w('image', 0)), snap(w('ans', 0)), snap(w('five', 9))]


def pose(t, T):
    E = events(T)
    obj = {}
    for n in PLATES:
        x, y, z = at_path(t, ROW[n], E['S'][n])
        for tk, nn, kk in E['knocks']:
            if nn == n:
                z += (-.11 if n == 'pn' else .11) * bump(t, tk, .26) * (1 if kk else .7)
        obj[n] = (x, y, z, PI2, 0., 0.)
    for k in (1, 2, 3, 4):
        obj[f'b{k}'] = (BX[k], -.06 + button_dip(k, t, E), BZ, PI2, 0., 0.)
    props = {}
    for k in (1, 2, 3, 4):
        a = lit(k, t, E['on'])
        if a:
            a += .4 * sum(amp * pulse(t, s, d) for kk, s, d, amp in E['pulses'] if kk == k)
        props[f'a{k}'] = round(a * AMB, 3)
        props[f'w{k}'] = round(min(1., sum(amp * pulse(t, s, d) for kk, s, d, amp in E['whites'] if kk == k)) * WHT, 3)
    tx, tz, r, az, el = cam_of(t, T)
    return {'objects': obj, 'cam': {'loc': orbit((tx, 0., tz), r, az, el), 'to': (tx, 0., tz), 'lens': 50, 'fstop': 6.3, 'focus': (0., -.1, 2.2)},
            'props': props}


# ------------------------------------------------------------------ the chalk
def loop(x0, x1, z0, z1, r=.2):
    """A rounded loop, drawn from the left side, a little overlap at the end."""
    pts = []
    zm = (z0 + z1) / 2
    pts += [(x0, zm), (x0, z1 - r)]
    for a in (0, 30, 60, 90):
        pts.append((x0 + r - r * math.cos(math.radians(a)), z1 - r + r * math.sin(math.radians(a))))
    pts += [(x1 - r, z1)]
    for a in (0, 30, 60, 90):
        pts.append((x1 - r + r * math.sin(math.radians(a)), z1 - r + r * math.cos(math.radians(a))))
    pts += [(x1, z0 + r)]
    for a in (0, 30, 60, 90):
        pts.append((x1 - r + r * math.cos(math.radians(a)), z0 + r - r * math.sin(math.radians(a))))
    pts += [(x0 + r, z0)]
    for a in (0, 30, 60, 90):
        pts.append((x0 + r - r * math.sin(math.radians(a)), z0 + r - r * math.cos(math.radians(a))))
    pts += [(x0, zm), (x0, zm + .15)]
    return pts


def writing(T):
    w, e = T.at, T.end
    ch = dict(col='cream', plane=WALL)
    out = []
    # AB: the three letters, f above, A at the left, B at the right
    out.append(dict(text='f', a=w('AB', 5), b=w('trap', 0) - .1, pos=(0., 3.98), size=.46, write=.25, **ch))
    out.append(dict(text='A', a=w('AB', 8), b=w('trap', 0) - .1, pos=(-1.0, 3.55), size=.46, write=.25, **ch))
    out.append(dict(text='B', a=w('AB', 14), b=w('trap', 0) - .1, pos=(1.0, 3.55), size=.46, write=.25, **ch))
    # arrow: the chalk arrow from A to B under f
    a0 = w('arrow', 2)
    out.append(dict(stroke=[(-.66, 3.72), (.62, 3.72), (.50, 3.83), (.64, 3.72), (.50, 3.61)], w=.028, a=a0, b=w('trap', 0) - .1, write=.75, chalk=True, col='cream', plane=WALL))
    # trap: the loop around all four buttons, and the set; the red line comes on "לא נקבל"
    out.append(dict(stroke=loop(-1.42, .86, 1.80, 2.60), w=.03, a=w('trap', 3), b=w('but', 7) + .05, write=.8, chalk=True, col='cream', plane=PANEL))
    out.append(dict(text='{1,2,3,4}', a=w('trap', 8), b=w('before', 1), pos=(0., 3.78), size=.5, write=.5, **ch))
    out.append(dict(stroke=[(-1.02, 3.72), (1.02, 4.16)], w=.032, a=w('but', 7), b=w('before', 1), write=.28, chalk=True, col='red', plane=WALL))
    # before / range: B over the lit board, then "טווח B" (stays to the end of the rule)
    out.append(dict(text='B', a=w('before', 9), b=w('range', 8), pos=(0., 3.78), size=.55, write=.2, **ch))
    out.append(dict(text='טווח B', a=w('range', 8), b=e('rule') + .3, pos=(0., 3.78), size=.46, write=.5, **ch))
    # image: the loop around 3 and 4, and the word "תמונה" beside it (dark ink on the steel); it goes before Omer's plate comes to the empty place
    out.append(dict(stroke=loop(-.34, .84, 1.82, 2.58), w=.03, a=w('image', 4), b=w('ask', 0) - .50, write=.6, chalk=True, col='cream', plane=PANEL))
    out.append(dict(text='תמונה', a=w('image', 4) + .2, b=w('five', 0), pos=(1.19, 1.98), size=.18, write=.5, col='ink', plane=PANEL))
    # ans: the answer; inc: the inclusion, and "טווח", "תמונה" again
    out.append(dict(text='Im(f)={3,4}', a=w('ans', 3), b=w('five', 9), pos=(0., 3.78), size=.33, write=.55, **ch))
    out.append(dict(text='טווח', a=w('inc', 3), b=w('yaad', 0), pos=(1.19, 2.50), size=.19, write=.45, col='ink', plane=PANEL))
    out.append(dict(text='תמונה', a=w('inc', 3) + .1, b=w('yaad', 0), pos=(1.19, 1.98), size=.18, write=.45, col='ink', plane=PANEL))
    out.append(dict(text='Im(f)⊆B', a=w('inc', 5), b=w('yaad', 0), pos=(0., 3.78), size=.42, write=.55, **ch))
    # dom: "תחום" beside the plates; yaad: "טווח = יעד" in the top zone, "יעד" written on its word
    out.append(dict(text='תחום', a=w('dom', 8), b=w('ask', 0) - .50, pos=(-.74, 1.38), size=.30, write=.5, **ch))
    out.append(dict(text='טווח', a=w('yaad', 0), b=w('ask', 0) - .50, pos=(.66, 3.78), size=.46, write=.4, **ch))
    out.append(dict(text='=', a=w('yaad', 2), b=w('ask', 0) - .50, pos=(0., 3.78), size=.46, write=.15, **ch))
    out.append(dict(text='יעד', a=w('yaad', 3), b=w('ask', 0) - .50, pos=(-.66, 3.78), size=.46, write=.35, **ch))
    return out


def solids(T):
    return {}


# ------------------------------------------------------------------ sounds
def sounds(T):
    E = events(T)
    out = []
    pan = lambda x: max(-.6, min(.6, x / 2.5))
    for n, segs in E['S'].items():
        p = ROW[n]
        for a, d, q, lift in segs:
            if d > .30 and math.dist(p, q) > .35:
                out.append(dict(kind='slide', t=a, len=d, gain=.16, pan=pan(q[0])))
            p = q
    for tc, k, yh, d1 in E['taps']:
        out.append(dict(kind='click', t=tc + .02, gain=.30, pan=pan(BX[k]), pitch=.62))
        out.append(dict(kind='tick', t=tc, gain=.14, pan=pan(BX[k]), pitch=.8))
    for tk, n, k in E['knocks']:
        if k:
            out.append(dict(kind='click', t=tk + .04, gain=.18, pan=pan(BX[k]), pitch=.55))
        if n:
            out.append(dict(kind='tick', t=tk + .02, gain=.12, pan=pan(BX[k] if k else 0), pitch=.9))
    for k, a in ((3, E['off1']), (4, E['off1']), (3, E['off2']), (4, E['off2'])):
        out.append(dict(kind='click', t=a, gain=.14, pan=pan(BX[k]), pitch=.5))
    tk = T.at('five', 9) + .16
    out += [dict(kind='clack', t=tk, gain=.20, pan=.3, pitch=.8), dict(kind='clack', t=tk + .56, gain=.20, pan=.3, pitch=.8)]
    out.append(dict(kind='coin', t=T.at('ask', 0) + .0, len=1.8, gain=.20, pan=0., pitch=1.0))        # the lift arrives
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=min(i['write'], .6), gain=.10))
    out.append(dict(kind='pencil', t=T.D - .55, len=.35, gain=.10))
    return out
