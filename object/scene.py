"""7.3: a double clothesline on a plastered wall. Upper rope: three felt socks (1 and 2 yellow, 3 blue, a blue 4th waits outside the frame),
held by wooden pegs. Lower rope: a thin paper note under each, held by a peg that carries its number.
World: x right, y away from the camera (the wall is at y = WY), z up. Every moving thing is an empty at its place on the rope; its
child 'face' is turned so that, inside it, x is right, y is up and z points to the camera. All pieces are modelled in that face."""
import math

import bpy
import bmesh

from object_kit import base, lib

Z1, Z2, WY = 6.3, 2.85, .75                 # upper rope, lower rope, the wall
YEL, BLU = (.80, .56, .04), (.05, .14, .60)
SOCKS = {'s1': (YEL, '1', .30), 's2': (YEL, '2', .12), 's3': (BLU, '3', .12), 's4': (BLU, '4', .12)}
NOTES = {'n1': ('1', .10, -.45), 'n2': ('2', .26, 0.), 'n3': ('3', .44, .45), 'n4': ('4', .10, 0.)}   # number, depth, where the peg sits: left to right in the order they land on one another
NOTE_W, NOTE_H, NOTE_T = 1.30, 1.15, .03
PEG_W = .30


def textures(tex):
    tex.wood('birch')
    tex.felt()
    tex.smudge()
    for n in '1234':
        tex.text('d' + n, n, size=.62)


