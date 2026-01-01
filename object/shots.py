"""7.14 lexicographic order. Everything that moves is a list of timed events built from the spoken words (T.at / T.end), never from typed seconds.
The level (פלס) rests on two stacks; its tilt is the difference of the two heights, so a stack that changes makes the level fall or lift by itself,
and the bubble (a spring that follows the tilt) runs to the high side. One thing moves at a time."""
import math

from object_kit import core
from object_kit.core import ease, euler, keys, orbit

R, H, TZ = .42, .20, .16                      # medal radius, thickness, top of a tray
THK, DSP = .45, 3.0                           # the level: thickness, distance between its two contact points
FY, BY = -.85, .85                            # front slot = gold = first place, back slot = silver = second place
SY3 = (-1.4, 0., 1.4)                         # slots of a word tray
TX = {'pl': -3., 'il': 0., 'ph': 3.}
FALL = .40
BMAX = .80
CYL_H = {'ד': .48, 'ג': .36, 'נ': 1.68, 'ן': 1.68, 'ה': .60}
FAR = 1e6


def clamp(x, a=0., b=1.):
    return max(a, min(b, x))


class Trk:
    """A number or a point that is moved by events: (t0, seconds, target, kind). 'ease' = smooth, 'fall' = gravity (u squared) with a small
    bounce when it lands, 'set' = a jump (only at a cut or out of sight). lift = an arc added to the last number on the way."""

    def __init__(s, v0):
        s.v0 = tuple(v0) if isinstance(v0, (tuple, list)) else (v0,)
        s.ev = []

    def to(s, t0, d, v, kind='ease', lift=0., amp=.06):
        v = tuple(v) if isinstance(v, (tuple, list)) else (v,)
        if s.ev and t0 < s.ev[-1][0] + s.ev[-1][1] - 1e-6:
            raise ValueError(f'event at {t0:.2f} starts before the one at {s.ev[-1][0]:.2f} (+{s.ev[-1][1]:.2f}) ended')
        s.ev.append((t0, 0. if kind == 'set' else d, v, kind, lift, amp))
        return s

    def at(s, t):
        p, last = s.v0, None
        for t0, d, q, k, lift, amp in s.ev:
            if t < t0:
                break
            u = clamp((t - t0) / d) if d > 0 else 1.
            if u < 1:
                f = u * u if k == 'fall' else ease(u)
                cur = tuple(a + (b - a) * f for a, b in zip(p, q))
                if lift:
                    cur = cur[:-1] + (cur[-1] + lift * math.sin(math.pi * ease(u)),)
                return cur
            p, last = q, ((t0 + d, amp) if k == 'fall' and amp else None)
        if last:
            s_ = t - last[0]
            b = last[1] * math.sin(math.pi * s_ / .15) if 0 <= s_ < .15 else .35 * last[1] * math.sin(math.pi * (s_ - .15) / .11) if .15 <= s_ < .26 else 0.
            p = p[:-1] + (p[-1] + b,)
        return p


def q24(t):
    return round(t * 24) / 24


def P(tray, slot, k):
    return TX[tray], (FY if slot == 'F' else BY), TZ + k * H


def up(p, n=0):
    return p[0], p[1], 10. + n * H


_cache = {}


