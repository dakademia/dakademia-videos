"""Spiral oak staircase round a brass pole: 7 treads per turn, 5 turns, a blue cube that climbs. x right, y away, z up."""
import math

from object_kit import base, lib

N, PER = 42, 7
RISE, TH = .24, .22
BASE_TOP = .22
ALPHA = 2 * math.pi / PER
PHI0 = -math.pi / 2                                    # step 0 faces the camera
LETTERS = 'אבגדהוש'
TILT = math.radians(19)
BOARD_C = (0., -4.0, .34)


def phi(k):
    return PHI0 + k * ALPHA


def tread_pos(k, r=.85):
    return (r * math.cos(phi(k)), r * math.sin(phi(k)), BASE_TOP + TH / 2 + .0 + RISE * k)


def textures(tex):
    tex.smudge()
    tex.wood('oak')
    tex.wood('walnut')
    tex.wood('maple')
    tex.wood('slate', h=2048, w=2048)
    for i, ch in enumerate(LETTERS):
        tex.text('l%d' % i, ch, size=.78)


def build(film, T):
    base.table(lib.woodm('table', 'walnut', (.22, .22, .22), .5, .1, bump=.3, tint=(.80, .74, .70)), size=400)
    oak = lib.woodm('oak', 'oak', (.35, .35, .35), .42, .2, tint=(1.05, 1.0, .95))
    # the round base and the pole
    base.obj('base', lib.disc('base', 2.55, BASE_TOP, .05), lib.woodm('basem', 'walnut', (.25, .25, .25), .4, .25, tint=(.95, .9, .85)))
    base.obj('pole', lib.lathe('pole', [(0, 0), (.17, 0), (.17, 14.2), (0, 14.2)], 48),
             lib.plain('brass', (.85, .58, .22), .22, 0., 1.))
    for i in range(PER):
        film.add('tile%d' % i, base.rbox('tile%d' % i, .62, .62, .07, lib.woodm('tile%d' % i, 'maple', (.3, .3, .3), .4, .3, decal='l%d' % i, decal_width=.78),
                                         (0, 0, 0), .015))
    # the treads
    for k in range(N):
        film.add('t%d' % k, base.rbox('t%d' % k, 1.0, .80, TH, oak, (0, 0, 0), .025))
    # the chalk board, tilted a little towards the camera
    b = base.rbox('board', 4.6, 1.5, .14, lib.woodm('board', 'slate', (.3, .3, .3), .6, 0., bump=.3, tint=(.42, .46, .50)), BOARD_C, .04)
    b.rotation_euler = (TILT, 0, 0)
    blue = lib.enamel('blue', (.04, .20, .85), .3, .5)
    dark = lib.plain('shade', (.26, .17, .10), .7)
    film.add('cube', base.rbox('cube', .34, .34, .34, blue, (0, 0, 0), .035))
    # the blue marks on the treads rise out of them
    for name in marks():
        film.add(name, base.rbox(name, .9, .7, .05, blue, (0, 0, 0), .012))
    for k in range(0, 8):
        film.add('dim%d' % k, base.rbox('dim%d' % k, .96, .76, .04, dark, (0, 0, 0), .01))
    base.rbox('wall', 300, 2, 80, lib.plain('wall', (.05, .035, .03), .8), (0, 45, 30), .1)
    base.studio(1.1, exposure=.35)


def marks():
    out = ['a%d' % k for k in range(0, N, 7)] + ['d%d' % k for k in range(3, N, 7)] + ['p%d_%d' % (j, m) for j in range(1, 7) for m in range(3)]
    return out
