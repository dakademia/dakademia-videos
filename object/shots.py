"""7.99 summary of unit 7: a wooden mobile (sun, moon, star, cloud) hanging from a beam in front of a chalkboard wall.
The motion is the proof: colour = the pieces that turn together (equivalence, a partition drawn in chalk), the strings = the order
(whatever hangs under a piece rises with it, and only with it). Times are always taken from the words, never typed.
x right, y away from the camera, z up; the beam's centre is z = 0. Points are (x, z) in the plane of the mobile (y = 0)."""
import math

from object_kit.core import clamp, ease, go, keys, orbit

# ------------------------------------------------------------------ geometry (the same numbers as scene.shapes(): check_geom in the report)
AX = -.20                              # x of the beam's knot
ANCH = (AX, -.15)
L0 = .86                               # the string from the beam to the sun
HANG = {'sun': .909}                   # from the sun's knot down to its lowest point (where its two strings are tied)
HOOK_MOON = (0., -.9985)             # where the star's string is tied to the moon, relative to the moon's knot (at rest)
TILT0 = -.241                          # the moon hangs by a knot a little to the side of its centre of mass, so it leans
VM = (-1.30, -.68)                     # from the sun's lowest point to the knot of the moon
VC = (1.45, -.68)                      # ... and to the knot of the cloud
LS0 = .45                              # from the moon's lowest point to the knot of the star
YW = .99                               # chalk lies on the wall, just in front of it
WALL = {'o': [0, YW, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}
MOBILE = {'o': [0, 0, 0], 'u': [1, 0, 0], 'v': [0, 0, 1]}           # the plane of the mobile (for light on the strings)
SIZE = .46
Y0, Y1 = 1.165, .59                    # the two chalk lines above the beam (z of the baseline)
FADE_ROUND = .12

# ------------------------------------------------------------------ the cameras
VIEWS = {   # centre, distance, degrees aside, degrees up, lens
    'A': ((0., 0., -2.32), 14.0, 0., 1.5, 50),                 # front
    'B': ((0., 0., -2.55), 14.4, 20., 2., 50),                 # three quarters, from the right
    'C': ((0., 0., -2.50), 14.4, -10., -10., 50),              # low, looking up
}


def cam_loc(n):
    c, r, az, el, _ = VIEWS[n]
    return orbit(c, r, az, el)


def wall_pt(p, n):
    """Where on the wall the camera `n` sees the point p = (x, z) of the mobile's plane (y = 0)."""
    C = cam_loc(n)
    lam = (YW - C[1]) / (0 - C[1])
    return (C[0] + lam * (p[0] - C[0]), C[2] + lam * (p[1] - C[2]))


def wall_k(n):
    C = cam_loc(n)
    return (YW - C[1]) / (0 - C[1])


# ------------------------------------------------------------------ small helpers of motion
def hump(t, a, d, h):
    """Up and down once, smooth at both ends."""
    u = (t - a) / d
    return h * math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.


def track(t, K):
    return keys(t, K, ease)


def turn(t, a, d):
    """One turn about the string (360 degrees) that starts and ends at rest; 0 when nothing turns."""
    u = (t - a) / d
    return 2 * math.pi * ease(u) if 0 < u < 1 else 0.


def swing(t, a, d, amp, n=2):
    """A damped pendulum that starts and ends at rest (amp in degrees, n swings)."""
    u = (t - a) / d
    if not 0 < u < 1:
        return 0.
    return math.radians(amp) * math.sin(2 * math.pi * n * u) * math.sin(math.pi * u) ** 2


def rot(p, c, a):
    dx, dz = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * math.cos(a) + dz * math.sin(a), c[1] - dx * math.sin(a) + dz * math.cos(a))


def unit(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n)


DM, DC = unit(VM), unit(VC)
LM, LC = math.hypot(*VM), math.hypot(*VC)


