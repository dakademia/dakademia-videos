"""Bears and chairs. Row: 24 blue chairs along x (chair 0 at x=0), bear k sits on chair k and all jump one chair to the right.
Stage (x = -50): 3 chairs, then a 4th and a 5th, for the counting. All times come from the words."""
import math

from object_kit.core import go, hop, orbit, track

S, SEAT, X, NB = 1.6, .85, -50., 23
WY = 5.3


def tm(T):
    w, e = T.at, T.end
    return dict(
        jump=w('data', 1) - .04, but=w('but', 0), func=w('func', 0), back=w('back', 0), sets=w('sets', 0),
        form=w('form', 0), cutN=w('form', 3) + .0, only=w('only', 11), end=T.D - .72, c10=w('ask', 5),
        d1=w('func', 6) - .03, d2=w('func', 7) + .58, d3=w('func', 7) + 1.3,
    )


def sx(i):
    return X + (i - 2) * S


_cache = {}


def plan(T):
    if id(T) not in _cache:
        _cache[id(T)] = build(T)
    return _cache[id(T)]


def build(T):
    w, e, D = T.at, T.end, T.D
    m = tm(T)
    sit = lambda x, dx=0.: (x + dx, -.12, SEAT)
    floor = lambda i, y=-2.6: (sx(i), y, 0.)
    mv, hp = {}, []
    # ---- stage moves: name -> (start, [moves])
    t1 = w('func', 6) - .06                                       # "כל אחד בוחר"
    j1, j2, j3 = w('func', 5) - .02, w('func', 7) + .02, w('func', 9) - .1
    ch = {1: 2, 2: 3, 3: 1}                                        # bear i sits on chair ch[i]: a mixed-up choice, never two on one
    mv['t1'] = [floor(1), [(j1, .6, sit(sx(ch[1])), 1.3)]]
    mv['t2'] = [floor(2), [(j2, .6, sit(sx(ch[2])), 1.3)]]
    mv['t3'] = [floor(3), [(j3, .6, sit(sx(ch[3])), 1.3)]]
    # 3 bears on 3 chairs: who squeezes where
    s2 = sx(2)
    bk = w('back', 2)                                              # "חולקים"
    mv['t1'][1] += [(bk - .16, .35, sit(s2, -.42), 0), (w('sets', 0) + .08, .4, sit(s2), 0), (w('gen', 7) - .16, .35, sit(s2, -.42), 0),
                    (w('gen', 11) + .05, .4, sit(s2), 0)]
    mv['t2'][1] += [(bk - .02, .6, sit(s2, .42), .6), (w('sets', 0), .6, sit(sx(3)), .6), (w('gen', 7) - .02, .6, sit(s2, .42), .6),
                    (w('gen', 11) - .1, .6, sit(sx(3)), .6),
                    (w('le', 5) - .2, .4, sit(sx(3), -.42), 0), (w('le', 6) + .6, .4, sit(sx(3)), 0)]
    # the 4th bear (le) jumps in, squeezes onto the right chair, and leaves
    lin = w('le', 2) - .1
    mv['t4a'] = ((X + S * 2 + 7, -1.6, 0.), [(lin, .6, (sx(3) + 1.5, -1.6, 0.), 1.1), (w('le', 5) - .1, .45, sit(sx(3), .42), .9),
                                              (w('le', 6), .6, (sx(3) + 7, -1.6, 0.), 1.2)])
    # the 4th chair slides in and out (ge)
    mv['c4a'] = ((sx(4) + 7., 0., 0.), [(w('ge', 1) - .02, .85, (sx(4), 0., 0.), 0), (w('ge', 6) - .12, .65, (sx(4) + 7., 0., 0.), 0)])
    # the question for the comments: 5 bears, 5 chairs
    a0 = w('ask', 1) - .06                                        # "חמישה שחקנים"
    mv['t4b'] = ((sx(4) + 9., -2.6, 0.), [(a0, .6, floor(4), 1.0)])
    mv['t5b'] = ((sx(5) + 9., -2.6, 0.), [(a0 + .55, .6, floor(5), 1.0)])
    mv['c4b'] = ((sx(4) + 9., 0., 0.), [(w('ask', 3) - .5, .7, (sx(4), 0., 0.), 0)])
    mv['c5b'] = ((sx(5) + 9., 0., 0.), [(w('ask', 3) - .4, .7, (sx(5), 0., 0.), 0)])

    # ---- hops: (name, start, duration, height)
    R = lambda ks: ['r%d' % k for k in ks]
    for n in R(range(NB)):
        hp.append((n, .10, .45, .30))                                      # the first second: all jump in place
    for i, n in enumerate(R(range(5, 13))):
        hp.append((n, w('hook', 4) + .17 * i, .3, .17))                    # "בכל כיסא שחקן": a bear after bear
    for i, n in enumerate(R(range(6, 14))):
        hp.append((n, w('trap', 0) + .4 + .33 * i, .3, .15))               # the light walks along the row
    hp.append(('r0', w('but', 7), .4, .22))                                # the bear that was on chair 0 is now on chair 1
    hp += [('r0', w('ans', 1), .35, .2), ('r1', w('ans', 1) + .4, .35, .2), ('r0', w('ans', 3), .35, .2), ('r1', w('ans', 3), .35, .2)]
    # stage: light on the bears, then on the chairs
    for i, n in enumerate(('t1', 't2', 't3')):
        hp.append((n, w('func', 2) + .2 * i, .35, .3))
        hp.append(('c%d' % (i + 1), w('func', 4) + .2 * i, .35, .16))
    seat = {'c1': 't3', 'c2': 't1', 'c3': 't2'}                            # chair -> the bear on it
    for i, n in enumerate(('t1', 't2', 't3')):
        hp.append((n, w('inj', 1) + .22 * i, .3, .13))
    for k, (c, b) in enumerate(seat.items()):
        hp += [(c, w('fwd', 1) + .33 * k, .33, .15), (b, w('fwd', 1) + .33 * k, .33, .15)]
        hp += [(c, w('onto', 0) + .35 * k, .33, .15), (b, w('onto', 0) + .35 * k, .33, .15)]
    hp.append(('c3', w('back', 8) - .1, .4, .2))                                # the empty blue seat
    hp.append(('c3', w('gen', 9), .4, .2))
    for i, n in enumerate(('t1', 't2', 't3')):
        hp.append((n, w('gen', 13) + .2 * i, .3, .13))
        hp.append((n, w('gen', 2) + .3 * i, .3, .13))
    for k, (c, b) in enumerate(seat.items()):
        hp += [(c, w('gen', 4) + .3 * k, .3, .12), (b, w('gen', 4) + .3 * k, .3, .12)]
    for i, n in enumerate(('t3', 't1', 't2')):
        hp += [(n, w('rule', 0) + .3 * i, .3, .12), ('c%d' % (1 + i), w('rule', 2) + .25 * i, .3, .12)]
    hp += [(n, w('rule', 6) + .22 * i, .3, .14) for i, n in enumerate(('t3', 't1', 't2'))]
    hp += [(c, w('rule', 9) + .2 * i, .3, .14) for i, c in enumerate(('c1', 'c2', 'c3'))]
    hp += [(n, w('rule', 11) + .2 * i, .3, .14) for i, n in enumerate(('t2', 't1', 't3'))]
    for i, n in enumerate(('t3', 't1', 't2')):
        hp += [(n, w('sets', 13) + .16 * i, .3, .12), ('c%d' % (1 + i), w('sets', 14) + .16 * i, .3, .12)]
        hp.append((n, w('sets', 4) - .1 + .2 * i, .3, .1))
    hp.append(('c4a', w('ge', 5) - .05, .4, .22))
    hp.append(('c5b', w('ask', 5) + .4, .4, .14))
    return m, mv, hp


