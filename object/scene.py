"""7.6: enamel cups without handles (blue, yellow, white) that nest in stacks, and a round wooden tray, on a slate table in front of a dark wall.
x right, y away from the camera, z up. A cup is 1.0 tall; the next cup of a stack sits .342 higher, on the rim of the one below."""
import math

import bpy
import bmesh
from object_kit import base, ink, lib

STEP = .342                                   # how much higher the next nested cup stands
NUMS = list(range(-3, 19))                    # printed numbers: -3 ... 18
BLUE, YELLOW, WHITE = (28, 84, 176), (240, 188, 38), (238, 235, 224)
CLASS = {1: ('blue', BLUE), 2: ('yellow', YELLOW), 0: ('white', WHITE)}
GLOW = ('0', '1', '2', '3', '4')              # cups that can glint (props g0 ... g4)
WALL_Y = 4.7
_mats = {}


def lin(c):
    return tuple((v / 255) ** 2.2 for v in c)


def textures(tex):
    tex.wood('slate', h=2048, w=2048)
    tex.wood('oak')
    tex.smudge()
    W, H = 1440, 512
    for n in NUMS:
        name, col = CLASS[n % 3]
        a, c = tex.canvas(W, H, back=col)
        import skia
        rim = (24, 36, 84) if name != 'blue' else (240, 240, 232)
        p = skia.Paint(AntiAlias=True)
        p.setColor(skia.Color(*rim))
        c.drawRect(skia.Rect(0, 8, W, 20), p)                       # the dark line of the rim
        c.drawRect(skia.Rect(0, 150, W, 156), p)                    # and a faint seam under the band
        ink_col = (245, 244, 236) if name == 'blue' else (20, 24, 58)
        for u in (.75,):                                                # one number, facing the front (270 degrees)
            ink.text(c, str(n).replace('-', '\u2212'), W * u, 92, 120, ink_col, middle=True)
        tex.save(f'cup_{n}', a[..., :3])


def cup_geometry(seg=64):
    """(vertices, faces, number of outer faces rows) of one cup standing on z = 0: outer wall, rim, inner wall."""
    r = lambda z: .34 + .14 * z
    outer = [(0, 0), (.29, 0), (.325, .012), (r(.04), .04), (r(.66), .66), (.472, .66), (.476, .675), (.472, .69), (r(.71), .71), (.48, 1.0)]
    inner = [(.478, 1.008), (.465, 1.012), (.452, 1.008), (.45, 1.0), (.314, .03), (.28, .03), (0, .03)]
    prof = outer + inner
    V, rows, F, mat = [], [], [], []
    for rr, z in prof:
        if rr < 1e-6:
            rows.append([len(V)] * seg)
            V.append((0, 0, z))
            continue
        rows.append(list(range(len(V), len(V) + seg)))
        V += [(rr * math.cos(2 * math.pi * s / seg), rr * math.sin(2 * math.pi * s / seg), z) for s in range(seg)]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for s in range(seg):
            t = (s + 1) % seg
            q = list(dict.fromkeys([a[s], b[s], b[t], a[t]]))
            if len(q) > 2:
                F.append(q)
                mat.append(0 if i < len(outer) - 1 else 1)
    return V, F, mat


def mesh_from(name, V, F, mat, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    uv = me.uv_layers.new(name='UV')
    for p, k in zip(me.polygons, mat):
        p.use_smooth = True
        p.material_index = k
        us = []
        for v in p.vertices:
            x, y, _ = V[v]
            us.append(math.atan2(y, x) / (2 * math.pi) % 1. if math.hypot(x, y) > 1e-6 else None)
        known = [u for u in us if u is not None]
        mid = sum(known) / len(known) if known else 0.
        if known and max(known) - min(known) > .5:                  # a face across the seam of the picture
            us = [None if u is None else (u + 1 if u < .5 else u) for u in us]
            known = [u for u in us if u is not None]
            mid = sum(known) / len(known)
        for li, v, u in zip(p.loop_indices, p.vertices, us):
            uv.data[li].uv = (mid if u is None else u, V[v][2])
    me.set_sharp_from_angle(angle=math.radians(30))
    return me


def cup_material(n):
    name, col = CLASS[n % 3]
    m = lib.picture(f'cup{n}', f'cup_{n}', rough=.30, coat=.55)
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = (*lin(col), 1)
    b.inputs['Emission Strength'].default_value = 0.
    _mats[str(n)] = b
    inside = lib.plain(f'in{n}', lin(col), .32, .4)
    return m, inside


def build(film, T):
    base.table(lib.woodm('table', 'slate', (.10, .10, .10), .55, 0., bump=.3, tint=(.42, .46, .50)))
    base.rbox('wall', 70, 1.2, 40, lib.woodm('wall', 'slate', (.07, .07, .07), .6, 0., rot=(1.5708, 0, 0), bump=.2, tint=(.20, .23, .25)), (0, WALL_Y + .6, 20), .05)
    V, F, mat = cup_geometry()
    for n in NUMS:
        o, i = cup_material(n)
        film.add(f'c{n}', base.obj(f'c{n}', mesh_from(f'cup{n}', V, F, mat, [o, i])))
    metal = lib.plain('metal', (.55, .56, .58), .34, 0., 1.)
    inner_metal = metal
    film.add('mc', base.obj('mc', mesh_from('mcup', V, F, mat, [metal, inner_metal])))
    V3, F3, m3 = [], [], []                                          # a stack of three nested metal cups, one body
    for k in range(3):
        off = len(V3)
        V3 += [(x, y, z + STEP * k) for x, y, z in V]
        F3 += [[off + i for i in f] for f in F]
        m3 += mat
    for s in range(7):
        film.add(f's{s}', base.obj(f's{s}', mesh_from(f'stack{s}', V3, F3, m3, [metal, metal])))
    prof = [(0, 0), (1.72, 0), (1.98, .05), (2.10, .30), (2.14, .345), (2.07, .355), (1.99, .31), (1.90, .13), (1.74, .09), (0, .09)]
    wood = lib.woodm('tray', 'oak', (.28, .28, .28), .42, .3, bump=.3, tint=(.95, .85, .78))
    for k in (1, 2):
        film.add(f'tray{k}', base.obj(f'tray{k}', lib.lathe(f'tray{k}', prof, 96), wood))
    base.studio(1.05, exposure=.42)


def apply(film, props):
    for n in GLOW:
        _mats[n].inputs['Emission Strength'].default_value = float(props.get('g' + n, 0.))
