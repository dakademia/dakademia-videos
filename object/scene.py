"""8.8: sticky notes on a charcoal wall, two pads of notes on an oak shelf. x right, y away from the camera (the wall is y = 0), z up.
Yellow notes are 1.0 wide, blue notes 0.8. Every note is a thin box lying in its own x-y plane (the printed face looks along +z)."""
import os

import numpy as np
from object_kit import base, lib
from object_kit.textures import noise

SH = -6.0                                   # top of the shelf
YEL, BLU = (1.0, .78, .10), (.05, .25, .78)   # linear colours of the paper
NUM_Y = (.03, .03, .10)
NUM_B = (1., 1., .97)
BLUE_K = range(-3, 4)
YEL_J = range(10)


def textures(tex):
    tex.smudge()
    tex.wood('oak')
    for j in YEL_J:
        tex.text(f'py{j}', str(j), size=.74)
    for k in BLUE_K:
        tex.text(f'pb{k + 3}', ('\u2212' if k < 0 else '') + str(abs(k)), size=.62 if k < 0 else .74)
    h = w = 1024                                           # the wall: painted, a little uneven, with faint old chalk dust
    n = noise(h, w, 90, 90, 4, 5) * .5 + noise(h, w, 6, 6, 3, 6) * .25
    dust = np.clip(noise(h, w, 40, 160, 3, 7) - .9, 0, 2) * .5
    g = 46 + 3.2 * n + 9 * dust
    tex.save('wall', np.clip(np.stack([g, g + 1.5, g + 4.5], -1) / 255, 0, 1))


def _wall_material():
    m, n, l, b = base.nt('wall')
    tc, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.045, .045, .045)
    l.new(tc.outputs['Object'], mp.inputs[0])
    i = lib.img(n, 'wall')
    i.projection = 'BOX'
    i.extension = 'MIRROR'
    l.new(mp.outputs[0], i.inputs[0])
    l.new(i.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .92
    return m


def build(film, T):
    base.table(lib.plain('floor', (.01, .01, .012), .9), z=-34.)      # never seen: far below the shelf
    base.rbox('wall', 90, 1, 70, _wall_material(), (0, .5, 0), .002, seg=1)
    oak = lib.woodm('oak', 'oak', (.22, .22, .22), .5, .12, rot=(0, 0, 1.5708), tint=(.95, .9, .85))
    base.rbox('shelf', 26, 2.2, .4, oak, (0, -1.1, SH - .2), .05)
    pad_y = lib.enamel('pad_y', YEL, .8, 0.)
    pad_b = lib.enamel('pad_b', BLU, .8, 0.)
    base.rbox('pad_yel', 1.0, 1.0, 1.2, pad_y, (4.7, -1.1, SH + .6), .02)
    base.rbox('pad_blu', 1.1, 1.1, 1.2, pad_b, (-4.7, -1.1, SH + .6), .02)
    blank = lib.enamel('yel', YEL, .8, 0.)
    for n in ('tl', 'tr', 'bl', 'br', 'en', 'es', 'ew', 'ee', 'ec'):
        film.add(n, base.rbox(n, 1.0, 1.0, .03, blank, (0, 0, 0), .004, seg=2))
    for j in YEL_J:
        m = lib.enamel(f'my{j}', YEL, .8, 0., decal=f'py{j}', ink=NUM_Y, decal_width=1.0)
        film.add(f'y{j}', base.rbox(f'y{j}', 1.0, 1.0, .03, m, (0, 0, 0), .004, seg=2))
    for k in BLUE_K:
        m = lib.enamel(f'mb{k + 3}', BLU, .8, 0., decal=f'pb{k + 3}', ink=NUM_B, decal_width=1.1)
        film.add(f'b{k}', base.rbox(f'b{k}', 1.1, 1.1, .03, m, (0, 0, 0), .004, seg=2))
    base.studio(2.6, exposure=1.05)
