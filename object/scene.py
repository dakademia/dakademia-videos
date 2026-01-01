"""Two mint enamel fridges, open and lit from inside, in a dark flatmates' kitchen. The old one has two shelves, the new one three.
Three food boxes with names on masking tape stand on the shelves. x right, y away from the camera, z up."""
import math

import bpy
from object_kit import base, lib

FX = {'o': -1.0, 'n': 1.0}                 # centres of the old and the new fridge
Z = (.34, 1.24, 2.14)                      # top of shelf 1, 2, 3 (the same in both fridges)
CEIL = {'o': Z[1] + .80, 'n': Z[2] + .80}
GLOW = {}                                  # 'o1' ... 'n3' -> the lip of that shelf (its light is a prop)
MINT, WHITE = (.30, .70, .52), (.86, .88, .88)
NAMES = {'dan': 'דן', 'noa': 'נועה', 'omer': 'עומר'}


def textures(tex):
    tex.wood('oak', name='floor', planks=6)
    tex.smudge()
    for n in '123':
        tex.text('n' + n, n, size=.56)
    for k, s in NAMES.items():
        tex.text('t_' + k, s, size=.40)


def emit(name, col, strength, rough=.5):
    m = lib.plain(name, col, rough)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value = (*col, 1)
    b.inputs['Emission Strength'].default_value = strength
    return m, b


def fridge(key, shelves):
    cx, top = FX[key], CEIL[key]
    mint = lib.enamel('mint_' + key, MINT, .28, .5)
    white = lib.enamel('white_' + key, WHITE, .35, .2)
    chrome = lib.plain('chrome_' + key, (.8, .8, .82), .18, 0., 1.)
    back = emit('back_' + key, (1.0, .97, .90), 1.2)[0]
    h = top + .09
    base.rbox('plinth_' + key, 1.8, 1.2, .12, mint, (cx, 0, .06), .02)
    for s in (-1, 1):
        base.rbox(f'wall{s}_{key}', .09, 1.2, top - .12, mint, (cx + s * .855, 0, .12 + (top - .12) / 2), .03)
        base.rbox(f'sheet{s}_{key}', .02, 1.0, top - .12, white, (cx + s * .80, 0, .12 + (top - .12) / 2), .004)
    base.rbox('shell_' + key, 1.8, .08, top - .12, mint, (cx, .56, .12 + (top - .12) / 2), .03)
    base.rbox('panel_' + key, 1.58, .02, top - .12, back, (cx, .51, .12 + (top - .12) / 2), .003)
    base.rbox('roof_' + key, 1.8, 1.2, .09, mint, (cx, 0, top + .045), .035)
    base.rbox('trim_' + key, 1.8, .03, .05, chrome, (cx, -.615, top + .045), .012)
    base.rbox('drawer_' + key, 1.58, 1.0, .18, white, (cx, 0, .21), .02)
    for k in range(1, shelves + 1):
        if key == 'n' and k == 3:
            continue                                     # shelf 3 of the new fridge is a moving object
        shelf(key, k, None)


def shelf(key, k, film):
    """Sheet, glowing lip, number plate. With film: the whole shelf is one moving object, its origin the centre of the sheet."""
    cx, z = FX[key], Z[k - 1]
    metal = lib.plain(f'sheetmat_{key}{k}', (.80, .82, .83), .3, 0., .6)
    lipm, b = emit(f'lip_{key}{k}', (.38, .42, .43), 0., .3)
    b.inputs['Emission Color'].default_value = (1., .97, .88, 1)
    GLOW[key + str(k)] = b
    plate = lib.enamel(f'plate_{key}{k}', (.92, .93, .9), .4, .1, decal='n' + str(k), ink=(.02, .13, .07), decal_width=.40)
    par = None
    if film:
        loc, rel = (cx, 0, z - .02), (lambda x, y, zz: (x, y, zz - z + .02))
    else:
        loc, rel = (0, 0, 0), (lambda x, y, zz: (cx + x, y, zz))
    sheet = base.rbox(f'sheet_{key}{k}', 1.58, 1.0, .04, metal, (loc[0], loc[1], loc[2]) if film else (cx, 0, z - .02), .008)
    par = sheet if film else None
    lip = base.rbox(f'lip_{key}{k}', 1.58, .04, .20, lipm, rel(0, -.52, z - .10) if film else (cx, -.52, z - .10), .008, parent=par)
    pl = base.rbox(f'plt_{key}{k}', .40, .19, .02, plate, rel(-.50, -.55, z - .10) if film else (cx - .50, -.55, z - .10), .004, parent=par)
    pl.rotation_euler = (math.pi / 2, 0, 0)
    if film:
        film.add('shelf3', sheet)
    return sheet


def box(film, k):
    ivory = lib.enamel('ivory_' + k, (.90, .86, .76), .32, .3)
    yellow = lib.enamel('yellow_' + k, (.95, .70, .06), .3, .35)
    tape = lib.enamel('tape_' + k, (.97, .93, .78), .55, 0., decal='t_' + k, ink=(.01, .01, .01), decal_width=.60)
    body = base.rbox('box_' + k, .66, .50, .40, ivory, (0, 0, 0), .045)
    base.rbox('lid_' + k, .70, .54, .07, yellow, (0, 0, .235), .02, parent=body)
    t = base.rbox('tape_' + k, .60, .28, .012, tape, (0, -.256, -.02), .003, parent=body)
    t.rotation_euler = (math.pi / 2, 0, 0)
    film.add(k, body)


def build(film, T):
    base.table(lib.woodm('floor', 'floor', (.22, .22, .22), .45, .15, tint=(.62, .50, .42), bump=.35))
    base.rbox('wall', 40, .3, 30, lib.plain('wall', (.06, .075, .085), .8), (0, .85, 10), .02)
    fridge('o', 2)
    fridge('n', 3)
    shelf('n', 3, film)
    for k in ('dan', 'noa', 'omer'):
        box(film, k)
    base.studio(.95, exposure=-.1)
    for n, f in (('key', .85), ('fill', .9), ('rim', .8)):
        bpy.data.lights[n].energy *= f
    bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[1].default_value = .06


def apply(film, props):
    for k, b in GLOW.items():
        b.inputs['Emission Strength'].default_value = 7. * float(props.get(k, 0.))
