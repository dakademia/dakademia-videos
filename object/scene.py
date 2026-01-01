"""8.7 one-to-one function: three deep-purple football shirts on wooden hangers on a steel rod, in front of a plaster wall with an oak
wainscot. Each shirt carries a cream name on the back; cream felt numbers (7, 10, 9) are stuck on later. x right, y away from the
camera, z up. Every shirt is one empty (k1, k2, lv) at the rod; a shirt turns about the rod like a pendulum.
A light that passes over a name, a disc or a number is a prop (apply)."""
import math

import bpy
import bmesh  # noqa: E402  (a part of bpy: only after it)
from object_kit import base, lib

R = 3.9                                   # height of the rod
WY = .95                                  # face of the wall
YB = {'k1': -.275, 'k2': -.165, 'lv': -.275}      # the plane of each shirt (the middle one is behind the other two)
NAME = {'k1': 'nm_kohen', 'k2': 'nm_kohen', 'lv': 'nm_levi'}
NUM = {'k1': 'pl_7', 'k2': 'pl_10', 'lv': 'pl_9'}
DISC = {'k1': 'dk_1', 'k2': 'dk_2', 'lv': 'dk_3'}
PW, NZ = 1.6, -1.47                       # the square of a printed name, and the height of its middle on the shirt
PL = 1.6                                  # a felt number is a square of this size, hanging from its top edge
GLOW = {}                                 # prop name -> the value nodes that drive it


def textures(tex):
    tex.wood('oak')
    tex.wood('oak', name='panel', h=2048, w=2048, planks=7, seed=5)
    tex.wood('maple')
    tex.smudge()
    tex.text('nm_kohen', 'כהן', size=.50)
    tex.text('nm_levi', 'לוי', size=.50)
    for n in ('7', '10', '9'):
        tex.text('pl_' + n, n, size=.62)
    for n in '123':
        tex.text('dk_' + n, n, size=.85)


# ------------------------------------------------------------------ nodes
def _math(n, l, op, a, b=None):
    m = n.new('ShaderNodeMath')
    m.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            l.new(v, m.inputs[i])
    return m.outputs[0]


def _mix(n, l, fac, a, b):
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    if isinstance(fac, (int, float)):
        m.inputs[0].default_value = fac
    else:
        l.new(fac, m.inputs[0])
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple):
            m.inputs[i].default_value = (*v, 1)
        else:
            l.new(v, m.inputs[i])
    return m.outputs[2]


def _value(n, name):
    v = n.new('ShaderNodeValue')
    v.outputs[0].default_value = 0.
    GLOW.setdefault(name, []).append(v)
    return v.outputs[0]


def _emit(n, l, b, amount, col):
    b.inputs['Emission Color'].default_value = (*col, 1)
    l.new(amount, b.inputs['Emission Strength'])


def _principled(m):
    return m.node_tree.nodes, m.node_tree.links, next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')


# ------------------------------------------------------------------ materials
def shirt_mat(k):
    """Deep purple cloth with soft folds and the name printed in cream on the back (y < the plane of this shirt). One value lights it."""
    m, n, l, b = base.nt('shirt_' + k)
    tc, sep = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs[0])
    x, y, z = sep.outputs
    front = _math(n, l, 'LESS_THAN', y, YB[k])
    cx = n.new('ShaderNodeCombineXYZ')
    l.new(_math(n, l, 'ADD', _math(n, l, 'MULTIPLY', x, 1 / PW), .5), cx.inputs[0])
    l.new(_math(n, l, 'ADD', _math(n, l, 'MULTIPLY', _math(n, l, 'SUBTRACT', z, NZ), 1 / PW), .5), cx.inputs[1])
    d = lib.img(n, NAME[k], False)
    d.extension = 'CLIP'
    l.new(cx.outputs[0], d.inputs[0])
    mask = _math(n, l, 'MULTIPLY', d.outputs[0], front)
    col = _mix(n, l, mask, (.105, .016, .250), (.80, .74, .58))
    l.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .74
    b.inputs['Sheen Weight'].default_value = .45
    b.inputs['Sheen Roughness'].default_value = .5
    # folds: the big soft noise bumps the cloth
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.55, .55, .55)
    l.new(tc.outputs['Object'], mp.inputs[0])
    f = lib.img(n, 'smudge', False)
    f.projection = 'BOX'
    l.new(mp.outputs[0], f.inputs[0])
    bu = n.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .9, .05
    l.new(f.outputs[0], bu.inputs['Height'])
    l.new(bu.outputs[0], b.inputs['Normal'])
    g = _value(n, 'nm_' + k)
    ecol = _mix(n, l, mask, (.30, .10, .62), (1., .78, .30))
    b.inputs['Emission Color'].default_value = (1, .8, .4, 1)
    l.new(ecol, b.inputs['Emission Color'])
    l.new(_math(n, l, 'MULTIPLY', g, _math(n, l, 'ADD', _math(n, l, 'MULTIPLY', mask, 2.6), .22)), b.inputs['Emission Strength'])
    return m


