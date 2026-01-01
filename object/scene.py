"""8.6 onto function: a dark walnut tray, three tall pink milkshake cups a, b, c with white lids (one dark hole each) and three striped
straws, on a pale counter in front of a cream wall. x right, y away from the camera, z up.
A light that passes over a lid, a hole, a cup, a straw or the tray rim is a prop (apply)."""
import math

import bpy
from object_kit import base, lib

FZ = .14                                  # the floor of the tray
TW, TD = 4.62, 2.50                       # the tray
CH = 2.0                                  # cup height, without the lid
LID = 2.16                                # top of the lid above the floor
SL, SR = 1.90, .068                       # a straw
GLOW = {}                                 # prop name -> the value node that drives it


def textures(tex):
    tex.wood('walnut')
    tex.wood('maple', h=2048, w=2048)
    tex.smudge()
    tex.felt()
    for k in 'abc':
        tex.text('l' + k, k, size=.74)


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


def _emit(n, l, b, amount, col=(1., .74, .30)):
    b.inputs['Emission Color'].default_value = (*col, 1)
    l.new(amount, b.inputs['Emission Strength'])


def cup_mat(k):
    """Pink glazed paper, two cream stripes, a white round label with the letter on the front; the whole cup can glow."""
    m, n, l, b = base.nt('cup_' + k)
    tc, sep = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs[0])
    x, y, z = sep.outputs
    stripe = lambda lo, hi: _math(n, l, 'MULTIPLY', _math(n, l, 'GREATER_THAN', z, lo), _math(n, l, 'LESS_THAN', z, hi))
    cream = _math(n, l, 'ADD', stripe(1.72, 1.82), stripe(.14, .24))
    col = _mix(n, l, cream, (.80, .17, .30), (.92, .80, .72))
    front = _math(n, l, 'LESS_THAN', y, 0.)
    r2 = _math(n, l, 'ADD', _math(n, l, 'POWER', x, 2.), _math(n, l, 'POWER', _math(n, l, 'SUBTRACT', z, 1.0), 2.))
    disc = _math(n, l, 'MULTIPLY', _math(n, l, 'LESS_THAN', r2, .31 ** 2), front)
    col = _mix(n, l, disc, col, (.90, .86, .80))
    w = .56
    cx = n.new('ShaderNodeCombineXYZ')
    l.new(_math(n, l, 'ADD', _math(n, l, 'MULTIPLY', x, 1 / w), .5), cx.inputs[0])
    l.new(_math(n, l, 'ADD', _math(n, l, 'MULTIPLY', _math(n, l, 'SUBTRACT', z, 1.0), 1 / w), .5), cx.inputs[1])
    d = lib.img(n, 'l' + k, False)
    d.extension = 'CLIP'
    l.new(cx.outputs[0], d.inputs[0])
    col = _mix(n, l, _math(n, l, 'MULTIPLY', d.outputs[0], front), col, (.030, .012, .030))
    l.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .34
    b.inputs['Coat Weight'].default_value, b.inputs['Coat Roughness'].default_value = .35, .14
    _emit(n, l, b, _math(n, l, 'MULTIPLY', _value(n, 'cup_' + k), .55), (1., .36, .22))
    return m


def lid_mat(k):
    """A cream plastic lid. lid_k = the whole lid glows, ring_k = a bright ring around the hole."""
    m, n, l, b = base.nt('lid_' + k)
    tc, sep = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs[0])
    x, y, _ = sep.outputs
    r = _math(n, l, 'SQRT', _math(n, l, 'ADD', _math(n, l, 'POWER', x, 2.), _math(n, l, 'POWER', y, 2.)))
    ring = _math(n, l, 'MULTIPLY', _math(n, l, 'LESS_THAN', r, .37), _value(n, 'ring_' + k))
    lid = _math(n, l, 'MULTIPLY', _value(n, 'lid_' + k), .6)
    b.inputs['Base Color'].default_value = (.82, .74, .66, 1)
    b.inputs['Roughness'].default_value = .30
    b.inputs['Coat Weight'].default_value, b.inputs['Coat Roughness'].default_value = .3, .1
    _emit(n, l, b, _math(n, l, 'ADD', lid, _math(n, l, 'MULTIPLY', ring, 2.6)))
    return m


def cup(k, mats):
    """Body, lid and the well under the hole, one turned mesh with three materials."""
    body = [(0, 0), (.40, 0), (.435, .03), (.555, CH - .04), (.56, CH)]
    lid = [(.605, CH), (.61, CH + .08), (.575, CH + .11), (.50, CH + .13), (.30, LID - .005), (.245, LID), (.215, LID - .012)]
    well = [(.212, LID - .65), (0, LID - .65)]
    me = lib.lathe('cup' + k, body + lid + well, 72, 35)
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        z = p.center.z
        r = math.hypot(p.center.x, p.center.y)
        p.material_index = 2 if r < .216 and z < LID - .02 else (1 if z > CH - .002 else 0)
    return base.obj('cup' + k, me)


