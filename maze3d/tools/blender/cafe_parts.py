"""cafe_parts.py - the Exalted Cup kit's materials and the shapes its models are made of.

THE EXALTED CUP (kit `cafe`, tag cf): an Age of War coffee chain, built from Marco's two guides (HaveNot Hard-Surface
Design Vocabulary; Monster Design Language) and his three picture sheets (Dec 2026). Its design family is Commercial
Extravagance over Soviet Industrial Futurism: Googie and Streamline Moderne shapes (chamfers, stepped masses, bands
that run round a piece) in warm ivory, cherry red, tangerine and faded teal on rusted steel frames, lit by cyan
under-glow and amber and magenta neon. Each piece has one busy place (the terminal, the eye, the tanks) and broad quiet
panels round it; small detail (lettering, logos, labels, data plates, the menu) is printed on one shared picture,
art/cf_graphics.png, painted by cafe_art.py, rather than modelled. Light comes from glowing materials, not lamps, except
where the piece it stands in for had a lamp: the counter and the order machine, so a room has as many lights as before.

Budgets (claude/maze3d-model-budgets.md): furniture 300 to 3,000 triangles, the order machine up to 7,000; walls under
3,000; no more than about seven materials a piece, because every material is a draw in every shadow pass that sees it."""
import math
import bmesh
from mathutils import Vector, Matrix
from mz import T, R
import cafe_art

MATS = {
    'cf_cream':    dict(color=(0.84, 0.77, 0.62), metal=0.0, rough=0.55, shader='worn', grime=0.45),     # enamelled ivory
    'cf_cream2':   dict(color=(0.66, 0.60, 0.48), metal=0.0, rough=0.7, shader='worn', grime=0.55),      # its shadow side, grout
    'cf_red':      dict(color=(0.60, 0.13, 0.10), metal=0.0, rough=0.45, shader='worn', grime=0.4),      # cherry
    'cf_tile_r':   dict(color=(0.45, 0.12, 0.09), metal=0.0, rough=0.4, shader='worn', grime=0.65),     # the floor's checks: muted,
    'cf_tile_c':   dict(color=(0.74, 0.68, 0.55), metal=0.0, rough=0.4, shader='worn', grime=0.65),     # as a floor fills the view
    'cf_orange':   dict(color=(0.82, 0.36, 0.13), metal=0.0, rough=0.45, shader='worn', grime=0.4),      # tangerine
    'cf_teal':     dict(color=(0.14, 0.43, 0.39), metal=0.0, rough=0.35, shader='worn', grime=0.4),      # glazed teal
    'cf_teal2':    dict(color=(0.07, 0.25, 0.24), metal=0.1, rough=0.5, shader='worn', grime=0.5),
    'cf_steel':    dict(color=(0.42, 0.41, 0.39), metal=0.75, rough=0.45, shader='worn', grime=0.7),     # the frames, rusting
    'cf_rust':     dict(color=(0.34, 0.19, 0.11), metal=0.3, rough=0.85, shader='worn', grime=0.6),
    'cf_dark':     dict(color=(0.09, 0.09, 0.10), metal=0.4, rough=0.5, shader='worn', grime=0.4),
    'cf_chrome':   dict(color=(0.78, 0.78, 0.76), metal=1.0, rough=0.18),
    'cf_rubber':   dict(color=(0.05, 0.05, 0.05), metal=0.0, rough=0.9),
    'cf_vinyl':    dict(color=(0.58, 0.12, 0.09), metal=0.0, rough=0.3, shader='worn', grime=0.3),       # red upholstery
    'cf_vinyl2':   dict(color=(0.12, 0.40, 0.36), metal=0.0, rough=0.3, shader='worn', grime=0.3),       # teal upholstery
    'cf_mustard':  dict(color=(0.84, 0.58, 0.12), metal=0.0, rough=0.35, shader='worn', grime=0.3),
    'cf_gel':      dict(color=(0.95, 0.40, 0.07), metal=0.0, rough=0.06, emit=(0.95, 0.38, 0.05), energy=0.35),   # gel, opaque
    'cf_cookie':   dict(color=(0.55, 0.34, 0.15), metal=0.0, rough=0.9),
    'cf_glow_c':   dict(color=(0.4, 0.95, 0.92), emit=(0.3, 0.93, 0.88), energy=2.4, shader='glow', pulse=0.03),   # under-glow
    'cf_glow_a':   dict(color=(1.0, 0.75, 0.35), emit=(1.0, 0.68, 0.28), energy=2.2, shader='glow', pulse=0.04),   # amber
    'cf_glow_p':   dict(color=(1.0, 0.35, 0.8), emit=(1.0, 0.3, 0.78), energy=2.4, shader='glow', pulse=0.06),     # magenta neon
    'cf_glow_g':   dict(color=(0.5, 1.0, 0.3), emit=(0.45, 1.0, 0.25), energy=1.8, shader='glow', pulse=0.12),    # Stim-Coffee
    'cf_glow_v':   dict(color=(0.7, 0.4, 1.0), emit=(0.62, 0.3, 1.0), energy=1.8, shader='glow', pulse=0.12),     # Obedience Blend
    'cf_glow_r':   dict(color=(1.0, 0.25, 0.15), emit=(1.0, 0.18, 0.1), energy=2.4, shader='glow', pulse=0.2),
    'cf_print':    dict(color=(0.70, 0.52, 0.40), texture='art/cf_graphics.png', rough=0.7),                      # posters, labels
    'cf_lit':      dict(color=(0.70, 0.52, 0.40), texture='art/cf_graphics.png', lit=True, energy=1.4),          # screens, signs
}


