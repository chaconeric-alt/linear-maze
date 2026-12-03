"""warbunker_parts.py - the War Bunker's materials and the parts its machines share.

THE WAR BUNKER (kit `warbunker`, tag aw), from Marco's Age of War bunker sheet (Dec 2026): military-industrial,
brutalist, rusted. Every machine is a slab of riveted steel with its corners cut, rusting (the worn shader's grime,
turned up), in a heavier frame with a bolt at each corner; a header band along the top stencilled with the citadel's
emblem and the bunker's own script; a cyan tube lamp in clamps on top; an amber lamp in a cage; three status lights
(cyan, amber, red); a cyan grille low down on the right; hazard stripes; and cables, black and red, clamped down the
left side and into the works. One busy place each (a screen, the hatch, the bays) and quiet plate round it. The
stencils, screens, pads and labels are one picture, art/aw_graphics.png (warbunker_art.py); the small lights and the
cables are flat colours on it (mz.ATLAS), so a machine is about seven materials."""
import math
from mz import T, R
import cafe_parts, warbunker_art
from cafe_parts import block

MATS = {
    'aw_steel':  dict(color=(0.40, 0.37, 0.33), metal=0.5, rough=0.7, shader='worn', grime=0.9),     # the plate, rusting
    'aw_steel2': dict(color=(0.27, 0.25, 0.23), metal=0.5, rough=0.7, shader='worn', grime=0.9),     # the frames, darker
    'aw_rust':   dict(color=(0.42, 0.22, 0.11), metal=0.3, rough=0.85, shader='worn', grime=0.7),    # clamps, bolts, pipes
    'aw_dark':   dict(color=(0.08, 0.08, 0.08), metal=0.4, rough=0.6, shader='worn', grime=0.5),     # recesses, bezels
    'aw_glass':  dict(color=(0.5, 0.95, 0.92), metal=0.0, rough=0.08, alpha=0.3, shader='glass'),    # the tube lamps' glass
    'aw_leather': dict(color=(0.34, 0.08, 0.07), metal=0.0, rough=0.5, shader='worn', grime=0.5),   # InterTain's chair
    'aw_olive':  dict(color=(0.28, 0.30, 0.17), metal=0.2, rough=0.7, shader='worn', grime=0.6),     # ammunition boxes
    'aw_scan':   dict(color=(0.45, 0.95, 0.9), metal=0.0, rough=0.1, alpha=0.12, shader='glass'),     # the node's cone
    'aw_glow_c': dict(color=(0.4, 0.95, 0.9), emit=(0.3, 0.93, 0.88), energy=2.4, shader='glow', pulse=0.03),
    'aw_glow_a': dict(color=(1.0, 0.72, 0.3), emit=(1.0, 0.66, 0.22), energy=2.2, shader='glow', pulse=0.04),
    'aw_glow_r': dict(color=(1.0, 0.3, 0.2), emit=(1.0, 0.22, 0.14), energy=2.2, shader='glow', pulse=0.25),
    'aw_glow_g': dict(color=(0.4, 1.0, 0.4), emit=(0.3, 1.0, 0.3), energy=2.0, shader='glow'),
    'aw_cable':  dict(color=(0.05, 0.05, 0.06), metal=0.0, rough=0.6),
    'aw_cable_r': dict(color=(0.5, 0.08, 0.06), metal=0.0, rough=0.5),
    'aw_cable_y': dict(color=(0.75, 0.55, 0.1), metal=0.0, rough=0.5),
    'aw_print':  dict(color=(0.45, 0.42, 0.38), texture='art/aw_graphics.png', rough=0.8),
    'aw_lit':    dict(color=(0.2, 0.6, 0.58), texture='art/aw_graphics.png', lit=True, energy=1.5),
}


def _swatch(region):
    u0, v0, u1, v1 = warbunker_art.uv(region)
    return ((u0 + u1) / 2, (v0 + v1) / 2)


