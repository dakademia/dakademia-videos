"""8.4: a heavy desk calculator with a paper tape, on an oak desk. x right, y away from the camera, z up.
Sizes and places that shots.py also needs are kept in both files as the same numbers."""
import math

import bpy
import skia

from object_kit import base, ink, lib

TH = math.atan(.885 / 1.81)                       # the slope of the display face
PHI = math.radians(55)                            # the tape leans back
SLOT = (0., 3.05, 2.30)
PAPER = (231, 227, 214)
BLUE, DARK = (24, 62, 170), (22, 22, 30)
COLS, ROWS = (-1.8, 0., 1.8), (.20, -.95, -2.10, -3.25)
KEYS = {'7': (0, 0), '8': (1, 0), '9': (2, 0), '4': (0, 1), '5': (1, 1), '6': (2, 1), '1': (0, 2), '2': (1, 2), '3': (2, 2),
        'pm': (0, 3), '0': (1, 3), 'sq': (2, 3)}
PRINT = {'r1': ('(−3)', '9'), 'r2': ('3', '9'), 'r3': ('0', '0'), 'r4': ('2', '4')}
TAPE = 7.25                                       # the whole tape: at the end its lower edge stands at the slot
SEG = {'a': (0, .585, 1), 'b': (.31, .2925, 0), 'c': (.31, -.2925, 0), 'd': (0, -.585, 1), 'e': (-.31, -.2925, 0), 'f': (-.31, .2925, 0), 'g': (0, 0, 1)}
GLOW = 1.35
_lit = []


def face(x, s, lift):
    c, n = math.cos(TH), math.sin(TH)
    return (x, 1.855 + s * c - lift * n, 1.7425 + s * n + lift * c)


def textures(tex):
    tex.wood('oak', h=2048, w=2048)
    tex.smudge()
    for n in '0123456789':
        tex.text('k' + n, n, size=.46)
    tex.text('kpm', '±', size=.50)
    a, c = tex.canvas(1024, 1024, (0, 0, 0))
    ink.text(c, 'x', 470, 680, 540, skia.ColorWHITE)
    ink.text(c, '2', 690, 450, 330, skia.ColorWHITE)
    tex.save('ksq', a[..., 0])
    a, _ = tex.canvas(64, 64, PAPER)
    tex.save('paper', a[..., :3])
    for name, (x, y) in PRINT.items():            # 300 px a unit; x at -.85, the sign at .1, the result at .95
        a, c = tex.canvas(1080, 240, PAPER)
        px = lambda u: 540 + u * 300
        small = x.startswith('(')
        xx = px(-1.02 if small else -.85)
        w = ink.text(c, x, xx, 190, 200, BLUE)
        ink.text(c, '2', xx + w / 2 + 32, 108, 112, DARK)
        ink.text(c, '=', px(.22), 186, 190, DARK)
        ink.text(c, y, px(.99), 190, 200, DARK)
        tex.save(name, a[..., :3])


def emit(name, col, strength, base_col=(.02, .01, 0)):
    m, n, l, b = base.nt(name)
    b.inputs['Base Color'].default_value = (*base_col, 1)
    b.inputs['Emission Color'].default_value = (*col, 1)
    b.inputs['Emission Strength'].default_value = strength
    b.inputs['Roughness'].default_value = .5
    return m


