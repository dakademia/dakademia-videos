"""Wooden hall after a birthday party: a row of small blue chairs on a white floor stripe, a yellow mustard teddy on each.
x right, y away from the camera, z up. The row runs along x from chair 0 (x=0); a separate stage far to the left holds the
three/four/five chairs. Bears and the stage chairs move; the row chairs stand."""
import math

import bpy
from object_kit import base, lib

S = 1.6                     # distance between chairs
SEAT = .85                  # height of a seat
NCH = 24                    # chairs 0..23 in the row
STAGE_X = -50.


def textures(tex):
    tex.wood('maple', planks=9)
    tex.felt()
    tex.smudge()
    for i in range(NCH):
        tex.text('n%d' % i, str(i), size=.66)


def ball(name, r, seg=24):
    prof = [(r * math.sin(a), -r * math.cos(a)) for a in [math.pi * k / 10 for k in range(11)]]
    return lib.lathe(name, prof, seg)


def chair(name, x, y, mats, num=None):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x, y, 0)
    blue = mats['blue']
    base.rbox(name + 's', 1.3, 1.16, .14, blue, (0, 0, SEAT - .07), .035, root)
    for i, (lx, ly) in enumerate(((-.54, -.47), (.54, -.47), (-.54, .47), (.54, .47))):
        base.rbox(name + 'l%d' % i, .13, .13, .78, blue, (lx, ly, .39), .03, root)
    for i, lx in enumerate((-.54, .54)):
        base.rbox(name + 'u%d' % i, .13, .11, 1.0, blue, (lx, .52, SEAT + .5), .03, root)
    base.rbox(name + 'r1', 1.22, .09, .2, blue, (0, .52, SEAT + .92), .03, root)
    base.rbox(name + 'r2', 1.22, .09, .13, blue, (0, .52, SEAT + .5), .03, root)
    if num is not None:
        p = base.rbox(name + 'p', .5, .5, .04, mats['plate%d' % num], (0, -.6, SEAT - .2), .012, root)
        p.rotation_euler = (math.pi / 2, 0, 0)
    return root


def build(film, T):
    base.table(lib.woodm('floor', 'maple', (.10, .10, .10), .5, .25, rot=(0, 0, 1.5708), bump=.3, tint=(1.0, .86, .72)), size=160)
    cream = lib.plain('stripe', (.76, .75, .55), .5)
    base.rbox('stripe', 40., .5, .02, cream, (20.3, 0, .01), .005)
    base.rbox('stripe2', 22., .5, .02, cream, (STAGE_X + 2, 0, .01), .005)
    wall = lib.plain('wall', (.030, .045, .055), .85)
    base.rbox('wall', 400., 1., 16., wall, (0, 6.3, 8), .02)
    base.rbox('endwall', 1., 30., 16., wall, (41.5, 0, 8), .02)
    base.rbox('endwall2', 1., 30., 16., wall, (-100., 0, 8), .02)

    blue = lib.enamel('blue', (.013, .075, .40), .35, .3)
    mats = {'blue': blue}
    for i in range(NCH):
        mats['plate%d' % i] = lib.enamel('plate%d' % i, (.80, .78, .60), .4, .1, decal='n%d' % i, decal_width=.5)
    fur = lib.feltm('fur', (.62, .36, .02))
    muz = lib.feltm('muz', (.80, .58, .22))
    dark = lib.plain('dark', (.012, .008, .006), .3)

    body_p = [(0, 0), (.2, .0), (.33, .1), (.385, .32), (.33, .56), (.2, .72), (0, .8)]
    body_m, head_m, ear_m, snout_m, eye_m, arm_m, leg_m = (lib.lathe('bodym', body_p, 28), ball('headm', .30), ball('earm', .10, 16),
                                                              ball('snoutm', .13, 16), ball('eyem', .035, 10), ball('armm', .12, 16), ball('legm', .15, 16))

    def bear(name):
        root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(root)
        base.obj(name + 'b', body_m, fur, (0, 0, 0), root)
        base.obj(name + 'h', head_m, fur, (0, -.03, .98), root)
        for sx in (-1, 1):
            base.obj(name + 'e%d' % sx, ear_m, fur, (sx * .21, -.02, 1.2), root)
            base.obj(name + 'y%d' % sx, eye_m, dark, (sx * .11, -.27, 1.03), root)
            a = base.obj(name + 'a%d' % sx, arm_m, fur, (sx * .37, -.09, .5), root)
            a.scale = (.8, 1., 1.9)
            a.rotation_euler = (0, sx * .22, 0)
            g = base.obj(name + 'g%d' % sx, leg_m, fur, (sx * .19, -.32, .12), root)
            g.scale = (.95, 1.35, .9)
        s = base.obj(name + 'sn', snout_m, muz, (0, -.29, .93), root)
        s.scale = (1., .8, .85)
        base.obj(name + 'no', eye_m, dark, (0, -.41, .97), root).scale = (1.3, 1.2, 1.1)
        return root

    for i in range(NCH):
        chair('rc%d' % i, i * S, 0, mats, i)
    for k in range(NCH - 1):
        film.add('r%d' % k, bear('r%d' % k))
    for i in range(1, 6):
        film.add('c%d' % i, chair('c%d' % i, 0, 0, mats))
        film.add('t%d' % i, bear('t%d' % i))

    # light: one warm key, a cool fill and a rim over the row, and the same over the stage
    base.world((.80, .86, .95), .22)
    for cx, k in ((12.5, 1.15), (STAGE_X + 1, 1.0)):
        base.area('key%d' % cx, (cx - 9 * k, -4 * k, 19 * k), (cx, 1.5, 0), 3.4 * k, 3300 * k * k, (1, .89, .74), 3.4 * k)
        base.area('fill%d' % cx, (cx + 10 * k, -14 * k, 10 * k), (cx, 0, 0), 9 * k, 360 * k * k, (.78, .88, 1))
        base.area('rim%d' % cx, (cx + 7 * k, 14 * k, 15 * k), (cx, 1.5, 0), 6 * k, 520 * k * k, (1, .95, .88))
    bpy.context.scene.view_settings.exposure = .4