# ------------------------------------------------------------------ what moves when (every time from a word)
def plan(T):
    w, e = T.at, T.end
    P = {}
    # the strings carry: the sun's string gathers (everything below rises), the moon's string gathers (moon and star rise),
    # the star's own string gathers (the star alone), the cloud's string gathers (the cloud alone)
    P['sun'] = [(w('e2', 2), .70, .10),                      # "strings": a tug, everything hangs on it
                (w('p9', 8), .55, .12),                       # "exactly one": a jump in its own line
                (w('u11', 4), .70, .10),                      # "hangs": the strings tighten
                (w('z18', 5), 1.40, .46)]                     # "under": the whole mobile up and down
    P['sun_hold'] = [(w('d12', 3) - .02, .85, w('d12', 10) - .25, .85, .45)]       # (rise at, seconds, lower at, seconds, height)
    P['moon'] = [(w('p9', 8) + .25, .55, .14)]
    P['moon_hold'] = [(w('d12', 1) - .02, .80, w('d12', 10) - .25, .85, .62),
                      (w('o14', 7) + .02, .50, w('o14', 7) + .62, .45, .55)]
    P['star'] = [(w('p9', 8) + .45, .55, .20)]
    P['star_hold'] = [(w('a13', 1) - .04, .95, w('a13', 9) + .45, .80, .27),
                      (w('o14', 9) - .04, .45, w('o14', 9) + .60, .45, .27)]
    P['cloud'] = [(w('p9', 8) + .65, .55, .14)]
    # turns about the string: name -> [(start, seconds)]
    P['spin'] = {
        'sun': [(w('e2', 3), .75), (w('r3', 6), .90), (w('f4', 4), .80), (w('e7', 8), .80), (w('p9', 3), .75), (w('u11', 10), .80), (w('o14', 6), .55), (w('z18', 1), .80)],
        'moon': [(w('e2', 4), .75), (w('r3', 6), .90), (w('f4', 4) + .10, .80), (w('e7', 8), .80), (w('p9', 3), .75), (w('u11', 10) + .10, .80), (w('o14', 6), .55), (w('z18', 1), .80)],
        'star': [(w('e2', 6), .75), (w('r3', 6), .90), (w('f4', 4) + .20, .80), (w('e7', 8), .80), (w('p9', 3), .75), (w('u11', 10) + .20, .80), (w('o14', 6), .55), (w('z18', 1), .80)],
        'cloud': [(w('e2', 7), .75), (w('f4', 4) + .30, .80), (w('p9', 4) + .45, .75), (w('u11', 10) + .30, .80), (w('o14', 6), .55)],
    }
    # the first sway of the sun, and the last sentence's rock of the star and the cloud
    P['sway'] = (.08, 2.9)
    P['rock'] = {'star': (w('l16', 0), 1.25, 13), 'cloud': (w('l16', 1), 1.25, 11)}
    return P


_cache = {}