def straw_mat(k):
    """A paper straw with a teal spiral."""
    m, n, l, b = base.nt('straw' + k)
    tc, sep = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs[0])
    x, y, z = sep.outputs
    ang = _math(n, l, 'MULTIPLY', _math(n, l, 'ARCTAN2', y, x), 1 / (2 * math.pi))
    u = _math(n, l, 'FRACT', _math(n, l, 'ADD', _math(n, l, 'MULTIPLY', z, 3.6), ang))
    col = _mix(n, l, _math(n, l, 'LESS_THAN', u, .56), (.90, .90, .86), (.008, .23, .30))
    l.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .36
    b.inputs['Coat Weight'].default_value = .25
    _emit(n, l, b, _math(n, l, 'MULTIPLY', _value(n, 'straw' + k), 1.1))
    return m


def rim_mat():
    """The walnut of the rim, with a spot of light at x = rim_x (strength rim)."""
    m = lib.woodm('rim', 'walnut', (.25, .25, .25), .34, .3, tint=(.80, .74, .72))
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(q for q in n if q.type == 'BSDF_PRINCIPLED')
    geo, sep = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], sep.inputs[0])
    d = _math(n, l, 'SUBTRACT', sep.outputs[0], _value(n, 'rim_x'))
    g = _math(n, l, 'POWER', math.e, _math(n, l, 'MULTIPLY', _math(n, l, 'POWER', d, 2.), -1.6))
    _emit(n, l, b, _math(n, l, 'MULTIPLY', _math(n, l, 'MULTIPLY', g, _value(n, 'rim')), .75))
    return m


def wall_mat():
    m, n, l, b = base.nt('wall')
    b.inputs['Base Color'].default_value = (.70, .62, .50, 1)
    b.inputs['Roughness'].default_value = .85
    tc, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.45, .45, .45)
    l.new(tc.outputs['Object'], mp.inputs[0])
    f = lib.img(n, 'smudge', False)
    f.projection = 'BOX'
    l.new(mp.outputs[0], f.inputs[0])
    bu = n.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .35, .05
    l.new(f.outputs[0], bu.inputs['Height'])
    l.new(bu.outputs[0], b.inputs['Normal'])
    return m


def build(film, T):
    GLOW.clear()
    base.table(lib.woodm('counter', 'maple', (.075, .075, .075), .48, .12, bump=.2, tint=(.74, .70, .68)))
    floor = lib.woodm('trayfloor', 'walnut', (.20, .20, .20), .46, .15, rot=(0, 0, 1.5708), tint=(.52, .47, .46))
    rim = rim_mat()
    tray = base.rbox('tray', TW, TD, FZ, floor, (0, 0, FZ / 2), .03)
    film.add('tray', tray)
    t, h = .13, .24
    for n, sx, sy, x, y in (('front', TW + 2 * t, t, 0, -(TD + t) / 2), ('back', TW + 2 * t, t, 0, (TD + t) / 2),
                            ('left', t, TD, -(TW + t) / 2, 0), ('right', t, TD, (TW + t) / 2, 0)):
        base.rbox('rim_' + n, sx, sy, h, rim, (x, y, h / 2 - FZ / 2), .045, parent=tray)
    well = lib.plain('well', (.012, .004, .006), .7)
    for k in 'abc':
        film.add(k, cup(k, [cup_mat(k), lid_mat(k), well]))
    inside = lib.plain('strawin', (.01, .05, .06), .6)
    for k in '123':
        prof = [(0, 0), (SR - .01, 0), (SR, .015), (SR, SL - .015), (SR - .012, SL), (SR - .024, SL - .006), (SR - .027, SL - .16), (0, SL - .16)]
        me = lib.lathe('straw' + k, prof, 40, 40)
        me.materials.append(straw_mat(k))
        me.materials.append(inside)
        for p in me.polygons:
            p.material_index = 1 if p.center.z > SL - .2 and math.hypot(p.center.x, p.center.y) < SR - .018 else 0
        film.add('s' + k, base.obj('s' + k, me))
    film.add('wall', base.rbox('wall', 30, .3, 14, wall_mat(), (0, 0, 0), .02))
    base.studio(1.0, exposure=.30)


def apply(film, props):
    for k, nodes in GLOW.items():
        for v in nodes:
            v.outputs[0].default_value = float(props.get(k, 0.))
