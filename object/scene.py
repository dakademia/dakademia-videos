"""Three tin letter boxes on a stairwell wall, each with a door that falls open downwards, and three mustard cardboard envelopes.
x right, y away from the camera, z up. The wall is at y = .36, a box is 1.5 wide, .7 deep and 1.65 high, its floor at z = 0."""
import math

import bpy
from mathutils import Vector

from object_kit import base, ink, lib

X = {'a': -1.8, 'b': 0., 'c': 1.8}
EW, ET, EH = .56, .04, .95                  # an envelope
DOOR_T = .045
MUSTARD = (218, 160, 44)
PEN = (24, 26, 56)


def _envelope_print(tex, name, digit, back):
    w, h = int(EW * 1000), int(EH * 1000)
    a, c = tex.canvas(w, h, MUSTARD)
    import skia
    line = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, Color=skia.Color(150, 103, 22))
    c.drawRect(skia.Rect(14, 14, w - 14, h - 14), line)
    if back:                                                   # the closed flap, on the side that lies up on an open door
        c.drawLine(14, 14, w / 2, 262, line)
        c.drawLine(w / 2, 262, w - 14, 14, line)
        cy = h * (1 - .48)
    else:                                                      # a stamp near the top: it is what peeks out of the slot
        c.drawRect(skia.Rect(w - 178, 42, w - 48, 152), skia.Paint(AntiAlias=True, Color=skia.Color(247, 238, 214)))
        c.drawRect(skia.Rect(w - 160, 60, w - 66, 134), skia.Paint(AntiAlias=True, Color=skia.Color(176, 122, 30)))
        cy = h * (1 - .52)
    ink.text(c, digit, w / 2, cy, 470, PEN, middle=True)
    tex.save(name, a[..., :3])


def textures(tex):
    tex.smudge()
    tex.wood('walnut', h=1024, w=768)
    for n in '123':
        _envelope_print(tex, 'front' + n, n, False)
        _envelope_print(tex, 'back' + n, n, True)
    for k in 'abc':
        tex.text('letter_' + k, k, size=.92)


def _empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def _plaster(name, col, rough=.85, grain=38., bump=.35):
    m, n, l, b = base.nt(name)
    tc = n.new('ShaderNodeTexCoord')
    big, small = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value, small.inputs['Scale'].default_value = .8, grain
    big.inputs['Detail'].default_value = 3
    for q in (big, small):
        l.new(tc.outputs['Object'], q.inputs['Vector'])
    r = base.ramp(n, [(.3, tuple(c * .9 for c in col)), (.7, tuple(min(1, c * 1.07) for c in col))])
    l.new(big.outputs['Fac'], r.inputs[0])
    l.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    bu = n.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = bump, .02
    l.new(small.outputs['Fac'], bu.inputs['Height'])
    l.new(bu.outputs[0], b.inputs['Normal'])
    return m


def _sheet(name, mat, x0, x1, z0, z1, y):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)])
    return base.obj(name, me, mat)


