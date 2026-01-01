"""7.99: a wooden mobile of a sun, a moon, a star and a cloud, hanging from a beam in front of a chalkboard wall.
x right, y away from the camera, z up. The beam's centre is z = 0. Everything that hangs is made from its own top attach point downwards:
the origin of every shape is the knot of its string, the hang axis is the local x axis (pointing UP), so that  euler (spin, -pi/2 + tilt, 0)
turns the shape about its string (spin) and swings it about the knot (tilt)."""
import math

import bpy
import bmesh
import numpy as np

from object_kit import base, lib

YW = 1.0                          # the wall (its face)
THICK = .15                       # of the wooden shapes
STRING = .017


# ------------------------------------------------------------------ outlines (p right, q up), origin = the knot of the string
def chaikin(pts, n=2):
    p = [tuple(x) for x in pts]
    for _ in range(n):
        q = []
        for a, b in zip(p, p[1:] + p[:1]):
            q += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
        p = q
    return p


def centroid(P):
    a = cx = cz = 0.
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        c = x0 * z1 - x1 * z0
        a += c
        cx += (x0 + x1) * c
        cz += (z0 + z1) * c
    return cx / (3 * a), cz / (3 * a)


def hang_at(P, x):
    """(highest, lowest) z of the outline on the vertical line at x."""
    zs = []
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        if (x0 - x) * (x1 - x) <= 0 and x0 != x1:
            zs.append(z0 + (z1 - z0) * (x - x0) / (x1 - x0))
    return max(zs), min(zs)


def settle(P, dk=0.):
    """Move the outline so that the knot (the top of the shape, above its centre of mass, dk to the side) is the origin.
    -> outline, (the lowest point on the vertical line through the centre of mass, relative to the knot), (the centre of mass, relative to the knot)"""
    cx, cz = centroid(P)
    top, _ = hang_at(P, cx + dk)
    _, low = hang_at(P, cx)
    Q = [(x - cx - dk, z - top) for x, z in P]
    return Q, (-dk, low - top), (-dk, cz - top)


def sun_outline(R=.5, rays=12):
    pts = []
    for i in range(2 * rays):
        a = math.pi / 2 - i * math.pi / rays
        r = R if i % 2 == 0 else R * .66
        pts.append((r * math.cos(a), r * math.sin(a) - R))
    return chaikin(pts, 2), 0


def star_outline(R=.62):
    pts = []
    for i in range(10):
        a = math.pi / 2 - i * math.pi / 5
        r = R if i % 2 == 0 else R * .40
        pts.append((r * math.cos(a), r * math.sin(a)))
    return chaikin(pts, 2)


def moon_outline(R=.5, r=.41, off=(.20, .13)):
    """A crescent: the big circle without the small one, horns to the right and up a little."""
    d = math.hypot(*off)
    a0 = math.atan2(off[1], off[0])
    b = math.acos((R * R + d * d - r * r) / (2 * R * d))             # half of the angle of the big circle that is cut away
    outer = [(R * math.cos(a0 + b + k * (2 * math.pi - 2 * b) / 60), R * math.sin(a0 + b + k * (2 * math.pi - 2 * b) / 60)) for k in range(61)]
    p2 = outer[-1]                                                  # where the outer arc ends: go back along the small circle
    p1 = outer[0]
    wrap = lambda x: (x + math.pi) % (2 * math.pi) - math.pi
    mid = a0 + math.pi
    d2 = wrap(math.atan2(p2[1] - off[1], p2[0] - off[0]) - mid)
    d1 = wrap(math.atan2(p1[1] - off[1], p1[0] - off[0]) - mid)
    inner = [(off[0] + r * math.cos(mid + d2 + (d1 - d2) * k / 60), off[1] + r * math.sin(mid + d2 + (d1 - d2) * k / 60)) for k in range(1, 60)]
    return chaikin(outer + inner, 1)


def cloud_outline():
    circles = [(-.50, 0.00, .28), (-.22, .17, .34), (.18, .20, .38), (.50, .02, .27), (0., 0., .30)]
    zb = -.24
    xs = np.linspace(-.78, .77, 160)
    top = []
    for x in xs:
        z = max([cz + math.sqrt(max(0., r * r - (x - cx) ** 2)) for cx, cz, r in circles if abs(x - cx) <= r] or [0.])
        top.append((float(x), z))
    (lx, lz, lr), (rx, rz, rr) = circles[0], circles[3]
    la = math.asin(max(-1, (zb - lz) / lr))                              # the lower round ends
    ra = math.asin(max(-1, (zb - rz) / rr))
    left = [(lx + lr * math.cos(math.pi - a), lz + lr * math.sin(math.pi - a)) for a in np.linspace(0, la, 8)]
    right = [(rx + rr * math.cos(a), rz + rr * math.sin(a)) for a in np.linspace(0, ra, 8)]
    return chaikin(top + right[1:] + left[::-1][:-1], 2)


def shapes():
    """name -> (outline around the knot, hook: where the next string is tied, centre of mass); all relative to the knot, at rest"""
    sun, _ = sun_outline()
    out = {'sun': settle(sun), 'moon': settle(moon_outline(), .15), 'star': settle(star_outline()), 'cloud': settle(cloud_outline())}
    return {k: (v[0], v[1], v[2]) for k, v in out.items()}


# ------------------------------------------------------------------ meshes
def extrude(name, outline, mat, depth=THICK):
    n = len(outline)
    V = [(q, d, -p) for d in (depth / 2, -depth / 2) for p, q in outline]
    F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35))
    o = base.obj(name, me, mat)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = .022, 3
    return o


def cylinder_x(name, r, mat, seg=8):
    V = [(x, r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)) for x in (0., 1.) for k in range(seg)]
    F = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    return base.obj(name, me, mat)


STRINGS = ('st_top', 'st_sm', 'st_sc', 'st_ms')


# ------------------------------------------------------------------ the scene
def textures(tex):
    tex.wood('birch')
    tex.wood('oak')
    tex.smudge()


def build(film, T):
    wall = lib.enamel('wall', (.050, .070, .066), rough=.62, coat=0.)
    base.rbox('wall', 80, .6, 60, wall, (0, YW + .3, -6), .02)
    oak = lib.woodm('beam', 'oak', (.35, .35, .35), .42, .25, rot=(0, 0, 1.5708), tint=(.82, .74, .66))
    base.rbox('beam', 11, .62, .30, oak, (0, .05, 0), .04)
    for x in (-3.9, 3.9):                                  # a plate where the beam is fixed to the wall
        base.rbox('plate%+.0f' % x, .5, .20, .5, oak, (x, YW - .08, 0), .03)
    yellow = lib.woodm('yellow', 'birch', (.45, .45, .45), .45, .30, tint=(1.5, 1.34, .30))
    blue = lib.woodm('blue', 'birch', (.45, .45, .45), .45, .30, tint=(.12, .50, 2.5))
    cotton = lib.plain('cotton', (.86, .82, .70), .9)
    sh = shapes()
    for name, mat in (('sun', yellow), ('moon', yellow), ('star', yellow), ('cloud', blue)):
        film.add(name, extrude(name, sh[name][0], mat))
    for s in STRINGS:
        film.add(s, cylinder_x(s, STRING, cotton))
    base.studio(1.0, exposure=.45)


def apply(film, props):
    """props: the length of every string (the cylinder is 1 long along its own x)."""
    for k, v in props.items():
        film.objects[k].scale = (max(v, 1e-4), 1, 1)
