"""7.8: an oak drawer with a brass handle, two birch dividers, four ivory dice and cotton thread. x right, y away from the camera, z up.
The drawer is 3.6 square (the walls are 0.2 thick, 0.72 high, the floor top is at 0.10); the dice are 0.70 and stand at (+-0.85, +-0.85)."""
import math

import bpy
import numpy as np

from object_kit import base, lib

FLOOR, WALL, DIV_H, DIE = .10, .72, .62, .70
LEN = 3.4                                   # a divider is longer than the inside (3.2): its ends sit in the grooves of the walls
X = .85
HOLE = .55                                  # height of the thread holes
TL = .50                                    # one half of a thread
PIPS = {1: [(.5, .5)], 2: [(.27, .73), (.73, .27)], 3: [(.25, .75), (.5, .5), (.75, .25)], 4: [(.27, .27), (.27, .73), (.73, .27), (.73, .73)]}
PI = math.pi

# thread halves: name -> (die, outward direction)
HALVES = {'r12a': (1, (1, 0)), 'r12b': (2, (-1, 0)), 'r34a': (3, (1, 0)), 'r34b': (4, (-1, 0)),
          'c13a': (1, (0, -1)), 'c13b': (3, (0, 1)), 'c24a': (2, (0, -1)), 'c24b': (4, (0, 1))}
DIE_XY = {1: (-X, X), 2: (X, X), 3: (-X, -X), 4: (X, -X)}


def textures(tex):
    tex.wood('oak')
    tex.wood('dark')
    tex.wood('birch')
    tex.smudge()
    for n, pts in PIPS.items():
        a, c = tex.canvas(512, 512, back=(0, 0, 0))
        import skia
        p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        for x, y in pts:
            c.drawCircle(512 * x, 512 * y, 512 * .105, p)
        tex.save(f'pip{n}', a[..., 0])


def slab(name, prof, t, axis, mat):
    """A board of thickness t whose outline `prof` [(along, z)] is cut from the long side: axis 'x' = the board runs along x, 'y' = along y."""
    n = len(prof)
    V = []
    for s in (-1, 1):
        for a, z in prof:
            V.append((a, s * t / 2, z) if axis == 'x' else (s * t / 2, a, z))
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    F += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = base.obj(name, me, mat)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = .012, 2
    b.limit_method = 'ANGLE'
    for p in me.polygons:
        p.use_smooth = False
    return o


def build(film, T):
    from mathutils import Vector
    base.table(lib.woodm('table', 'dark', (.16, .16, .16), .5, .1, rot=(0, 0, 1.5708), bump=.35, tint=(.78, .72, .70)))
    oak = lib.woodm('oak', 'oak', (.30, .30, .30), .42, .25, bump=.3, tint=(.95, .9, .86))
    oakf = lib.woodm('oakf', 'oak', (.26, .26, .26), .40, .3, rot=(0, 0, 1.5708), bump=.3, tint=(.88, .82, .78))
    birch = lib.woodm('birch', 'birch', (.34, .34, .34), .45, .2, bump=.2, tint=(1.04, 1.0, .96))
    brass = lib.plain('brass', (.86, .62, .24), .26, 0., 1.)
    dark = lib.plain('slot', (.05, .03, .02), .9)
    blue = lib.plain('blue', (.10, .30, .85), .5, .15)
    yellow = lib.plain('yellow', (.98, .74, .08), .5, .15)
    cb, cy = lib.plain('thread_b', (.08, .27, .80), .9), lib.plain('thread_y', (.97, .72, .06), .9)

    # ---- the drawer: floor, four walls with the front panel, groove marks and a brass handle; one thing that can shake
    drawer = bpy.data.objects.new('drawer', None)
    bpy.context.scene.collection.objects.link(drawer)
    film.add('drawer', drawer)
    base.rbox('floor', 3.6, 3.7, FLOOR, oakf, (0, -.05, FLOOR / 2), .02, drawer)
    base.rbox('wall_far', 3.6, .2, WALL, oak, (0, 1.7, WALL / 2), .025, drawer)
    base.rbox('wall_l', .2, 3.2, WALL, oak, (-1.7, 0, WALL / 2), .025, drawer)
    base.rbox('wall_r', .2, 3.2, WALL, oak, (1.7, 0, WALL / 2), .025, drawer)
    base.rbox('front', 3.84, .30, WALL, oakf, (0, -1.75, WALL / 2), .03, drawer)
    for x in (-.45, .45):
        base.rbox(f'post{x}', .07, .12, .07, brass, (x, -1.96, .40), .015, drawer)
    base.rbox('bar', 1.1, .07, .08, brass, (0, -2.03, .40), .03, drawer, 4)
    for name, (cx, cy_, w, d) in {'g_far': (0, 1.598, .12, .006), 'g_near': (0, -1.598, .12, .006), 'g_l': (-1.598, 0, .006, .12), 'g_r': (1.598, 0, .006, .12)}.items():
        base.rbox(name, w, d, WALL - FLOOR, dark, (cx, cy_, FLOOR + (WALL - FLOOR) / 2), .001, drawer, 1)

    # ---- the two dividers: the cross one (rows) has its half slot open at the top, the along one (columns) at the bottom
    h, L = DIV_H / 2, LEN / 2
    s = .06
    cross = slab('cross', [(-L, -h), (L, -h), (L, h), (s, h), (s, 0), (-s, 0), (-s, h), (-L, h)], .1, 'x', birch)
    alng = slab('along', [(-L, -h), (-s, -h), (-s, 0), (s, 0), (s, -h), (L, -h), (L, h), (-L, h)], .1, 'y', birch)
    for sx in (-1, 1):                                                         # a coloured stripe along the top edge: blue = row, yellow = column
        base.rbox(f'stripe_c{sx}', L - s - .02, .104, .016, blue, (sx * (s + L) / 2 + sx * .01, 0, h + .004), .004, cross, 1)
    base.rbox('stripe_a', .104, LEN - .04, .016, yellow, (0, 0, h + .004), .004, alng, 1)
    for o in bpy.data.objects:
        if o.name.startswith(('stripe', 'g_')):
            for p in o.data.polygons:
                p.use_smooth = False
    film.add('cross', cross)
    film.add('along', alng)

    # ---- dice: ivory, pips only on the top, blank sides (nobody must be able to tell which side is which)
    for n, (x, y) in DIE_XY.items():
        m = lib.enamel(f'die{n}', (.93, .87, .72), .42, .12, decal=f'pip{n}', ink=(.02, .016, .014), decal_width=DIE)
        d = base.rbox(f'die{n}', DIE, DIE, DIE, m, (0, 0, 0), .06, None, 3)
        film.add(f'd{n}', d)
    for name, (n, (dx, dy)) in HALVES.items():
        d = bpy.data.objects[f'die{n}']
        rot = (0, PI / 2 * dx, 0) if dx else (-PI / 2 * dy, 0, 0)
        e = base.obj('eye_' + name, lib.disc('eye_' + name, .052, .022, .008, 28), brass, (dx * DIE / 2, dy * DIE / 2, HOLE - FLOOR - DIE / 2), d)
        e.rotation_euler = rot
        col = cb if name[0] == 'r' else cy
        r_, l_ = (.027, TL + .02) if name.endswith('b') else (.028, TL)
        film.add(name, base.obj(name, lib.lathe(name, [(0, 0), (r_, 0), (r_, l_), (0, l_)], 10), col))
    base.studio(1.0, exposure=.4)
