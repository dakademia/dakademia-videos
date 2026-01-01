"""7.11 Hasse diagram: a wooden marble run. The board is the diagram: a cup per number, a groove strip per line, the marble finds its way down.
The motion is the proof: without the straight strip 12-2 the marble still arrives, without 4-2 it is stuck.
Every time is taken from the words (T.at / T.end), never typed in as a number of seconds of the narration."""
import math

from object_kit.core import clamp, ease, go, hop, orbit

# ---------------------------------------------------------------- the board (the same numbers as in scene.py)
TH = math.radians(65)
BC = (0., 1.16, 2.34)
CUPS = {'1': (0, -1.72), '2': (-1.2, -.67), '3': (1.2, -.67), '4': (-1.32, .70), '6': (1.32, .70), '12': (0, 1.73)}
RING = {'12': (0, 1), '4': (-1, 0), '6': (1, 0), '2': (-1, 0), '3': (1, 0), '1': (.7, -.7)}
FLOOR = (.005, .10, .20)
SEVEN = (('1', '2'), ('1', '3'), ('2', '4'), ('2', '6'), ('3', '6'), ('4', '12'), ('6', '12'))
SHORT = (('1', '4', 1), ('1', '6', 1), ('1', '12', 1), ('2', '12', 2), ('3', '12', 2))
END = .32
BLUE = 's2_12'
OUT4 = ('s3_12', 's1_12', 's1_6', 's1_4')                # the shortcuts that leave at "cut" (the blue one left earlier)
S, C = math.sin(TH), math.cos(TH)
WALL_Y = 2.29


def W(u, v, n=0.):
    return BC[0] + u, BC[1] + v * C - n * S, BC[2] + v * S + n * C


NORM = (0., -S, C)
EDGES = {}
for _a, _b in SEVEN:
    EDGES['s%s_%s' % (_a, _b)] = (_a, _b, 0)
for _a, _b, _f in SHORT:
    EDGES['s%s_%s' % (_a, _b)] = (_a, _b, _f)


def edge(a, b):
    """(name, floor, from-cup is the lower number?) of the strip between two cups."""
    for n, (x, y, f) in EDGES.items():
        if {x, y} == {a, b}:
            return n, f
    raise KeyError((a, b))


def geom(name):
    a, b, f = EDGES[name]
    (u0, v0), (u1, v1) = CUPS[a], CUPS[b]
    d = math.hypot(u1 - u0, v1 - v0)
    du, dv = (u1 - u0) / d, (v1 - v0) / d
    return (u0 + du * END, v0 + dv * END), math.atan2(dv, du), d - 2 * END, f


# ---------------------------------------------------------------- rotations
def _mx(a):
    c, s = math.cos(a), math.sin(a)
    return ((1, 0, 0), (0, c, -s), (0, s, c))


def _my(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))