def plan(T):
    if id(T) in _cache:
        return _cache[id(T)]
    w, e, D = T.at, T.end, T.D
    C = dict(data=q24(w('data', 0)), trap=q24(w('trap', 0)), word=q24(w('dag', 7)), pair=q24(w('pair', 0)), after=q24(w('after', 6)),
             differ=q24(w('differ', 3)), name=q24(w('name', 0)), ask=q24(w('ask', 3)), end=q24(w('ask', 11)))
    BIG = D + 5
    base_vis = [(0., C['word']), (C['pair'], BIG)]
    phwin = (0., C['differ']), (w('total', 3), BIG)                # the tray of the Philippines is out of the picture of beat 8 until the camera steps back
    S, RING = [], []                                        # sounds, ring lights

    def vis(*wins):
        out = []
        for a, b in (wins or [(0., BIG)]):
            for x, y in base_vis:
                if min(b, y) > max(a, x):
                    out.append((max(a, x), min(b, y)))
        return out

    def coin(t, x, g=.30, pitch=1.):
        S.append(dict(kind='coin', t=t, gain=g, pan=clamp(x / 4, -.6, .6), pitch=pitch))

    # ---------------------------------------------------------------- the tray of Poland slides in from the left
    pan0 = q24(w('tie', 5))
    slide0 = pan0 + .78
    plx = Trk(-9.).to(slide0, .85, -3.)
    S.append(dict(kind='slide', t=slide0, len=.85, gain=.30, pan=-.4))
    # ---------------------------------------------------------------- medals
    M = {}
    tl_g = w('data', 6) + .05
    tl_s = [w('data', 7) + .04 + .2 * j for j in range(5)]
    tl_p = [w('data', 10) + .12, w('data', 11) + .14]
    tl_x = [w('after', 12) + .04 + .2 * j for j in range(4)]
    JOIN = C['trap'] + .06
    PULL = w('but', 8)                                        # on "זהב": the silver is pulled out from under the level
    PLUNGE = PULL + .5
    removal = [C['ask'] + .25, C['ask'] + .55]
    # Israel: gold in front, five silver on top of it in frame 0 (the sum, the tempting answer), later in the back slot
    t = Trk(P('il', 'F', 0)).to(C['data'], 0, up(P('il', 'F', 0)), 'set').to(tl_g - FALL, FALL, P('il', 'F', 0), 'fall', amp=.07)
    t.to(removal[0], .5, up(P('il', 'F', 0)), 'ease').to(C['end'], 0, P('il', 'F', 0), 'set')
    M['il_g'] = (t, 'il', vis())
    coin(tl_g, 0)
    for j in range(5):
        t = Trk(P('il', 'F', j + 1)).to(C['data'], 0, up(P('il', 'B', j), j), 'set')
        t.to(tl_s[j] - FALL, FALL, P('il', 'B', j), 'fall', amp=.025)
        t.to(JOIN, .55, P('il', 'F', j + 1), 'ease', lift=.55)
        t.to(PULL, .9, (0., BY, TZ + (j + 1) * H), 'ease').to(PULL + .9, .12, P('il', 'B', j), 'fall', amp=.03)
        t.to(C['end'], 0, P('il', 'F', j + 1), 'set')
        M[f'il_s{j + 1}'] = (t, 'il', vis())
        coin(tl_s[j], 0, .26, 1.1)
    S.append(dict(kind='slide', t=JOIN, len=.55, gain=.2, pan=-.1))
    S.append(dict(kind='slide', t=PULL, len=.9, gain=.24, pan=0.))
    for j in range(4):
        k = 5 + j
        t = Trk(up(P('il', 'B', k), j)).to(C['after'], 0, up(P('il', 'B', k), j), 'set')
        t.to(tl_x[j] - FALL, FALL, P('il', 'B', k), 'fall', amp=.025)
        t.to(w('differ', 0), .55, up(P('il', 'B', k), j), 'ease').to(C['ask'], 0, P('il', 'B', k), 'set')
        M[f'il_x{j + 1}'] = (t, 'il', vis((C['after'], C['differ']), (C['ask'], C['end'])))
        coin(tl_x[j], 0, .24, 1.2)
    S.append(dict(kind='air', t=w('differ', 0), len=.4, gain=.12))
    # the Philippines: two gold, stacked in the front slot
    for i in range(2):
        t = Trk(P('ph', 'F', i)).to(C['data'], 0, up(P('ph', 'F', i), i), 'set').to(tl_p[i] - FALL, FALL, P('ph', 'F', i), 'fall', amp=.07)
        if i:
            t.to(removal[1], .5, up(P('ph', 'F', i), i), 'ease')
        t.to(C['end'], 0, P('ph', 'F', i), 'set')
        M[f'ph_g{i + 1}'] = (t, 'ph', vis(*phwin))
        coin(tl_p[i], 3)
    # Poland: one gold in front, four silver behind (the fifth lands later and is pulled out again)
    plin = (pan0, C['word']), (C['pair'], C['after']), (C['differ'], C['ask'])
    M['pl_g'] = (Trk(P('pl', 'F', 0)), 'pl', vis(*plin))
    for j in range(4):
        M[f'pl_s{j + 1}'] = (Trk(P('pl', 'B', j)), 'pl', vis(*plin))
    tl5 = w('same', 2) + .04
    OUT = w('total', 6)
    t = Trk(up(P('pl', 'B', 4))).to(tl5 - FALL, FALL, P('pl', 'B', 4), 'fall', amp=.06)
    t.to(OUT, .45, (-4.5, BY, TZ + 4 * H), 'ease').to(OUT + .45, .5, (-9., BY, 0.), 'ease')
    M['pl_x'] = (t, 'pl', vis((q24(tl5 - FALL - .2), C['name'])))
    coin(tl5, -3, .3, 1.3)
    S.append(dict(kind='slide', t=OUT, len=.95, gain=.24, pan=-.4))
    # ---------------------------------------------------------------- the level
    def newL(xc, y, hA, hB, lift=0.):
        return dict(xc=Trk(xc), y=Trk(y), hA=Trk(hA), hB=Trk(hB), lift=Trk(lift), dA=Trk(0.), dB=Trk(0.))

    def setL(L, t, xc, y, hA, hB, lift=0.):
        for k, v in (('xc', xc), ('y', y), ('hA', hA), ('hB', hB), ('lift', lift), ('dA', 0.), ('dB', 0.)):
            L[k].to(t, 0, v, 'set')

    def hop_to(L, t0, tl, xc=None, y=None, hA=None, hB=None, lift=1.6, low0=None, low_to=.22, sound=True):
        """The level is carried: up, across, down onto the next two stacks, landing at tl."""
        mv, md = t0 + .22, .42
        fall0 = tl - .12
        low0 = (mv + md - .10) if low0 is None else low0
        assert fall0 > low0 + .08, (t0, tl, low0)
        L['lift'].to(t0, .22, lift).to(low0, fall0 - low0, low_to).to(fall0, .12, 0., 'fall', amp=.03)
        for k, v in (('xc', xc), ('y', y), ('hA', hA), ('hB', hB)):
            if v is not None:
                L[k].to(mv, md, v)
        if sound:
            S.append(dict(kind='slide', t=mv, len=md, gain=.16, pan=0.))
            S.append(dict(kind='knock', t=tl, gain=.32, pan=clamp(((xc if xc is not None else 0) / 4), -.5, .5), pitch=.8))

    def land(L, t0, d=FALL, amp=.06):
        L['lift'].to(t0, d, 0., 'fall', amp=amp)
        S.append(dict(kind='knock', t=t0 + d, gain=.40, pan=0., pitch=.75))

    L = newL(1.5, FY, TZ + 6 * H, TZ + 2 * H)
    # beat 1: the side of Israel jumps twice and calms down
    for i, (a, h) in enumerate(((.12, .34), (.62, .22))):
        L['dA'].to(a, .12, h).to(a + .12, .15, 0., 'fall', amp=.04)
        S.append(dict(kind='knock', t=a + .27, gain=.36, pan=-.2, pitch=1.0 - .12 * i))
    # beat 3 (trap): from the top edge onto the two piles, 6 against 2
    L['lift'].to(C['data'], 0, 14.)
    land(L, w('trap', 1), .48, .06)
    # beat 4: the silver is pulled out, the side of Israel drops onto the one gold
    L['hA'].to(PLUNGE, .28, TZ + H, 'fall', amp=.05)
    S.append(dict(kind='thump', t=PLUNGE + .28, gain=.40, pan=-.2))
    # beat 5: the level goes to the golds of Poland and Israel (flat), then to the silver (4 against 5) - lowered slowly, touching on "מתחת"
    hop_to(L, w('tie', 9) - .2, w('tie', 9) + .74, xc=-1.5, hA=TZ + H, hB=TZ + H, lift=.7)
    t_sil = w('silver', 4)
    hop_to(L, t_sil - .80, t_sil, y=BY, hA=TZ + 4 * H, hB=TZ + 5 * H, lift=1.6)
    OUTT = w('dag', 3)
    L['lift'].to(OUTT, 1.0, 14.)
    S.append(dict(kind='air', t=OUTT, len=.8, gain=.12))
    # beat 6: the level slides in from the right and lies in front of the trays, the name up
    SL = w('rule', 4)
    setL(L, C['pair'], 7., -3.9, 0., 0.)
    L['xc'].to(SL, .9, 0.)
    S.append(dict(kind='slide', t=SL, len=.9, gain=.30, pan=.3))
    # beat 7: cut to the golds of Israel and the Philippines (the level leans to Israel's low side)
    setL(L, C['after'], 1.5, FY, TZ + H, TZ + 2 * H)
    # beat 8: Poland and Israel
    setL(L, C['differ'], -1.5, FY, TZ + H, TZ + H)
    hop_to(L, w('differ', 11), w('differ', 11) + .80, y=BY, hA=TZ + 4 * H, hB=TZ + 5 * H, lift=1.5)
    # "same": the level steps aside to the golds, the fifth silver lands, the level comes back: flat in gold and in silver
    t_a = w('same', 0)
    hop_to(L, t_a, w('same', 3) + .02, y=FY, hA=TZ + H, hB=TZ + H, lift=1.3)
    t_b = w('same', 5) - .31
    hop_to(L, t_b, w('same', 6) - .12, y=BY, hA=TZ + 5 * H, hB=TZ + 5 * H, lift=1.3)
    # "total": the fifth silver of Poland is pulled out, the Poland side drops
    L['hA'].to(OUT + .36, .25, TZ + 4 * H, 'fall', amp=.03)
    S.append(dict(kind='thump', t=OUT + .61, gain=.34, pan=-.2))
    setL(L, C['name'], 0., -3.9, 0., 0.)
    setL(L, C['ask'], 1.5, -4.4, 0., 0.)
    # the last picture is frame 0 again: the level comes down from the top edge onto 6 and 2
    setL(L, C['end'], 1.5, FY, TZ + 6 * H, TZ + 2 * H, 14.)
    land(L, C['end'] + .16, .42, .06)
    lvis = [(0., C['data']), (C['trap'], C['word']), (SL - .1, BIG)]
    # the level in the word scene
    LW = newL(-1.5, SY3[0], TZ + CYL_H['ד'], TZ + CYL_H['ד'], 14.)
    land(LW, w('dag', 11) - .45, .45, .06)
    hop_to(LW, w('dag', 15) - .02, w('dag', 17) + .02, y=SY3[1], hA=TZ + CYL_H['ג'], hB=TZ + CYL_H['ן'], lift=2.3)
    hop_to(LW, w('dan', 0) + .06, w('dan', 4) - .15, xc=1.5, y=SY3[0], hA=TZ + CYL_H['ד'], hB=TZ + CYL_H['ד'], lift=2.3)
    hop_to(LW, w('dan', 5) + .15, w('dan', 6) + .42, y=SY3[1], hA=TZ + CYL_H['ן'], hB=TZ + CYL_H['נ'], lift=2.3)
    hop_to(LW, w('dan', 7) - .06, w('dan', 9) - .23, y=SY3[2], hA=TZ, hB=TZ + CYL_H['ה'], lift=2.3)
    wvis = [(C['word'], C['pair'])]
    # ---------------------------------------------------------------- the lights on the slots
    def lamp(t, x, y, dur=.9):
        RING.append((t, dur, x, y))
    lamp(w('data', 12), 3., BY, 1.0)
    lamp(w('gold', 8), 0., BY, 1.2)
    lamp(w('tie', 0), 0., BY, 1.0)
    lamp(w('silver', 1), -3., BY, .9)
    lamp(w('silver', 3), 0., BY, .9)
    lamp(w('dan', 11), 0., SY3[2], .6)
    for x in TX.values():
        lamp(w('pair', 8), x, FY, .85)
        lamp(w('pair', 10), x, BY, .85)
    for x in (0., 3.):
        lamp(w('rule', 6), x, FY, 1.5)
    lamp(w('dir', 3), 0., FY, 1.0)
    lamp(w('dir', 10), 0., FY, 1.1)
    for x in (-3., 0.):
        lamp(w('same', 3), x, FY, .8)
        lamp(w('same', 5), x, BY, .8)
    pool = [-1.] * 8
    rings = []
    for t_on, dur, x, y in sorted(RING):
        i = next(i for i, b in enumerate(pool) if b <= t_on)
        pool[i] = t_on + dur + .3
        rings.append((i, t_on, dur, x, y))
        S.append(dict(kind='tick', t=t_on, gain=.12, pan=clamp(x / 4, -.5, .5), pitch=1.4))
    # ---------------------------------------------------------------- cameras: (start, [(time, (to x, y, z, distance, azimuth, elevation))])
    F = (1.5, -.8, .3, 17.6, 0., 46.)
    FP = (-2.1, -.8, .3, 17.6, 0., 46.)
    pan_end = pan0 + .7
    T6 = (0., -1.3, .2, 27.5, 0., 66.)
    wide = (0., -1.0, .6, 27.5, 0., 42.)
    cams = [
        (0., [(0, F)]),
        (C['data'], [(0, (1.5, -.8, .3, 17.6, -9., 30.))]),
        (C['trap'], [(0, F), (pan0, F), (pan_end, FP)]),
        (C['word'], [(0, (0., -1.0, .5, 27.5, 0., 48.))]),
        (C['pair'], [(0, T6), (w('dir', 10), T6), (C['after'] - .05, (0., -1.3, .2, 26.5, 0., 66.))]),
        (C['after'], [(0, (2.0, -.7, .6, 17.4, 14., 34.))]),
        (C['differ'], [(0, (-2.1, -.7, .6, 17.4, -12., 32.)), (w('total', 3), (-2.1, -.7, .6, 17.4, -12., 32.)), (w('total', 3) + .95, wide)]),
        (C['name'], [(0, T6)]),
        (C['ask'], [(0, (1.5, -2.3, .5, 19.5, 24., 44.))]),
        (C['end'], [(0, F)]),
    ]
    bub = bubble_track(T, L, LW, C, w)
    res = dict(C=C, M=M, plx=plx, L=L, LW=LW, lvis=lvis, wvis=wvis, rings=rings, cams=cams, S=S, bub=bub, D=D, w=w, e=e, pan0=pan0,
               plin=plin, phwin=phwin, tl_x=tl_x, slide0=slide0)
    _cache[id(T)] = res
    return res


