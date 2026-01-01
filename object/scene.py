"""7.1: a tower of thick cloth notebooks (Dan blue on top, Noa blue and mustard tied together, Omer mustard at the bottom) on a cream
table in front of a slate board; thin notebooks, wooden triangles and grey linen notebooks for the examples. x right, y away, z up."""
import math

import numpy as np

from object_kit import base, lib

SX, SY, SZ = 3.4, 2.3, .62               # a thick notebook: width (x), depth (y), thickness (z); the spine faces the camera (-y)
TX, TY, TZ = 1.3, .98, .15             # a thin notebook
GAP = .012
TILT = math.radians(8)                   # the slate leans back
BY, BW, BH = 2.6, 6.8, 6.4               # slate: centre y, width, height

CLOTH = {'cb': (34, 84, 168), 'cm': (208, 142, 20), 'cg': (118, 114, 106), 'ck': (172, 138, 96)}   # blue, mustard, grey linen, kraft


def cloth(tex, name, rgb):
    """A woven cloth: colour and height, tiled."""
    from object_kit.textures import noise
    n = 512
    y, x = np.mgrid[0:n, 0:n] / n
    k = 30
    ix, iy = np.floor(x * k).astype(int), np.floor(y * k).astype(int)
    fx, fy = x * k - ix, y * k - iy
    warp = np.sin(np.pi * fx) ** .7
    weft = np.sin(np.pi * fy) ** .7
    over = ((ix + iy) % 2) == 0
    h = np.where(over, warp, weft)
    nz = noise(n, n, 3, 3, 2, 5) * .05 + noise(n, n, 40, 40, 2, 6) * .035
    c = np.array(rgb, float) / 255
    col = c[None, None, :] * (.74 + .30 * h[..., None] + nz[..., None])
    tex.save(name, np.clip(col, 0, 1))
    tex.save(name + '_h', np.clip(.5 + .5 * h + nz, 0, 1))


def pages(tex):
    n = 512
    y = np.mgrid[0:n, 0:n][0] / n
    f = (y * 28) % 1
    line = np.clip(1 - np.abs(f - .5) * 9, 0, 1)
    col = np.array((236, 228, 204), float) / 255
    dark = np.array((150, 140, 112), float) / 255
    a = col[None, None, :] * (1 - line[..., None]) + dark[None, None, :] * line[..., None]
    tex.save('pages', np.clip(a, 0, 1))
    tex.save('pages_h', np.clip(.8 - .5 * line, 0, 1))


def slate(tex):
    """A matt blackboard: a dull green-grey with wiped chalk smudges, no grain."""
    from object_kit.textures import noise
    n = 1024
    a = noise(n, n, 90, 90, 3, 21) * .5 + noise(n, n, 6, 6, 2, 22) * .25 + noise(n, n, 300, 40, 2, 23) * .25
    base = np.array((58, 80, 78), float) / 255
    tex.save('slate', np.clip(base[None, None, :] * (1 + .10 * a[..., None]), 0, 1))
    tex.save('slate_h', np.clip(.5 + .08 * a, 0, 1))


def textures(tex):
    slate(tex)
    for w in ('oak', 'maple', 'birch', 'walnut'):
        tex.wood(w)
    tex.smudge()
    for k, v in CLOTH.items():
        cloth(tex, k, v)
    pages(tex)


def notebook(name, sx, sy, sz, cov, pag, parent=None, loc=(0, 0, 0), inset=.07, cb=.03, label=None, labmat=None, lab_h=.38, lab_dz=0.):
    """The block of pages is the body that moves; covers and spine are its children."""
    t = max(.035, sz * .1)
    main = base.rbox(name, sx - 2 * inset, sy - 2.5 * inset, sz - 2 * t, pag, loc, .008, parent)
    base.rbox(name + '_t', sx, sy, t, cov, (0, -.015, sz / 2 - t / 2), cb, main)
    base.rbox(name + '_b', sx, sy, t, cov, (0, -.015, -sz / 2 + t / 2), cb, main)
    base.rbox(name + '_s', sx, inset + .03, sz - .008, cov, (0, -sy / 2 - .015 + (inset + .03) / 2, 0), cb, main)
    if label is not None:
        base.rbox(name + '_l', 1.3, .016, lab_h, labmat, (label, -sy / 2 - .015 - .006, lab_dz), .006, main)
    return main


