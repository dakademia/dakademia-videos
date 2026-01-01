"""7.10 full order: key bundles (steel ring, leather tag, brass round key, blue enamel square key) on a dark walnut tray with a groove.
x right, y away from the camera, z up. Every bundle: ring at its origin, keys along +x, tag on the -x side."""
import math

import bpy
import bmesh  # noqa: E402 (bpy first)
import numpy as np
from PIL import Image

from object_kit import base, lib

TOP = .25                       # top of the tray
R, TUBE = .42, .045             # ring
KT = .06                        # key thickness
GY = -3.05                      # the groove


def ftext(tex, name, s, size):
    """A mask flipped top to bottom: it lies under a part that turns over about its x axis, and is upright after the turn."""
    tex.text(name + '_', s, size=size)
    a = np.asarray(Image.open(tex.path(name + '_')))
    tex.save(name, a[::-1])


def textures(tex):
    tex.wood('walnut')
    tex.smudge()
    for n, s, z in (('dan', 'דן', .75), ('noa', 'נועה', .48), ('omer', 'עומר', .6), ('sa', '{a}', .7), ('sb', '{b}', .7),
                    ('sab', '{a,b}', .42), ('se', '∅', .6)):
        ftext(tex, 'm_' + n, s, z)
    ftext(tex, 'm_la', 'a', .8)
    ftext(tex, 'm_lb', 'b', .8)
    for n in '235':
        tex.text('m_n' + n, n, size=.6)


def torus(name, R, r, seg=72, sides=14):
    V = [((R + r * math.cos(2 * math.pi * j / sides)) * math.cos(2 * math.pi * i / seg),
          (R + r * math.cos(2 * math.pi * j / sides)) * math.sin(2 * math.pi * i / seg), r * math.sin(2 * math.pi * j / sides))
         for i in range(seg) for j in range(sides)]
    F = [(i * sides + j, ((i + 1) % seg) * sides + j, ((i + 1) % seg) * sides + (j + 1) % sides, i * sides + (j + 1) % sides)
         for i in range(seg) for j in range(sides)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def annulus(name, ro, ri, h, c=.012):
    return lib.lathe(name, [(ri, -h / 2), (ro - c, -h / 2), (ro, -h / 2 + c), (ro, h / 2 - c), (ro - c, h / 2), (ri, h / 2), (ri, -h / 2)], seg=64)


def build(film, T):
    # the world: a pale table (the colour of the video) and the tray
    base.table(lib.plain('table', (.753, .723, .521), .85))
    walnut = lib.woodm('walnut', 'walnut', (.22, .22, .22), .5, .06, rot=(0, 0, 1.5708))
    base.rbox('tray', 6.2, 8.5, TOP, walnut, (0, .25, TOP / 2), .05)
    base.rbox('groove', 5.6, .55, .02, lib.plain('groove', (.012, .007, .004), .85), (0, GY, TOP), .004)

    steel = lib.plain('steel', (.78, .80, .83), .22, 0., 1.)
    brass = lib.plain('brass', (.85, .60, .22), .28, .1, 1.)
    steelk = lib.plain('steelk', (.60, .62, .66), .3, 0., 1.)
    blue = lib.enamel('blue', (.04, .14, .56), .22, .5)
    leather = lib.plain('leather', (.30, .14, .06), .55, .1)

    def ring(name):
        film.add(name, base.obj(name, torus(name, R, TUBE), steel))

    def blade(root, name, mat, x0, ln, w, teeth, side):
        base.rbox(name, ln, w, .05, mat, (x0 + ln / 2, 0, 0), .012, root)
        for k, (x, tl, th) in enumerate(teeth):
            base.rbox(f'{name}_t{k}', tl, th, .05, mat, (x, side * (w / 2 + th / 2 - .006), 0), .01, root)

    def key(name, kind, plate=None, rot=0.):
        root = base.obj(name, None)
        if kind == 'brass':
            base.obj(name + '_bow', annulus(name + '_bow', .36, .12, KT), brass, (R, 0, 0), root)
            blade(root, name + '_bl', brass, .70, .95, .20, [(1.15, .11, .09), (1.38, .11, .09), (1.58, .11, .09)], -1)
        elif kind == 'blue':
            s, rim = .66, .21
            for k, (x, y, sx, sy) in enumerate(((0, s / 2 - rim / 2, s, rim), (0, -s / 2 + rim / 2, s, rim),
                                                 (s / 2 - rim / 2, 0, rim, s - 2 * rim), (-s / 2 + rim / 2, 0, rim, s - 2 * rim))):
                base.rbox(f'{name}_r{k}', sx, sy, KT, blue, (R + x, y, 0), .016, root)
            blade(root, name + '_bl', blue, .72, 1.2, .26, [(1.45, .12, .10), (1.70, .12, .10), (1.88, .12, .10)], 1)
        else:
            base.obj(name + '_bow', annulus(name + '_bow', .34, .12, KT), steelk, (R, 0, 0), root)
            blade(root, name + '_bl', steelk, .70, 1.05, .22, [(1.2, .12, .10), (1.5, .12, .10)], 1)
        if plate:
            mat = lib.enamel(name + '_pl', (.82, .58, .22) if kind == 'brass' else (.04, .14, .56), .3, .2, decal=plate,
                             ink=(.05, .03, .01) if kind == 'brass' else (.93, .93, .85), decal_width=.38)
            pl = base.obj(name + '_plate', lib.disc(name + '_plate', .18, .012, .004), mat, (.57, 0, -.042), root)
            pl.rotation_euler = (0, 0, rot)                      # the letter is upright once the key is turned over on its yaw
            base.obj(name + '_cap', lib.disc(name + '_cap', .17 if kind == 'blue' else .13, .01, .003), brass if kind == 'brass' else blue, (R, 0, -.03), root)
        film.add(name, root)

    def tag(name, label, dw=.78):
        root = base.rbox(name, 1.0, .62, .05, leather, (0, 0, 0), .018)
        mat = lib.enamel(name + '_pl', (.84, .78, .60), .5, .1, decal=label, ink=(.05, .03, .02), decal_width=dw)
        base.rbox(name + '_plate', .9, .52, .006, mat, (0, 0, -.028), .002, root)
        film.add(name, root)

    for n in 'dnoe':
        ring('ring_' + n)
    key('k_d', 'brass', 'm_la')
    key('k_n', 'blue', 'm_lb')
    key('k_o1', 'brass', 'm_la', math.radians(56))
    key('k_o2', 'blue', 'm_lb', -math.radians(56))
    key('k_y1', 'blue')
    key('k_y2', 'steel')
    for n, lab in (('d', 'm_dan'), ('n', 'm_noa'), ('o', 'm_omer')):
        tag('tg_' + n, lab, .58 if n == 'd' else .78)
    for n, lab in (('d', 'm_sa'), ('n', 'm_sb'), ('o', 'm_sab'), ('e', 'm_se')):
        tag('ts_' + n, lab, .58 if n in 'dn' else .78)
    for n in '235':
        name = 'n' + n
        root = base.rbox(name, .78, .50, .05, leather, (0, 0, 0), .018)
        mat = lib.enamel(name + '_pl', (.84, .78, .60), .5, .1, decal='m_n' + n, ink=(.05, .03, .02), decal_width=.52)
        base.rbox(name + '_plate', .68, .40, .006, mat, (0, 0, .028), .002, root)
        film.add(name, root)
    base.studio(.95, exposure=.3)
