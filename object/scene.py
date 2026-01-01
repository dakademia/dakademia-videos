"""7.4 A wooden toy train: a purple and a yellow flat car on a birch track, three wooden passengers numbered 1, 2, 3, a short bare
wooden car that visits once, and a low platform in front. x right, y away from the camera, z up. Everything that moves is in shots.py."""
import math

from object_kit import base, lib

LC, LW = 1.6, 1.0                   # length of the two big cars, of the short wooden car
CAR_Z, DECK = .36, .44              # the deck of a car is centred on CAR_Z; a passenger stands on DECK
WHEEL = .14
PURPLE, YELLOW = (.20, .05, .42), (.95, .60, .0)

BODY = [(0, 0), (.205, 0), (.225, .035), (.225, .07), (.20, .28), (.15, .48), (.115, .58), (.105, .64), (.115, .69)]
BODY += [(.2 * math.cos(math.radians(a)), .86 + .2 * math.sin(math.radians(a))) for a in (-34, -8, 18, 42, 64, 82)] + [(0, 1.06)]


def textures(tex):
    tex.wood('birch')
    tex.wood('maple')
    tex.wood('dark', h=2048, w=2048)
    tex.smudge()
    for n in '123':
        tex.text('h' + n, n, size=.66)
        tex.text('t' + n, n, size=.82)


def wheels(parent, xs, y_out, mat):
    """Four small turned wheels on the outside of a deck, axle along y."""
    for i, x in enumerate(xs):
        for side in (1, -1):
            w = base.obj(f'{parent.name}_w{i}{side}', lib.disc(f'{parent.name}_wh{i}{side}', WHEEL, .07, .02, 40), mat, (x, y_out if side > 0 else -y_out + .07, -.09), parent)
            w.rotation_euler = (math.pi / 2, 0, 0)


def car(film, name, length, mat, wheel_mat, width=1.0, bevel=.035):
    deck = base.rbox(name, length, width, .16, mat, (0, 0, CAR_Z), bevel)
    wheels(deck, (-length * .32, length * .32), width / 2 + .09, wheel_mat)
    for sx in (-1, 1):                                                  # a stubby coupling block at each end
        base.rbox(f'{name}_c{sx}', .04, .22, .07, wheel_mat, (sx * (length / 2 - .01), 0, -.01), .012, deck)
    return film.add(name, deck)


def passenger(film, n, body_mat):
    body = base.obj('p' + n, lib.lathe('pb' + n, BODY, 48), body_mat)
    hat = base.obj('hat' + n, lib.disc('hatm' + n, .25, .07, .025, 48), lib.woodm('hat' + n, 'birch', (.5, .5, .5), .35, .3, decal='h' + n, decal_width=.5, tint=(1.12, 1.05, .98)), (0, 0, .99), body)
    tag = base.rbox('tag' + n, .32, .32, .04, lib.woodm('tag' + n, 'maple', (.5, .5, .5), .35, .3, decal='t' + n, decal_width=.32, tint=(1.12, 1.06, .98)), (0, -.205, .34), .012, body)
    tag.rotation_euler = (math.pi / 2, 0, 0)
    return film.add('p' + n, body)


def build(film, T):
    base.table(lib.woodm('table', 'dark', (.12, .12, .12), .5, 0., bump=.25, tint=(.82, .80, .80)))
    bed = lib.woodm('bed', 'maple', (.25, .25, .25), .45, .1, rot=(0, 0, 1.5708), tint=(.92, .88, .84))
    base.rbox('bed', 15., 1.7, .08, bed, (0, 0, .04), .02)
    steel = lib.plain('steel', (.42, .43, .45), .32, .1, .6)
    for sx in (-1, 1):
        base.rbox(f'rail{sx}', 15., .07, .06, steel, (0, sx * .555, .11), .012)
    for i in range(30):
        base.rbox(f'sl{i}', .17, 1.4, .035, bed, (-7.25 + i * .5, 0, .0975), .01)
    base.rbox('platform', 4.8, .9, .22, lib.woodm('platform', 'maple', (.3, .3, .3), .45, .15, rot=(0, 0, 1.5708), tint=(.95, .92, .88)), (0, -1.95, .11), .03)

    dark = lib.woodm('wheel', 'dark', (.4, .4, .4), .4, .2, tint=(1.1, 1.1, 1.1))
    car(film, 'P', LC, lib.enamel('purple', PURPLE, .3, .45), dark)
    car(film, 'Y', LC, lib.enamel('yellow', YELLOW, .3, .45), dark)
    car(film, 'W', LW, lib.woodm('wcar', 'maple', (.4, .4, .4), .4, .25, tint=(1.0, .92, .84)), dark)
    body = lib.woodm('pbody', 'birch', (.5, .5, .5), .35, .3, tint=(1.08, 1.02, .95))
    for n in '123':
        passenger(film, n, body)
    base.studio(1.05, exposure=.40)
