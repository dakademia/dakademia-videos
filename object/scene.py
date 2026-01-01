"""6.99 unit summary: a thick walnut peg board (3 x 3 holes), a smooth tilted panel behind it for the chalk, engraved name slats (row = who trusts)
and initials (column = whom they trust), carved beech pegs (the relation R) and blue pegs (a pair that is added to show something).
x right, y away from the camera, z up. A hole is an ordered pair: row 1 is far (Dan), column 1 is left (the initial of Dan)."""
import math

from object_kit import base, lib

TOP = .70                                   # the board is this thick
PITCH = 1.5
HOLE_R = .46
PEG_H = 1.28
XC = -.55                                   # the middle of board and panel (the slats make the board wider on the left)
BOARD_W, BOARD_D = 6.4, 5.1
PANEL_W, PANEL_L, PANEL_T = 7.2, 3.1, .30
TH = math.radians(58)                       # the panel leans back, rising away from the camera
SLAT_X, SLAT_W, SLAT_H = -2.95, 1.2, .95
LET_Y, LET_W, LET_H, LET_T = .62, .84, .66, .06      # the initials sit on the panel, just above the board: no peg stands in front of them
NAMES = ('דן', 'נועה', 'גיל')
LETTERS = ('ד', 'נ', 'ג')
PEGS = ('p12', 'p23')
BLUES = ('b1', 'b2', 'b3')


def peg_profile():
    return [(0, 0), (.27, 0), (.31, .04), (.31, .30), (.27, .40), (.22, .55), (.21, .70), (.26, .82), (.33, .95), (.35, 1.05), (.30, 1.18), (.18, 1.25), (0, PEG_H)]


def textures(tex):
    tex.wood('walnut')
    tex.wood('oak')
    tex.wood('maple')
    tex.wood('slate', h=2048, w=2048)
    tex.smudge()
    for k, s in enumerate(NAMES):
        tex.text(f'nm{k}', s, size=.46)
    for k, s in enumerate(LETTERS):
        tex.text(f'lt{k}', s, size=.62)


def build(film, T):
    base.table(lib.woodm('table', 'slate', (.10, .10, .10), .55, 0., bump=.3, tint=(.40, .44, .48)))
    walnut = lib.woodm('walnut', 'walnut', (.22, .22, .22), .38, .25, rot=(0, 0, 1.5708), tint=(1.1, 1.05, 1.0))
    base.rbox('board', BOARD_W, BOARD_D, TOP, walnut, (XC, 0, TOP / 2), .07)
    s, c = math.sin(TH), math.cos(TH)
    cy, cz = 2.55 + PANEL_L / 2 * c + PANEL_T / 2 * s, TOP + PANEL_L / 2 * s - PANEL_T / 2 * c
    pan = base.rbox('panel', PANEL_W, PANEL_T, PANEL_L, lib.woodm('panel', 'walnut', (.30, .30, .30), .50, .10, rot=(0, 0, 1.5708), tint=(.78, .74, .70)),
                    (XC, cy, cz), .05)
    pan.rotation_euler = (TH - math.pi / 2, 0, 0)
    dark = lib.plain('hole', (.012, .008, .005), .8)
    for i in (1, 2, 3):
        for j in (1, 2, 3):
            x, y = (j - 2) * PITCH, (2 - i) * PITCH
            base.obj(f'hole{i}{j}', lib.disc(f'hole{i}{j}', HOLE_R, .02, .01, 48), dark, (x, y, TOP))
    for k in range(3):                                   # the engraved slats: names of the rows, initials of the columns
        mat = lib.woodm(f'slat{k}', 'oak', (.3, .3, .3), .42, .25, rot=(0, 0, 1.5708), tint=(1.0, .96, .90), decal=f'nm{k}', decal_width=SLAT_W,
                        ink=(.06, .03, .012))
        base.rbox(f'slat{k}', SLAT_W, SLAT_H, .07, mat, (SLAT_X, (1 - k) * PITCH, TOP + .035), .02)
        mat = lib.woodm(f'let{k}', 'oak', (.3, .3, .3), .42, .25, rot=(0, 0, 1.5708), tint=(1.0, .96, .90), decal=f'lt{k}', decal_width=LET_W,
                        ink=(.06, .03, .012))
        o = base.rbox(f'let{k}', LET_W, LET_H, LET_T, mat, ((k - 1) * PITCH + XC * 0, 2.55 + LET_Y * c - (LET_T / 2 + .012) * s, TOP + LET_Y * s + (LET_T / 2 + .012) * c), .015)
        o.rotation_euler = (TH, 0, 0)
    beech = lib.woodm('beech', 'maple', (.45, .45, .45), .36, .30, rot=(0, 0, 1.5708), tint=(1.08, 1.0, .90))
    blue = lib.enamel('blue', (.03, .20, .62), .28, .45)
    prof = peg_profile()
    for n in PEGS:
        film.add(n, base.obj(n, lib.lathe(n, prof, 64), beech))
    for n in BLUES:
        film.add(n, base.obj(n, lib.lathe(n, prof, 64), blue))
    base.studio(1.0, exposure=.38)