def _mz(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def _mm(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def rot(a, phi, al):
    """tilt a about x, turn phi in the object's own plane, hinge al about its own y axis (lifts the far end)."""
    return _mm(_mm(_mx(a), _mz(phi)), _my(-al))


def euler(R):
    ry = math.asin(max(-1., min(1., -R[2][0])))
    return math.atan2(R[2][1], R[2][2]), ry, math.atan2(R[1][0], R[0][0])


def up(st):
    R = rot(*st[3:])
    return R[0][2], R[1][2], R[2][2]


# ---------------------------------------------------------------- the things that are handled: (x, y, z, tilt, turn, hinge)
def board_strip(name, lift=0., al=0.):
    (u, v), phi, L, f = geom(name)
    return (*W(u, v, FLOOR[f] + lift), TH, phi, al)


def ring_pos(n):
    (u, v), (du, dv) = CUPS[n], RING[n]
    k = .48 / math.hypot(du, dv)
    return u + du * k, v + dv * k


def board_ring(n, lift=0.):
    return (*W(*ring_pos(n), lift), TH, 0., 0.)


STRIP_T = {'s2_12': (1.52, .02, -.87), 's3_12': (1.35, -.03, -1.11), 's1_12': (1.48, .025, -1.35), 's1_6': (1.30, .03, -1.59), 's1_4': (1.45, -.02, -1.83), 's2_4': (1.40, .015, -2.07)}      # where the right end of the strip lies
RING_T = {'12': (-1.4, -2.55), '4': (-.9, -2.60), '6': (-.4, -2.55), '2': (.1, -2.60), '3': (.6, -2.55), '1': (1.1, -2.60)}


def table_strip(name):
    xe, psi, y = STRIP_T[name]
    L = geom(name)[2]
    return (xe - L * math.cos(psi), y - L * math.sin(psi), .004, 0., psi, 0.)


def table_ring(n):
    x, y = RING_T[n]
    return (x, y, .003, 0., 0., 0.)


def trk(t, start, moves):
    """A thing carried by hand: moves = [(time, seconds, state, {arc, rd}), ...]; arc = hump in z, rd = share of the move that keeps the old turn."""
    p, free = tuple(start), -1e9
    for m in moves:
        a, d, q = m[:3]
        kw = m[3] if len(m) > 3 else {}
        if a < free - 1e-6:
            raise ValueError(f'the move at {a:.2f} s starts before the last one ended at {free:.2f} s')
        free = a + d
        if t >= a:
            u = clamp((t - a) / d)
            e = ease(u)
            rd = kw.get('rd', 0.)
            ro = ease(clamp((u - rd) / (1 - rd)))
            pos = [p[i] + (q[i] - p[i]) * e for i in range(3)]
            pos[2] += kw.get('arc', 0.) * math.sin(math.pi * e)
            p = (*pos, *[p[i] + (q[i] - p[i]) * ro for i in (3, 4, 5)])
    return p


# ---------------------------------------------------------------- marbles
MR = .15


def rest(n, k=0.):
    u, v = CUPS[n]
    return W(u, v - .14, .24 + k)


def leg(a, b):
    """The way of a marble from the hollow of cup a to the hollow of cup b along their strip."""
    _, f = edge(a, b)
    (u0, v0), (u1, v1) = CUPS[a], CUPS[b]
    d = math.hypot(u1 - u0, v1 - v0)
    du, dv = (u1 - u0) / d, (v1 - v0) / d
    n = FLOOR[f] + .213
    return [rest(a), W(u0 + du * .42, v0 + dv * .42, n), W(u1 - du * .42, v1 - dv * .42, n), rest(b)]


def length(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


def along(pts, u):
    """the point at fraction u of the length of a polyline."""
    tot, want = length(pts), clamp(u) * length(pts)
    for p, q in zip(pts, pts[1:]):
        d = math.dist(p, q)
        if want <= d + 1e-9:
            return tuple(a + (b - a) * (want / d if d else 0) for a, b in zip(p, q))
        want -= d
    return tuple(pts[-1])


EXIT = [W(0, -2.05, .20), W(0, -2.50, .15), (-.4, -.13, .15), (-3.3, -.15, .15), (-4.8, -1.2, .15)]       # off the bottom of the board, over the table, out of the picture


def speed_dur(pts, v=2.6):
    return max(.45, length(pts) / v)


def marble_pos(t, segs, start=None):
    """segs: ('drop', t0, t1, from, to) | ('leg', t0, t1, pts, mode) | ('hide', t0, t0). Before the first one the marble is `start` (or not there)."""
    pos = start
    for s in segs:
        k, a, b = s[:3]
        if t < a:
            break
        u = clamp((t - a) / (b - a)) if b > a else 1.
        if k == 'hide':
            pos = None
        elif k == 'drop':
            e = u * u
            pos = tuple(p + (q - p) * e for p, q in zip(s[3], s[4]))
        else:
            pos = along(s[3], u ** 1.3 if s[4] == 'acc' else u)
    return pos


def drop(t_land, n='12', dur=.5, h=.8, dx=3.2):
    q = rest(n)
    return ('drop', t_land - dur, t_land, (q[0] + dx, q[1], q[2] + h), q)


def route(t0, cups, mode='acc', gap=.07, v=2.6):
    """Legs from cup to cup, one after the other. -> (segments, end time, [(arrival, cup)])."""
    segs, t, land = [], t0, []
    for a, b in zip(cups, cups[1:]):
        pts = leg(a, b)
        d = speed_dur(pts, v)
        segs.append(('leg', t, t + d, pts, mode))
        land.append((t + d, b))
        t += d + gap
    return segs, t - gap, land


def leave(t0, cups, v=2.6, gap=.07):
    """Down the strips from the first cup of `cups`, off the bottom of the board and out of the picture."""
    segs, t, land = route(t0, cups, 'acc', gap, v)
    t += gap
    pts = [rest(cups[-1])] + EXIT
    d = speed_dur(pts, 3.4) + .1
    segs.append(('leg', t, t + d, pts, 'acc'))
    segs.append(('hide', t + d, t + d))
    return segs, t + d, land


def shake(t, ev):
    """Tremble of a marble: ev = [(time, strength)]. -> a shift along the normal of the board and sideways."""
    dn = du = 0.
    for a, k in ev:
        x = t - a
        if 0 < x < .5:
            f = math.exp(-x / .09) * math.sin(2 * math.pi * 17 * x) * k
            dn += f * .03
            du += f * .018
    return du, dn


# ---------------------------------------------------------------- the story, from the words
_cache = {}


def story(T):
    if id(T) in _cache:
        return _cache[id(T)]
    w, e, D = T.at, T.end, T.D
    S_ = {}                                               # name -> (start state, [moves])
    hops, shakes, M = [], {}, {}                          # hops: (name, time, height); marbles: name -> (start position or None, segments)
    sounds = []                                           # (kind, time, gain, pan, len)
    chalk = []

    def snd(kind, t, gain=.3, pan=0., ln=None, pitch=None):
        d = dict(kind=kind, t=t, gain=gain, pan=pan)
        if ln:
            d['len'] = ln
        if pitch:
            d['pitch'] = pitch
        sounds.append(d)

    pan = lambda x: max(-.6, min(.6, x / 3.))
    # ---- everything starts on the board
    for n in EDGES:
        S_[n] = (board_strip(n), [])
    for n in CUPS:
        S_['r' + n] = (board_ring(n), [])
    cup_hops = []

    def knock_cup(n, t, h=.11):
        hops.append(('c' + n, t, h))
        snd('knock', t + .14, .26, pan(CUPS[n][0]), pitch=1.5)

    def hop_strip(n, t, h=.09, d=.24):
        hops.append((n, t, h))
        snd('clack', t + .13, .17, pan(board_strip(n)[0]), pitch=1.2)

    # ---- 1. the hook: the blue strip knocks twice on the cup of 12, the marble trembles
    hk = [.20, .66]
    hinge = [(a, .24, .16) for a in hk]
    for a in hk:
        snd('knock', a + .12, .34, 0., pitch=1.1)
    shakes.setdefault('m0', []).extend([(a + .12, 1.) for a in hk])

    # ---- 2. who: the list of the divisors is written; each cup hops when its number appears (see chalk below)
    A_t, A_wr = w('who', 3) + .05, 1.7
    A_frac = {'1': 3.14 - .44, '2': 4.01 - .44, '3': 4.88 - .44, '4': 5.75 - .44, '6': 6.62 - .44, '12': 7.74 - .44}   # right end of the number, in width of the string at size 1
    A_tot = 8.30
    for n in CUPS:
        knock_cup(n, A_t + A_wr * A_frac[n] / A_tot - .04, .13)

    # ---- 3. pair: a wave over the twelve strips, then the marble 12 6 3 1
    wave = sorted(EDGES, key=lambda n: (geom(n)[0][1]))
    for i, n in enumerate(wave):
        hop_strip(n, w('pair', 4) + .09 * i, .10)
    s0, end0, land = leave(w('pair', 8), ['12', '6', '3', '1'])
    M['m0'] = (rest('12'), s0)
    for t, n in land:
        snd('knock', t, .30, pan(CUPS[n][0]), pitch=1.3)
    # the next marble drops onto 12
    t_m1 = end0 - 1.0
    land1 = w('trap', 0) - .15
    m1 = [drop(land1)]
    snd('knock', land1, .34, 0., pitch=1.3)
    # ---- 4. trap: the marble races along the blue strip, straight from 12 to 2
    # the line of the strip runs from 12 (0, 1.73) to 2 (-1.2, -.67)
    d12 = (-1.2 / 2.683, -2.4 / 2.683)
    pts = [rest('12'), W(0 + d12[0] * .42, 1.73 + d12[1] * .42, FLOOR[2] + .213), W(-1.2 - d12[0] * .42, -.67 - d12[1] * .42, FLOOR[2] + .213), rest('2')]
    t_dash = w('trap', 6)
    d_dash = .62
    m1.append(('leg', t_dash, t_dash + d_dash, pts, 'acc'))
    snd('slide', t_dash, .10, -.2, ln=d_dash)
    snd('knock', t_dash + d_dash, .42, -.3, pitch=1.2)
    # ---- 5. but: the marble goes on (2 to 1, off the board), the blue strip slides to the table, a new marble goes 12, 4, 2
    seg, end1, land = leave(w('but', 0) + .45, ['2', '1'])
    m1 += seg
    M['m1'] = (None, m1)
    for t, n in land:
        snd('knock', t, .26, pan(CUPS[n][0]), pitch=1.3)
    tb = w('but', 2)
    S_[BLUE][1].extend([(tb - .28, .30, board_strip(BLUE, .36)), (tb + .03, .80, table_strip(BLUE), {'rd': .35, 'arc': .0})])
    snd('slide', tb, .20, -.1, ln=.8)
    snd('thump', tb + .83, .26, 0., pitch=1.2)
    land2 = w('but', 3) - .46
    segs2 = [drop(land2 + .0)]
    snd('knock', land2, .34, 0., pitch=1.3)
    r2, end2, land = route(w('but', 3) + .0, ['12', '4', '2'])
    M['m2'] = (None, segs2 + r2)
    for t, n in land:
        snd('knock', t, .30, pan(CUPS[n][0]), pitch=1.3)
    # ---- 6. mid / why: the cups and strips that explain it
    knock_cup('4', w('mid', 0), .13)
    hop_strip('s4_12', w('mid', 6) - .08, .12)
    hop_strip('s2_4', w('mid', 7) - .08, .12)
    knock_cup('12', w('why', 3) - .1, .1)
    knock_cup('4', w('why', 3) + .35, .1)
    knock_cup('4', w('why', 5) - .1, .1)
    knock_cup('2', w('why', 5) + .3, .1)
    # the marble at 2 leaves at the end of "why", the next one drops onto 12
    seg, end3, land = leave(w('why', 10) - .45, ['2', '1'])
    M['m2'] = (None, segs2 + r2 + seg)
    for t, n in land:
        snd('knock', t, .26, pan(CUPS[n][0]), pitch=1.3)
    land3 = e('why') + .55
    m3 = [drop(land3)]
    snd('knock', land3, .34, 0., pitch=1.3)
    # ---- 7. trans: the marble passes both strips in a row, over 4
    r3, end4, land = route(w('trans', 4) + .05, ['12', '4', '2'], 'lin', 0.0, 2.4)
    m3 += r3
    snd('slide', w('trans', 4), .08, -.2, ln=end4 - w('trans', 4))
    snd('knock', end4, .40, -.3, pitch=1.2)
    # ---- 8. cut: four shortcuts slide out, one after the other
    for i, n in enumerate(OUT4):
        t = w('cut', 7) + .28 * i
        S_[n][1].extend([(t - .27, .28, board_strip(n, .36)), (t + .03, .72, table_strip(n), {'rd': .35})])
        snd('slide', t, .18, pan(board_strip(n)[0]), ln=.74)
        snd('thump', t + .75, .26, pan(table_strip(n)[0]), pitch=1.1 + .08 * i)
    # ---- 9. loop: the ring of 2 jumps, then all six rings fall to the table
    hops.append(('r2', w('loop', 2), .13))
    snd('knock', w('loop', 2) + .14, .28, -.4, pitch=1.6)
    order = ['12', '6', '4', '3', '2', '1']
    for i, n in enumerate(order):
        t = w('loop', 7) + .13 * i
        S_['r' + n][1].extend([(t - .22, .24, board_ring(n, .22)), (t + .03, .66, table_ring(n), {'rd': .3})])
        snd('slide', t, .12, pan(board_ring(n)[0]), ln=.6)
        snd('thump', t + .70, .22, pan(table_ring(n)[0]), pitch=1.6 + .05 * i)
    # the marble at 2 leaves while "every number divides itself"
    seg, end5, land = leave(w('loop', 11) - .1, ['2', '1'])
    m3 += seg
    M['m3'] = (None, m3)
    for t, n in land:
        snd('knock', t, .26, pan(CUPS[n][0]), pitch=1.3)
    # ---- 10. poset: the cups knock from the bottom up
    for i, n in enumerate(['1', '2', '3', '4', '6', '12']):
        knock_cup(n, w('poset', 3) + .17 * (i // 1) * .75 + (0 if n not in ('3', '6') else .04), .12)
    knock_cup('2', w('poset', 7) - .05, .16)
    knock_cup('4', w('poset', 9) - .12, .16)
    # ---- 11. rule: the seven strips jump together on "kav"
    for n, _ in zip([f's{a}_{b}' for a, b in SEVEN], range(7)):
        hops.append((n, w('rule', 7), .13))
    snd('clack', w('rule', 7) + .14, .34, 0., pitch=.9)
    # ---- 12. need: the strip between 4 and 2 knocks, the cup of 3 jumps, the strip is lifted and the marble sticks
    hop_strip('s2_4', w('need', 3) - .02, .13)
    knock_cup('3', w('need', 5) - .05, .13)
    knock_cup('3', w('need', 10) - .05, .10)
    land4 = w('need', 13) - .1
    m4 = [drop(land4)]
    snd('knock', land4, .34, 0., pitch=1.3)
    t_up = w('need', 16)
    S_['s2_4'][1].extend([(t_up - .1, .28, board_strip('s2_4', .36)), (t_up + .21, .62, table_strip('s2_4'), {'rd': .35}),
                          (e('need') + .05, .5, board_strip('s2_4', .30), {'arc': .5}), (e('need') + .55, .18, board_strip('s2_4', 0.))])
    snd('slide', t_up - .1, .16, -.3, ln=.8)
    snd('thump', t_up + .85, .24, 0., pitch=1.2)
    snd('clack', e('need') + .72, .34, -.3, pitch=1.1)
    sgs, end6, land = route(t_up + .45, ['12', '4'])
    t_st = land[-1][0]
    snd('knock', t_st, .34, -.3, pitch=1.1)
    shakes.setdefault('m4', []).extend([(t_st + .02, 1.6), (t_st + .30, 1.1)])
    sg2, end7, land = route(e('need') + .66, ['4', '2'])
    snd('knock', land[-1][0], .40, -.3, pitch=1.2)
    # ---- 13. ans: the blue strip rises from the table towards the board and goes back
    t1 = w('ans', 0) + .05
    S_[BLUE][1].extend([(t1, .85, board_strip(BLUE, .62), {'arc': .5, 'rd': .1}), (w('ans', 5) - .08, .7, table_strip(BLUE), {'rd': .3})])
    snd('slide', t1, .14, -.2, ln=.85)
    snd('slide', w('ans', 5) - .08, .14, -.2, ln=.7)
    snd('thump', w('ans', 5) + .64, .26, 0., pitch=1.2)
    knock_cup('4', w('ans', 8) - .02, .14)
    # the marble at 2 leaves while the table is shown
    seg, end8, land = leave(e('arrows') - .85, ['2', '1'])
    M['m4'] = (None, [m4[0]] + sgs + sg2 + seg)
    for t, n in land:
        snd('knock', t, .26, pan(CUPS[n][0]), pitch=1.3)
    # ---- 14. arrows: the rings and the five strips on the table rattle
    for i, n in enumerate(['12', '4', '6', '2', '3', '1']):
        hops.append(('r' + n, w('arrows', 5) + .09 * i, .07))
        snd('click', w('arrows', 5) + .09 * i + .05, .13, pan(table_ring(n)[0]), pitch=1.5)
    for i, n in enumerate([BLUE, 's3_12', 's1_12', 's1_6', 's1_4']):
        hops.append((n, w('arrows', 6) + .10 * i, .06))
        snd('clack', w('arrows', 6) + .10 * i + .05, .14, pan(table_strip(n)[0]), pitch=1.0)
    # ---- 15. seven: the seven strips knock one by one
    seven = ['s1_2', 's1_3', 's2_4', 's3_6', 's2_6', 's4_12', 's6_12']
    knock7 = []
    for i, n in enumerate(seven):
        t = w('seven', 0) + .12 + .19 * i
        knock7.append(t + .20)
        hop_strip(n, t, .12, .22)
    # ---- 16. read: six marbles land on 12 and split; one stops in every cup, from the bottom up
    plan = [('m1', ['12', '6', '3', '1']), ('m2', ['12', '6', '3']), ('m3', ['12', '4', '2']), ('m4', ['12', '6']), ('m5', ['12', '4']), ('m0', ['12'])]
    L0 = e('seven') - .35
    for k, (name, cups) in enumerate(plan):
        tl = L0 + .40 * k
        segs = [drop(tl)]
        snd('knock', tl, .32, 0., pitch=1.3)
        if len(cups) > 1:
            sgs_, _, land = route(tl + .06, cups)
            segs += sgs_
            for t, n in land:
                snd('knock', t, .28, pan(CUPS[n][0]), pitch=1.3)
        M.setdefault(name, (None, []))
        M[name] = (M[name][0], M[name][1] + segs)
    # ---- 17. comments: the marbles leave, the rings and strips are carried back in a wave, only the marble on 12 stays
    t_c = w('comments', 0) + .05
    leaving = [('m1', ['1']), ('m2', ['3', '1']), ('m3', ['2', '1']), ('m4', ['6', '3', '1']), ('m5', ['4', '2', '1'])]
    for k, (name, cups) in enumerate(leaving):
        seg, _, land = leave(t_c + (0, .30, .58, .86, 1.14)[k], cups, 4.2)
        M[name] = (M[name][0], M[name][1] + seg)
        for t, n in land:
            snd('knock', t, .24, pan(CUPS[n][0]), pitch=1.3)
    back = [('s' + k) for k in ()]
    t_b = w('comments', 0) + .12
    for i, n in enumerate(['1', '2', '3', '4', '6', '12']):
        t = t_b + .15 * i
        S_['r' + n][1].extend([(t, .62, board_ring(n, .28), {'arc': .55, 'rd': .0}), (t + .62, .16, board_ring(n, 0.))])
        snd('slide', t, .10, pan(table_ring(n)[0]), ln=.6)
        snd('knock', t + .78, .24, pan(board_ring(n)[0]), pitch=1.7)
    for i, n in enumerate(['s1_4', 's1_6', 's1_12', 's3_12', BLUE]):
        t = t_b + .08 + .15 * i
        S_[n][1].extend([(t, .70, board_strip(n, .34), {'arc': .6, 'rd': .0}), (t + .70, .18, board_strip(n, 0.))])
        snd('slide', t, .12, pan(table_strip(n)[0]), ln=.7)
        snd('clack', t + .88, .26, pan(board_strip(n)[0]), pitch=1.0)
    # the marble on 12 is the same one as in frame 0 (m0); its trembling is over by the end
    out = dict(S=S_, hops=hops, shakes=shakes, M=M, hinge=hinge, sounds=sounds, knock7=knock7, A=(A_t, A_wr))
    _cache[id(T)] = out
    return out


# ---------------------------------------------------------------- the poses
VIEWS = {                                              # centre of what is looked at, distance, degrees aside, degrees up
    'A': (W(0, .15, 0), 14.3, 8., 32.),
    'B': (W(0, .3, 0), 15., -20., 14.),
    'C': (W(-.3, .3, 0), 14., -14., 27.),
    'D': (W(0, .15, 0), 14.3, 0., 25.),
    'D2': (W(0, .15, 0), 13.3, 0., 25.),
}


def camera(t, T):
    w, e = T.at, T.end
    moves = [(w('who', 12) + .05, 1.4, 'B'), (e('pair'), 1.4, 'A'), (e('but'), 1.4, 'C'), (w('cut', 0) - .6, 1.4, 'A'), (w('poset', 0) - .5, 1.4, 'D'),
             (w('rule', 0) - .2, 5.0, 'D2'), (w('need', 0) - .55, 1.4, 'C'), (e('need') - .15, 1.4, 'A'), (w('arrows', 0) - .3, 1.4, 'B'), (e('arrows'), 1.4, 'A')]
    V = VIEWS['A']
    state = (*V[0], V[1], V[2], V[3])
    for a, d, v in moves:
        V = VIEWS[v]
        state = go(t, a, a + d, state, (*V[0], V[1], V[2], V[3]), soft_)
    return state


def soft_(x):
    x = clamp(x)
    return .25 * x + .75 * x * x * (3 - 2 * x)


def pose(t, T):
    st = story(T)
    obj = {}
    # strips
    for name, (start, mv) in st['S'].items():
        s = trk(t, start, mv)
        al = 0.
        if name == BLUE:
            al = sum(hop(t, a, d, h) for a, d, h in st['hinge'])
        s = (*s[:5], s[5] + al)
        R = rot(*s[3:])
        z = sum(hop(t, a, .26, h) for n, a, h in st['hops'] if n == name)
        nx, ny, nz = R[0][2], R[1][2], R[2][2]
        obj[name] = (s[0] + nx * z, s[1] + ny * z, s[2] + nz * z, *euler(R))
    for n in CUPS:
        z = sum(hop(t, a, .30, h) for nm, a, h in st['hops'] if nm == 'c' + n)
        q = W(*CUPS[n], z)
        obj['c' + n] = (*q, TH, 0., 0.)
    # marbles
    for name, (start, segs) in st['M'].items():
        p = marble_pos(t, segs, start)
        if p is None:
            continue
        du, dn = shake(t, st['shakes'].get(name, []))
        z = sum(hop(t, a, .22, h) for nm, a, h in st['hops'] if nm == name)
        obj[name] = (p[0] + du, p[1] + NORM[1] * (dn + z), p[2] + NORM[2] * (dn + z), 0., 0., 0.)
    # m0 is not in the story as a plain name when it lands at the very end: keep frame 0 and the last frame the same
    if 'm0' in obj and t > T.D - 1.2:
        obj['m0'] = (*rest('12'), 0., 0., 0.)
    c = camera(t, T)
    loc = orbit(c[:3], *c[3:])
    return {'objects': obj, 'cam': {'loc': loc, 'to': c[:3], 'lens': 50, 'fstop': 5.6, 'focus': c[:3]}}


# ---------------------------------------------------------------- chalk
WALL = {'o': [0, WALL_Y, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
BOARD = {'o': list(W(0, 0, .012)), 'u': [1, 0, 0], 'v': [0, C, S]}


def writing(T):
    w, e = T.at, T.end
    st = story(T)
    ch = dict(plane=WALL, col='cream')
    bd = dict(plane=BOARD, col='cream')
    out = []
    until_q = w('who', 0) - .12
    # the name under the question, in frame 0 and again at the end (the loop)
    out.append(dict(text='דיאגרמת האסה', a=-1., b=until_q, size=.36, write=0., pos=(0, 4.93), fade=.15, **ch))
    out.append(dict(text='דיאגרמת האסה', a=T.D - .5, b=T.D + 1., size=.36, write=.3, pos=(0, 4.93), fade=.15, **ch))
    # who: the set
    A_t, A_wr = st['A']
    out.append(dict(text='A={1,2,3,4,6,12}', a=A_t, b=w('trap', 0) + .0, size=.43, write=A_wr, pos=(-.05, 5.36), **ch))
    # trap: the pair 2 | 12, and "must have a line"
    out.append(dict(text='2 ∣ 12', a=w('trap', 1), b=w('mid', 0) - .35, size=.55, write=.5, pos=(1.05, 5.36), **ch))
    out.append(dict(text='חייבים קו', a=w('trap', 7), b=w('mid', 0) - .35, size=.55, write=.6, pos=(-1.2, 5.36), **ch))
    out.append(dict(stroke=[(-2.15, 5.28), (-.2, 5.55)], a=w('but', 0) + .22, b=w('mid', 0) - .35, write=.4, w=.075, plane=WALL, col='red', chalk=True))
    # mid / why: 4 | 12, 2 | 4, then the whole chain
    fs = .40
    out.append(dict(text='4 ∣ 12', a=w('mid', 6) + .0, b=w('cut', 7) - .07, size=fs, write=.5, pos=(-.322, 5.50), **ch))
    out.append(dict(text='2 ∣ 4,', a=w('mid', 7) + .0, b=w('cut', 7) - .07, size=fs, write=.5, pos=(-1.356, 5.50), **ch))
    out.append(dict(text='⇒ 2 ∣ 12', a=w('why', 6), b=w('cut', 7) - .07, size=fs, write=.6, pos=(1.034, 5.50), **ch))
    out.append(dict(text='12=4+4+4', a=w('why', 3), b=w('trans', 3) - .35, size=.40, write=.8, pos=(-.75, 4.93), **ch))
    out.append(dict(text='4=2+2', a=w('why', 5), b=w('trans', 3) - .35, size=.40, write=.6, pos=(1.2, 4.93), **ch))
    out.append(dict(text='טרנזיטיבי', a=w('trans', 3), b=w('cut', 7) - .07, size=.40, write=.8, pos=(0, 4.93), **ch))
    # loop: 2 | 2 beside the ring of 2, on the board
    out.append(dict(text='2 ∣ 2', a=w('loop', 2), b=e('loop'), size=.34, write=.5, pos=(-1.62, -1.55), **bd))
    # poset: "partial order"
    out.append(dict(text='סדר חלקי', a=w('poset', 13), b=w('rule', 0), size=.55, write=.9, pos=(0, 5.40), **ch))
    # rule: the name, big, and the rule under it
    out.append(dict(text='דיאגרמת האסה', a=w('rule', 0), b=w('need', 5) - .10, size=.55, write=1.1, pos=(0, 5.36), **ch))
    out.append(dict(text='קו רק כשאין איבר באמצע', a=w('rule', 7), b=w('need', 5) - .10, size=.37, write=1.5, pos=(0, 4.93), **ch))
    # ans / arrows
    out.append(dict(text='2 ל-12: אין קו', a=w('ans', 5), b=e('arrows') + .1, size=.46, write=.7, pos=(0, 5.38), **ch))
    out.append(dict(text='דיאגרמת חיצים', a=w('arrows', 9), b=e('arrows') + .1, size=.46, write=.9, pos=(0, 4.93), **ch))
    # seven: a counter on the board, 1 ... 7
    cnt = dict(size=.62, pos=(1.5, -1.5), **bd)
    k7 = st['knock7']
    for i in range(6):
        out.append(dict(text=str(i + 1), a=k7[i], b=k7[i + 1], write=0., fade=.03, **cnt))
    out.append(dict(text='7', a=w('seven', 3), b=e('seven') + .08, write=0., fade=.05, **cnt))
    # read: the rule again
    out.append(dict(text='דיאגרמת האסה', a=e('seven') + .12, b=w('comments', 0) - .07, size=.55, write=.8, pos=(0, 5.36), **ch))
    out.append(dict(text='קו רק כשאין איבר באמצע', a=e('seven') + .35, b=w('comments', 0) - .07, size=.37, write=1.0, pos=(0, 4.93), **ch))
    # comments: the question
    out.append(dict(text='המחלקים של 6: כמה קווים?', a=w('comments', 0) + .02, b=T.D - .5, size=.36, write=1.1, pos=(-.15, 5.50), **ch))
    return out


def solids(T):
    return {n: (MR, 2 * MR) for n in ('m0', 'm1', 'm2', 'm3', 'm4', 'm5')}


def sounds(T):
    out = [dict(s) for s in story(T)['sounds']]
    for i in writing(T):
        if i.get('text') and i['a'] >= 0 and i.get('write', 0) > .2:
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.12))
        elif i.get('stroke'):
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.14))
    out.append(dict(kind='pencil', t=T.D - .5, len=.3, gain=.12))
    return sorted(out, key=lambda s: s['t'])
