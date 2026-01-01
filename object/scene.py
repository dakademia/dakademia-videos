"""8.2 domain, range, image: a brushed-steel elevator panel on a dark wood wall, four round buttons that sink and light amber (a white light
can run over them), a smooth place where a fifth would be, and three blue enamel name plates. x right, y away from the camera, z up.
The wall is at y = 0; the panel stands out of it towards the camera (y < 0). Every body that moves is rotated a quarter turn about x, so that
its face looks at the camera and its decal reads upright."""
import math

import bpy
from object_kit import base, lib

PI2 = math.pi / 2
BX = {1: -1.12, 2: -.56, 3: 0., 4: .56}
BZ = 2.2
R, H = .20, .14                      # a button: radius and length (its face is at y = origin - H)
PW, PH, PT = .54, .40, .08           # a name plate: width, height, thickness
NAMES = (('pd', 'nd', 'דן'), ('pn', 'nn', 'נועה'), ('po', 'no', 'עומר'))
AMBER, WHITE = 3.0, 5.0              # emission at full amount
NODES = {}


def textures(tex):
    tex.wood('dark', name='wallwood', planks=6)
    tex.smudge()
    for k in '1234':
        tex.text('k' + k, k, size=.60)
    for _, name, s in NAMES:
        tex.text(name, s, size=.40)


def steel(name, col=(.62, .64, .66), rough=.30, streak=1.):
    """Brushed stainless: metal, roughness from the smudge map, fine horizontal streaks as a bump."""
    m, n, l, b = base.nt(name)
    b.inputs['Metallic'].default_value = 1.
    b.inputs['Base Color'].default_value = (*col, 1)
    tc = n.new('ShaderNodeTexCoord')
    sm = lib.img(n, 'smudge', False)
    sm.projection = 'BOX'
    l.new(tc.outputs['Object'], sm.inputs[0])
    r = n.new('ShaderNodeMapRange')
    l.new(sm.outputs[0], r.inputs[0])
    for i, v in ((1, .3), (2, .75), (3, rough - .02), (4, rough + .03)):
        r.inputs[i].default_value = v
    l.new(r.outputs[0], b.inputs['Roughness'])
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (3., 3., 260.)
    l.new(tc.outputs['Object'], mp.inputs[0])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.
    nz.inputs['Detail'].default_value = 4.
    l.new(mp.outputs[0], nz.inputs['Vector'])
    bu = n.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .25 * streak, .004
    l.new(nz.outputs[0], bu.inputs['Height'])
    l.new(bu.outputs[0], b.inputs['Normal'])
    return m


def button_mat(k):
    """A steel face with the number printed dark. Emission = amber * a + white * w, kept off the number, set by apply()."""
    m, n, l, b = base.nt(f'button{k}')
    b.inputs['Roughness'].default_value = .28
    tc = n.new('ShaderNodeTexCoord')
    d = lib.img(n, 'k' + str(k), False)
    d.extension = 'CLIP'
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / (2 * R), 1 / (2 * R), 1)
    mp.inputs['Location'].default_value = (.5, .5, 0)
    l.new(tc.outputs['Object'], mp.inputs[0])
    l.new(mp.outputs[0], d.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(d.outputs[0], mix.inputs[0])
    mix.inputs[7].default_value = (.02, .02, .025, 1)
    va, vw = n.new('ShaderNodeValue'), n.new('ShaderNodeValue')
    lf = n.new('ShaderNodeMath')                         # how lit the face is, 0..1: the lit face is dark amber glass, not steel
    lf.operation = 'MINIMUM'
    lf.inputs[1].default_value = 1.
    l.new(va.outputs[0], lf.inputs[0])
    face = n.new('ShaderNodeMix')
    face.data_type = 'RGBA'
    face.inputs[6].default_value = (.70, .72, .75, 1)
    face.inputs[7].default_value = (.30, .075, .006, 1)
    l.new(lf.outputs[0], face.inputs[0])
    l.new(face.outputs[2], mix.inputs[6])
    l.new(mix.outputs[2], b.inputs['Base Color'])
    met = n.new('ShaderNodeMath')
    met.operation = 'MULTIPLY_ADD'
    met.inputs[1].default_value = -.9
    met.inputs[2].default_value = 1.
    l.new(lf.outputs[0], met.inputs[0])
    l.new(met.outputs[0], b.inputs['Metallic'])
    inv = n.new('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.
    l.new(d.outputs[0], inv.inputs[1])
    ca, cw = n.new('ShaderNodeVectorMath'), n.new('ShaderNodeVectorMath')
    for v, c, col, kk in ((va, ca, (1., .30, .02), AMBER), (vw, cw, (1., .96, .88), WHITE)):
        c.operation = 'SCALE'
        c.inputs[0].default_value = col
        sc = n.new('ShaderNodeMath')
        sc.operation = 'MULTIPLY'
        sc.inputs[1].default_value = kk
        l.new(v.outputs[0], sc.inputs[0])
        l.new(sc.outputs[0], c.inputs['Scale'])
    add = n.new('ShaderNodeVectorMath')
    add.operation = 'ADD'
    l.new(ca.outputs[0], add.inputs[0])
    l.new(cw.outputs[0], add.inputs[1])
    msk = n.new('ShaderNodeVectorMath')
    msk.operation = 'SCALE'
    l.new(add.outputs[0], msk.inputs[0])
    l.new(inv.outputs[0], msk.inputs['Scale'])
    l.new(msk.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.
    NODES[k] = (va, vw)
    return m


def plate_mat(name, decal):
    return lib.enamel(name, (.018, .060, .30), rough=.22, coat=.55, decal=decal, ink=(.92, .92, .88), decal_width=PW)


def build(film, T):
    wall = lib.woodm('wall', 'wallwood', (.22, .22, .22), .5, .12, tint=(.95, .86, .78))
    base.rbox('wall', 16, .30, 12, wall, (0, .15, 2.4), .01)
    st = steel('panel')
    base.rbox('panel', 2.90, .06, 1.00, st, (0, -.03, BZ), .012)
    ring = steel('ring', (.5, .52, .55), .36, .5)
    for k, x in BX.items():
        me = lib.lathe(f'ringm{k}', [(.215, 0), (.30, 0), (.30, .03), (.265, .04), (.215, .03)], 64)
        o = base.obj(f'ring{k}', me, ring, (x, -.06, BZ))
        o.rotation_euler = (PI2, 0, 0)
    for k, x in BX.items():
        film.add(f'b{k}', base.obj(f'b{k}', lib.disc(f'b{k}', R, H, .025, 64), button_mat(k)))
    for n, name, _ in NAMES:
        film.add(n, base.rbox(n, PW, PH, PT, plate_mat('plate_' + n, name), (0, 0, 0), .02))
    _lights()


def _lights():
    base.world((.20, .17, .15), .35)
    base.area('key', (-4.5, -8.5, 7.5), (0, 0, 2.3), 3.2, 1500, (1, .90, .76), 3.2)
    base.area('fill', (7., -10., 3.), (0, 0, 2.2), 6., 220, (.80, .88, 1.))
    base.area('rim', (0., -4., 11.), (0, 0, 2.5), 5., 420, (1, .95, .88))
    bpy.context.scene.view_settings.exposure = .35


def apply(film, props):
    for k, (va, vw) in NODES.items():
        va.outputs[0].default_value = float(props.get(f'a{k}', 0.))
        vw.outputs[0].default_value = float(props.get(f'w{k}', 0.))
