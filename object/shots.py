"""7.3: what moves when. x right, y away, z up (the wall is behind the ropes). Socks s1..s4 hang from the upper rope, notes n1..n4 from the
lower one; a sock or a note slides along its rope, sways on its peg or hops. The camera stands still in four places (front, low from the
left, from the right, from above) and moves between them. Every time is taken from the words (T.at / T.end), none is typed."""
import math

from object_kit.core import clamp, ease, go, hop, orbit, track

Z1, Z2, WY = 6.3, 2.55, .75
ROPE = {'s': Z1, 'n': Z2}
OFF = 5.9                                                  # where the fourth sock and its note wait, outside the frame on the right
HOME = {'s1': -2.0, 's2': 0.0, 's3': 2.0, 's4': OFF, 'n1': -2.0, 'n2': 0.0, 'n3': 2.0, 'n4': OFF}
PAIR = -0.85                                               # sock 2 hung against sock 1
BLUE_SIDE = .20                                            # sock 2 hung beside the blue sock
S3_SHIFT, S4_REST, N4_REST = 1.65, 3.35, 3.2
NAMES = list(HOME)


def moves(T):
    """name -> (start x, [(time, seconds, x)]); the same list makes the slide sounds."""
    w, e, D = T.at, T.end, T.D
    n2_to_1 = (w('same', 9) + .25, 1.15, -2.0)                      # on "פתקים": slides, lands on "רשימה"
    n3_in = (w('rule', 8) - .10, 1.25, -2.0)                       # lies on the double note on "גרב"
    n3_out = (w('why', 0) + .07, 1.05, 2.0)
    s2_pair = (w('eqv', 10), .95, PAIR)
    s2_blue, s2_back = (w('shared', 4) - .02, 1.1, BLUE_SIDE), (w('shared', 12), 1.1, PAIR)
    t0 = w('comments', 0) + .12                                    # in the pause after "בתגובות"
    home2 = (t0, .80, 0.0)
    shift3 = (w('comments', 1) - .50, .65, S3_SHIFT)
    in4 = w('comments', 3) - .13
    out4 = D - .42                                                 # the question is heard over four socks; they all go home in the last half second
    return {
        's2': (HOME['s2'], [s2_pair, s2_blue, s2_back, home2]),
        's3': (HOME['s3'], [shift3, (out4 + .02, .30, HOME['s3'])]),
        's4': (OFF, [(in4, .90, S4_REST), (out4, .33, OFF)]),
        'n2': (HOME['n2'], [n2_to_1, home2]),
        'n3': (HOME['n3'], [n3_in, n3_out, shift3, (out4 + .04, .30, HOME['n3'])]),
        'n4': (OFF, [(in4 + .08, .90, N4_REST), (out4 + .03, .33, OFF)]),
    }


def present(name, t, T):
    """s4 and n4 are in the pose only while they are in or near the frame; the rest of the time they wait where nobody looks."""
    if name not in ('s4', 'n4'):
        return True
    return T.at('comments', 3) - .45 <= t <= T.D - .06


def e_sign(T):
    return T.end('sign', -1) + .15


def swings(T):
    """name -> [(time, amplitude (rad), seconds)]: a gust or a bump that sets it swinging on its peg."""
    w, e = T.at, T.end
    s = {n: [] for n in NAMES}
    for i, n in enumerate(('s1', 's2', 's3')):
        s[n].append((.15 + .16 * i, .17, 1.45))                                  # the gust of the first second
        s['n' + n[1]].append((w('hook', 4) + .14 * i, .14, 1.25))                # and on "פתק" the notes
    for i, (a, n) in enumerate(zip((4.15, 4.95, 5.75), '123')):                  # "ברשימה נכתוב...": each sock and its note, one after the other
        s['s' + n].append((a, .13, 1.1))
        s['n' + n].append((a + .06, .12, 1.1))
    for n in ('n1', 'n2'):
        s[n] += [(w('blue', 11) + .05, .12, 1.1), (w('name', 1), .12, 1.1), (w('eqv', 7), .11, 1.0), (w('def', 8), .12, 1.1), (w('why', 9), .12, 1.1),
                 (w('gen', 11), .12, 1.1)]
    s['n3'] += [(w('blue', 11) + .5, .12, 1.1), (w('gen', 13), .12, 1.1), (w('each', 11) - .5, .12, 1.1)]
    for n in ('s1', 's2'):
        s[n].append((w('def', 6), .11, 1.1))
    s['s3'].append((w('each', 11) - .5, .12, 1.1))
    for i, n in enumerate(('s1', 's2', 's3')):
        s[n].append((w('rel', 13) + .10 * i, .11, 1.0))
    return s