def mobile(t, T):
    """-> positions (x, z) of the knots and of the lowest points, the tilt and the spin of every shape, the four strings."""
    if id(T) not in _cache:
        _cache[id(T)] = plan(T)
    P = _cache[id(T)]
    lift = sum(hump(t, a, d, h) for a, d, h in P['sun'])
    for a, da, b, db, h in P['sun_hold']:
        lift += track(t, [(a, 0.), (a + da, h), (b, h), (b + db, 0.)])
    sm = sum(hump(t, a, d, h) for a, d, h in P['moon'])
    for a, da, b, db, h in P['moon_hold']:
        sm += track(t, [(a, 0.), (a + da, h), (b, h), (b + db, 0.)])
    ss = sum(hump(t, a, d, h) for a, d, h in P['star'])
    for a, da, b, db, h in P['star_hold']:
        ss += track(t, [(a, 0.), (a + da, h), (b, h), (b + db, 0.)])
    sc = sum(hump(t, a, d, h) for a, d, h in P['cloud'])
    a0, d0 = P['sway']
    th = swing(t, a0, d0, 3.6, 2)                       # the whole mobile, about the beam
    dm, dc = .55 * swing(t - .22, a0, d0 + .0, -3.6, 2), .70 * swing(t - .30, a0, d0, 3.6, 2)     # the branches, a little late
    ds = .8 * swing(t - .45, a0, d0 + .0, 3.6, 2)
    tau = {'sun': 0., 'moon': 0., 'star': 0., 'cloud': 0.}
    for k, (a, d, amp) in P['rock'].items():
        tau[k] = swing(t, a, d, amp, 2)
    Ts = (ANCH[0], ANCH[1] - (L0 - lift))
    Hs = (Ts[0], Ts[1] - HANG['sun'])
    M = (Hs[0] + DM[0] * (LM - sm), Hs[1] + DM[1] * (LM - sm))
    hk = rot(HOOK_MOON, (0., 0.), TILT0)
    Hm = (M[0] + hk[0], M[1] + hk[1])
    S = (Hm[0], Hm[1] - (LS0 - ss))
    C = (Hs[0] + DC[0] * (LC - sc), Hs[1] + DC[1] * (LC - sc))
    # the branches swing about the sun's lowest point, the star about the moon's lowest point
    M, Hm = rot(M, Hs, dm), rot(Hm, Hs, dm)
    S = rot(rot(S, Hs, dm), Hm, ds)
    C = rot(C, Hs, dc)
    pts = {'Ts': Ts, 'Hs': Hs, 'M': M, 'Hm': Hm, 'S': S, 'C': C}
    pts = {k: rot(v, ANCH, th) for k, v in pts.items()}
    tilt = {'sun': th, 'moon': th + dm + TILT0, 'star': th + dm + ds + tau['star'], 'cloud': th + dc + tau['cloud']}
    spin = {k: sum(turn(t, a, d) for a, d in v) for k, v in P['spin'].items()}
    return pts, tilt, spin, th


