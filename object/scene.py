"""Stone gate: two light limestone pillars and a beam with engraved course names, a wide honey sandstone base, on a dark slate board in front of a
blackboard wall. Every stone has its origin at the middle of its bottom face. x right, y away from the camera, z up."""
import bpy

from object_kit import base, lib

PW, PD, PH = 1.5, 1.5, 2.6              # pillar
BW, BD, BH = 4.8, 1.5, 1.15             # beam
SW, SD, SH = 5.8, 2.6, .7               # base stone
WALL_Y = 3.7

# name: (text, x centre, z centre, width of the square that carries the text, text height as a part of that square)
NAMES = {'mavo': ('מבוא', 0., 1.55, 1.5, .27), 'bdida': ('בדידה', 0., 1.55, 1.5, .25), 'algo': ('אלגוריתמים', 0., .76, 3.6, .118),
         'hakhana': ('הכנה', -1.3, .34, 3.0, .125)}


def textures(tex):
    tex.wood('slate', h=2048, w=2048)
    for k, (s, x, z, wt, size) in NAMES.items():
        tex.text('n_' + k, s, size=size, res=2048 if k == 'algo' else 1024, soft=1.0)


def stone_mesh(name, sx, sy, sz, uv=None, bevel=.06):
    """A box with its origin in the middle of its bottom face. uv = (x centre, z centre, width): the engraving sits on the face toward the camera."""
    x, y = sx / 2, sy / 2
    V = [(a * x, b * y, c * sz) for a in (-1, 1) for b in (-1, 1) for c in (0, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    layer = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if uv and p.normal.y < -.5:
                layer.data[li].uv = ((v.x - uv[0]) / uv[2] + .5, (v.z - uv[1]) / uv[2] + .5)
            else:
                layer.data[li].uv = (-9., -9.)
        p.use_smooth = True
    return me


def stone_mat(name, cols, mask, groove=(.10, .075, .05)):
    """Stone: grain from a noise texture on the object's own coordinates; the name is engraved (darker, and sunk) where the mask is white."""
    m, n, l, b = base.nt(name)
    tc = n.new('ShaderNodeTexCoord')
    big, fine = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value, big.inputs['Detail'].default_value, big.inputs['Roughness'].default_value = 3.2, 7., .62
    fine.inputs['Scale'].default_value, fine.inputs['Detail'].default_value, fine.inputs['Roughness'].default_value = 26., 5., .6
    l.new(tc.outputs['Object'], big.inputs['Vector'])
    l.new(tc.outputs['Object'], fine.inputs['Vector'])
    r = base.ramp(n, [(.30, cols[0]), (.70, cols[1])])
    l.new(big.outputs['Fac'], r.inputs[0])
    out = r.outputs[0]
    h = fine.outputs['Fac']
    if mask:
        d = lib.img(n, mask, False)
        d.extension = 'CLIP'
        l.new(n.new('ShaderNodeUVMap').outputs[0], d.inputs[0])
        mm = n.new('ShaderNodeMix')
        mm.data_type = 'RGBA'
        l.new(d.outputs[0], mm.inputs[0])
        l.new(out, mm.inputs[6])
        mm.inputs[7].default_value = (*groove, 1)
        out = mm.outputs[2]
        sink = n.new('ShaderNodeMath')
        sink.operation = 'MULTIPLY'
        l.new(d.outputs[0], sink.inputs[0])
        sink.inputs[1].default_value = -.9
        add = n.new('ShaderNodeMath')
        add.operation = 'ADD'
        l.new(sink.outputs[0], add.inputs[0])
        l.new(h, add.inputs[1])
        h = add.outputs[0]
    l.new(out, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .8
    bu = n.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .8, .035
    l.new(h, bu.inputs['Height'])
    l.new(bu.outputs[0], b.inputs['Normal'])
    return m


def build(film, T):
    base.table(lib.woodm('slate', 'slate', (.22, .22, .22), .55, 0., bump=.25, tint=(.50, .54, .58)))
    base.rbox('wall', 60, .3, 40, lib.plain('wall', (.030, .048, .046), .92), (0, WALL_Y + .15, 12), .01)
    lime = ((.60, .55, .45), (.80, .75, .64))
    sand = ((.66, .44, .20), (.84, .60, .30))

    def add(key, nm, sx, sy, sz, cols):
        s, x, z, wt, size = NAMES[nm]
        film.add(key, base.obj(key, stone_mesh(key, sx, sy, sz, (x, z, wt)), stone_mat(key, cols, 'n_' + nm)))
    add('p1', 'mavo', PW, PD, PH, lime)
    add('p2', 'bdida', PW, PD, PH, lime)
    add('beam', 'algo', BW, BD, BH, lime)
    add('base', 'hakhana', SW, SD, SH, sand)
    add('base2', 'hakhana', SW, SD, SH, sand)
    base.studio(1.35, exposure=.40)
