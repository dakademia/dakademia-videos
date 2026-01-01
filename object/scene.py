"""7.5: three round ivory gift boxes with a blue ribbon, two green tin trays, a blue cloth ribbon, on brown packing paper.
x right, y away from the camera, z up. Each present = a box (it alone turns under its lid) + a lid (numeral in front, bow behind)."""
import math

import bpy  # noqa: I001  (bpy first: it makes bmesh importable)
import bmesh
import numpy as np

from object_kit import base, lib

R, H = .62, .90                          # the box
LR, LH = .65, .20                        # the lid
LAB_Z0, LAB_Z1 = .06, .66                # the printed labels on the wall
ARC = 46                                 # a label spans +-40 degrees
TRAY_FLOOR, TRAY_RIM, TRAY_D = .08, .20, 1.65
TRAY_W = {'tw': 3.1, 'tn': 1.6}
N_RIB, RIB_W = 18, .095                  # points of the cloth ribbon, half its width
WORDS = {'haifa': 'חיפה', 'eilat': 'אילת', 'march': 'מרץ', 'july': 'יולי'}
PAPER = (.95, .90, .80)                  # the colour of a label (sRGB 0..1)
INK_DARK = (.10, .09, .13)


def label_tex(tex, name, word, back, ink_col):
    w, h = 704, 424
    a, c = tex.canvas(w, h, back=back)
    from object_kit import ink
    ink.text(c, word, w / 2, h / 2, h * .83, ink_col, middle=True)
    tex.save(name, a[..., :3])


def textures(tex):
    tex.smudge()
    for k, word in WORDS.items():
        label_tex(tex, 'lab_' + k, word, (246, 239, 221), (28, 26, 40))
    label_tex(tex, 'lab_sticker', WORDS['eilat'], (250, 232, 150), (28, 26, 40))
    import skia
    from object_kit import ink
    res = 1024
    for n in '123':
        a = np.zeros((res, res, 4), np.uint8)
        a[..., 3] = 255
        # the lid is 1.5 units wide in the decal; the numeral sits on the front half (y < 0 = lower rows)
        ink.text(skia.Surface(a).getCanvas(), n, res / 2, res * .64, res * .46, skia.ColorWHITE, middle=True)
        tex.save('n' + n, a[..., :3])


def blob(name, sx, sy, sz, loc, mat, parent, rotz=0., rotx=0.):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = base.obj(name, me, mat, loc, parent)
    o.rotation_euler = (rotx, 0, rotz)
    return o


def patch(name, radius, half, z0, z1, mat, parent=None, seg=16):
    """A curved paper label on the wall, centred on the front (-y) at rest, UV-mapped: u along the arc, v up."""
    V, F, UV = [], [], []
    for s in range(seg + 1):
        ang = math.radians(-90 - half + 2 * half * s / seg)
        for z in (z0, z1):
            V.append((radius * math.cos(ang), radius * math.sin(ang), z))
    for s in range(seg):
        i = 2 * s
        F.append((i, i + 2, i + 3, i + 1))
        UV.append([(s / seg, 0), ((s + 1) / seg, 0), ((s + 1) / seg, 1), (s / seg, 1)])
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    uv = me.uv_layers.new(name='UVMap')
    k = 0
    for q in UV:
        for u, v in q:
            uv.data[k].uv = (u, v)
            k += 1
    for p in me.polygons:
        p.use_smooth = True
    return base.obj(name, me, mat, (0, 0, 0), parent)


def tray(name, w, mat):
    """No two faces share a plane (they flickered black): the floor is a hair smaller than the walls that stand round it,
    the side walls run the whole depth, the front and back walls fit between them, and the tray is lifted .006 off the paper."""
    root = base.obj(name, None)
    e = .006
    base.rbox(name + '_floor', w - .03, TRAY_D - .03, TRAY_FLOOR, mat, (0, 0, e + TRAY_FLOOR / 2), .015, root)
    t = .07
    h = TRAY_RIM
    z = e + .012 + (h - .012) / 2
    base.rbox(name + '_l', t, TRAY_D, h - .012, mat, (-(w / 2 - t / 2), 0, z), .02, root)
    base.rbox(name + '_r', t, TRAY_D, h - .012, mat, ((w / 2 - t / 2), 0, z), .02, root)
    base.rbox(name + '_f', w - 2 * t - .004, t, h - .012, mat, (0, -(TRAY_D / 2 - t / 2), z + .003), .02, root)
    base.rbox(name + '_b', w - 2 * t - .004, t, h - .012, mat, (0, (TRAY_D / 2 - t / 2), z + .003), .02, root)
    return root