def string_pose(a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    return (a[0], 0., a[1], 0., math.atan2(-dz, dx), 0.), math.hypot(dx, dz)


def pose(t, T):
    pts, tilt, spin, th = mobile(t, T)
    obj, props = {}, {}
    for name, key in (('sun', 'Ts'), ('moon', 'M'), ('star', 'S'), ('cloud', 'C')):
        x, z = pts[key]
        obj[name] = (x, 0., z, spin.get(name, 0.), -math.pi / 2 + tilt[name], 0.)
    for name, a, b in (('st_top', ANCH, pts['Ts']), ('st_sm', pts['Hs'], pts['M']), ('st_sc', pts['Hs'], pts['C']), ('st_ms', pts['Hm'], pts['S'])):
        obj[name], props[name] = string_pose(a, b)
    # the camera stands still in each view and moves between them
    move = [(T.at('e7', 10) + .62, 1.0, 'B'), (T.at('u11', 0) + .10, 1.5, 'C'), (T.end('o14') + .10, 1.0, 'A'),
            (T.end('m15') + .20, .80, 'B'), (T.end('h17') + .05, 2.2, 'A')]
    flat_c = lambda n: (*VIEWS[n][0], VIEWS[n][1], VIEWS[n][2], VIEWS[n][3])
    cur = flat_c('A')
    for a, d, n in move:
        cur = go(t, a, a + d, cur, flat_c(n))
    cx, cy, cz, r, az, el = cur
    loc = orbit((cx, cy, cz), r, az, el)
    return {'objects': obj, 'props': props,
            'cam': {'loc': loc, 'to': (cx, cy, cz), 'lens': 50, 'fstop': 6.3, 'focus': (0., 0., -2.2)}}


# ------------------------------------------------------------------ chalk
def on_wall(path, n):
    return [wall_pt(p, n) for p in path]


def bezier(p0, p1, p2, n=30):
    return [((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * p1[1] + u * u * p2[1])
            for u in (k / (n - 1) for k in range(n))]


def head(path, size=.17):
    """Two short strokes of an arrowhead at the end of a path."""
    (x0, z0), (x1, z1) = path[-4], path[-1]
    a = math.atan2(z1 - z0, x1 - x0)
    return [[(x1 + size * math.cos(a + math.pi + s * .5), z1 + size * math.sin(a + math.pi + s * .5)), (x1, z1)] for s in (-1, 1)]


def centres(T):
    """Rough circles (centre, radius) of the four shapes at rest, in the plane of the mobile."""
    pts = mobile(0., T)[0]
    return {'sun': ((pts['Ts'][0], pts['Ts'][1] - .46), .50), 'moon': ((pts['M'][0] + .12, pts['M'][1] - .49), .55),
            'star': ((pts['S'][0], pts['S'][1] - .46), .55), 'cloud': ((pts['C'][0], pts['C'][1] - .37), .80)}


def blob(circles, margin, n=72):
    """The outline of the union of discs (found by walking out of the middle disc along n rays), smoothed; the last point is the first."""
    cs = [(c, r + margin) for c, r in circles]
    o = cs[len(cs) // 2][0]
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        d = 0.
        while d < 6 and any(math.hypot(o[0] + d * math.cos(a) - c[0], o[1] + d * math.sin(a) - c[1]) <= r for c, r in cs):
            d += .01
        out.append((o[0] + d * math.cos(a), o[1] + d * math.sin(a)))
    for _ in range(3):
        out = [(.25 * out[i - 1][0] + .5 * out[i][0] + .25 * out[(i + 1) % n][0], .25 * out[i - 1][1] + .5 * out[i][1] + .25 * out[(i + 1) % n][1]) for i in range(n)]
    return out + [out[0]]


def classes(T):
    """The two loops of chalk (in the plane of the mobile): the yellow shapes, and the cloud."""
    c = centres(T)
    (cx, cz), r = c['cloud']
    sun, moon, star = (c[k][0] for k in ('sun', 'moon', 'star'))
    mid = lambda a, b, f, r: (((a[0] + (b[0] - a[0]) * f), (a[1] + (b[1] - a[1]) * f)), r)
    chain = [c['sun'], mid(sun, moon, .33, .36), mid(sun, moon, .67, .36), c['moon'], mid(moon, star, .5, .36), c['star']]
    return blob(chain[:-1] + [(c['star'][0], .47)], .28), blob([((cx - .36, cz), .40), ((cx + .36, cz), .40)], .30)


def writing(T):
    w, e = T.at, T.end
    D = T.D
    out = []

    def ch(text, a, b, x=0., z=Y0, write=.55, size=SIZE, view=None):
        if view:
            x, z = wall_pt((x, z), view)
        out.append(dict(plane=WALL, col='cream', text=text, a=a, b=b, size=size, write=write, pos=(x, z)))

    def stroke(path, a, b, write, wd=.05, n='A', plane=WALL):
        out.append(dict(plane=plane, col='cream', chalk=True, stroke=on_wall(path, n) if plane is WALL else path, a=a, b=b, write=write, w=wd, seed=len(out) + 3))

    # --- the relation: a ~ b, a ~ a, a ~ b => b ~ a, a ~ b and b ~ c => a ~ c, and the name
    ch('a ~ b', w('r3', 3), w('f4', 4))
    ch('a ~ a', w('f4', 4), w('t6', 11))
    ch('a ~ b ⇒ b ~ a', w('s5', 8), w('t6', 11), z=Y1)
    ch('a ~ b, b ~ c ⇒ a ~ c', w('t6', 11), w('e7', 8), write=.8)
    ch('יחס שקילות ~', w('e7', 1), w('c8', 5), z=Y1)
    # --- arcs of chalk between the shapes (front view): sun to moon and back, moon to star, sun to star
    c = centres(T)
    sun, moon, star, cloud = (c[k][0] for k in ('sun', 'moon', 'star', 'cloud'))
    arcs = {
        'sm': bezier((sun[0] - .64, sun[1] - .05), (sun[0] - 1.50, sun[1] + .10), (moon[0] - .50, moon[1] + .86), 30),
        'ms': bezier((moon[0] + .72, moon[1] - .46), (sun[0] + .62, sun[1] - 1.55), (sun[0] + .12, sun[1] - .66), 30),
        'mt': bezier((moon[0] - .50, moon[1] - .45), (moon[0] - .98, (moon[1] + star[1]) / 2 + .1), (star[0] - .52, star[1] + .42), 24),
        'st': bezier((sun[0] + .58, sun[1] - .22), (sun[0] + .62, star[1] - .35), (star[0] + .74, star[1] + .38), 40),
    }
    gone = e('e7') + .10
    for nm, a, wr in (('sm', w('s5', 0), .8), ('ms', w('s5', 4), .6), ('mt', w('t6', 3), .6), ('st', w('t6', 6), .85)):
        stroke(arcs[nm], a, gone, wr)
        for hd in head(arcs[nm]):
            stroke(hd, a + wr, gone, .12)
    for nm, a in (('sm', w('e7', 9)), ('ms', w('e7', 9)), ('st', w('e7', 10)), ('sm', w('s5', 10)), ('ms', w('s5', 10)), ('sm', w('t6', 0))):       # the arcs light up when their property is named
        stroke(arcs[nm], a, a + .75, .28, .095)
    # --- the classes: a loop around the yellow shapes, one around the cloud (three quarters view)
    yel, cld = classes(T)
    out_loops = e('p10') + 1.40
    stroke(yel, w('c8', 0), out_loops, 1.3, .055, 'B')
    stroke(cld, w('c8', 7), out_loops, .8, .055, 'B')
    for lp in (yel, cld):
        for a in (w('p10', 3), w('p9', 13)):
            stroke(lp, a, a + .8, .35, .10, 'B')
    ch('[שמש]', w('c8', 5), w('p10', 6), x=cloud[0] + .05, z=sun[1] + .12, view='B')
    ch('חלוקה', w('p10', 5), w('u11', 7))
    # --- the order: a <= b ...
    ch('a ≤ b', w('u11', 7), w('d12', 6))
    ch('a ≤ b, b ≤ c ⇒ a ≤ c', w('d12', 6), w('a13', 8), write=.8)
    ch('a ≤ b, b ≤ a ⇒ a = b', w('a13', 8), w('o14', 6), z=Y0 + .25, write=.8)
    ch('סדר חלקי ≤', w('o14', 1), w('m15', 3) - .15, z=Y1 + .25)
    # --- the message: two lines, loops again (front view), then the strings light up
    ch('שקילות(~): חלוקה', w('m15', 3), e('l16', 9), write=.6)
    ch('סדר(≤): מי מתחת למי', w('m15', 4), e('l16', 9), z=Y1, write=.7)
    stroke(yel, w('m15', 3), w('m15', 4) + .05, .55, .055, 'A')
    stroke(cld, w('m15', 3) + .2, w('m15', 4) + .05, .40, .055, 'A')
    # the strings, in the plane of the mobile
    pts = mobile(0., T)[0]
    strings = {'ms': (pts['Hm'], pts['S']), 'sm': (pts['Hs'], pts['M']), 'sc': (pts['Hs'], pts['C'])}
    lit = []
    for k, (p, q) in strings.items():
        lit.append([p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q])
    for path in lit:
        stroke(path, w('m15', 4), e('m15') + .8, .5, .06, plane=MOBILE)
    # --- the picture of the order: the strings light up from below, a dotted chalk line star -> sun is rubbed out, the name
    for (k, path), a in zip(zip(strings, lit), (w('h17', 0), w('h17', 0) + .5, w('h17', 0) + 1.0)):
        stroke(path, a + .03, w('z18', 0) - .1, .4, .06, plane=MOBILE)
    dotted = bezier((star[0] + .74, star[1] + .30), (sun[0] + .55, star[1] + .35), (sun[0] + .12, sun[1] - .66), 60)
    k = 0
    for i in range(0, 60 - 4, 7):
        stroke(dotted[i:i + 4], w('h17', 5) + .05 * k, w('h17', 7) + .15, .08, .05, 'B')
        k += 1
    lab = wall_pt((cloud[0] - .09, cloud[1] - 1.05), 'A')
    ch('דיאגרמת', w('h17', 12), w('z18', 7), x=lab[0], z=lab[1] - 0.02, size=.40)
    ch('האסה', w('h17', 12) + .25, w('z18', 7), x=lab[0], z=lab[1] - .50, size=.40)
    # --- the message again, and where the page is
    end = e('z18') + 1.5
    ch('שקילות(~): חלוקה', w('z18', 1), end, write=.6)
    ch('סדר(≤): מי מתחת', w('z18', 4), end, z=Y1, write=.6)
    ch('בתיאור', w('z18', 9), end, x=lab[0], z=lab[1] - .02, size=.40)
    a0 = wall_pt((cloud[0] - .09, cloud[1] - 1.35), 'A')
    a1 = wall_pt((cloud[0] - .09, cloud[1] - 1.90), 'A')
    arrow = [a0, a1]
    out.append(dict(plane=WALL, col='cream', chalk=True, stroke=[a0, (a0[0], (a0[1] + a1[1]) / 2), a1], a=w('z18', 9) + .3, b=end, write=.35, w=.05, seed=91))
    for s in (-1, 1):
        out.append(dict(plane=WALL, col='cream', chalk=True, stroke=[(a1[0] + s * .15, a1[1] + .17), a1], a=w('z18', 9) + .65, b=end, write=.12, w=.05, seed=92 + s))
    return out


def sounds(T):
    """Wood when a shape comes to rest, string when it gathers, chalk for the writing, air for the first sway. From the same lists as the moves."""
    P = plan(T)
    out = [dict(kind='air', t=.1, len=1.6, gain=.10, pan=0.)]
    X = {'sun': -.2, 'moon': -1.4, 'star': -1.4, 'cloud': 1.1}
    for name, v in P['spin'].items():
        for a, d in v:
            out.append(dict(kind='knock', t=a + d - .04, gain=.13, pan=max(-.6, min(.6, X[name] / 3)), pitch=1.5 if name != 'cloud' else 1.15))
    for key, x in (('sun', -.2), ('moon', -1.4), ('star', -1.4), ('cloud', 1.1)):
        for a, d, h in P.get(key, []):
            out += [dict(kind='slide', t=a, len=d * .5, gain=.10, pan=x / 3, pitch=1.2), dict(kind='knock', t=a + d - .05, gain=.14, pan=x / 3, pitch=1.3)]
        for a, da, b, db, h in P.get(key + '_hold', []):
            out += [dict(kind='slide', t=a, len=da, gain=.11, pan=x / 3, pitch=1.1), dict(kind='knock', t=a + da - .03, gain=.15, pan=x / 3, pitch=1.4),
                    dict(kind='slide', t=b, len=db, gain=.10, pan=x / 3, pitch=.9), dict(kind='knock', t=b + db - .03, gain=.15, pan=x / 3, pitch=1.2)]
    for k, (a, d, amp) in P['rock'].items():
        out.append(dict(kind='air', t=a, len=d, gain=.08, pan=0.))
    for i in writing(T):
        out.append(dict(kind='pencil', t=i['a'], len=max(.12, min(i['write'], 1.4)), gain=.12 if i.get('text') else .09, pan=0.))
    out.append(dict(kind='pencil', t=T.D - 1.0, len=.35, gain=.12))
    return [s for s in out if 0 <= s['t'] < T.D - .05]
