"""8.1 what is a function: a thick birch dartboard with three rings (10, 20, 50) on a dark walnut wall, and three brass darts with
numbered blue tails. x right, y away from the camera (the wall is the plane y = 0, the board stands on it), z up."""
import math

import bpy
import numpy as np

from object_kit import base, ink, lib, textures as tx

FY = -.5                                  # the front of the board
RB, RF = 2.0, 1.96                        # board and printed face radius
ZONES = (.72, 1.42, 1.94)                 # bull (50), middle ring (20), outer ring (10)
LABELS = (('50', .0, -.36), ('20', .0, -1.10), ('10', .0, -1.70))
N = 2048


def textures(tex):
    tex.wood('walnut', name='wall', planks=4, seed=5)
    tex.wood('birch')
    tex.smudge()
    for n in '123':
        tex.text('n' + n, n, size=.62)
    for text, x, z in LABELS:
        tex.text('lab' + text, text, size=.30 / .8, soft=.8)
    col, _ = tx.wood_maps(N, N, *(lambda s: (s[0], s[1], s[2], s[3], s[4]))(tx.WOODS['birch']))
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    X, Y = ((xx + .5) / N * 2 - 1) * RF, (1 - (yy + .5) / N * 2) * RF
    r = np.hypot(X, Y)
    tint = np.ones((N, N, 3), np.float32)
    for lo, hi, c in ((0, ZONES[0], (.80, .60, .42)), (ZONES[0], ZONES[1], (1.04, .99, .90)), (ZONES[1], ZONES[2], (.86, .74, .58)), (ZONES[2], 9, (.95, .88, .76))):
        m = np.clip((r - lo) / .012 + .5, 0, 1) * np.clip((hi - r) / .012 + .5, 0, 1) if lo else np.clip((hi - r) / .012 + .5, 0, 1)
        tint = tint * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
    img = col * tint
    line = np.zeros_like(r)
    for z in ZONES:
        line = np.maximum(line, np.exp(-((r - z) / .016) ** 2))
    img = img * (1 - .78 * line[..., None]) + np.array((.07, .035, .02), np.float32) * .78 * line[..., None]
    a, c = tex.canvas(N, N)
    a[..., :3] = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    px = N / (2 * RF)
    for text, x, z in LABELS:
        ink.text(c, text, N / 2 + x * px, N / 2 - z * px, .30 * px, (62, 34, 18), .92, middle=True)
    tex.save('face', a[..., :3])


