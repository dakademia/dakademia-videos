"""A perpetual wooden calendar on a big sheet of paper: 28 maple date cubes in a dark walnut frame, seven to a row (Sunday on the right,
as in Hebrew), and two empty rows below that the cubes jump into. x right, y away from the camera, z up."""
import bpy
from object_kit import base, lib

TOP = .16                     # top of the frame
SOCK = .012                   # the dark square seat of every place
CUBE = .44
CZ = TOP + SOCK + CUBE / 2 * .0 + .1          # centre height of a cube sitting in its seat (cube is .2 high)
PAPER = (1.0, .97, .40)    # #E1DDBF, the unit shade of the card, as the sheet the calendar lies on
TURQ = (5, 12, 19)            # the dates the question is about: the only theme colour (OBJECT-STYLE rule 14)


def pos(col, row):
    return 1.44 - .48 * col, 1.2 - .48 * row


def textures(tex):
    tex.wood('maple')
    tex.wood('walnut')
    tex.smudge()
    for d in range(1, 29):
        tex.text(f'n{d}', str(d), size=.60)
    for i, ch in enumerate('אבגדהוש'):
        tex.text(f'l{i}', ch, size=.62)


def top_only(mat):
    """The printed number lies on the top face only (no streaks on the sides)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mix = next(x for x in n if x.type == 'MIX')
    fac = mix.inputs[0]
    src = fac.links[0].from_socket
    geo, sep = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ')
    cmp, mul = n.new('ShaderNodeMath'), n.new('ShaderNodeMath')
    cmp.operation, mul.operation = 'GREATER_THAN', 'MULTIPLY'
    cmp.inputs[1].default_value = .8
    l.new(geo.outputs['Normal'], sep.inputs[0])
    l.new(sep.outputs['Z'], cmp.inputs[0])
    l.new(src, mul.inputs[0])
    l.new(cmp.outputs[0], mul.inputs[1])
    l.new(mul.outputs[0], fac)
    return mat


def build(film, T):
    paper = lib.plain('paper', PAPER, .92)
    base.table(paper, size=60)
    frame = lib.woodm('frame', 'walnut', (.22, .22, .22), .38, .25, rot=(0, 0, 1.5708), tint=(.62, .55, .52))
    base.rbox('frame', 3.7, 3.7, TOP, frame, (0, 0, TOP / 2), .05)
    seat = lib.plain('seat', (.035, .022, .014), .95)
    for r in range(6):
        for c in range(7):
            x, y = pos(c, r)
            base.rbox(f'seat{r}{c}', CUBE + .012, CUBE + .012, SOCK, seat, (x, y, TOP + SOCK / 2), .008, seg=2)
    for i in range(7):                                         # the day letters, engraved on small maple plates along the top of the frame
        x, _ = pos(i, 0)
        m = lib.woodm(f'plate{i}', 'maple', (.4, .4, .4), .4, .2, decal=f'l{i}', decal_width=.3)
        top_only(m)
        base.rbox(f'plate{i}', .40, .24, .03, m, (x, 1.68, TOP + .015), .01, seg=2)
    for d in range(1, 29):
        if d in TURQ:
            m = lib.enamel(f'c{d}', (.03, .40, .38), .38, .3, decal=f'n{d}', ink=(.01, .02, .02), decal_width=CUBE)
        else:
            m = lib.woodm(f'c{d}', 'maple', (.5, .5, .5), .35, .3, decal=f'n{d}', decal_width=CUBE, tint=(1.0, .97, .93))
        top_only(m)
        film.add(f'd{d}', base.rbox(f'd{d}', CUBE, CUBE, .2, m, (0, 0, 0), .028))
    base.studio(1.0, exposure=.75)
