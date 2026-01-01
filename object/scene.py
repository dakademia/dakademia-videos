"""7.13: a pizza box, a shoe box and a big carton on a parquet floor in an empty living room. x right, y away from the camera, z up, 1 unit = 10 cm.
Sizes of real boxes: pizza 3.8 x 3.8 x 0.45, shoe 1.9 x 3.3 x 1.1, carton 6.0 x 4.1 x 4.3 lying on its side, opening to the camera, flap up 2.1.
Every box has its origin at the middle of its floor. The two lids are children of their boxes (their pose is local), the flap is its own body."""
import bpy

from object_kit import base, lib

WALL_Y = 11.0


def textures(tex):
    tex.wood('maple', name='floor', planks=9, h=2048, w=2048)


def empty(name):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    return o


def part(name, parent, size, loc, mat, bevel=.015, rot=None):
    o = base.rbox(name, *size, mat, loc, bevel, parent, seg=2)
    if rot:
        o.rotation_euler = rot
    return o


def build(film, T):
    # ---- room
    floor = lib.woodm('floor', 'floor', (.075, .075, .075), .5, .18, bump=.2, tint=(1.0, .97, .90))
    base.table(floor)
    wall = lib.plain('wall', (.86, .80, .58), .9)
    base.rbox('wall', 90, .3, 60, wall, (0, WALL_Y + .15, 30), .001, seg=1)
    base.rbox('skirting', 90, .12, .55, lib.plain('skirting', (.62, .60, .48), .6), (0, WALL_Y - .06, .27), .02, seg=2)
    tape = lib.plain('tape', (.78, .66, .42), .55)                       # masking tape on the floor: the place of "first"
    base.rbox('tape', 3.6, 1.3, .016, tape, (-.9, -2.65, .008), .004, seg=2)

    white = lib.plain('white', (.80, .78, .73), .7)
    green = lib.plain('green', (.06, .36, .14), .5)
    grease = lib.plain('grease', (.50, .30, .09), .35)
    blue = lib.plain('blue', (.025, .075, .33), .42, .15)
    tissue = lib.plain('tissue', (.88, .87, .84), .95)
    card = lib.plain('card', (.36, .205, .09), .88)
    cardlight = lib.plain('cardlight', (.50, .31, .15), .85)

    # ---- pizza box: a tray open at the front, and a lid whose front flange hangs down (hinge at the back edge)
    pz = empty('pizza')
    part('pz_floor', pz, (3.7, 3.7, .04), (0, 0, .02), white, .008)
    part('pz_l', pz, (.05, 3.8, .45), (-1.875, 0, .225), white, .01)
    part('pz_r', pz, (.05, 3.8, .45), (1.875, 0, .225), white, .01)
    part('pz_b', pz, (3.7, .05, .45), (0, 1.875, .225), white, .01)
    stain = base.obj('pz_stain', lib.lathe('pz_stain', [(0, 0), (1.05, 0), (1.05, .004), (0, .004)], 64), grease, (0, -.25, .041), pz)
    stain.scale = (1, .9, 1)
    pl = empty('pizzaLid')
    pl.parent = pz
    part('pl_top', pl, (3.8, 3.8, .05), (0, -1.9, .025), white, .012)
    part('pl_front', pl, (3.8, .05, .45), (0, -3.775, -.225), white, .01)
    for i, (sx, sy, x, y) in enumerate(((3.3, .1, 0, -.3), (3.3, .1, 0, -3.5), (.1, 3.1, -1.6, -1.9), (.1, 3.1, 1.6, -1.9))):
        part(f'pl_g{i}', pl, (sx, sy, .012), (x, y, .055), green, .003)
    film.add('pizza', pz)
    film.add('pizzaLid', pl)

    # ---- shoe box: deep blue, one piece with a lid hinged on the right long side, white tissue inside
    sh = empty('shoe')
    part('sh_floor', sh, (1.78, 3.2, .05), (0, 0, .025), blue, .01)
    part('sh_l', sh, (.06, 3.3, 1.1), (-.92, 0, .55), blue, .012)
    part('sh_r', sh, (.06, 3.3, 1.1), (.92, 0, .55), blue, .012)
    part('sh_f', sh, (1.78, .06, 1.1), (0, -1.62, .55), blue, .012)
    part('sh_b', sh, (1.78, .06, 1.1), (0, 1.62, .55), blue, .012)
    part('sh_t1', sh, (1.7, 3.1, .08), (0, 0, .30), tissue, .02)
    part('sh_t2', sh, (1.0, 1.2, .10), (.15, .5, .36), tissue, .03, rot=(0, 0, .35))
    part('sh_t3', sh, (.9, 1.0, .09), (-.25, -.7, .35), tissue, .03, rot=(0, 0, -.5))
    sl = empty('shoeLid')
    sl.parent = sh
    part('sl_top', sl, (1.9, 3.3, .05), (-.95, 0, .025), blue, .012)
    film.add('shoe', sh)
    film.add('shoeLid', sl)

    # ---- carton: lying on its side, the open side to the camera, the top flap standing up like a sign
    ct = empty('carton')
    part('ct_floor', ct, (6, 4.1, .07), (0, 0, .035), card, .01)
    part('ct_top', ct, (6, 4.1, .07), (0, 0, 4.265), card, .01)
    part('ct_l', ct, (.07, 4.1, 4.3), (-2.965, 0, 2.15), card, .01)
    part('ct_r', ct, (.07, 4.1, 4.3), (2.965, 0, 2.15), card, .01)
    part('ct_back', ct, (6, .07, 4.3), (0, 2.015, 2.15), cardlight, .01)
    part('ct_seam', ct, (.5, 4.12, .075), (0, 0, 4.268), lib.plain('pk', (.62, .48, .26), .35), .006)       # a strip of packing tape over the top
    # a weak light that sits in the carton and goes with it: the inside is dim, but never black
    base.area('ct_fill', (0, -1.0, 3.2), (0, 1.5, 1.2), 3.2, 70, (1, .93, .82), 2.2).parent = ct
    fl = empty('flap')
    part('fl_panel', fl, (6, .06, 2.1), (0, 0, 1.05), card, .01)
    part('fl_tape', fl, (.5, .07, 2.1), (-1.7, 0, 1.05), lib.plain('pk2', (.62, .48, .26), .35), .006)
    film.add('carton', ct)
    film.add('flap', fl)

    base.studio(1.4, exposure=.55)