def art(m, region, w, h, at=(0, 0, 0), rot=(0, 0, 0), mat='cf_print', disc=0, uv=None):
    """A flat w x h panel showing one picture of the graphics sheet, facing -Y (the front) unless turned by `rot`
    (rot=(-90, 0, 0) faces up, (90, 0, 0) down). `disc`: a round panel of that many sides, the picture's middle.
    `uv`: another kit's sheet (its `uv(region)`; the Clinic's and the War Bunker's use this panel too)."""
    M = m.M @ T(*at) @ R(*rot)
    u0, v0, u1, v1 = (uv or cafe_art.uv)(region)
    if disc:
        pts = [(math.cos(2 * math.pi * i / disc) / 2, math.sin(2 * math.pi * i / disc) / 2) for i in range(disc)]
    else:
        pts = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    t = 0.004                                            # a thin card, not one face: Mesh turns a lone face whichever way
    fr = [m.bm.verts.new(M @ Vector((x * w, -t / 2, z * h))) for x, z in pts]
    bk = [m.bm.verts.new(M @ Vector((x * w, t / 2, z * h))) for x, z in pts]
    f = m.bm.faces.new(fr)
    m.bm.faces.new(list(reversed(bk)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        m.bm.faces.new([fr[j], fr[i], bk[i], bk[j]])
    lay = m.bm.loops.layers.uv.verify()
    for loop, (x, z) in zip(f.loops, pts):
        loop[lay].uv = (u0 + (x + 0.5) * (u1 - u0), v0 + (z + 0.5) * (v1 - v0))
    return m._done(fr + bk, mat)


def octagon(w, d, c):
    """A w x d rectangle with its corners cut c back: the plan of a chamfered block, counter-clockwise."""
    x, y = w / 2, d / 2
    return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]


def block(m, w, d, h, c, at=(0, 0, 0), mat='cf_cream', rot=(0, 0, 0)):
    """A chamfered block standing on `at` (its foot, not its middle): the kit's basic mass."""
    return m.prism(octagon(w, d, c), h, at=at, rot=rot, mat=mat)


SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))       # a polygon in (y, z), drawn along x


def side(m, pts, x0, x1, mat='cf_cream'):
    """A piece with the same cross-section (pts: (y, z), counter-clockwise seen from +X) from x0 to x1: counter fronts,
    stepped tops, a sofa's arm. Shapes that read from the side are cheap this way."""
    m.push(T(x0, 0, 0) @ SIDE)
    vs = m.prism(pts, x1 - x0, mat=mat)
    m.pop()
    return vs


def underglow(m, w, y, z=0.04, mat='cf_glow_c'):
    """The strip of light under a piece's kick plate, which makes it float: Marco's cyan line."""
    m.box((w, 0.02, 0.03), at=(0, y, z), mat=mat)


def stripe(m, w, y, z, h=0.06, mat='cf_red'):
    """A painted band round the front: decorative pinstriping that follows the form."""
    m.box((w, 0.006, h), at=(0, y - 0.003, z), mat=mat)


def P(m, name, solid=None, **meta):
    d = dict(type='prop', name=name, **meta)
    if solid:
        d['solid'] = solid
    return dict(objects=[m.to_object()], meta=d)


def LAMP(at, color=(1.0, 0.8, 0.55), energy=0.6, rng=4.5):
    return dict(color=color, energy=energy, range=rng, at=at)