def face(name, R, seg=128):
    """A flat disc with a UV map, for the printed face of the board (local +z is its front)."""
    V = [(0, 0, 0)] + [(R * math.cos(2 * math.pi * s / seg), R * math.sin(2 * math.pi * s / seg), 0) for s in range(seg)]
    F = [(0, 1 + s, 1 + (s + 1) % seg) for s in range(seg)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    uv = me.uv_layers.new(name='UV')
    for p in me.polygons:
        for li in p.loop_indices:
            x, y, _ = V[me.loops[li].vertex_index]
            uv.data[li].uv = (x / R / 2 + .5, y / R / 2 + .5)
    for p in me.polygons:
        p.use_smooth = True
    return me


def quad(name, S):
    V = [(-S / 2, -S / 2, 0), (S / 2, -S / 2, 0), (S / 2, S / 2, 0), (-S / 2, S / 2, 0)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], [(0, 1, 2, 3)])
    me.update()
    uv = me.uv_layers.new(name='UV')
    for li, (u, v) in zip(me.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = (u, v)
    return me


def digit_material(name, tex):
    """The ring number again, on top of the light: dark ink where the mask is white, nothing elsewhere."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out, mix, tr, bs, im, tc = (n.new(k) for k in ('ShaderNodeOutputMaterial', 'ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeBsdfDiffuse', 'ShaderNodeTexImage', 'ShaderNodeTexCoord'))
    im.image = bpy.data.images.load(lib.os.path.join(lib.TEX, tex + '.png'), check_existing=True)
    im.image.colorspace_settings.name = 'Non-Color'
    bs.inputs['Color'].default_value = (.045, .017, .008, 1)
    l.new(tc.outputs['UV'], im.inputs[0])
    l.new(im.outputs[0], mix.inputs[0])
    l.new(tr.outputs[0], mix.inputs[1])
    l.new(bs.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs['Surface'])
    return m


def glow_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out, add, tr, em = (n.new(k) for k in ('ShaderNodeOutputMaterial', 'ShaderNodeAddShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeEmission'))
    em.inputs['Color'].default_value = (1., .60, .16, 1)
    em.inputs['Strength'].default_value = 0.
    l.new(tr.outputs[0], add.inputs[0])
    l.new(em.outputs[0], add.inputs[1])
    l.new(add.outputs[0], out.inputs['Surface'])
    return m, em


def build(film, T):
    wall_m = lib.woodm('wall', 'wall', (.30, .30, .30), .55, .10, bump=.35, tint=(.78, .74, .72))
    base.rbox('wall', 44, .6, 30, wall_m, (0, .3, 0), .01)

    # the board: a thick birch disc, its printed face, and the three lights (they are lit by apply)
    wood = lib.woodm('birch_edge', 'birch', (.35, .35, .35), .45, .25, rot=(0, 0, 1.5708), tint=(.95, .9, .85))
    b = base.obj('board', lib.disc('board', RB, -FY, edge=.07, seg=128), wood)
    b.rotation_euler = (math.pi / 2, 0, 0)
    f = base.obj('face', face('face', RF), lib.picture('face_m', 'face', .50, .12), (0, FY - .003, 0))
    f.rotation_euler = (math.pi / 2, 0, 0)
    film.glow = {}
    for key, (lo, hi) in (('g50', (0, ZONES[0])), ('g20', (ZONES[0], ZONES[1])), ('g10', (ZONES[1], ZONES[2]))):
        m, em = glow_material('glow' + key)
        prof = [(lo, 0), (hi, 0)] if lo else [(0, 0), (hi, 0)]
        o = base.obj(key, lib.lathe(key, prof, 128), m, (0, FY - .008, 0))
        o.rotation_euler = (math.pi / 2, 0, 0)
        film.glow[key] = em

    for text, x, z in LABELS:
        d = base.obj('digit' + text, quad('digit' + text, .8), digit_material('digit' + text, 'lab' + text), (x, FY - .016, z))
        d.rotation_euler = (math.pi / 2, 0, 0)
    brass = lib.plain('brass', (.88, .62, .22), .26, 0., 1.)
    steel = lib.plain('steel', (.72, .74, .78), .22, 0., 1.)
    blue = (.04, .14, .62)
    for i in '123':
        root = base.obj('dart' + i, lib.lathe('barrel' + i, [(0, .22), (.055, .22), (.088, .34), (.096, .55), (.09, .78), (.06, .95), (0, .95)]), brass)
        base.obj('tip' + i, lib.lathe('tip' + i, [(0, 0), (.03, .05), (.055, .23), (0, .23)]), steel, parent=root)
        base.obj('shaft' + i, lib.lathe('shaft' + i, [(0, .94), (.03, .94), (.03, 1.1), (0, 1.1)]), brass, parent=root)
        base.obj('tail' + i, lib.lathe('tail' + i, [(0, 1.05), (.03, 1.05), (.215, 1.44), (0, 1.44)]), lib.enamel('blue' + i, blue, .32, .35), parent=root)
        base.obj('cap' + i, lib.disc('cap' + i, .215, .012, edge=.005, seg=64), lib.enamel('capm' + i, blue, .32, .35, decal='n' + i, ink=(.93, .93, .88), decal_width=.43),
                 (0, 0, 1.44), parent=root)
        film.add('d' + i, root)
    hole = base.obj('hole', lib.disc('hole', .075, .004, edge=.0015, seg=32), lib.plain('hole', (.03, .015, .008), .8))
    film.add('hole', hole)

    base.world((.95, .85, .72), .10)
    base.area('key', (-6.5, -12.5, 9.5), (0, 0, 0), 6, 1900, (1, .88, .70), 6)
    base.area('fill', (11, -13, 2.5), (0, 0, 0), 9, 330, (.78, .88, 1))
    base.area('top', (0, -6, 12), (0, 0, 0), 4, 420, (1, .93, .82))
    import bpy as _b
    _b.context.scene.view_settings.exposure = .35


def apply(film, props):
    for k, v in props.items():
        film.glow[k].inputs['Strength'].default_value = 1.1 * float(v)