def cams(T, m):
    """Each shot: (x, y, z of the point looked at, distance, degrees aside, degrees up, lens)."""
    w = T.at
    A = (10., 0., 1.6, 13.5, 24., 15., 40.)
    A1 = (10.7, 0., 1.6, 13.3, 22., 15., 40.)
    B = (11.9, 0., 1.6, 13.3, 20., 16., 40.)
    C0 = (1.4, 0., 1.5, 8.6, -28., 9., 40.)
    C1 = (.9, 0., 1.3, 7.4, -27., 8., 40.)
    C2 = (-.7, 0., 1.1, 7.4, -26., 8., 40.)
    ST = (X, -.5, 1.3, 10.6, 5., 13., 40.)
    ST2 = (X + .5, -.5, 1.3, 10.6, 5., 13., 40.)
    GH = (X, -.3, 1.5, 10.4, 9., 17., 40.)
    ST3 = (X + .8, -.5, 1.3, 13.4, 5., 13., 40.)
    ST3b = (X + .8, -.5, 1.3, 19., 5., 14., 40.)
    N0 = (12., 0., -1.5, 30., -84., 24., 40.)
    N1 = (12., 0., -1.5, 29., -84., 24., 40.)
    N2 = (12., 0., -1.5, 29., -84., 24., 40.)
    K4 = (X, -.5, 1.3, 10.6, 5., 13., 40.)
    K5 = (X + S, -.5, 1.3, 18.5, 4., 14., 40.)
    K6 = (sx(5) + .3, -.5, 1.05, 3.7, 0., 8., 40.)
    K7 = (sx(5) + .3, -.5, 1.05, 3.3, 0., 8., 40.)

    def at(t):
        if t >= m['end'] or t < 0:
            return A
        if t < m['but']:
            c = go(t, .6, 3.4, A, A1)
            return go(t, w('trap', 0) + .2, w('trap', 0) + 3.4, c, B)
        if t < m['func']:
            c = go(t, w('but', 5) - .3, w('but', 5) + .8, C0, C1)
            return go(t, w('but', 14), w('but', 14) + 1.3, c, C2)
        if t < m['back']:
            c = go(t, w('fwd', 3) - .1, w('fwd', 3) + .7, ST, ST2)
            return go(t, w('onto', 0) + .5, w('onto', 0) + 1.3, c, ST)
        if t < m['sets']:
            return go(t, w('back', 4), w('back', 4) + 1.0, GH, (X, -.3, 1.5, 10.4, 7., 19., 40.))
        if t < m['cutN']:
            GH2 = (X, -.3, 1.5, 10.4, 7., 19., 40.)
            gz = w('gen', 5) + .3
            DR = (X + .65, -.5, 1.3, 14.0, -6., 14., 40.)
            c = go(t, w('sets', 0) - .4, w('sets', 0) + .8, GH2, ST3)
            c = go(t, gz, w('gen', 6) - .3, c, DR)
            c = go(t, w('gen', 7) - .6, w('gen', 7) + .4, c, ST3) if t > w('gen', 6) else c
            return go(t, w('form', 0), w('form', 3), c, ST3b)
        if t < m['only']:
            c = go(t, w('form', 7), w('form', 7) + 1.6, N0, N1)
            return go(t, w('only', 0) - .1, w('only', 2) + .2, c, N2)
        if t >= m['c10']:
            return go(t, m['c10'], m['end'], K6, K7)
        return go(t, w('ask', 0) + .4, w('ask', 3) + .3, K4, K5)
    return at