def hops(T):
    """name -> [(time, height)]: a short jump, "this one" without an arrow."""
    w = T.at
    h = {n: [] for n in NAMES}
    for i, n in enumerate('123'):                                                # "שונות" and the knocks of the trap
        h['n' + n].append((w('ask', 9) + .12 * i, .09))
        h['n' + n].append((w('trap', 1) + .20 * i, .10))
    h['s1'] += [(w('but', 1), .12), (w('but', 3), .10), (w('same', 6), .12), (w('eqv', 3), .12), (w('why', 7) + .12, .12), (w('rel', 5), .12)]
    h['s2'] += [(w('but', 2), .12), (w('but', 3) + .12, .10), (w('same', 6) + .12, .12), (w('eqv', 3) + .14, .12), (w('why', 7) + .26, .12), (w('rel', 5) + .13, .12)]
    h['s3'] += [(w('blue', 1), .13), (w('each', 5), .13), (w('rel', 9), .13)]
    for i, n in enumerate(('s1', 's2', 's3')):
        h[n].append((w('each', 7) + .12 * i, .10))                               # "לכל גרב"
        h[n].append((w('gen', 4) + .12 * i, .10))                                # "כל דבר"
    h['n1'] += [(w('but', 7), .09), (w('cls', 2), .09), (w('sign', 5), .10)]
    h['n2'] += [(w('cls', 2) + .14, .09), (e_sign(T) + .0, .10)]
    h['n3'] += [(w('blue', 3), .10)]
    return {k: [x for x in v if x[1] > 0] for k, v in h.items()}


def lifts(T):
    """name -> [(time, seconds, angle)]: a note tilts away from the wall and lands again (rotation about the rope)."""
    w = T.at
    return {'n2': [(w('cls', 5) - .08, .75, -.42), (w('shared', 20) - .05, .90, -.42)]}


def _bump(t, a, d, amp):
    u = (t - a) / d
    return amp * math.sin(math.pi * clamp(u)) ** 2 if 0 < u < 1 else 0.


def _swing(t, a, amp, d):
    u = (t - a) / d
    return amp * math.sin(2 * math.pi * 1.6 * u) * (1 - u) ** 1.7 * min(1., u * 9) if 0 < u < 1 else 0.


_cache = {}


def plan(T):
    if id(T) not in _cache:
        mv = moves(T)
        _cache[id(T)] = (mv, swings(T), hops(T), lifts(T))
    return _cache[id(T)]


def pose_of(name, t, T, mv, sw, hp, lf):
    z0 = ROPE[name[0]]
    start, ms = mv.get(name, (HOME[name], []))
    x, _, _ = track(t, (start, 0., 0.), [(a, d, (q, 0., 0.), 0) for a, d, q in ms])
    x2, _, _ = track(t + .03, (start, 0., 0.), [(a, d, (q, 0., 0.), 0) for a, d, q in ms])
    vel = (x2 - x) / .03
    ry = .07 * max(-1.6, min(1.6, vel))                                          # dragged along: the foot trails behind
    ry += sum(_swing(t, a, amp, d) for a, amp, d in sw[name])
    z = z0
    for a, h in hp[name]:
        z += hop(t, a, .30, h)
        ry += _swing(t, a, .20 if name[0] == 's' else .10, .50)
    if abs(ry) < 1e-3:
        ry = 0.
    rx = sum(_bump(t, a, d, ang) for a, d, ang in lf.get(name, []))
    return (x, 0., z, rx, ry, 0.)