def plate_mat(k):
    """A felt number: cream where the digits are, clear everywhere else."""
    m, n, l, b = base.nt('plate_' + k)
    tc = n.new('ShaderNodeTexCoord')
    d = lib.img(n, NUM[k], False)
    d.extension = 'CLIP'
    l.new(tc.outputs['UV'], d.inputs[0])
    l.new(d.outputs[0], b.inputs['Alpha'])
    b.inputs['Base Color'].default_value = (.84, .78, .60, 1)
    b.inputs['Roughness'].default_value = .92
    b.inputs['Sheen Weight'].default_value = .5
    _emit(n, l, b, _math(n, l, 'MULTIPLY', _value(n, 'pl_' + k), 2.2), (1., .78, .30))
    return m


def disc_mat(k):
    """A brass tag with a dark digit printed on it; it can glow, but the digit stays dark."""
    m, n, l, b = base.nt('disc_' + k)
    tc, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / .52, 1 / .52, 1)
    mp.inputs['Location'].default_value = (.5, .5, 0)
    l.new(tc.outputs['Object'], mp.inputs[0])
    d = lib.img(n, DISC[k], False)
    d.extension = 'CLIP'
    l.new(mp.outputs[0], d.inputs[0])
    col = _mix(n, l, d.outputs[0], (.80, .56, .20), (.02, .012, .006))
    l.new(col, b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = .55
    b.inputs['Roughness'].default_value = .32
    _emit(n, l, b, _math(n, l, 'MULTIPLY', _math(n, l, 'SUBTRACT', 1., d.outputs[0]), _math(n, l, 'MULTIPLY', _value(n, 'dk_' + k), .35)), (1., .72, .28))
    return m


def wall_mat():
    m, n, l, b = base.nt('wall')
    b.inputs['Base Color'].default_value = (.66, .61, .45, 1)
    b.inputs['Roughness'].default_value = .88
    tc, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.35, .35, .35)
    l.new(tc.outputs['Object'], mp.inputs[0])
    f = lib.img(n, 'smudge', False)
    f.projection = 'BOX'
    l.new(mp.outputs[0], f.inputs[0])
    bu = n.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .4, .04
    l.new(f.outputs[0], bu.inputs['Height'])
    l.new(bu.outputs[0], b.inputs['Normal'])
    return m


# ------------------------------------------------------------------ bodies
def empty(name):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    return o


OUT = [(-.34, -.74), (-.17, -.84), (.17, -.84), (.34, -.74), (.80, -.94), (1.24, -1.32), (1.10, -1.64), (.73, -1.40), (.71, -2.30),
       (.72, -2.88), (.36, -2.93), (-.36, -2.93), (-.72, -2.88), (-.71, -2.30), (-.73, -1.40), (-1.10, -1.64), (-1.24, -1.32), (-.80, -.94)]