def pose(t, T):
    m, mv, hp = plan(T)
    w = T.at
    obj = {}
    def h(name):
        return sum(hop(t, a, d, hh) for n, a, d, hh in hp if n == name)
    # the row
    for k in range(NB):
        x0 = k * S
        if t < m['func']:
            p = track(t, (x0, -.12, SEAT), [(m['jump'], .55, (x0 + S, -.12, SEAT), .5)])
        elif t < m['cutN']:
            p = (x0, -.12, SEAT)
        elif t < m['end']:
            p = (x0 + S, -.12, SEAT)
        else:
            p = (x0, -.12, SEAT)
        obj['r%d' % k] = (p[0], p[1], p[2] + h('r%d' % k))
    # the stage
    if m['func'] <= t < m['end']:
        for i in (1, 2, 3):
            obj['c%d' % i] = (sx(i), 0., h('c%d' % i))
        for n in ('t1', 't2', 't3'):
            p = track(t, *mv[n])
            obj[n] = (p[0], p[1], p[2] + h(n))
        a, b = mv['t4a'], mv['c4a']
        if w('le', 2) - .2 <= t <= w('le', 9) + .8:
            p = track(t, *a)
            obj['t4'] = p
        if w('ge', 2) - .1 <= t <= w('ge', 6) + .7:
            p = track(t, *b)
            obj['c4'] = (p[0], p[1], p[2] + h('c4a'))
        if w('ask', 1) - .2 <= t < m['c10']:
            obj['t4'] = track(t, *mv['t4b'])
            obj['t5'] = track(t, *mv['t5b'])
        if w('ask', 1) - .2 <= t:
            p = track(t, *mv['c4b'])
            obj['c4'] = p
            p = track(t, *mv['c5b'])
            obj['c5'] = (p[0], p[1], p[2] + h('c5b'))
    at = cams(T, m)(t)
    c = at[:3]
    loc = orbit(c, at[3], at[4], at[5])
    return {'objects': obj, 'cam': {'loc': loc, 'to': c, 'lens': at[6], 'fstop': 5.6, 'focus': c}}


def cuts(T):
    m = tm(T)
    return [m['but'], m['func'], m['back'], m['cutN'], m['only'], m['c10'], m['end']]