ATLAS = {m: (to, _swatch('sw_' + r)) for m, to, r in (
    ('aw_glow_c', 'aw_lit', 'cyan'), ('aw_glow_a', 'aw_lit', 'amber'), ('aw_glow_r', 'aw_lit', 'red'),
    ('aw_glow_g', 'aw_lit', 'green'), ('aw_cable', 'aw_print', 'black'), ('aw_cable_r', 'aw_print', 'cable_r'),
    ('aw_cable_y', 'aw_print', 'cable_y'))}


def art(m, region, w, h, at=(0, 0, 0), rot=(0, 0, 0), mat='aw_print', disc=0):
    """A flat panel showing one region of the bunker's picture, facing -Y unless turned."""
    return cafe_parts.art(m, region, w, h, at=at, rot=rot, mat=mat, disc=disc, uv=warbunker_art.uv)


def slab(m, w, h, d, at, c=0.1, mat='aw_steel'):
    """A chamfered slab standing out from the wall (or whatever is behind it) by `d`, its middle at `at`."""
    x, y, z = at
    block(m, w, h, d, c, at=(x, y, z), mat=mat, rot=(90, 0, 0))


def bolts(m, pts, r=0.035, y=0.0):
    """Hex bolt heads facing out, at (x, z) points on a face at depth y."""
    for x, z in pts:
        m.cyl(r, 0.03, at=(x, y - 0.015, z), rot=(90, 0, 0), mat='aw_rust', seg=6, smooth=False)


def screen(m, region, w, h, at, rim=0.05, mat='aw_lit'):
    """A screen in a dark bezel in a rusted frame, facing -Y: the bunker's cyan displays."""
    x, y, z = at
    slab(m, w + 2 * rim + 0.06, h + 2 * rim + 0.06, 0.04, (x, y, z), c=0.06, mat='aw_steel2')
    slab(m, w + 2 * rim, h + 2 * rim, 0.03, (x, y - 0.04, z), c=0.04, mat='aw_dark')
    art(m, region, w, h, at=(x, y - 0.072, z), mat=mat)


def tube_lamp(m, at, length=0.6, r=0.07, mat='aw_glow_c'):
    """The cyan tube lamp along a machine's top: glass in clamps, three lit segments inside, dark end caps."""
    x, y, z = at
    m.cyl(r, length, at=(x, y, z), rot=(0, 90, 0), mat='aw_glass', seg=12)
    seg = (length - 0.06) / 3
    for k in range(3):
        m.cyl(r * 0.72, seg - 0.05, at=(x - length / 2 + 0.03 + seg * (k + 0.5), y, z), rot=(0, 90, 0), mat=mat, seg=10)
    for k in range(4):
        cx = x - length / 2 + 0.03 + k * (length - 0.06) / 3
        m.box((0.03, 2 * r + 0.02, 2 * r + 0.02), at=(cx, y, z), mat='aw_steel2', bevel=0.006)
    for s in (-1, 1):
        m.cyl(r + 0.02, 0.05, at=(x + s * (length / 2 + 0.02), y, z), rot=(0, 90, 0), mat='aw_steel2', seg=10)


def cage_lamp(m, at, length=0.24, r=0.06, mat='aw_glow_a'):
    """An amber lamp lying in a cage: a lit capsule, three ribs round it, a rim each end."""
    x, y, z = at
    m.cyl(r, length, at=(x, y, z), rot=(0, 90, 0), mat=mat, seg=10)
    for k in range(3):
        m.ring(r + 0.01, 0.008, at=(x - length / 3 + k * length / 3, y, z), rot=(0, 90, 0), mat='aw_rust', seg=12, tseg=4)
    for s in (-1, 1):
        m.cyl(r + 0.02, 0.03, at=(x + s * length / 2, y, z), rot=(0, 90, 0), mat='aw_steel2', seg=10)


def status(m, at, legend=True):
    """Three status lights, cyan, amber and red, one above another, and (`legend`) their words beside them: `at` is
    the lights' middle, the words to its right."""
    x, y, z = at
    slab(m, 0.3 if legend else 0.1, 0.28, 0.03, (x + (0.1 if legend else 0.0), y, z), c=0.03, mat='aw_dark')
    for k, mat in enumerate(('aw_glow_c', 'aw_glow_a', 'aw_glow_r')):
        m.box((0.045, 0.02, 0.045), at=(x, y - 0.035, z + 0.08 - k * 0.08), mat=mat, bevel=0.005)
    if legend:
        art(m, 'legend', 0.18, 0.135, at=(x + 0.13, y - 0.032, z), mat='aw_lit')