def shirt_body(name, yb, mat, t=.07):
    """The shirt as seen from behind: body and two short sleeves in one solid, with rounded edges."""
    bm = bmesh.new()
    f = [bm.verts.new((x, yb - t / 2, z)) for x, z in OUT]
    b = [bm.verts.new((x, yb + t / 2, z)) for x, z in OUT]
    bm.faces.new(f)
    bm.faces.new(b[::-1])
    for i in range(len(OUT)):
        j = (i + 1) % len(OUT)
        bm.faces.new((f[i], f[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40))
    o = base.obj(name, me, mat)
    bv = o.modifiers.new('b', 'BEVEL')
    bv.width, bv.segments = .028, 2
    return o


def wire(name, pts, r, mat, parent):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = r, 3, 3
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, (x, y, z) in zip(sp.points, pts):
        p.co = (x, y, z, 1)
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def hook_points(yb):
    """A hanger hook: up from the hub, over the rod, down the far side. The rod (radius .05, at 0,0) touches the inside of the top,
    and there is room under it for the shirt to jump."""
    rho = (.165 - yb) / 2
    yc, c = (yb + .165) / 2, .072 - rho
    pts = [(0, yb, -.50), (0, yb, c)]
    pts += [(0, yc + rho * math.cos(math.radians(a)), c + rho * math.sin(math.radians(a))) for a in range(168, -1, -12)]
    pts.append((0, .165, c - .30))
    return pts


def plate(k):
    """A felt number: a square hanging from its top edge (the origin), so that peeling it off is a turn about that edge."""
    me = bpy.data.meshes.new('plate_' + k)
    w = PL
    me.from_pydata([(-w / 2, 0, -w), (w / 2, 0, -w), (w / 2, 0, 0), (-w / 2, 0, 0)], [], [(0, 1, 2, 3)])
    me.update()
    uv = me.uv_layers.new(name='UVMap')
    for lp, q in zip(me.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[lp.index].uv = q
    return base.obj('plate_' + k, me, plate_mat(k))


def build(film, T):
    GLOW.clear()
    wall = base.rbox('wall', 60, .3, 60, wall_mat(), (0, WY + .15, R), .02)
    panel = lib.woodm('panel', 'panel', (.20, .20, .20), .46, .18, tint=(.86, .80, .76))
    oak = lib.woodm('oak', 'oak', (.3, .3, .3), .40, .2, tint=(.95, .88, .82))
    zt = R - 3.95                                         # top of the wainscot
    base.rbox('wainscot', 60, .16, 30, panel, (0, WY - .08, zt - 15), .02)
    base.rbox('rail', 60, .30, .13, oak, (0, WY - .15, zt + .02), .03)
    steel = lib.plain('steel', (.60, .62, .66), .26, 0., 1.)
    me = lib.lathe('rod', [(0, -7.5), (.05, -7.5), (.05, 7.5), (0, 7.5)], 40, 40)
    me.materials.append(steel)
    rod = base.obj('rod', me)
    rod.location = (0, 0, R)
    rod.rotation_euler = (0, math.pi / 2, 0)
    for s in (-1, 1):                                    # brackets of oak
        base.rbox('bracket%d' % s, .56, WY + .30, .56, oak, (s * 5.2, (WY - .30) / 2, R - .02), .06)
        base.rbox('cap%d' % s, .62, .10, .62, oak, (s * 5.2, -.34, R - .02), .05)
    maple = lib.woodm('hanger', 'maple', (.3, .3, .3), .42, .25, tint=(1.0, .92, .84))
    for k in ('k1', 'k2', 'lv'):
        yb = YB[k]
        root = empty(k)
        film.add(k, root)
        body = shirt_body('body_' + k, yb, shirt_mat(k))
        body.parent = root
        base.rbox('hub_' + k, .16, .07, .40, maple, (0, yb, -.70), .022, parent=root)
        wire('hook_' + k, hook_points(yb), .022, steel, root)
        d = base.obj('disc_' + k, lib.disc('disc_' + k, .26, .03, .012, 48), disc_mat(k), (0, yb - .035, -.36), root)
        d.rotation_euler = (math.pi / 2, 0, 0)
    for k in ('k1', 'k2', 'lv'):
        film.add('p_' + k, plate(k))
    base.world()
    base.area('key', (-9, -15, 13), (0, .3, 3.3), 4.5, 2600, (1, .89, .74), 4.5)
    base.area('fill', (10, -16, 6), (0, 0, 3), 9, 440, (.78, .88, 1))
    base.area('top', (0, -7, 20), (0, .6, 2), 7, 520, (1, .95, .88))
    bpy.context.scene.view_settings.exposure = .35


def apply(film, props):
    for k, nodes in GLOW.items():
        for v in nodes:
            v.outputs[0].default_value = float(props.get(k, 0.))