# ------------------------------------------------------------------ chalk
WALL = lambda x, z=0.: {'o': [x, WY - .02, z], 'u': [1, 0, 0], 'v': [0, 0, 1]}
FRONT = lambda x, y=-.7: {'o': [x, y, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
FLOOR = lambda x, y=0.: {'o': [x, y, .02], 'u': [1, 0, 0], 'v': [0, 1, 0]}
ENDW = {'o': [20.0, 0, 0], 'u': [0, -1, 0], 'v': [0, 0, 1]}


def ellipse(cx, cy, rx, ry, n=48, a0=-1.2, turns=1.05):
    return [(cx + rx * math.cos(a0 + 2 * math.pi * turns * k / n), cy + ry * math.sin(a0 + 2 * math.pi * turns * k / n)) for k in range(n + 1)]


def writing(T):
    m = tm(T)
    w, e, D = T.at, T.end, T.D
    ch = dict(col='cream')
    out = []
    q = w('but', 0) - .25
    out.append(dict(text='חח״ע ועל', a=-1., b=w('trap', 0) + .3, size=.6, write=0., plane=WALL(8.2, 0.), pos=(0, 6.2), **ch))
    out.append(dict(text='חח״ע ועל', a=D - .6, b=D + 1., size=.6, write=.3, plane=WALL(8.2, 0.), pos=(0, 6.2), **ch))
    out.append(dict(text='לא', a=w('trap', 5), b=q, size=1.0, write=.35, plane=WALL(8.2, 0.), pos=(0, 2.6), **ch))
    # chair 0
    out.append(dict(text='לא', a=m['but'], b=m['func'], size=1.3, write=0., plane=WALL(3.4), pos=(0, 4.0), **ch))
    out.append(dict(stroke=[(-.9, 4.9), (.9, 3.1)], a=w('but', 17), b=m['func'], write=.3, w=.1, plane=WALL(3.4), col='red', chalk=True))
    arc = [(.35 + .72 * u / 18, .95 + .95 * math.sin(math.pi * u / 18)) for u in range(19)]
    arc += [(.80, 1.22), (1.07, .93), (.74, .80)]
    out.append(dict(stroke=arc, a=w('but', 7) - .1, b=w('but', 13), write=.5, w=.06, plane=FRONT(0.), col='cream', chalk=True))
    # three bears, three chairs
    out.append(dict(text='חח״ע', a=w('inj', 6), b=e('back'), size=.8, write=.6, plane=WALL(X), pos=(1.2, 3.7), **ch))
    out.append(dict(text='על', a=w('onto', 6), b=e('back'), size=.95, write=.35, plane=WALL(X), pos=(-1.2, 3.7), **ch))
    for k, (i, j) in enumerate(((1, 2), (2, 3), (3, 1))):
        out.append(dict(stroke=[(sx(i) - X, -2.35), ((sx(i) + sx(j)) / 2 - X, -1.9 + .12 * k), (sx(j) - X, -1.25)], a=w('func', 9) + .35 * k + .1, b=w('inj', 3),
                        write=.3, w=.05, plane=FLOOR(X, 0.), col='cream', chalk=True))
    XC = X + .8
    out.append(dict(stroke=ellipse(0, 1.65, 3.2, .95), a=w('sets', 7), b=w('form', 3), write=.7, w=.07, plane=FRONT(XC), col='cream', chalk=True))
    out.append(dict(text='A', a=w('sets', 7) + .3, b=w('form', 3), size=1.0, write=.3, plane=FRONT(XC), pos=(-2.2, 3.0), **ch))
    out.append(dict(stroke=ellipse(0, .0, 3.3, 1.05), a=w('sets', 8), b=w('form', 3), write=.7, w=.07, plane=FLOOR(XC, -.05), col='cream', chalk=True))
    out.append(dict(text='B', a=w('sets', 8) + .3, b=w('form', 3), size=1.0, write=.3, plane=FRONT(XC, -3.4), pos=(-1.6, .2), **ch))
    out.append(dict(text='|A|=|B|', a=w('sets', 17), b=w('le', 2), size=.95, write=.6, plane=WALL(XC), pos=(0, 4.8), **ch))
    # the rule card
    out.append(dict(text='חח״ע', a=w('rule', 4), b=w('le', 2), size=.8, write=.4, plane=WALL(XC), pos=(1.2, 3.5), **ch))
    out.append(dict(text='על', a=w('rule', 4) + .1, b=w('le', 2), size=.8, write=.4, plane=WALL(XC), pos=(-1.2, 3.5), **ch))
    out.append(dict(stroke=ellipse(0., 3.7, 2.5, .65, a0=-1.6), a=w('rule', 5), b=w('le', 2), write=.7, w=.06, plane=WALL(XC), col='cream', chalk=True))
    for lab, fo, z, a_ in (('חח״ע:', '|A|≤|B|', 5.25, w('le', 9)), ('על:', '|A|≥|B|', 4.5, w('ge', 9))):
        out.append(dict(text=lab, a=a_, b=m['cutN'], size=.62, write=.5, plane=WALL(XC), pos=(1.5, z), **ch))
        out.append(dict(text=fo, a=a_, b=m['cutN'], size=.62, write=.5, plane=WALL(XC), pos=(-.7, z), **ch))
    # the endless row
    for lab, fo, z in (('חח״ע:', '|A|≤|B|', 7.2), ('על:', '|A|≥|B|', 6.1)):
        out.append(dict(text=lab, a=m['cutN'], b=w('form', 6), size=.9, write=0., plane=ENDW, pos=(.6, z), **ch))
        out.append(dict(text=fo, a=m['cutN'], b=w('form', 6), size=.9, write=0., plane=ENDW, pos=(-2.2, z), **ch))
    for k in range(3):
        x0 = k * S
        x1 = x0 + S - .1
        pts = [(x0 + .25 + (x1 - x0 - .25) * u / 18, -.6 - .85 * math.sin(math.pi * u / 18)) for u in range(19)]
        pts += [(x1 - .3, -.6 - .3), (x1, -.6), (x1 - .34, -.6 + .12)]
        out.append(dict(stroke=pts, a=w('form', 6) + .45 * k, b=m['only'], write=.4, w=.08, plane={'o': [0, 0, .87], 'u': [1, 0, 0], 'v': [0, 1, 0]}, col='cream', chalk=True))
    out.append(dict(text='f(n)=n+1', a=w('form', 9), b=m['only'], size=.95, write=.7, plane=ENDW, pos=(0, 7.0), **ch))
    out.append(dict(text='חח״ע', a=w('ans', 6), b=m['only'], size=.9, write=.45, plane=ENDW, pos=(2.4, 5.8), **ch))
    out.append(dict(text='לא על', a=w('only', 2), b=m['only'], size=.9, write=.4, plane=ENDW, pos=(-2.4, 5.8), **ch))
    # back to three and three: the rule card
    out.append(dict(text='|A|=|B|', a=m['only'], b=m['c10'], size=.95, write=.5, plane=WALL(X), pos=(0, 4.8), **ch))
    out.append(dict(text='חח״ע', a=m['only'] + .3, b=m['c10'], size=.95, write=.4, plane=WALL(X), pos=(1.5, 3.6), **ch))
    out.append(dict(text='על', a=m['only'] + .4, b=m['c10'], size=.95, write=.4, plane=WALL(X), pos=(-1.5, 3.6), **ch))
    return out


def solids(T):
    return {}


def sounds(T):
    m, mv, hp = plan(T)
    w = T.at
    out = []
    lands = lambda t, g, pan=0.: out.append(dict(kind='thump', t=t, gain=g, pan=pan, pitch=1.2))
    lands(.55, .4, -.3)
    lands(.6, .3, .3)
    lands(m['jump'] + .55, .4, -.3)
    lands(m['jump'] + .6, .3, .3)
    for n, (start, moves) in mv.items():
        for a, d, q, lift in moves:
            pan = max(-.5, min(.5, (q[0] - X) / 8))
            if lift:
                out.append(dict(kind='knock' if n[0] == 'c' else 'thump', t=a + d - .05, gain=.3, pan=pan, pitch=1.3))
            else:
                out.append(dict(kind='slide', t=a, len=d, gain=.22, pan=pan))
    for n, a, d, hh in hp:
        if n[0] == 'r' and a > .2 and a < 13:
            out.append(dict(kind='thump', t=a + d * .85, gain=.10, pan=.2, pitch=1.4))
        elif n[0] in 'tc' and n[1] in '12345':
            out.append(dict(kind='knock', t=a + d * .85, gain=.12, pan=-.2, pitch=1.6))
    out.append(dict(kind='thump', t=w('but', 7) + .3, gain=.12))
    for i in writing(T):
        if i.get('write'):
            out.append(dict(kind='pencil', t=i['a'], len=i['write'], gain=.12))
    return [s for s in out if 0 <= s['t'] <= T.D - .05]