def pack(name, cov, pag, string):
    """Five thin notebooks tied with a string: the first is the body, the rest are its children."""
    root = notebook(name, TX, TY, TZ, cov, pag, cb=.012, inset=.05)
    step = TZ + GAP
    for k in range(1, 5):
        notebook(f'{name}_{k}', TX, TY, TZ, cov, pag, parent=root, loc=(0, 0, k * step), cb=.012, inset=.05)
    h = 4 * step + TZ
    zc = 2 * step
    for x in (-.42, .42):
        base.rbox(f'{name}_st{x}', .05, TY + .04, .02, string, (x, -.015, zc + h / 2 + .006), .006, root)
        base.rbox(f'{name}_sb{x}', .05, TY + .04, .02, string, (x, -.015, zc - h / 2 - .006), .006, root)
        base.rbox(f'{name}_sf{x}', .05, .02, h + .04, string, (x, -.015 - TY / 2 - .006, zc), .006, root)
        base.rbox(f'{name}_sk{x}', .05, .02, h + .04, string, (x, -.015 + TY / 2 + .006, zc), .006, root)
    return root


def prism(name, pts, h, mat):
    """A flat wooden triangle, centred on its own centre."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    P = [(x - cx, y - cy) for x, y in pts]
    V = [(x, y, -h / 2) for x, y in P] + [(x, y, h / 2) for x, y in P]
    F = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
    me = base.bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = base.obj(name, me, mat)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = .035, 3
    return o


def build(film, T):
    base.table(lib.plain('table', (.80, .77, .55), .9))
    slate = lib.woodm('slate', 'slate', (.09, .09, .09), .8, 0., bump=.15, tint=(1.25, 1.2, 1.2))
    frame = lib.woodm('frame', 'oak', (.25, .25, .25), .45, .2, tint=(.50, .40, .32))
    for name, sx, sz, sy, dz in (('slab', BW, BH, .10, 0.), ('frameb', BW + .36, BH + .36, .06, .13)):
        o = base.rbox(name, sx, sy, sz, slate if name == 'slab' else frame,
                      (0, BY + dz * math.cos(TILT), BH / 2 + (0 if name == 'slab' else -.02)), .03)
        o.rotation_euler = (-TILT, 0, 0)
    base.rbox('ledge', BW + .36, .42, .12, frame, (0, BY - .45, .06), .04)

    cb = lib.woodm('cb', 'cb', (1.6,) * 3, .78, 0., bump=.7, rot=(0, 0, 0))
    cm = lib.woodm('cm', 'cm', (1.6,) * 3, .78, 0., bump=.7)
    cg = lib.woodm('cg', 'cg', (1.6,) * 3, .80, 0., bump=.6)
    ck = lib.woodm('ck', 'ck', (1.6,) * 3, .72, 0., bump=.3)
    pg = lib.woodm('pg', 'pages', (1.0,) * 3, .85, 0., bump=.35)
    pgt = lib.woodm('pgt', 'pages', (1.0,) * 3, .85, 0., bump=.2)
    lab = lib.plain('lab', (.80, .76, .62), .85)
    string = lib.plain('string', (.03, .03, .035), .6)

    for n, m in (('omer', cm), ('noam', cm), ('noab', cb), ('dan', cb)):
        if n == 'noab':       # one name strip across both of Noa's spines
            film.add(n, notebook(n, SX, SY, SZ, m, pg, label=-.75, labmat=lab, lab_h=.95, lab_dz=-.31))
        elif n == 'noam':
            film.add(n, notebook(n, SX, SY, SZ, m, pg))
        else:
            film.add(n, notebook(n, SX, SY, SZ, m, pg, label=-.75, labmat=lab))
    # the band that ties Noa's two notebooks: a ring around both, at the left end
    zc, hh = 0., 2 * SZ + .04
    band = base.rbox('band', .1, SY + .04, .02, string, (0, -.015, hh / 2 + .01), .006)
    base.rbox('band_b', .1, SY + .04, .02, string, (0, -.015, -hh / 2 - .01), .006, band)
    base.rbox('band_f', .1, .02, hh + .04, string, (0, -.015 - SY / 2 - .01, 0), .006, band)
    base.rbox('band_k', .1, .02, hh + .04, string, (0, -.015 + SY / 2 + .01, 0), .006, band)
    film.add('band', band)
    for n in ('la', 'lb', 'lc'):
        film.add(n, notebook(n, SX, SY, SZ, cg, pg, label=0., labmat=lab))

    for n, w in (('tx', 'maple'), ('tm', 'walnut'), ('ta', 'birch')):
        film.add(n, prism(n, [(0, 0), (3.2, 0), (0, 2.4)], .22, lib.woodm('w' + n, w, (.3, .3, .3), .38, .3, tint=(1.05, 1, .95) if n != 'tm' else (1.6, 1.4, 1.3))))

    for n in ('pa', 'pb1', 'pb2'):
        film.add(n, pack(n, ck, pgt, string))
    for n in ('a1', 'a2', 'b1', 'b2', 'c1', 'c2'):
        film.add(n, notebook(n, TX, TY, TZ, ck, pgt, cb=.012, inset=.05))
    base.studio(1.0, exposure=.55)
    base.world((.80, .76, .56), .55)
