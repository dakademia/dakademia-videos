"""Example: seven numbered wooden discs on two walnut boards, on a slate table. x right, y away from the camera, z up."""
from object_kit import base, lib

R, H = .44, .15                         # a disc
TOP = .16                               # height of the boards
Y = {'a': .95, 'b': -.95}               # the two boards


def textures(tex):
    tex.wood('birch')
    tex.wood('walnut')
    tex.wood('slate', h=2048, w=2048)
    for n in '123':
        tex.text('n' + n, n, size=.62)


def build(film, T):
    base.table(lib.woodm('table', 'slate', (.10, .10, .10), .55, 0., bump=.3, tint=(.42, .46, .50)))
    walnut = lib.woodm('walnut', 'walnut', (.22, .22, .22), .38, .25, rot=(0, 0, 1.5708))
    for k, y in Y.items():
        base.rbox('board_' + k, 4.75, 1.35, TOP, walnut, (0, y, TOP / 2), .05)
    mat = {n: lib.woodm('disc' + n, 'birch', (.5, .5, .5), .35, .3, decal='n' + n, tint=(1.05, 1.02, .98)) for n in '123'}
    for name in ('a1', 'a2', 'a2x', 'a3', 'b3', 'b2', 'b1'):
        film.add(name, base.obj(name, lib.disc(name, R, H), mat[name[1]]))
    base.studio(1.05, exposure=.35)