# the camera: centre (x, y, z), distance, degrees aside, degrees up
A = (-0.15, .30, 4.30, 21.0, 0.0, 1.5)             # front, the whole rope
B = (-0.90, .20, 2.90, 14.0, -30.0, -2.0)          # low, close, from the left: the notes of 1 and 2
C = (0.10, .20, 3.80, 15.5, 32.0, 0.0)             # close to the blue one, from the other side
D_ = (-0.20, .20, 3.30, 16.0, -12.0, 20.0)         # from above, diagonal: both ropes


def cam_params(t, T):
    w, e = T.at, T.end
    c = A
    for a, d, to in ((w('but', 0) - .35, 1.55, B), (e('same', -1) + .05, 1.40, C), (e('blue', 7) + 1.0, 1.4, A), (w('cls', 8) + .03, 1.25, D_),
                     (e('shared', -1) + .05, 1.45, A)):
        c = go(t, a, a + d, c, to)
    return c


def pose(t, T):
    mv, sw, hp, lf = plan(T)
    obj = {}
    for name in NAMES:
        if present(name, t, T):
            obj[name] = pose_of(name, t, T, mv, sw, hp, lf)
    c = cam_params(t, T)
    center = c[:3]
    return {'objects': obj, 'cam': {'loc': orbit(center, c[3], c[4], c[5]), 'to': center, 'lens': 50, 'fstop': 8, 'focus': center}, 'props': {}}


def cuts(T):
    return []


# ------------------------------------------------------------------ what is written
def wall(cx, z):
    return {'o': [cx, WY - .03, z], 'u': [1, 0, 0], 'v': [0, 0, 1]}


def note_plane(name):
    depth = {'n1': .10, 'n2': .26, 'n3': .44, 'n4': .10}[name]
    return {'o': [0, -(depth + .03), -.92], 'u': [1, 0, 0], 'v': [0, 0, 1], 'on': name}


BOT = -0.15, .68                       # the writing below the notes
TOP = -0.15, 8.30                      # the writing above the socks