# ------------------------------------------------------------------ the level as a body
def lvl_state(r, t):
    Lv = r['LW'] if r['C']['word'] <= t < r['C']['pair'] else r['L']
    xc, y, hA, hB, lift, dA, dB = (Lv[k].at(t)[0] for k in ('xc', 'y', 'hA', 'hB', 'lift', 'dA', 'dB'))
    hA2, hB2 = hA + dA, hB + dB
    thf = math.atan((hA2 - hB2) / DSP)
    c = clamp(1. - lift / .9)
    th = thf * c
    s = -R * clamp(thf / .02, -1., 1.) * c
    cx = xc + s + THK / 2 * math.sin(th)
    cz = (hA2 + hB2) / 2 + lift + THK / 2 * math.cos(th)
    return cx, y, cz, th


def bubble_track(T, L, LW, C, w):
    """The bubble follows the tilt through a spring; at a cut it starts at rest. Slow where the story says it takes its time."""
    r = dict(L=L, LW=LW, C=C)
    D, dt = T.D, 1. / 240
    n = int(D / dt) + 2
    slow = [(w('trap', 0) + 1.1 + .2, w('trap', 10), -.30 * BMAX, 2.4), (w('but', 8) + .55, w('gold', 5) + .4, None, 1.5),
            (w('silver', 4) - .35, w('silver', 6) + .5, None, 2.2), (w('differ', 11) + .45, w('differ', 17) + .3, None, 1.6)]
    cuts = [C[k] for k in ('data', 'trap', 'word', 'pair', 'after', 'differ', 'name', 'ask', 'end')]
    xs, x, v, last = [], None, 0., None
    for i in range(n):
        t = i * dt
        th = lvl_state(r, t)[3]
        tgt = -clamp(math.degrees(th) / 3.2, -1., 1.) * BMAX
        om, ze = 15., .5
        for a, b, val, o in slow:
            if a <= t < b:
                om, ze = o, 1.
                if val is not None:
                    tgt = val
        if x is None or any(last is not None and last < c <= t for c in cuts):
            x, v = tgt, 0.
        v += (om * om * (tgt - x) - 2 * ze * om * v) * dt
        x += v * dt
        if abs(x) > .83:
            x, v = math.copysign(.83, x), 0.
        xs.append(x)
        last = t
    return xs, dt


