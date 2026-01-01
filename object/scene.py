"""Abacus: a walnut frame with three steel rods, painted wooden beads (yellow, blue, white), a maple board on the left, a wooden pocket on the right.
It stands on an oak shelf in front of a plaster wall. x right, y away from the camera, z up. Rods at z 4.7 (yellow), 3.0 (blue), 1.3 (white)."""
import math

import bpy
from mathutils import Matrix

from object_kit import base, lib

ROWS = {'Y': 4.7, 'B': 3.0, 'W': 1.3}
R, HB = .55, .29                       # bead radius and half width
TOPZ = 5.75
BOARD_FRONT = -.14
WALL_Y = 1.95
COL = {'Y': (.90, .50, .02), 'B': (.025, .10, .44), 'W': (.78, .75, .66)}
BEADS = {'Y': 6, 'B': 5, 'W': 3}


def textures(tex):
    tex.wood('walnut')
    tex.wood('maple')
    tex.wood('oak', h=2048, w=2048)
    tex.smudge()


def _turn(me, m):
    me.transform(m)
    me.update()
    return me


def bead_mesh(name):
    prof = []
    for i in range(15):
        phi = math.pi * i / 14
        prof.append((R * math.sin(phi) ** .55, -HB * math.cos(phi)))
    me = lib.lathe(name, prof, seg=48)
    return _turn(me, Matrix.Rotation(math.pi / 2, 4, 'Y'))        # axis z -> x


def rod_mesh(name, r, x0, x1):
    me = lib.lathe(name, [(0, x0), (r, x0), (r, x1), (0, x1)], seg=20, sharp=60)
    return _turn(me, Matrix.Rotation(math.pi / 2, 4, 'Y'))


def dot_mesh(name, r=.22, h=.05):
    me = lib.disc(name, r, h, edge=.02, seg=40)
    return _turn(me, Matrix.Rotation(math.pi / 2, 4, 'X'))        # z -> -y: the face looks at the camera


def build(film, T):
    shelf = lib.woodm('shelf', 'oak', (.16, .16, .16), .45, .15, rot=(0, 0, 1.5708), bump=.3, tint=(.80, .72, .62))
    base.table(shelf)
    wall = lib.plain('wall', (.035, .075, .080), .95)
    base.rbox('wall', 60, .3, 40, wall, (0, WALL_Y + .15, 12), .01)
    walnut = lib.woodm('walnut', 'walnut', (.28, .28, .28), .38, .25, rot=(0, 0, 1.5708))
    maple = lib.woodm('maple', 'maple', (.30, .30, .30), .42, .18, rot=(1.5708, 0, 1.5708), tint=(1.05, 1.03, .98))
    steel = lib.plain('steel', (.50, .52, .55), .24, 0., 1.)
    # base plank, board, left post, top bar, pocket
    base.rbox('plank', 8.65, 1.2, .4, walnut, (.025, 0, .2), .05)
    base.rbox('board', 2.15, .28, TOPZ - .4, maple, (-3.225, 0, .4 + (TOPZ - .4) / 2), .04)
    base.rbox('post', .2, .56, TOPZ - .4, walnut, (-2.05, 0, .4 + (TOPZ - .4) / 2), .03)
    base.rbox('topbar', 4.8, .56, .4, walnut, (.4, 0, TOPZ - .2), .04)
    base.rbox('pk_back', 1.6, .12, TOPZ - .4, walnut, (3.55, .71, .4 + (TOPZ - .4) / 2), .03)
    base.rbox('pk_front', 1.6, .12, TOPZ - .4, walnut, (3.55, -.71, .4 + (TOPZ - .4) / 2), .03)
    base.rbox('pk_right', .12, 1.54, TOPZ - .4, walnut, (4.29, 0, .4 + (TOPZ - .4) / 2), .03)
    base.rbox('pk_top', 1.6, 1.54, .12, walnut, (3.55, 0, TOPZ - .06), .03)
    for k, z in ROWS.items():
        base.obj('rod' + k, rod_mesh('rod' + k, .055, -2.0, 4.2), steel, (0, 0, z))
        base.obj('dot' + k, dot_mesh('dot' + k), lib.enamel('dot' + k, COL[k], .3, .3), (-2.95, BOARD_FRONT, z + 0.0))
    for k, n in BEADS.items():
        mat = lib.enamel('bead' + k, COL[k], .28, .45)
        for i in range(n):
            film.add(f'{k}{i + 1}', base.obj(f'{k}{i + 1}', bead_mesh(f'{k}{i + 1}'), mat))
    base.studio(1.25, exposure=.38)
