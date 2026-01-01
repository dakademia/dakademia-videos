"""8.14: a model of suitcase conveyors. A wide roller table under a tin cover (the first function, g), four roller conveyors (the second, f), three carts.
x right, y away from the camera, z up; everything runs down one slope, towards the camera."""
import math
import random

import bpy
import bmesh

from object_kit import base, lib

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

WARM, RED, COLD = (1., .62, .22), (.95, .02, .015), (.75, .9, 1.)
MATS, ROLL, LAMPS = {}, {}, []


def textures(tex):
    tex.wood('oak')
    tex.wood('slate', h=2048, w=2048)
    tex.smudge()


def glow(name, col, power):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    e, o = n.new('ShaderNodeEmission'), n.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value, e.inputs[1].default_value = (*col, 1), power
    l.new(e.outputs[0], o.inputs[0])
    return m


def empty(name):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh(name, V, F, mat, parent=None, smooth=False, bevel=0.):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = base.obj(name, me, mat, parent=parent)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bevel, 2
    for p in me.polygons:
        p.use_smooth = smooth
    return o


def sweep(name, fx, s0, s1, w, h0, h1, mat, parent=None, n=18):
    """a strip of width w that follows x = fx(s) on the slope, from height h0 to h1 above the rollers"""
    V, F = [], []
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        for dx, h in ((-w / 2, h0), (w / 2, h0), (w / 2, h1), (-w / 2, h1)):
            V.append(P(fx(s) + dx, s, h))
    for k in range(n):
        a, b = 4 * k, 4 * k + 4
        F += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    F += [(0, 1, 2, 3), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
    return mesh(name, V, F, mat, parent, bevel=.02)


def roller_mesh(w, r=.13, seg=20):
    """a steel roller along x, with one dark line so that its turning is seen"""
    V, F = [], []
    for x in (-w / 2, w / 2):
        V += [(x, r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    F = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    me = bpy.data.meshes.new('roller')
    me.from_pydata(V, [], F)
    me.update()
    for k, p in enumerate(me.polygons):
        p.use_smooth = k < seg
        p.material_index = 1 if k in (0, seg // 2) else 0
    return me


def rollers(key, spans, mat, parent=None):
    """spans = [(x0, x1, s)]: one roller each; the group turns together (prop spin_<key>)"""
    ROLL[key], cache = [], {}
    for x0, x1, s in spans:
        w = round(x1 - x0, 2)
        if w < .12:
            continue
        if w not in cache:
            cache[w] = roller_mesh(w)
            cache[w].materials.append(mat)
            cache[w].materials.append(MATS['line'])
        o = base.obj('r' + key, cache[w], None, P((x0 + x1) / 2, s, -.13), parent)
        ROLL[key].append(o)


def rollmat(key):
    m = lib.plain('steel' + key, (.62, .64, .66), .28, 0., 1.)
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = (*WARM, 1)
    b.inputs['Emission Strength'].default_value = 0
    MATS['glow' + key] = b
    return m


def suitcase(film, name, col):
    o = empty(name)
    skin = lib.enamel('skin' + name, col, .42, .25)
    base.rbox(name + 'b', 1.06, 1.36, .70, skin, (0, 0, 0), .12, o, 4)
    for y in (-.36, .36):
        base.rbox(name + 's', 1.10, .13, .74, MATS['strap'], (0, y, 0), .03, o, 2)
        base.rbox(name + 'k', .20, .17, .06, MATS['brass'], (.12, y, .37), .02, o, 2)
    for x in (-1, 1):
        for y in (-1, 1):
            base.rbox(name + 'c', .24, .24, .72, MATS['brass'], (x * .43, y * .58, 0), .09, o, 3)
    base.rbox(name + 'h1', .07, .07, .20, MATS['strap'], (-.20, 0, .42), .02, o, 2)
    base.rbox(name + 'h2', .07, .07, .20, MATS['strap'], (.20, 0, .42), .02, o, 2)
    base.rbox(name + 'h', .48, .10, .08, MATS['strap'], (0, 0, .52), .035, o, 3)
    film.add(name, o)


def frame_box(film, name, mat, sx, sy, sz, r):
    """only the edges of a box: an idea of a suitcase, not a suitcase"""
    o = empty(name)
    for a in (-1, 1):
        for b in (-1, 1):
            base.rbox(name, sx + r, r, r, mat, (0, a * sy / 2, b * sz / 2), r / 3, o, 1)
            base.rbox(name, r, sy + r, r, mat, (a * sx / 2, 0, b * sz / 2), r / 3, o, 1)
            base.rbox(name, r, r, sz + r, mat, (a * sx / 2, b * sy / 2, 0), r / 3, o, 1)
    film.add(name, o)


def cart(film, k):
    o = empty('cart%d' % k)
    c, d, z0, z1 = MATS['cart'], MATS['rim'], FLOOR, 1.30
    base.rbox('c', 2.0, 1.95, .08, c, (0, 0, z0 - .04), .02, o)
    for x in (-1, 1):
        base.rbox('c', .08, 1.95, z1 - z0 + .1, c, (x * .98, 0, (z0 + z1) / 2), .02, o)
        base.rbox('c', .13, 2.1, .10, d, (x * .98, 0, z1 + .03), .04, o)
    for y in (-1, 1):
        base.rbox('c', 2.0, .08, z1 - z0 + .1, c, (0, y * .96, (z0 + z1) / 2), .02, o)
        base.rbox('c', 2.1, .13, .10, d, (0, y * .96, z1 + .03), .04, o)
        for x in (-1, 1):
            w = base.obj('w', lib.disc('wheel', .24, .14, .03, 32), MATS['line'], (x * .86, y * .72, .24), o)
            w.rotation_euler = (0, math.pi / 2, 0)
            base.rbox('c', .07, .07, .34, d, (x * .80, y * .72, .46), .02, o)
    film.add('cart%d' % k, o)


def build(film, T):
    random.seed(8)
    M = MATS
    M['line'] = lib.plain('line', (.03, .03, .035), .5)
    M['strap'] = lib.plain('strap', (.13, .055, .025), .5, .2)
    M['brass'] = lib.plain('brass', (.78, .55, .22), .3, .1, 1.)
    M['rim'] = lib.plain('rim', (.55, .57, .60), .3, 0., 1.)
    M['cart'] = lib.enamel('cart', (.72, .70, .64), .35, .3)
    M['tin'] = lib.enamel('tin', (.10, .27, .30), .33, .35)
    M['rubber'] = lib.plain('rubber', (.02, .02, .022), .7)
    wood = lib.woodm('oak', 'oak', (.35, .35, .35), .42, .25)
    base.table(lib.woodm('table', 'slate', (.09, .09, .09), .6, 0., bump=.3, tint=(.34, .40, .46)))

    # the wide table (g)
    rollers('U', [(-3.85, 3.85, -5.66 + .345 * k) for k in range(34)], rollmat('U'))
    for x in (-3.98, 3.98):
        sweep('side', lambda s, x=x: x, -5.9, 6.05, .20, -.42, .16, wood, n=2)
    for s in (-5.85, 6.0):
        sweep('end', lambda s: 0., s - .05, s + .05, 7.9, -.42, -.24, wood, n=1)
    # ways on it: the funnel, the guides under the cover
    for q in (-1, 1):
        sweep('funnel', lambda s, q=q: q * (3.55 - 1.65 * sm(-3., 1., s)), -4.2, 2.2, .10, .0, .34, M['brass'])
    sep = {'sepA': (0, 1, 1), 'sepB': (1, 2, 0), 'sepC': (2, 2, 0)}
    a = sweep('sepA', lambda s: (xs(0, 0, s) + xs(1, 1, s)) / 2, 2.5, 5.9, .11, .0, .36, M['brass'])
    film.add('sepA', a)
    sweep('sepB', lambda s: (xs(1, 1, s) + xs(2, 2, s)) / 2, 2.5, 5.9, .11, .0, .36, M['brass'])
    sweep('sepC', lambda s: xs(2, 2, s) + .95 - .0 * s, 2.5, 5.9, .11, .0, .36, M['brass'])
    sweep('sepD', lambda s: xs(0, 0, s) - .78, 2.5, 5.9, .11, .0, .36, M['brass'])
    d = sweep('arm', lambda s: .68 + (-2.12 - .68) * (s - 2.5) / 3.4, 2.5, 5.9, .20, .0, .46, lib.enamel('arm', (.86, .42, .06), .3, .4))
    film.add('arm', d)

    # the four conveyors (f); the last one can be taken away
    bd = empty('beltD')
    film.add('beltD', bd)
    for b, key in enumerate('ABCD'):
        fx = lambda s, b=b: xs(min(b, 2), b, s)
        par = bd if b == 3 else None
        spans = []
        for k in range(14):
            s = 6.35 + .345 * k
            x0, x1 = fx(s) - .68, fx(s) + .68
            if b == 3:
                x0 = max(x0, xs(2, 2, s) + .72)
            spans.append((x0, x1, s))
        rollers(key, spans, rollmat(key), par)
        sweep('rail', lambda s: fx(s) - .78, 6.2, 11.0, .13, -.36, .16, wood, None) if b < 3 else None
        if b < 2:
            sweep('rail', lambda s: fx(s) + .78, 6.2, 11.0, .13, -.36, .16, wood, None)
        elif b == 2:
            sweep('rail', lambda s: fx(s) + .78, 6.2, 7.75, .13, -.36, .16, wood, None)
        else:
            sweep('rail', lambda s: fx(s) + .78, 6.2, 11.0, .13, -.36, .16, wood, par)
            sweep('rail', lambda s: fx(s) - .78, 6.2, 7.75, .13, -.36, .16, wood, par)
            for s in (6.5, 10.6):
                x, y, z = P(fx(s) + .78, s, -.3)
                base.rbox('leg', .16, .16, z, wood, (x, y, z / 2), .02, par)
    for x, s in ((-3.95, -5.4), (3.95, -5.4), (-3.95, -.5), (3.95, -.5), (-3.95, 5.6), (3.95, 5.6), (-3.7, 10.6), (-1.95, 10.6), (-.85, 10.6), (.85, 10.6), (1.65, 10.6)):
        _, y, z = P(x, s, -.38)
        base.rbox('leg', .18, .18, z, wood, (x, y, z / 2), .02)

    # the cover of the wide table
    V = []
    for s, w in ((1.75, 2.15), (6.1, 4.12)):
        for x, h in ((-w, .0), (-w, 1.25), (-w + .45, 1.62), (w - .45, 1.62), (w, 1.25), (w, .0)):
            V.append(P(x, s, h))
    F = [(j, j + 1, j + 7, j + 6) for j in range(5)]
    hood = mesh('hood', V, F, M['tin'])
    so = hood.modifiers.new('s', 'SOLIDIFY')
    so.thickness = .07
    be = hood.modifiers.new('b', 'BEVEL')
    be.width, be.segments = .03, 2
    for s, w in ((1.80, 2.05), (6.05, 4.02)):
        n = int(w / .17)
        for k in range(n):
            x = -w + .06 + (2 * w - .12) * (k + .5) / n
            sweep('flap', lambda s_, x=x: x, s - .02, s + .02, 2 * w / n - .03, .10 + .06 * (k % 2), 1.45 if abs(x) < w - .4 else 1.2, M['rubber'], hood, 1)
        sweep('lip', lambda s_: 0., s - .07, s + .07, 2 * w - .7, 1.36, 1.66, M['brass'], hood, 1)
    film.add('hood', hood)

    for k in range(3):
        cart(film, k)
    suitcase(film, 'bag0', (.035, .13, .42))
    suitcase(film, 'bag1', (.80, .46, .05))
    suitcase(film, 'bag2', (.06, .30, .13))
    ghost, red, warm = glow('ghost', (.80, .92, 1.), 5.), glow('red', RED, 1.6), glow('warm', (1., .72, .35), 14.)
    for n in ('gh0', 'gh1'):
        frame_box(film, n, ghost, 1.06, 1.36, .70, .05)
    for n in ('red0', 'red1'):
        o = empty(n)
        for y in (-.02,):
            base.rbox(n, 1.20, .16, .05, red, (0, y, .40), .02, o, 2)
            base.rbox(n, 1.20, .16, .05, red, (0, y, -.33), .02, o, 2)
            for x in (-.58, .58):
                base.rbox(n, .05, .16, .76, red, (x, y, .03), .02, o, 2)
        film.add(n, o)
    for k in range(4):
        film.add('bar%d' % k, base.rbox('bar', 1.30, .10, .05, warm, (0, 0, 0), .02))
    for k in range(3):
        me = lib.lathe('dot', [(0, -.2)] + [(.2 * math.cos(a), .2 * math.sin(a)) for a in (-1.1, -.6, 0, .6, 1.1)] + [(0, .2)], 24, 80)
        film.add('dot%d' % k, base.obj('dot', me, warm))
    for k in range(12):
        film.add('sp%d' % k, base.rbox('sp', .07, .07, .07, ghost, (0, 0, 0), .01, None, 1))

    # a second line, far behind: quiet, out of focus
    for z in (4.2, 9.4):
        base.rbox('far', 60, 2.2, .45, wood, (0, 19., z), .05)
        for x in range(-27, 28, 9):
            base.rbox('farleg', .35, .35, 12, wood, (x, 20.2, 5.), .05)
    base.rbox('wall', 90, .5, 40, lib.plain('wall', (.045, .075, .095), .8), (0, 25., 15.), .05)
    for k in range(18):
        film.add('far%d' % k, base.rbox('farbag', 1.9, 1.3, 1.1, [lib.plain('f0', (.25, .09, .06), .5), lib.plain('f1', (.10, .16, .24), .5), lib.plain('f2', (.32, .26, .16), .5)][k % 3], (0, 0, 0), .15))

    base.studio(1.75, exposure=.30)
    LAMPS[:] = [(o.data, o.data.energy, o.name) for o in bpy.data.objects if o.type == 'LIGHT']
    MATS['world'] = bpy.context.scene.world.node_tree.nodes['Background']


def apply(film, props):
    for key, objs in ROLL.items():
        a = props.get('spin' + key, 0.)
        for o in objs:
            o.rotation_euler = (a + TH, 0, 0)
        MATS['glow' + key].inputs['Emission Strength'].default_value = .26 * props.get('glow' + key, 0.)
    light = props.get('light', 1.)
    for d, e, n in LAMPS:
        d.energy = e * (light if n != 'key' else .15 + .85 * light)
    MATS['world'].inputs[1].default_value = .20 * light
