"""7.7 חשבון שאריות ב-Z_n: a round brass padlock lying on its back on a dark bench, a black enamel dial with seven digits (0-6),
and a 100-link steel bicycle chain (every third link blue) that runs through the steel shackle. x right, y away from the camera, z up.
The dial is the numbers that are added and multiplied (a whole turn of 7 clicks disappears); the chain is the exponent (one link
for each multiplication, a straight line that never comes back)."""
import math

import bpy
import bmesh
from mathutils import Vector

from object_kit import base, lib

DIAL_R, DIAL_W = 1.28, 2.6              # dial radius, width of the printed mask in scene units
PITCH, N_LINKS = .4, 100                # chain: 100 links, one link every .4
YC = 2.35                               # the chain runs along x at this y, under the shackle
WIRE = .05                              # radius of the chain wire
DIAL_Z = .73


def textures(tex):
    import skia
    from object_kit import ink
    tex.wood('dark')
    tex.smudge()
    res = 2048
    a, c = tex.canvas(res, res, back=(0, 0, 0))
    ppu = res / DIAL_W
    cx = cy = res / 2
    for d in range(7):                                   # digits clockwise, each one upright when it is under the mark at the top
        c.save()
        c.translate(cx, cy)
        c.rotate(d * 360 / 7)
        ink.text(c, str(d), 0, -.93 * ppu, .56 * ppu, skia.ColorWHITE, middle=True)
        c.restore()
        c.save()
        c.translate(cx, cy)
        c.rotate((d + .5) * 360 / 7)                    # a notch between two digits
        p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, StrokeWidth=.035 * ppu, StrokeCap=skia.Paint.kRound_Cap)
        c.drawLine(0, -1.14 * ppu, 0, -1.23 * ppu, p)
        c.restore()
    tex.save('dial', a[..., 0])


def tube(name, path, normal, r, closed, seg=8, mats=None):
    """Vertices and faces of a round wire swept along a flat path (lists of 3-tuples); normal = normal of the plane of the path."""
    n, N = len(path), Vector(normal)
    V, F = [], []
    for i, p in enumerate(path):
        a = Vector(path[(i + 1) % n] if closed or i < n - 1 else p)
        b = Vector(path[i - 1] if closed or i > 0 else p)
        t = (a - b).normalized()
        bi = N.cross(t).normalized()
        for k in range(seg):
            ph = 2 * math.pi * k / seg
            V.append(tuple(Vector(p) + r * (math.cos(ph) * bi + math.sin(ph) * N)))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(seg):
            m = (k + 1) % seg
            F.append((i * seg + k, j * seg + k, j * seg + m, i * seg + m))
    return V, F


def mesh_of(name, V, F, idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    if idx is not None:
        for p, m in zip(me.polygons, idx):
            p.material_index = m
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def stadium(half, rad, n=14):
    """The centre line of a chain link: two half circles of radius `rad` joined by straight parts; -> [(u, v)]."""
    pts = []
    for k in range(n + 1):
        a = -math.pi / 2 + math.pi * k / n
        pts.append((half + rad * math.cos(a), rad * math.sin(a)))
    for k in range(n + 1):
        a = math.pi / 2 + math.pi * k / n
        pts.append((-half + rad * math.cos(a), rad * math.sin(a)))
    return pts


def build(film, T):
    # ---- bench
    base.table(lib.woodm('bench', 'dark', (.22, .22, .22), .42, .15, rot=(0, 0, 1.5708), bump=.35, tint=(1.0, .95, .9)))
    brass = lib.plain('brass', (.80, .56, .20), .30, .15, 1.)
    steel = lib.plain('steel', (.66, .68, .72), .26, 0., 1.)
    ivory = lib.plain('ivory', (.92, .86, .70), .5)
    blue = lib.enamel('blue', (.025, .13, .62), rough=.22, coat=.6)
    dialm = lib.enamel('dial', (.010, .010, .013), rough=.30, coat=.55, decal='dial', ink=(.90, .83, .64), decal_width=DIAL_W)
    # ---- the lock: a turned brass body with a recess for the dial, a neck, a steel shackle and the steel plate it ends in
    prof = [(0, 0), (1.38, 0), (1.48, .06), (1.50, .16), (1.50, .70), (1.46, .78), (1.40, .80), (1.34, .80), (1.31, .74), (1.30, .72), (0, .72)]
    base.obj('body', lib.lathe('body', prof), brass)
    base.rbox('neck', 1.6, .95, .62, brass, (0, 1.66, .31), .06)
    # the shackle: a steel half ring lying flat in the plane of the lock (z .5), both legs coming out of the neck; the chain runs under it
    arc = [(.65 * math.cos(math.pi * k / 24), 2.55 + .65 * math.sin(math.pi * k / 24), .5) for k in range(25)]
    path = [(.65, 1.6, .5)] + arc + [(-.65, 1.6, .5)]
    V, F = tube('shackle', path, (0, 0, 1), .075, False, 10)
    base.obj('shackle', mesh_of('shackle', V, F), steel)
    # the mark: a small ivory triangle on the brass rim above the dial, pointing at the digit under it
    tri = bpy.data.meshes.new('mark')
    tri.from_pydata([(-.10, 1.50, .806), (.10, 1.50, .806), (0, 1.325, .806)], [], [(0, 1, 2)])
    base.obj('mark', tri, ivory)
    # the dial: black enamel, seven ivory digits (a printed mask), turns about the vertical axis
    film.add('dial', base.obj('dial', lib.disc('dial', DIAL_R, .12, .03), dialm))
    knob = lib.lathe('knob', [(0, 0), (.26, 0), (.26, .05), (.20, .10), (0, .12)])
    base.obj('knob', knob, brass, (0, 0, DIAL_Z + .12))
    # ---- the chain: one body of 100 links, link j lies at local x = -j * PITCH, the head (link 1) is on the right
    V, F, idx = [], [], []
    rad, half = .13, .12
    for j in range(1, N_LINKS + 1):
        roll = math.radians(45 if j % 2 else -45)
        c, s = math.cos(roll), math.sin(roll)
        pts = [(-j * PITCH + u, v * c, .142 + v * s) for u, v in stadium(half, rad)]
        v0, f0 = tube('l', pts, (0, -s, c), WIRE, True, 8)
        F += [tuple(i + len(V) for i in f) for f in f0]
        V += v0
        idx += [1 if j % 3 == 0 else 0] * len(f0)
    me = mesh_of('chain', V, F, idx)
    me.materials.append(steel)
    me.materials.append(blue)
    film.add('chain', base.obj('chain', me))
    base.studio(.95, exposure=.35)
