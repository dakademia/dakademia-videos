"""7.14 lexicographic order: a carpenter's spirit level on stacks of Paris-2024 medals, in light wooden trays on dark blue felt.
x right, y away from the camera, z up. Tray = a pair: front slot = first number (gold), back slot = second number (silver)."""
import math

import bpy

from object_kit import base, lib

R, H = .42, .20                        # medal: radius, thickness
TZ = .16                               # top of a tray
LEN, DEP, THK = 4.4, .90, .45          # the level
VIAL = 2.2
LETTERS = ('ד', 'ג', 'נ', 'ן', 'ה')
LKEY = {'ד': 'd', 'ג': 'g', 'נ': 'n', 'ן': 'nf', 'ה': 'h'}
MEDALS = (['il_g'] + [f'il_s{k}' for k in range(1, 6)] + [f'il_x{k}' for k in range(1, 5)] + ['ph_g1', 'ph_g2', 'pl_g']
          + [f'pl_s{k}' for k in range(1, 5)] + ['pl_x'])
CYL = ('wt0_a', 'wt0_b', 'wt1_a', 'wt1_b', 'wt2_a', 'wt2_b', 'wt2_c')            # letters on the word trays
CYL_LETTER = dict(zip(CYL, 'דגדןדנה'))
CYL_H = {'ד': .48, 'ג': .36, 'נ': 1.68, 'ן': 1.68, 'ה': .60}
RINGS = 8


def textures(tex):
    import numpy as np
    import skia
    from scipy.ndimage import gaussian_filter as gf
    from object_kit import ink
    tex.wood('birch')
    tex.wood('walnut')
    tex.felt()
    tex.smudge()
    for ch, k in zip(LETTERS, ('d', 'g', 'n', 'nf', 'h')):
        tex.text('r_' + k, ch, size=.62)
    # engraved name on the top of the level (front half): white = ink
    a, c = tex.canvas(1024, 1024, back=(0, 0, 0))
    ink.text(c, 'סדר לקסיקוגרפי', 512, 584, 86, skia.ColorWHITE, middle=True)
    tex.save('lvl', gf(a[..., 0].astype(np.float32), .9) / 255)
    # medal relief: rim, ring, star
    a, c = tex.canvas(512, 512, back=(105, 105, 105))
    p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=15)
    c.drawCircle(256, 256, 226, p)
    p.setStrokeWidth(6)
    c.drawCircle(256, 256, 160, p)
    f = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
    path = skia.Path()
    for i in range(10):
        r = 118 if i % 2 == 0 else 50
        ang = math.pi * i / 5 - math.pi / 2
        (path.moveTo if i == 0 else path.lineTo)(256 + r * math.cos(ang), 256 + r * math.sin(ang))
    path.close()
    c.drawPath(path, f)
    for i in range(28):
        ang = 2 * math.pi * i / 28
        c.drawCircle(256 + 193 * math.cos(ang), 256 + 193 * math.sin(ang), 6, f)
    tex.save('relief', gf(a[..., 0].astype(np.float32), .8) / 255)


def glow(name, strength=3.2):
    m, n, l, b = base.nt(name)
    b.inputs['Base Color'].default_value = (1., .86, .5, 1)
    b.inputs['Emission Color'].default_value = (1., .80, .38, 1)
    b.inputs['Emission Strength'].default_value = strength
    b.inputs['Roughness'].default_value = .6
    return m


def tray(name, sx, sy, slots, wood, slot_m):
    t = base.rbox(name, sx, sy, .16, wood, (0, 0, .08), .035)
    for i, (x, y) in enumerate(slots):
        base.obj(f'{name}_slot{i}', lib.disc(f'{name}_slot{i}', .54, .022, .008, 64), slot_m, (x, y, .075), t)
    return t


def build(film, T):
    felt = lib.feltm('felt', (.045, .08, .19))
    felt.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .12
    base.table(felt, size=300)
    wood = lib.woodm('tray', 'birch', (.28, .28, .28), .45, .25, rot=(0, 0, 1.5708), tint=(1.08, 1.04, 1.0))
    slot_m = lib.plain('slot', (.10, .065, .04), .55, .1)
    gold = lib.engraved('gold', (1., .70, .24), 'relief', .20, .9)
    silver = lib.engraved('silver', (.84, .87, .91), 'relief', .17, .9)
    # trays of the medals: the two slots lie at y = -.85 (front) and +.85 (back)
    for k in ('pl', 'il', 'ph'):
        film.add('tr_' + k, tray('tr_' + k, 1.9, 3.5, [(0, -.85), (0, .85)], wood, slot_m))
    # trays of the words: three slots
    for i in range(3):
        film.add(f'wt{i}', tray(f'wt{i}', 1.9, 4.6, [(0, -1.4), (0, 0), (0, 1.4)], wood, slot_m))
    for name in MEDALS:
        film.add(name, base.obj(name, lib.disc(name, R, H, .05, 72), gold if '_g' in name else silver))
    metal = {}
    for ch, k in zip(LETTERS, ('d', 'g', 'n', 'nf', 'h')):
        metal[ch] = lib.engraved('cyl_' + k, (.82, .50, .30), 'r_' + k, .22, .9)
    for name in CYL:
        ch = CYL_LETTER[name]
        film.add(name, base.obj(name, lib.disc(name, R, CYL_H[ch], .05, 72), metal[ch]))
    # the level
    lw = lib.woodm('levelwood', 'walnut', (.3, .3, .3), .35, .3, rot=(0, 0, 0), decal='lvl', ink=(.86, .70, .36), decal_width=3.2)
    lev = base.rbox('level', LEN, DEP, THK, lw, (0, 0, 0), .07)
    green = lib.enamel('vialm', (.22, .50, .32), .22, .5)
    cream = lib.enamel('bubblem', (.97, .98, .80), .12, .6)
    brass = lib.plain('brass', (.78, .62, .28), .25, .2, 1.)
    base.rbox('vial', VIAL, .36, .18, green, (0, .17, THK / 2), .07, lev)
    for x in (-.33, .33):
        base.rbox(f'tick{x}', .035, .38, .02, lib.plain('tickm', (.03, .05, .04), .5), (x, .17, THK / 2 + .09), .008, lev)
    for sx in (-1, 1):
        base.rbox(f'cap{sx}', .10, DEP + .02, THK + .02, brass, (sx * (LEN / 2 - .05), 0, 0), .03, lev)
    film.add('level', lev)
    film.add('bubble', base.rbox('bubble', .52, .22, .10, cream, (0, 0, 0), .045))
    rm = glow('ring')
    for i in range(RINGS):
        film.add(f'ring{i}', base.obj(f'ring{i}', lib.lathe(f'ring{i}', [(.57, 0), (.72, 0), (.72, .03), (.57, .03)], 72), rm))
    base.studio(1.2, exposure=.35)