def poly(name, verts, faces, mat, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if uv:
        layer = me.uv_layers.new()
        for i, q in enumerate(uv):
            layer.data[i].uv = q
    return base.obj(name, me, mat)


def tape_mesh(name, mat, length=TAPE, half=2.8):
    n = 28
    xs = [-half + 2 * half * i / n for i in range(n + 1)]
    top = [(x, -.07 if i % 2 else 0., 0.) for i, x in enumerate(xs)]
    low = [(x, -length - (.07 if i % 2 else 0.), 0.) for i, x in enumerate(xs)]
    V = top + low
    F = [(i, n + 1 + i, n + 2 + i, i + 1) for i in range(n)]
    uv = [(.5, .5)] * (4 * n)
    return poly(name, V, F, mat, uv)


def build(film, T):
    global _lit
    base.table(lib.woodm('desk', 'oak', (.062, .062, .062), .42, .18, bump=.3, tint=(1.16, 1.10, .98), rot=(0, 0, 1.5708)), size=300)
    body = lib.enamel('body', (.040, .044, .052), .30, .35)
    trim = lib.plain('trim', (.62, .60, .55), .30, 0., 1.)
    dark = lib.plain('dark', (.004, .004, .005), .45)
    glassy = lib.plain('screen', (.008, .005, .003), .28, .2)

    base.rbox('case', 6.2, 7.6, .9, body, (0, -.30, .45), .16)          # y -4.10 .. 3.50
    base.rbox('rim', 6.26, 7.66, .10, trim, (0, -.30, .36), .05)
    base.rbox('hump', 6.1, .74, 1.41, body, (0, 3.115, 1.595), .07)     # y 2.745 .. 3.485, top 2.30
    x, y0, y1, z0, zf, zb = 2.98, .95, 2.76, .88, 1.30, 2.185
    V = [(-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0), (-x, y0, zf), (x, y0, zf), (x, y1, zb), (-x, y1, zb)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    w = poly('wedge', V, F, body)
    bev = w.modifiers.new('b', 'BEVEL')
    bev.width, bev.segments = .06, 3
    p = base.rbox('panel', 5.25, 1.72, .04, glassy, face(0, 0, .012), .012)
    p.rotation_euler = (TH, 0, 0)

    lit = emit('lit', (1.0, .27, .0), GLOW, (.10, .03, .0))
    _lit = [lit]
    for slot in '01':
        for s, (dx, dy, flat) in SEG.items():
            film.add(f'd{slot}{s}', base.rbox(f'd{slot}{s}', .52 if flat else .135, .135 if flat else .52, .02, lit, (0, 0, 0), .008))
    film.add('minus', base.rbox('minus', .52, .135, .02, lit, (0, 0, 0), .008))

    ivory = (.76, .70, .56)
    amber = (.86, .40, .018)
    for k, (i, j) in KEYS.items():
        m = lib.enamel('m' + k, amber if k == 'sq' else ivory, .30, .30, decal='k' + k, ink=(.012, .010, .014), decal_width=1.5)
        film.add('k' + k, base.rbox('k' + k, 1.50, .90, .42, m, (0, 0, 0), .13, seg=4))
        base.rbox('well' + k, 1.62, 1.02, .02, dark, (COLS[i], ROWS[j], .897), .005)

    film.add('spark', base.rbox('spark', .16, .46, .05, emit('spark', (1.0, .42, .02), 5.0), (0, 0, 0), .02))

    # the slot, the tear bar with its teeth, and the wire that holds the tape
    base.rbox('slot', 5.9, .30, .02, dark, (0, SLOT[1], SLOT[2] + .004), .004)
    v, n = (0, math.cos(PHI), math.sin(PHI)), (0, -math.sin(PHI), math.cos(PHI))
    at = lambda xx, up, out: (xx, SLOT[1] + up * v[1] + out * n[1], SLOT[2] + up * v[2] + out * n[2])
    bar = base.rbox('tearbar', 5.9, .11, .035, trim, at(0, .055, .095), .008)
    bar.rotation_euler = (PHI, 0, 0)
    V, F = [], []
    for i in range(40):
        a = -2.9 + i * .145
        k = len(V)
        V += [at(a, .11, .095), at(a + .145, .11, .095), at(a + .0725, .185, .095)]
        F.append((k, k + 1, k + 2))
    poly('teeth', V, F, trim)
    for xx in (-2.45, 2.45):
        r = base.rbox(f'wire{xx}', .07, .80, .07, trim, at(xx, .18, -.10), .03)
        r.rotation_euler = (PHI, 0, 0)

    paper = lib.picture('paper', 'paper', .75, .02)
    film.add('strip', tape_mesh('strip', paper))
    film.add('torn', tape_mesh('torn', paper))
    for name in PRINT:
        V = [(-1.8, -.4, 0), (1.8, -.4, 0), (1.8, .4, 0), (-1.8, .4, 0)]
        film.add(name, poly(name, V, [(0, 1, 2, 3)], lib.picture(name, name, .75, .02), [(0, 0), (1, 0), (1, 1), (0, 1)]))
    base.studio(1.30, exposure=.22)


def apply(film, props):
    for m in _lit:
        b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
        b.inputs['Emission Strength'].default_value = GLOW * props['glow']