def _envelope(name, front, back, side):
    x, y, h = EW / 2, ET / 2, EH
    V = [(-x, -y, 0), (x, -y, 0), (x, -y, h), (-x, -y, h), (-x, y, 0), (x, y, 0), (x, y, h), (-x, y, h)]
    F = [(0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    for m in (front, back, side):
        me.materials.append(m)
    uv = me.uv_layers.new(name='UVMap')
    for i, p in enumerate(me.polygons):
        p.material_index = min(i, 2)
        for li in p.loop_indices:
            vx, _, vz = me.vertices[me.loops[li].vertex_index].co
            u = (vx + x) / EW
            uv.data[li].uv = (u, vz / h) if i == 0 else (u, 1 - vz / h)
    o = base.obj(name, me)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = .008, 2
    return o


def _spot():
    d = bpy.data.lights.new('pointer', 'SPOT')
    d.energy, d.color = 0, (1, .70, .28)
    d.spot_size, d.spot_blend = math.radians(28), .6
    d.shadow_soft_size = .25
    o = bpy.data.objects.new('pointer', d)
    bpy.context.scene.collection.objects.link(o)
    return o


def apply(film, props):
    o = film.pointer
    e = props.get('L', 0.)
    o.data.energy = 650 * e
    o.hide_render = e <= 0
    t = Vector((props.get('lx', 0.), props.get('ly', 0.), props.get('lz', 0.)))
    p = t + Vector((-.5, -3.0, 1.4))
    o.location = p
    o.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()


def build(film, T):
    # the stairwell: pale plaster, a darker painted dado with a wooden rail
    _sheet('wall', _plaster('plaster', (.70, .64, .53)), -14, 14, -1.5, 16, .36)
    _sheet('dado', _plaster('dado', (.060, .052, .047), .6, 30., .25), -14, 14, -12, -1.5, .355)
    base.rbox('rail', 28, .13, .13, lib.woodm('rail', 'walnut', (.3, .3, .3), .42, .25, rot=(0, 1.5708, 0)), (0, .29, -1.52), .035)

    blue = lib.enamel('blue', (.010, .052, .175), .30, .35)
    door_blue = lib.enamel('door_blue', (.013, .064, .210), .28, .40)
    dark = lib.plain('inside', (.002, .004, .011), .85)
    brass = lib.plain('brass', (.55, .38, .14), .32, 0., 1.)
    steel = lib.plain('steel', (.55, .56, .58), .30, 0., 1.)
    cream = (.80, .73, .55)

    for k, x in X.items():
        def box(n, sx, sy, sz, loc, mat=blue, bev=.012, parent=None, k=k):
            return base.rbox(n + '_' + k, sx, sy, sz, mat, loc, bev, parent)
        box('back', 1.5, .05, 1.65, (x, .325, .825))
        box('liner', 1.40, .006, 1.55, (x, .296, .825), dark, .001)
        for s, sx in (('l', -1), ('r', 1)):
            box('side' + s, .05, .65, 1.65, (x + sx * .725, -.025, .825))
            box('sideliner' + s, .006, .60, 1.50, (x + sx * .697, -.02, .80), dark, .001)
        box('floor', 1.40, .65, .05, (x, -.025, .025))
        box('floorliner', 1.39, .60, .004, (x, -.02, .052), dark, .001)
        box('rooff', 1.40, .085, .05, (x, -.3075, 1.625))             # the slot lies between these two
        box('roofb', 1.40, .525, .05, (x, .0875, 1.625))
        for s, sx in (('l', -1), ('r', 1)):
            box('roofend' + s, .045, .09, .05, (x + sx * .682, -.22, 1.625), blue, .004)
        box('strip', 1.50, .045, .45, (x, -.3725, 1.425))
        plate = base.rbox('plate_' + k, .54, .33, .015, lib.enamel('plate_' + k, cream, .35, .3, decal='letter_' + k, decal_width=.48), (x, -.4025, 1.475), .006)
        plate.rotation_euler = (math.pi / 2, 0, 0)

        door = film.add('door_' + k, _empty('door_' + k))
        box('panel', 1.42, DOOR_T, 1.195, (0, DOOR_T / 2, .5975), door_blue, .014, door)
        box('lip', 1.30, .075, .045, (0, DOOR_T + .037, 1.1675), door_blue, .012, door)
        box('keyplate', .15, .012, .20, (0, -.007, .86), brass, .004, door)
        box('keyslot', .028, .006, .09, (0, -.015, .86), dark, .001, door)
        for s, sx in (('l', -1), ('r', 1)):                            # a pressed rib on the front
            box('rib' + s, .035, .008, .90, (sx * .55, -.005, .60), door_blue, .004, door)

        latch = film.add('latch_' + k, _empty('latch_' + k))
        box('tongue', .20, .022, .125, (0, 0, 0), steel, .008, latch)
        box('knob', .075, .03, .05, (0, -.022, -.012), steel, .012, latch)

    side = lib.plain('mustard_edge', (.58, .30, .025), .6)
    for n in '123':
        film.add('e' + n, _envelope('e' + n, lib.picture('front' + n, 'front' + n, .55, .08), lib.picture('back' + n, 'back' + n, .55, .08), side))

    film.pointer = _spot()
    # morning light from a stair window, upper left
    base.world((.86, .88, .93), .38)
    base.area('key', (-7.5, -8.5, 8.0), (0, 0, 1.0), 3.0, 1250, (1, .88, .70), 3.0)
    base.area('fill', (9.0, -11.0, 1.0), (0, 0, 1.0), 7.0, 300, (.80, .88, 1))
    base.area('high', (1.0, -3.0, 9.0), (0, 0, 2.0), 6.0, 190, (1, .95, .86))
    bpy.context.scene.view_settings.exposure = .18
