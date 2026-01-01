"""Backgammon checkers on kraft paper: dark walnut ones, light maple ones, a round cork coaster behind them.
x right, y away from the camera, z up. The paper top is at z = .03, the cork top at z = .17."""
import numpy as np

from object_kit import base, lib
from object_kit.textures import noise

R, H = .52, .18                                # a checker
PT, CT = .03, .17                              # top of the paper, top of the cork
X = (-2.4, -.8, .8, 2.4)                       # the four pencil marks (y = 0)
CORK = (0., 3.5)
A = [f'a{k}' for k in range(10)]               # the ten checkers of the first password (they become the pile of ten)
B = [f'b{k}' for k in range(10)]               # the ten checkers of the message
L = [f'l{i}' for i in range(4)]                # the four light ones


def textures(tex):
    tex.wood('walnut')
    tex.wood('maple')
    tex.wood('oak')
    tex.smudge()
    # kraft paper: brown, with long fibres
    n = 1024
    fib = noise(n, n, 40, .9, 3, 5) * .6 + noise(n, n, 6, 6, 3, 6) * .4
    blot = noise(n, n, 90, 90, 2, 7)
    k = 1 + .045 * fib + .035 * blot
    col = np.stack([.67 * k, .50 * k, .32 * k], -1)
    tex.save('kraft', np.clip(col, 0, 1))
    h = .5 + .1 * fib
    tex.save('kraft_h', np.clip((h - h.min()) / np.ptp(h), 0, 1))
    # cork: tan, with dark and light grains
    g = noise(n, n, 2.2, 2.2, 3, 8)
    big = noise(n, n, 20, 20, 2, 9)
    dark = np.clip(g - .55, 0, 2)
    c = .84 + .06 * big - .22 * dark
    tex.save('cork', np.clip(np.stack([.70 * c, .50 * c, .31 * c], -1), 0, 1))
    hh = .6 - .35 * dark + .05 * big
    tex.save('cork_h', np.clip((hh - hh.min()) / np.ptp(hh), 0, 1))
    # the carved ring on a checker
    a, cv = tex.canvas(512, 512, back=(0, 0, 0))
    import skia
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=15, Color=skia.ColorWHITE)
    cv.drawCircle(256, 256, 160, p)
    tex.save('ring', a[..., 0])


def build(film, T):
    base.table(lib.woodm('table', 'oak', (.22, .22, .22), .5, .1, bump=.3, tint=(.55, .42, .34)), size=200)
    paper = lib.woodm('paper', 'kraft', (.22, .22, .22), .8, 0., bump=.12)
    base.rbox('paper', 7.6, 11.0, PT, paper, (0, 1.1, PT / 2), .008)
    base.obj('cork', lib.disc('cork', 1.18, CT - PT, .035), lib.woodm('corkm', 'cork', (.5, .5, .5), .85, 0., bump=.5), (CORK[0], CORK[1], PT))
    pencil = lib.plain('pencil', (.07, .07, .08), .6)
    for i, x in enumerate(X):
        base.obj(f'mark{i}', lib.lathe(f'mark{i}', [(.51, 0), (.56, 0), (.56, .006), (.51, .006)], 64), pencil, (x, 0, PT))
    dark = lib.woodm('dark', 'walnut', (.4, .4, .4), .38, .3, tint=(.80, .74, .70), decal='ring', decal_width=1.1, ink=(.07, .04, .025))
    light = lib.woodm('light', 'maple', (.4, .4, .4), .34, .3, tint=(1.1, 1.06, 1.0), decal='ring', decal_width=1.1, ink=(.35, .20, .09))
    for n in A + B:
        film.add(n, base.obj(n, lib.disc(n, R, H, .035), dark))
    for n in L:
        film.add(n, base.obj(n, lib.disc(n, R, H, .035), light))
    base.studio(1.2, exposure=.40)