def empty(name, parent=None, rot=(0., 0., 0.)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = rot
    if parent:
        o.parent = parent
    return o


def outline_sock():
    """The silhouette of a sock hanging by its cuff, the foot to the left (x, y; the cuff edge is y = .15)."""
    pts = [(-.5, .15), (-.5, -1.9), (-.65, -1.9)]
    pts += [(-.65 + .4 * math.cos(a), -2.3 + .4 * math.sin(a)) for a in [math.pi / 2 + k * math.pi / 12 for k in range(1, 12)]]
    pts += [(-.65, -2.7), (0., -2.7)]
    pts += [(.5 * math.cos(a), -2.2 + .5 * math.sin(a)) for a in [-math.pi / 2 + k * math.pi / 16 for k in range(1, 8)]]
    pts += [(.5, -2.2), (.5, .15)]
    return pts


def flat(name, pts, thick, mat, parent, loc=(0, 0, 0), bevel=.03):
    """A flat body: the outline pts (counter-clockwise seen from +z) pulled out by thick."""
    n = len(pts)
    V = [(x, y, thick / 2) for x, y in pts] + [(x, y, -thick / 2) for x, y in pts]
    F = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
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
    o = base.obj(name, me, mat, loc, parent)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = bevel, 3
    return o


def peg(name, parent, x, depth, thick, front, dark, label=None):
    """A clothes peg of wood: a front leg, a back leg behind the rope, a head across the top, a dark pin. Seen from the front: one upright peg.
    label = the material of a small plate with the number, set on the upper part of a tall peg (above the paper that may lie in front of the leg)."""
    zf = depth + thick / 2 + .01 + .045
    zb = -.165
    top = .62 if label else .42                                  # top of the legs
    h = top + .38
    base.rbox(name + '_f', PEG_W, h, .09, front if not label else dark, (x, top - h / 2, zf), .025, parent)
    base.rbox(name + '_b', PEG_W, h, .09, dark, (x, top - h / 2, zb), .025, parent)
    head = top + .10
    base.rbox(name + '_h', PEG_W, .20, zf - zb + .09, dark, (x, head, (zf + zb) / 2), .03, parent)
    if label:
        base.rbox(name + '_n', PEG_W - .03, .40, .02, label, (x, .40, zf + .045 + .008), .006, parent)
    return zf + .045, head


def cylinder_x(name, r, length, mat, loc):
    me = lib.lathe(name, [(0, 0), (r, 0), (r, length), (0, length)], seg=20)
    o = base.obj(name, me, mat, loc)
    o.rotation_euler = (0, math.pi / 2, 0)
    return o


def wall_material():
    m, n, l, b = base.nt('wall')
    tc, big, fine = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value, big.inputs['Detail'].default_value = 1.1, 6
    fine.inputs['Scale'].default_value, fine.inputs['Detail'].default_value = 60, 4
    rp = base.ramp(n, [(.30, (.22, .20, .19)), (.70, (.32, .29, .27))])
    l.new(tc.outputs['Object'], big.inputs['Vector'])
    l.new(tc.outputs['Object'], fine.inputs['Vector'])
    l.new(big.outputs['Fac'], rp.inputs[0])
    l.new(rp.outputs[0], b.inputs['Base Color'])
    bu = n.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .12, .02
    l.new(fine.outputs['Fac'], bu.inputs['Height'])
    l.new(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = .92
    return m


def build(film, T):
    world_wall = wall_material()
    me = bpy.data.meshes.new('wall')
    me.from_pydata([(-60, WY, -40), (60, WY, -40), (60, WY, 50), (-60, WY, 50)], [], [(0, 1, 2, 3)])
    base.obj('wall', me, world_wall)

    rope = lib.plain('rope', (.62, .48, .30), .85)
    for k, z in (('r1', Z1), ('r2', Z2)):
        cylinder_x(k, .05, 140., rope, (-70., 0., z))

    wood = lib.woodm('peg', 'birch', (.45, .45, .45), .45, .12, tint=(1.0, .96, .90))
    dark = lib.woodm('peg_dark', 'birch', (.45, .45, .45), .5, .08, tint=(.78, .70, .62))
    pin = lib.plain('pin', (.12, .12, .13), .35, 0., 1.)
    cuff = lib.plain('cuff', (.90, .86, .74), .8)
    stripe = {YEL: lib.plain('stripe_y', (.55, .33, .03), .8), BLU: lib.plain('stripe_b', (.03, .07, .36), .8)}
    felt = {YEL: lib.feltm('felt_yellow', YEL), BLU: lib.feltm('felt_blue', BLU)}
    paper = lib.plain('paper', (.97, .94, .85), .85)
    paper.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .86

    outline = outline_sock()
    for name, (col, num, depth) in SOCKS.items():
        root = empty(name)
        face = empty(name + '_face', root, (math.pi / 2, 0., 0.))
        flat(name + '_body', outline, .09, felt[col], face, (0, 0, depth), .03)
        base.rbox(name + '_cuff', 1.0, .62, .13, cuff, (0, -.16, depth), .03, face)
        for k, y in enumerate((-.30, -.43)):
            base.rbox(f'{name}_stripe{k}', 1.0, .07, .145, stripe[col], (0, y, depth), .02, face)
        d = base.obj(name + '_disc', lib.disc(name + '_disc', .45, .05, .015), lib.enamel('disc' + num, (.93, .90, .80), .5, .1, decal='d' + num,
                     ink=(.05, .04, .10), decal_width=.9), (0, -1.15, depth + .045), face)
        zf, hd = peg(name + '_peg', face, 0., depth, .09, wood, dark)
        base.obj(name + '_pin', lib.disc(name + '_pin', .04, .02, .008), pin, (0, hd, zf), face)
        film.add(name, root)

    for name, (num, depth, px) in NOTES.items():
        root = empty(name)
        face = empty(name + '_face', root, (math.pi / 2, 0., 0.))
        flat(name + '_paper', [(-NOTE_W / 2, .12 - NOTE_H), (NOTE_W / 2, .12 - NOTE_H), (NOTE_W / 2, .12), (-NOTE_W / 2, .12)], NOTE_T, paper, face, (0, 0, depth), .008)
        lab = lib.woodm('peg' + num, 'birch', (.45, .45, .45), .45, .12, tint=(1.0, .96, .90), decal='d' + num, ink=(.10, .05, .02), decal_width=.80)
        zf, hd = peg(name + '_peg', face, px, depth, NOTE_T, wood, dark, lab)
        base.obj(name + '_pin', lib.disc(name + '_pin', .04, .02, .008), pin, (px, hd, zf), face)
        film.add(name, root)

    k = 1.9                                                    # the light: one big soft key from the front left, high, and a weak cool fill
    base.world((.82, .87, .95), .30)
    base.area('key', (-9 * k, -13 * k, 11 * k), (0, 1, 4), 3.6 * k, 3300 * k * k, (1, .90, .76), 3.6 * k)
    base.area('fill', (12 * k, -15 * k, 4 * k), (0, 1, 4), 9 * k, 330 * k * k, (.78, .88, 1))
    bpy.context.scene.view_settings.exposure = .55
