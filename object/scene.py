"""A wooden marble run leaning on a slate wall: a walnut board, six numbered beech cups, grooved strips, thin rings, one mustard marble.
x right, y away from the camera, z up. The board leans at 65 degrees; everything on it is built in the board's own plane and tilted by the same angle."""
import math

from object_kit import base, lib  # noqa: E402  (imports bpy first)
import bmesh  # noqa: E402
import bpy  # noqa: E402

TH = math.radians(65)                     # tilt of the board
BC = (0., 1.16, 2.34)                     # centre of the board's front face
BW, BH, BT = 4.4, 5.1, .14
CUP_R, CUP_H = .40, .09
MR = .15                                  # marble
CUPS = {1: (0, -1.72), 2: (-1.2, -.67), 3: (1.2, -.67), 4: (-1.32, .70), 6: (1.32, .70), 12: (0, 1.73)}
RING = {12: (0, 1), 4: (-1, 0), 6: (1, 0), 2: (-1, 0), 3: (1, 0), 1: (.7, -.7)}
FLOOR = {0: .005, 1: .10, 2: .20}         # height of the underside of the strip over the board
SEVEN = (('1', '2'), ('1', '3'), ('2', '4'), ('2', '6'), ('3', '6'), ('4', '12'), ('6', '12'))
SHORT = (('1', '4', 1), ('1', '6', 1), ('1', '12', 1), ('2', '12', 2), ('3', '12', 2))
END = .32                                 # a strip ends this far from the centre of a cup


def W(u, v, n=0.):
    c, s = math.cos(TH), math.sin(TH)
    return BC[0] + u, BC[1] + v * c - n * s, BC[2] + v * s + n * c


def textures(tex):
    import skia
    from object_kit import ink
    for k in ('walnut', 'birch', 'maple', 'oak', 'ash'):
        tex.wood(k)
    for n in CUPS:
        a, cv = tex.canvas(1024, 1024, back=(0, 0, 0))
        p = skia.Paint(AntiAlias=True, Color=skia.Color(70, 70, 70))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))
        cv.drawCircle(512, 512 + 143, 160, p)                         # the small hollow of the marble, below the number
        ink.text(cv, str(n), 512, 512 - 150, 1024 * (.34 if n < 10 else .31), skia.ColorWHITE, middle=True)
        tex.save('n%d' % n, a[..., 0])


def strip_mesh(name, L, pins=False):
    prof = [(-.085, 0), (-.085, .07), (-.045, .07), (-.045, .035), (.045, .035), (.045, .07), (.085, .07), (.085, 0)]
    V = [(x, y, z) for x in (0., L) for y, z in prof]
    k = len(prof)
    F = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    F += [tuple(reversed(range(k))), tuple(range(k, 2 * k))]
    if pins:
        for x in (.05, L - .05):
            b = len(V)
            for z in (-.11, 0.):
                V += [(x + .035 * math.cos(2 * math.pi * s / 8), .035 * math.sin(2 * math.pi * s / 8), z) for s in range(8)]
            F += [(b + s, b + (s + 1) % 8, b + 8 + (s + 1) % 8, b + 8 + s) for s in range(8)]
            F += [tuple(range(b + 8, b + 16)), tuple(reversed(range(b, b + 8)))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return me


def torus_mesh(name, R=.19, r=.03, a=36, b=8):
    V = [((R + r * math.cos(2 * math.pi * j / b)) * math.cos(2 * math.pi * i / a), (R + r * math.cos(2 * math.pi * j / b)) * math.sin(2 * math.pi * i / a),
          r * math.sin(2 * math.pi * j / b) + r) for i in range(a) for j in range(b)]
    F = [(i * b + j, i * b + (j + 1) % b, ((i + 1) % a) * b + (j + 1) % b, ((i + 1) % a) * b + j) for i in range(a) for j in range(b)]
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
    return me


def marble_mesh(name, R=MR, n=14):
    prof = [(0, -R)] + [(R * math.sin(math.pi * i / n), -R * math.cos(math.pi * i / n)) for i in range(1, n)] + [(0, R)]
    return lib.lathe(name, prof, 40, 80)


def edges():
    """name -> (lower number, upper number, floor)"""
    out = {}
    for a, b in SEVEN:
        out[f's{a}_{b}'] = (a, b, 0)
    for a, b, f in SHORT:
        out[f's{a}_{b}'] = (a, b, f)
    return out


def build(film, T):
    base.table(lib.woodm('table', 'oak', (.35, .35, .35), .5, .15, bump=.3, tint=(.50, .46, .43)))
    wall = lib.plain('wall', (.20, .26, .30), .92)
    base.rbox('wall', 60, .5, 40, wall, (0, 2.30 + .25, 20), .02)
    walnut = lib.woodm('walnut', 'walnut', (.26, .26, .26), .42, .25, rot=(0, 0, 1.5708))
    c, s = math.cos(TH), math.sin(TH)
    b = base.rbox('board', BW, BH, BT, walnut, (BC[0], BC[1] + BT / 2 * s, BC[2] - BT / 2 * c), .035)
    b.rotation_euler = (TH, 0, 0)
    for n in CUPS:
        m = lib.woodm('cup%d' % n, 'birch', (.5, .5, .5), .4, .3, decal='n%d' % n, tint=(1.1, 1.04, .94), decal_width=1.0)
        film.add('c%d' % n, base.obj('c%d' % n, lib.disc('c%d' % n, CUP_R, CUP_H, .03), m))
    maple = lib.woodm('maple', 'maple', (.4, .4, .4), .45, .3, rot=(0, 0, 1.5708), tint=(1.0, .96, .90))
    blue = lib.woodm('blue', 'maple', (.4, .4, .4), .40, .35, rot=(0, 0, 1.5708), tint=(.12, .40, 1.9))
    for name, (a, bb, f) in edges().items():
        (u0, v0), (u1, v1) = CUPS[int(a)], CUPS[int(bb)]
        L = math.hypot(u1 - u0, v1 - v0) - 2 * END
        film.add(name, base.obj(name, strip_mesh(name, L, f == 2), blue if name == 's2_12' else maple))
    ring = lib.woodm('ring', 'ash', (.4, .4, .4), .45, .25, tint=(1.0, .95, .88))
    for n in CUPS:
        film.add('r%d' % n, base.obj('r%d' % n, torus_mesh('r%d' % n), ring))
    mus = lib.plain('mustard', (.78, .50, .03), .10, 1.0)
    for k in range(7):
        film.add('m%d' % k, base.obj('m%d' % k, marble_mesh('m%d' % k), mus))
    base.studio(1.05, exposure=.42)