def writing(T):
    w, e, D = T.at, T.end, T.D
    out = []
    # the header of frame 0, small above the question; written again at the end of the loop
    header = dict(text='מחלקת שקילות', size=.50, col='cream', plane=wall(-.15, 9.10), fade=.15)
    out += [dict(header, a=-1., b=w('trap', 0) - .25, write=0.), dict(header, a=D - .30, b=D + 1., write=.20)]
    bot = lambda dx=0.: wall(BOT[0] + dx, BOT[1])
    out.append(dict(text='3 רשימות', a=w('trap', 5), b=w('blue', 0) + .25, write=.8, size=.60, plane=bot(), col='cream'))
    t = w('same', 11) + .12
    out.append(dict(stroke=[(-1.15, .12), (1.15, .40)], a=t, b=w('blue', 0) + .25, write=.30, w=.075, plane=bot(), col='red', chalk=True, seed=3))
    out.append(dict(text='2 רשימות', a=w('blue', 11), b=w('name', 3), write=.85, size=.60, plane=bot(), col='cream'))
    out.append(dict(text='מחלקת שקילות', a=w('name', 3), b=e('cls', -1) - .08, write=1.35, size=.62, plane=wall(*TOP), col='cream'))
    # "שוות או זרות" grows word by word, from the right (widths in units of the size: 1.87, .87, 1.68, a space .24)
    S, sp = .55, .24
    right = .35 + 4.90 * S / 2
    cx_sh = right - .5 * 1.87 * S
    cx_or = right - 1.87 * S - sp * S - .5 * .87 * S
    cx_zr = right - 1.87 * S - sp * S - .87 * S - sp * S - .5 * 1.68 * S
    b = w('each', 0) + .05
    for text, i, cx in (('שוות', 5, cx_sh), ('או', 6, cx_or), ('זרות', 7, cx_zr)):
        out.append(dict(text=text, a=w('rule', i), b=b, write=.30, size=S, plane=wall(cx, BOT[1]), col='cream'))
    out.append(dict(text='שוות או זרות', a=w('gen', 0), b=w('sign', 6), write=.8, size=S, plane=wall(.35, BOT[1]), col='cream'))
    # the notation
    f1 = lambda: wall(-1.45, BOT[1])
    morph, gone = e_sign(T) + .10, D - .50
    out.append(dict(text='[1] = {1,2}', a=w('sign', 7), b=morph, write=.95, size=.50, plane=f1(), col='cream'))
    out.append(dict(text='[1] = [2] = {1,2}', a=morph, b=gone, write=.60, size=.50, plane=f1(), col='cream'))
    wr, wl, S2 = 2.27, 6.29, .55                       # widths (units of the size) of "= [a]" and of "כל השקולים ל-a", read from the font
    tot = (wr + wl + .24) * S2
    xr = TOP[0] + tot / 2 - wr * S2 / 2
    xl = TOP[0] - tot / 2 + wl * S2 / 2
    out.append(dict(text='= [a]', a=w('comments', 0), b=gone, write=.45, size=S2, plane=wall(xr, TOP[1]), col='cream'))
    out.append(dict(text='כל השקולים ל-a', a=w('comments', 0) + .45, b=gone, write=.75, size=S2, plane=wall(xl, TOP[1]), col='cream'))
    # the lists on the notes, "1 2" in the first two places and "3" in the third
    erase = morph
    out.append(dict(text='1 2', a=w('but', 10), b=w('same', 11) + .12, write=.8, size=.42, plane=note_plane('n1'), pos=(-.20, 0)))
    out.append(dict(text='1 2', a=w('same', 6), b=erase, write=.8, size=.42, plane=note_plane('n2'), pos=(-.20, 0)))
    out.append(dict(text='3', a=w('blue', 7), b=erase, write=.45, size=.42, plane=note_plane('n3'), pos=(.40, 0)))
    return out


def solids(T):
    return {}


# ------------------------------------------------------------------ sounds
def sounds(T):
    w, e, D = T.at, T.end, T.D
    mv, sw, hp, lf = plan(T)
    out = []
    for name, (start, ms) in mv.items():
        p = start
        for a, d, q in ms:
            if abs(q - p) > .05:
                pan = max(-.6, min(.6, (p + q) / 8))
                out.append(dict(kind='slide', t=a, len=d, gain=.22, pan=pan, pitch=1.0 if name[0] == 's' else 1.25))
                if name in ('n2', 'n3') and q == -2.0:
                    out.append(dict(kind='paper', t=a + d - .12, len=.30, gain=.30, pan=-.3))
                else:
                    out.append(dict(kind='knock', t=a + d - .05, gain=.10, pan=pan, pitch=1.7))
            p = q
    for name, v in hp.items():
        for a, h in v:
            out.append(dict(kind='knock', t=a + .3, gain=.14 if name[0] == 'n' else .12, pan=max(-.6, min(.6, HOME[name] / 4)), pitch=1.6 if name[0] == 's' else 1.9))
    for name, v in sw.items():
        for a, amp, d in v:
            out.append(dict(kind='air', t=a, len=min(d, 1.0), gain=.07, pan=max(-.5, min(.5, HOME[name] / 5))))
    for name, v in lf.items():
        for a, d, ang in v:
            out.append(dict(kind='paper', t=a + d * .85, len=.28, gain=.28, pan=-.3))
    for i in writing(T):
        if (i.get('text') or i.get('stroke')) and 0 < i['a'] < D - .4:
            out.append(dict(kind='pencil', t=i['a'], len=min(i.get('write', .4), 1.2), gain=.12))
    out.append(dict(kind='pencil', t=D - .30, len=.22, gain=.12))
    return [x for x in out if 0 <= x['t'] <= D - .05]