def bubble_at(r, t):
    xs, dt = r['bub']
    f = clamp(t / dt, 0, len(xs) - 1.001)
    i = int(f)
    return xs[i] + (xs[i + 1] - xs[i]) * (f - i)


def inside(t, wins):
    return any(a - 1e-9 <= t < b - 1e-9 for a, b in wins)


# ------------------------------------------------------------------ the pose of every moment
def pose(t, T):
    r = plan(T)
    C = r['C']
    obj = {}
    word = C['word'] <= t < C['pair']
    dx = r['plx'].at(t)[0] + 3.
    for name, (trk, tray, vs) in r['M'].items():
        if inside(t, vs):
            x, y, z = trk.at(t)
            obj[name] = (x + (dx if tray == 'pl' else 0.), y, z)
    if not word:
        obj['tr_il'] = (TX['il'], 0., .08)
        if inside(t, r['phwin']):
            obj['tr_ph'] = (TX['ph'], 0., .08)
    if inside(t, r['plin']):
        obj['tr_pl'] = (-3. + dx - 0., 0., .08) if False else (r['plx'].at(t)[0], 0., .08)
    if word:
        for i, x in enumerate((-3., 0., 3.)):
            obj[f'wt{i}'] = (x, 0., .08)
        for name, (i, slot, ch) in WORD.items():
            obj[name] = ((-3., 0., 3.)[i], SY3[slot], TZ)
    on = inside(t, r['wvis']) if word else inside(t, r['lvis'])
    if on:
        cx, y, cz, th = lvl_state(r, t)
        obj['level'] = (cx, y, cz, 0., th, 0.)
        b = bubble_at(r, t)
        off = euler(0., th, 0.) @ (b, .17, THK / 2 + .09 + .05)
        obj['bubble'] = (cx + off[0], y + off[1], cz + off[2], 0., th, 0.)
    for i, t_on, dur, x, y in r['rings']:
        u = (t - t_on)
        if -.01 <= u <= dur + .26:
            z = TZ - .045 + .05 * (ease(u / .25) if u < dur else ease(1 - (u - dur) / .25))
            obj[f'ring{i}'] = (x, y, z)
    return {'objects': obj, 'cam': camera(r, t)}


