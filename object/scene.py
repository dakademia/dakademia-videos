"""Three faceless wooden dolls (Dan tall on the right, Noa short on the left) and a woollen hat that hops from head to head,
on a dark walnut table in front of a leaning slate board. x right, y away from the camera, z up."""
import math

from object_kit import base, lib

R = .40                                   # head radius
HEIGHT = {'dan': 3.0, 'mid': 2.25, 'noa': 1.55}
BX = {'dan': 1.7, 'mid': 0., 'noa': -1.7}
TILT = math.radians(8)                    # the board leans back
BOARD_Y, BOARD_W, BOARD_H = 2.62, 5.9, 5.6


def knit(tex):
    """A stitched wool texture over the plain felt: ribs and small stitches, strong enough to show on a 100 px hat."""
    import numpy as np
    from scipy.ndimage import gaussian_filter
    y, x = np.mgrid[0:512, 0:512] / 512.
    rib = np.abs(np.sin(np.pi * 14 * x))
    st = np.abs(np.sin(np.pi * 28 * y + 3 * np.sin(np.pi * 14 * x)))
    n = gaussian_filter(np.random.default_rng(7).standard_normal((512, 512)), 1.0)
    tex.save('felt', np.clip(.5 + .22 * (rib - .5) + .16 * (st - .5) + .08 * n, 0, 1))


def textures(tex):
    tex.wood('walnut', 'table')
    tex.wood('maple')
    tex.wood('birch')
    tex.wood('oak')
    tex.wood('slate', h=2048, w=2048)
    tex.felt()
    knit(tex)
    tex.smudge()


def body_r(s, neck=.20):
    return neck + (.58 - neck) * math.cos(math.pi / 2 * s) ** .85


def doll_profile(H):
    """A turned doll, bottom centre to top centre: a bell-shaped body, a groove, a neck and a round head."""
    neck = .20
    cz = H - R
    zn = cz - math.sqrt(R * R - neck * neck)
    prof = [(0, 0), (.50, 0), (.56, .035)]
    n = 14
    for i in range(1, n + 1):
        s = i / n
        z = .035 + s * (zn - .035)
        r = body_r(s, neck)
        for g in (.62, .74):                # turned grooves
            if g < s < g + .06:
                r -= .03 * math.sin(math.pi * (s - g) / .06)
        prof.append((r, z))
    a0 = -math.acos(neck / R)
    for k in range(1, 13):
        a = a0 + (math.pi / 2 - a0) * k / 12
        prof.append((max(R * math.cos(a), 0), cz + R * math.sin(a)))
    prof[-1] = (0, H)
    return prof


def hat_profile():
    """A woollen beanie with a rounded folded cuff and a round pompom, closed underneath."""
    p = [(0, 0), (.50, 0), (.56, .03), (.585, .08), (.59, .15), (.58, .22), (.555, .265), (.53, .275), (.515, .27)]
    for k in range(1, 13):
        a = k / 12 * math.pi / 2 * .96
        p.append((.515 * math.cos(a) ** .9, .27 + .48 * math.sin(a)))
    for k in range(0, 15):                               # the pompom: a ball
        a = math.radians(-57 + 147 * k / 14)
        p.append((max(.20 * math.cos(a), 0.), .91 + .20 * math.sin(a)))
    p[-1] = (0, 1.11)
    return p


def build(film, T):
    base.table(lib.woodm('table', 'table', (.10, .10, .10), .5, .05, bump=.3, tint=(.62, .56, .52)))
    slate = lib.woodm('slate', 'slate', (.09, .09, .09), .8, 0., bump=.15, tint=(.78, .86, .86))
    frame = lib.woodm('frame', 'oak', (.25, .25, .25), .45, .2, tint=(.55, .45, .38))
    cy, cz = BOARD_Y, BOARD_H / 2
    for name, sx, sz, dy in (('slab', BOARD_W, BOARD_H, 0.), ('frameb', BOARD_W + .34, BOARD_H + .34, .13)):
        o = base.rbox(name, sx, .10 if name == 'slab' else .06, sz, slate if name == 'slab' else frame, (0, cy + dy * math.cos(TILT) , cz + (0 if name == 'slab' else -.02)), .03)
        o.rotation_euler = (-TILT, 0, 0)
    base.rbox('ledge', BOARD_W + .34, .42, .12, frame, (0, cy - .38, .06), .04)
    mats = {'dan': ('maple', (1.04, .98, .92)), 'mid': ('birch', (1.03, .99, .95)), 'noa': ('oak', (1.05, .97, .88))}
    for n, H in HEIGHT.items():
        film.add(n, base.obj(n, lib.lathe(n, doll_profile(H)), lib.woodm('wood_' + n, mats[n][0], (.5, .5, .5), .38, .35, rot=(0, 0, 1.5708), tint=mats[n][1])))
        o = film.objects[n]
        o.location = (BX[n], 0, 0)
    hm = lib.lathe('hat', hat_profile())
    for n, col in (('hat', (.86, .68, .40)), ('hatm', (.88, .50, .03)), ('hatb', (.05, .21, .64))):
        film.add(n, base.obj(n, hm if n == 'hat' else lib.lathe(n, hat_profile()), lib.feltm('felt_' + n, col)))
    base.studio(1.0, exposure=.42)
    base.world((.34, .25, .18), .30)