def grille(m, at, w=0.4, h=0.18, n=6):
    """The cyan grille low on a machine's front: lit bars in a dark frame."""
    x, y, z = at
    slab(m, w, h, 0.05, (x, y, z), c=0.04, mat='aw_steel2')
    for k in range(n):
        m.box((0.022, 0.02, h * 0.6), at=(x - w * 0.35 + k * w * 0.7 / (n - 1), y - 0.05, z), mat='aw_glow_c')


def vent(m, at, w=0.24, h=0.16, n=5):
    """Dark slots in the plate."""
    x, y, z = at
    for k in range(n):
        m.box((w, 0.01, 0.018), at=(x, y - 0.004, z - h / 2 + k * h / (n - 1)), mat='aw_dark')


def cables(m, x, z0, z1, y=-0.05, colours=('aw_cable', 'aw_cable_r', 'aw_cable'), into=0.3, clamps=3):
    """Cables down a machine's side from z1 to z0, bending in along the bottom `into` metres, clamped as they go."""
    for k, mat in enumerate(colours):
        dx = k * 0.035
        m.tube([(x + dx, y, z1), (x + dx, y, z0 + 0.12 + dx), (x + dx + 0.06, y, z0 + dx * 0.4), (x + into, y, z0 + dx * 0.4)], 0.016,
               mat=mat, seg=6)
    for k in range(clamps):
        z = z1 - (k + 0.5) * (z1 - z0 - 0.15) / clamps
        m.box((0.05 + 0.035 * len(colours), 0.05, 0.04), at=(x + 0.035 * (len(colours) - 1) / 2, y, z), mat='aw_rust', bevel=0.008)


def hazard(m, w, h, at, rot=(0, 0, 0)):
    art(m, 'hazard', w, h, at=at, rot=rot)


def housing(m, w, h, z0, d=0.22, header='header1', lamp=True, cage=True, hz=True):
    """The wall machine's body, on the wall (y = 0) from z0 up `h`, `w` wide: the rusted slab, its heavier frame and
    corner bolts, the header band with its stencil and the tube lamp on top, the amber cage lamp under the band on the
    right, cables down the left, hazard stripes in the top left corner. Returns the front's depth and the band's foot."""
    zc = z0 + h / 2
    slab(m, w, h, d, (0, 0, zc), c=0.14, mat='aw_steel2')
    slab(m, w - 0.12, h - 0.16, 0.05, (0, -d, zc - 0.03), c=0.1, mat='aw_steel')
    f = -d - 0.05
    bz = z0 + h - 0.13
    slab(m, w - 0.08, 0.24, 0.1, (0, f + 0.04, bz), c=0.08, mat='aw_steel')         # the header band
    art(m, header, w * 0.62, w * 0.62 * 96 / 512, at=(0.1, f - 0.062, bz))
    if hz:
        hazard(m, 0.22, 0.055, (-w / 2 + 0.16, f - 0.062, bz + 0.085))
    bolts(m, [(sx * (w / 2 - 0.07), z) for sx in (-1, 1) for z in (z0 + 0.08, z0 + h - 0.08)], y=-d)
    if lamp:
        m.box((0.6, 0.14, 0.06), at=(0.12, -d / 2, z0 + h + 0.02), mat='aw_steel2', bevel=0.02)
        tube_lamp(m, (0.12, -d / 2 - 0.02, z0 + h + 0.11), 0.55)
    if cage:
        cage_lamp(m, (w / 2 - 0.26, f - 0.08, bz - 0.24))
        m.box((0.3, 0.06, 0.14), at=(w / 2 - 0.26, f - 0.02, bz - 0.24), mat='aw_steel2', bevel=0.02)
    cables(m, -w / 2 + 0.1, z0 + 0.1, z0 + h - 0.28, y=f - 0.02, into=0.35)
    return f, bz - 0.12