WORD = {'wt0_a': (0, 0, 'ד'), 'wt0_b': (0, 1, 'ג'), 'wt1_a': (1, 0, 'ד'), 'wt1_b': (1, 1, 'ן'),
        'wt2_a': (2, 0, 'ד'), 'wt2_b': (2, 1, 'נ'), 'wt2_c': (2, 2, 'ה')}


def camera(r, t):
    seg = r['cams'][0]
    for s in r['cams']:
        if s[0] - 1e-9 <= t:
            seg = s
    a, K = seg
    c = keys(t, [(a if k == 0 else k, v) for k, v in K], ease)
    to = c[:3]
    return {'loc': orbit(to, *c[3:]), 'to': to, 'lens': 50, 'fstop': 6., 'focus': to}


def cuts(T):
    C = plan(T)['C']
    return [C[k] for k in ('data', 'trap', 'word', 'pair', 'after', 'differ', 'name', 'ask', 'end')]


def solids(T):
    out = {n: (R, H) for n in plan(T)['M']}
    out.update({n: (R, CYL_H[ch]) for n, (i, s, ch) in WORD.items()})
    return out


# ------------------------------------------------------------------ writing
def writing(T):
    r = plan(T)
    w, e, D, C = r['w'], r['e'], r['D'], r['C']
    cr = dict(col='cream')
    out = []
    Y = -3.5                                                    # chalk line on the felt in front of the trays

    def table(text, a, b, x, y=Y, size=.8, write=.35, **k):
        out.append(dict(text=text, a=a, b=b, write=write, size=size, plane={'o': [0, y, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}, pos=(x, 0), **cr, **k))

    def name(text, x, a, b, dy=30):
        out.append(dict(text=text, a=a, b=b, world=(x, -2.25, 0.), dy=dy, size=62, **cr))
    # names under the trays
    t_pan = r['pan0']
    name('ישראל', 0., -1., w('trap', 5))
    name('פיליפינים', 3., -1., w('trap', 5))
    name('ישראל', 0., w('gold', 0) + .12, t_pan)
    name('פיליפינים', 3., w('gold', 0) + .12, t_pan)
    name('ישראל', 0., r['slide0'] + .8, C['word'])
    name('פולין', -3., r['slide0'] + .5, C['word'])
    name('ישראל', 0., C['end'] + .55, D + 2)
    name('פיליפינים', 3., C['end'] + .55, D + 2)
    # the trap: 6 and 2, then the red lines
    table('6', w('trap', 5), w('gold', 0), 0., size=.95)
    table('2', w('trap', 7) - .1, w('gold', 0), 3., size=.95)
    for i, (x, a) in enumerate(((0., w('but', 3)), (3., w('but', 3) + .35))):
        out.append(dict(stroke=[(x - .55, -.15), (x + .55, .95)], a=a, b=w('gold', 0), write=.3, w=.075, col='red',
                        plane={'o': [0, Y, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}, chalk=True, seed=3 + i))
    table('1 < 2', w('gold', 0) + .12, w('tie', 5), 1.5, size=.9, write=.45)
    # beat 5
    table('4 < 5', w('silver', 3), C['word'], -1.5, size=.9, write=.4)
    # the words: dag, dan, dang
    for x, text in ((-3., 'דג'), (0., 'דן'), (3., 'דנה')):
        out.append(dict(text=text, a=C['word'], b=C['pair'], world=(x, -2.8, 0.), dy=28, size=84, **cr))
    # pairs of numbers, then the chain
    pairs = (('(1,4)', -3.), ('(1,5)', 0.), ('(2,0)', 3.))
    Y2 = -2.6
    from object_kit import ink
    pl = {'o': [0, Y2, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}
    SZ = .62
    wd = lambda t: ink.layout(t, 100 * SZ)[1] / 100
    t_dim, t_chain = w('rule', 10), w('dir', 7) + .1
    for i, (text, x) in enumerate(pairs):
        a0 = w('pair', 3) + .12 * i
        if i == 0:
            out.append(dict(text=text, a=a0, b=t_chain, write=.4, size=SZ, plane=pl, pos=(x, 0), **cr))
            continue
        head, tail = text[:3], text[3:]
        out.append(dict(text=text, a=a0, b=t_dim, write=.4, size=SZ, plane=pl, pos=(x, 0), **cr))
        w1, w2 = wd(head), wd(tail)
        left = x - (w1 + w2) / 2
        out.append(dict(text=head, a=t_dim, b=t_chain, size=SZ, plane=pl, pos=(left + w1 / 2, 0), fade=.05, **cr))
        out.append(dict(text=tail, a=t_dim, b=t_chain, size=SZ, plane=pl, pos=(left + w1 + w2 / 2, 0), fade=.05, col='#8995ad', chalk=True))
        u0, u1 = left + wd('('), left + wd('(1')
        out.append(dict(stroke=[(u0, -.20), (u1, -.19)], a=w('rule', 6), b=t_chain, write=.25, w=.045, col='cream', plane=pl, seed=5 + i))
    chain = '(1,4) < (1,5) < (2,0)'
    out.append(dict(text=chain, a=t_chain, b=w('after', 6), write=.9, size=.6, plane={'o': [0, Y2, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}, pos=(0, 0), **cr))
    # beat 8
    out.append(dict(text='(1,5) = (1,5)', a=w('same', 6), b=w('total', 6) + .25, write=.6, size=.66,
                    plane={'o': [0, -2.9, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}, pos=(-2.0, 0), **cr))
    # the rule card comes back: the chain and the name of the level underlined
    out.append(dict(text=chain, a=C['name'] + .1, b=C['ask'], write=.9, size=.6, plane={'o': [0, Y2, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}, pos=(0, 0), **cr))
    out.append(dict(stroke=[(-1.02, -.42), (.30, -.40)], a=w('name', 5), b=C['ask'], write=.5, w=.05, col='cream',
                    plane={'o': [0, 0, THK / 2 + .006], 'u': [1, 0, 0], 'v': [0, 1, 0], 'on': 'level'}, seed=9))
    # the question for the comments
    out.append(dict(text='(0,9)', a=w('ask', 4), b=C['end'], write=.4, size=.8, plane={'o': [0, -2.7, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}, pos=(0., 0), **cr))
    out.append(dict(text='(1,0)', a=w('ask', 9), b=C['end'], write=.4, size=.8, plane={'o': [0, -2.7, .01], 'u': [1, 0, 0], 'v': [0, 1, 0]}, pos=(3., 0), **cr))
    for i in out:
        if 'plane' in i and i['plane'].get('on') is None and 'pos' not in i and not i.get('stroke'):
            i['pos'] = (0, 0)
    return out


# ------------------------------------------------------------------ sounds
def sounds(T):
    r = plan(T)
    out = [dict(s) for s in r['S']]
    for c in cuts(T):
        out.append(dict(kind='air', t=c, len=.25, gain=.10, pan=0.))
    for i in writing(T):
        if i.get('write'):
            out.append(dict(kind='pencil', t=i['a'], len=min(i['write'], 1.), gain=.11, pan=0.))
    return [s for s in out if 0 <= s['t'] <= r['D']]