def build(film, T):
    base.table(lib.enamel('paper', (.52, .30, .13), rough=.85, coat=0.))
    ivory = lambda n: lib.enamel(n, (.74, .66, .47), rough=.60, coat=.05)
    blue = lib.plain('blue', (.012, .055, .34), .55)
    tin = lib.enamel('tin', (.012, .105, .045), rough=.34, coat=.45)
    for i in '123':
        box = base.obj('b' + i, lib.lathe('boxm' + i, [(0, 0), (R - .02, 0), (R, .02), (R, H), (0, H)], 96), ivory('ivory' + i))
        film.add('b' + i, box)
        band = base.obj('band' + i, lib.lathe('bandm' + i, [(R + .006, H - .24), (R + .006, H - .12)], 96), blue, (0, 0, 0), box)
        city = 'haifa' if i != '3' else 'eilat'
        month = 'march' if i != '3' else 'july'
        patch('city' + i, R + .006, ARC, LAB_Z0, LAB_Z1, lib.picture('city' + i, 'lab_' + city, rough=.7, coat=.03), box)
        # the month label sits 120 degrees round the wall: rotate its mesh by making a second patch and turning it
        m = patch('month' + i, R + .006, ARC, LAB_Z0, LAB_Z1, lib.picture('month' + i, 'lab_' + month, rough=.7, coat=.03), box)
        m.rotation_euler = (0, 0, math.radians(120))
        lid = base.obj('l' + i, lib.lathe('lidm' + i, [(0, 0), (LR - .03, 0), (LR, .03), (LR, LH - .025), (LR - .025, LH), (0, LH)], 96),
                       lib.enamel('lid' + i, (.74, .66, .47), rough=.6, coat=.05, decal='n' + i, ink=(.012, .015, .10), decal_width=1.5))
        film.add('l' + i, lid)
        blob('knot' + i, .07, .06, .05, (0, .28, LH + .03), blue, lid)
        blob('loopa' + i, .17, .075, .035, (-.15, .30, LH + .04), blue, lid, rotz=.45, rotx=.15)
        blob('loopb' + i, .17, .075, .035, (.15, .30, LH + .04), blue, lid, rotz=-.45, rotx=.15)
        blob('taila' + i, .05, .15, .02, (-.05, .46, LH + .02), blue, lid, rotz=.3)
        blob('tailb' + i, .05, .15, .02, (.05, .46, LH + .02), blue, lid, rotz=-.3)
    film.add('tw', tray('tw', TRAY_W['tw'], tin))
    film.add('tn', tray('tn', TRAY_W['tn'], tin))
    # the sticker "Eilat": turns round the box of Noa (2) from the back to the front, a little wider than the label under it
    film.add('stk', patch('stk', R + .022, ARC + 6, LAB_Z0 - .03, LAB_Z1 + .03, lib.picture('stk', 'lab_sticker', rough=.6, coat=.05)))
    # the cloth ribbon: a strip whose points shots.py gives (props), so it follows the bows wherever they are
    V = [(0, 0, -60)] * (2 * N_RIB)
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N_RIB - 1)]
    me = bpy.data.meshes.new('ribbon')
    me.from_pydata(V, [], F)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    film.rib = base.obj('ribbon', me, lib.plain('ribbon', (.012, .06, .36), .55))
    base.studio(1.05, exposure=.35)


def apply(film, props):
    pts = np.array([[props[f'r{i}{c}'] for c in 'xyz'] for i in range(N_RIB)], float)
    co = np.zeros((2 * N_RIB, 3))
    if props['rv'] < .5:
        co[:, 2] = -60.
    else:
        up = np.array((0., 0., 1.))
        for i in range(N_RIB):
            t = pts[min(i + 1, N_RIB - 1)] - pts[max(i - 1, 0)]
            t /= np.linalg.norm(t) + 1e-9
            w = np.cross(t, up)
            if np.linalg.norm(w) < 1e-3:
                w = np.array((0., -1., 0.))
            w /= np.linalg.norm(w)
            w = -w * .65 + up * .76                    # a band that faces the camera, not edge-on
            co[2 * i], co[2 * i + 1] = pts[i] - w * RIB_W, pts[i] + w * RIB_W
    me = film.rib.data
    me.vertices.foreach_set('co', co.astype(np.float32).ravel())
    me.update()
