"""kits_warbunker_props2.py - the War Bunker's standing machines, from Marco's sheet: the drone magazine, InterTain
(a console of tapes and a show, and the chair in front of it), the requisition station, and the ammunition crates
(kit `warbunker`). Each is built as the wall machines are (warbunker_parts.housing), its back to +Y and its front to
-Y, on feet; the crates keep the bunker's crate stack's footprint (bk_crates), so the War Bunker look can swap them."""
import math
from mz import Mesh, T, R
from cafe_parts import P, LAMP
from warbunker_parts import art, slab, bolts, screen, tube_lamp, cage_lamp, status, grille, vent, cables, hazard, housing


def _feet(m, w, d):
    for s in (-1, 1):
        m.box((0.36, d - 0.1, 0.12), at=(s * (w / 2 - 0.28), 0.0, 0.06), mat='aw_steel2', bevel=0.03)


def _drone(m, x, y, z, s=1.0):
    """A little four-rotor drone sitting on a shelf: a body, four arms, rotors, a cyan eye."""
    m.box((0.16 * s, 0.12 * s, 0.07 * s), at=(x, y, z + 0.06 * s), mat='aw_steel', bevel=0.015)
    m.box((0.08 * s, 0.1 * s, 0.03 * s), at=(x, y, z + 0.11 * s), mat='aw_steel2')
    for sx in (-1, 1):
        for sy in (-1, 1):
            ex, ey = x + sx * 0.13 * s, y + sy * 0.09 * s
            m.box((0.12 * s, 0.02 * s, 0.02 * s), at=((x + ex) / 2, (y + ey) / 2, z + 0.08 * s), rot=(0, 0, sx * sy * 34), mat='aw_steel2')
            m.cyl(0.055 * s, 0.012, at=(ex, ey, z + 0.1 * s), mat='aw_dark', seg=10)
    m.cyl(0.02 * s, 0.02, at=(x, y - 0.065 * s, z + 0.06 * s), rot=(90, 0, 0), mat='aw_glow_c', seg=8)
    for sx in (-1, 1):
        m.box((0.01, 0.08 * s, 0.03 * s), at=(x + sx * 0.06 * s, y, z + 0.015 * s), mat='aw_steel2')


def _bay(m, cx, cz, f, what, w=0.52, h=0.46, d=0.3):
    """One of the magazine's bays, standing out `d` from the front: a frame, a dark back, a light along its top, a
    shelf with its label, and on it a drone, nothing (two cyan brackets), or (`repair`) a drone being mended."""
    m.box((w - 0.04, 0.01, h - 0.04), at=(cx, f - 0.005, cz), mat='aw_dark')
    for dz in (-1, 1):
        m.box((w, d, 0.05), at=(cx, f - d / 2, cz + dz * (h / 2 - 0.025)), mat='aw_steel2')
    for dx in (-1, 1):
        m.box((0.05, d, h), at=(cx + dx * (w / 2 - 0.025), f - d / 2, cz), mat='aw_steel2')
    m.box((w * 0.5, 0.04, 0.015), at=(cx, f - d * 0.6, cz + h / 2 - 0.058), mat='aw_glow_a' if what == 'repair' else 'aw_glow_c')
    m.box((w - 0.1, 0.22, 0.04), at=(cx, f - d * 0.55, cz - h / 2 + 0.09), mat='aw_steel')
    art(m, 'button', 0.2, 0.05, at=(cx, f - d * 0.55 - 0.112, cz - h / 2 + 0.09), mat='aw_lit')
    top = cz - h / 2 + 0.11
    if what == 'drone':
        _drone(m, cx, f - d * 0.5, top)
    elif what == 'empty':
        for dx in (-1, 1):
            m.box((0.015, 0.01, 0.12), at=(cx + dx * 0.13, f - 0.012, cz + 0.02), mat='aw_glow_c')
            m.box((0.04, 0.01, 0.015), at=(cx + dx * 0.115, f - 0.012, cz + 0.075), mat='aw_glow_c')
    else:
        m.ring(0.12, 0.012, at=(cx, f - d * 0.5, top + 0.01), mat='aw_glow_a', seg=16, tseg=4)
        _drone(m, cx, f - d * 0.5, top + 0.02, 0.9)
        for s in (-1, 1):
            m.tube([(cx + s * 0.22, f - 0.02, cz + 0.16), (cx + s * 0.16, f - 0.1, cz + 0.1), (cx + s * 0.06, f - d * 0.5, top + 0.12)],
                   0.015, mat='aw_rust', seg=6)
            m.ball(0.025, at=(cx + s * 0.16, f - 0.1, cz + 0.1), mat='aw_steel2', seg=8)


def aw_drones():
    """The drone magazine: six bays in a riveted cabinet, three drones docked, two bays empty, one drone on the bench
    being mended; down the left its screen, a keypad and a knob, a rack of tools and a port."""
    m = Mesh('aw_drones')
    _feet(m, 1.9, 0.8)
    m.push(T(0, 0.4, 0))
    f, top = housing(m, 1.9, 2.0, 0.12, d=0.42, header='header3', cage=False)
    slab(m, 0.5, 1.62, 0.28, (-0.48, f, 0.98), c=0.06, mat='aw_steel')                  # the left column
    g = f - 0.28
    screen(m, 'drones', 0.36, 0.225, (-0.48, g, 1.52))
    cage_lamp(m, (-0.48, g - 0.08, 1.75), length=0.2)
    slab(m, 0.42, 0.22, 0.04, (-0.48, g, 1.18), c=0.04, mat='aw_steel2')
    art(m, 'keypad', 0.15, 0.15, at=(-0.58, g - 0.042, 1.18), mat='aw_lit')
    m.cyl(0.055, 0.06, at=(-0.38, g - 0.06, 1.18), rot=(90, 0, 0), mat='aw_rust', seg=12)
    m.box((0.44, 0.02, 0.4), at=(-0.48, g - 0.01, 0.78), mat='aw_dark')                  # the tools
    m.box((0.36, 0.02, 0.015), at=(-0.48, g - 0.03, 0.96), mat='aw_glow_a')
    for k in range(3):
        x = -0.64 + k * 0.06
        m.box((0.025, 0.02, 0.2), at=(x, g - 0.03, 0.8), mat='aw_steel')
        m.ring(0.025, 0.008, at=(x, g - 0.03, 0.92), rot=(90, 0, 0), mat='aw_steel', seg=8, tseg=4)
    for k in range(2):
        x = -0.44 + k * 0.05
        m.cyl(0.018, 0.08, at=(x, g - 0.035, 0.86), mat='aw_cable_y', seg=6)
        m.cyl(0.006, 0.1, at=(x, g - 0.035, 0.77), mat='aw_steel', seg=4)
    m.box((0.1, 0.06, 0.08), at=(-0.32, g - 0.05, 0.82), mat='aw_cable_y', bevel=0.01)       # a drill
    m.cyl(0.01, 0.08, at=(-0.32, g - 0.12, 0.84), rot=(90, 0, 0), mat='aw_steel', seg=5)
    m.box((0.36, 0.06, 0.03), at=(-0.48, g - 0.04, 0.62), mat='aw_steel2')
    slab(m, 0.42, 0.2, 0.04, (-0.48, g, 0.4), c=0.04, mat='aw_steel2')                   # the port
    m.box((0.16, 0.02, 0.08), at=(-0.56, g - 0.05, 0.4), mat='aw_dark')
    for k in range(4):
        m.box((0.015, 0.01, 0.015), at=(-0.61 + k * 0.033, g - 0.062, 0.4), mat='aw_glow_a')
    status(m, (-0.36, g, 0.4), legend=False)
    for r in range(3):
        for c in range(2):
            what = 'repair' if (r, c) == (0, 0) else ('empty' if (r, c) in ((1, 1), (0, 1)) else 'drone')
            _bay(m, 0.05 + c * 0.56, 0.6 + r * 0.48, f, what)
    hazard(m, 0.5, 0.12, (-0.45, f - 0.002, 0.24))
    grille(m, (0.6, f, 0.24), w=0.4, h=0.14)
    m.pop()
    return P(m, 'Drone Magazine', (1.9, 2.2, 0.8), light=LAMP((0.3, -0.7, 1.3), (0.55, 1.0, 0.95), 0.5, 4.0))


def _chair(m, x, y):
    """InterTain's chair, facing the screen: oxblood leather, tufted, on a riveted base lit cyan, and a footrest."""
    slab(m, 0.6, 0.3, 0.5, (x, y + 0.25, 0.15), c=0.06, mat='aw_steel2')
    m.box((0.02, 0.3, 0.03), at=(x - 0.31, y, 0.2), mat='aw_glow_c')
    m.box((0.64, 0.56, 0.14), at=(x, y, 0.4), mat='aw_leather', bevel=0.05)
    for k in range(3):
        m.box((0.56, 0.01, 0.01), at=(x, y - 0.18 + k * 0.18, 0.475), mat='aw_dark')
    m.push(T(x, y - 0.28, 0.42) @ R(18, 0, 0))
    m.box((0.6, 0.14, 0.7), at=(0, 0, 0.38), mat='aw_leather', bevel=0.05)
    for k in range(3):
        m.box((0.5, 0.01, 0.01), at=(0, 0.075, 0.2 + k * 0.2), mat='aw_dark')
    m.box((0.36, 0.12, 0.12), at=(0, 0, 0.8), mat='aw_leather', bevel=0.04)
    m.pop()
    for s in (-1, 1):
        m.box((0.1, 0.5, 0.18), at=(x + s * 0.37, y - 0.02, 0.52), mat='aw_steel', bevel=0.03)
        m.box((0.02, 0.36, 0.02), at=(x + s * 0.425, y - 0.02, 0.5), mat='aw_glow_c')
    m.box((0.05, 0.05, 0.03), at=(x - 0.37, y + 0.15, 0.625), mat='aw_glow_a')
    m.box((0.56, 0.32, 0.1), at=(x, y + 0.48, 0.05), mat='aw_dark', bevel=0.02)          # the footrest
    for k in range(5):
        m.box((0.48, 0.02, 0.01), at=(x, y + 0.36 + k * 0.06, 0.1), mat='aw_steel2')


def aw_intertain():
    """InterTain: a console of evening entertainment, its tapes in a rack, its show on the screen, knobs and sliders,
    a ledge of buttons with a trackball and a drink, a fingerprint to pay with; and the oxblood chair in front."""
    m = Mesh('aw_intertain')
    _feet(m, 2.0, 0.55)
    m.push(T(0, 0.8, 0))
    f, top = housing(m, 2.0, 2.0, 0.12, d=0.55, header='header1')
    slab(m, 0.52, 0.38, 0.05, (-0.55, f, 1.62), c=0.05, mat='aw_steel2')
    art(m, 'tapes', 0.44, 0.3, at=(-0.55, f - 0.052, 1.62))
    screen(m, 'show', 0.62, 0.43, (0.14, f, 1.56))
    for k in range(2):
        m.cyl(0.045, 0.05, at=(0.78, f - 0.025, 1.72 - k * 0.14), rot=(90, 0, 0), mat='aw_rust', seg=10)
    for k in range(3):
        m.box((0.02, 0.01, 0.2), at=(0.68 + k * 0.08, f - 0.005, 1.36), mat='aw_dark')
        m.box((0.05, 0.03, 0.025), at=(0.68 + k * 0.08, f - 0.02, 1.3 + k * 0.05), mat='aw_steel2')
    m.push(T(0, f, 1.12))                                                                # the ledge
    m.box((1.8, 0.4, 0.06), at=(0, -0.2, 0), rot=(-12, 0, 0), mat='aw_steel', bevel=0.02)
    for k in range(6):
        m.box((0.06, 0.04, 0.03), at=(-0.6 + k * 0.08, -0.22, 0.05 - 0.0), mat=('aw_glow_a', 'aw_glow_c')[k % 2])
    art(m, 'button', 0.24, 0.06, at=(0.3, -0.25, 0.045), rot=(-102, 0, 0), mat='aw_lit')
    m.ball(0.05, at=(0.0, -0.22, 0.06), mat='aw_glow_c', seg=10)
    m.cyl(0.05, 0.14, at=(-0.78, -0.25, 0.1), mat='aw_steel', seg=10)                    # a drink, a straw
    m.tube([(-0.77, -0.25, 0.12), (-0.77, -0.25, 0.24), (-0.72, -0.25, 0.28)], 0.006, mat='aw_cable_r', seg=4)
    m.pop()
    slab(m, 0.2, 0.26, 0.05, (-0.62, f, 0.82), c=0.04, mat='aw_steel2')
    art(m, 'finger', 0.12, 0.16, at=(-0.62, f - 0.052, 0.84), mat='aw_lit')
    m.box((0.16, 0.02, 0.012), at=(-0.62, f - 0.06, 0.73), mat='aw_glow_a')
    vent(m, (-0.15, f, 0.8), w=0.4, h=0.18)
    for k in range(2):
        m.box((0.5, 0.02, 0.025), at=(0.4, f - 0.01, 0.62 - k * 0.12), mat='aw_glow_c')
    hazard(m, 0.5, 0.12, (-0.5, f - 0.002, 0.26))
    grille(m, (0.68, f, 0.26), w=0.36, h=0.14)
    _chair(m, 0.3, -1.12)
    m.pop()
    return P(m, 'InterTain', (2.0, 2.2, 1.6), light=LAMP((0.14, -0.1, 1.5), (0.95, 0.5, 1.0), 0.5, 4.0))


def _locker(m, cx, f, z0, z1, w=0.44, d=0.32):
    """The requisition station's glass-fronted locker: six shelves of olive boxes, each labelled for what is in it."""
    zc = (z0 + z1) / 2
    m.box((w - 0.04, 0.01, z1 - z0 - 0.04), at=(cx, f - 0.005, zc), mat='aw_dark')
    for dz in (z0, z1):
        m.box((w, d, 0.05), at=(cx, f - d / 2, dz), mat='aw_steel2')
    for dx in (-1, 1):
        m.box((0.05, d, z1 - z0), at=(cx + dx * (w / 2 - 0.025), f - d / 2, zc), mat='aw_steel2')
    m.box((w * 0.6, 0.04, 0.015), at=(cx, f - d * 0.6, z1 - 0.04), mat='aw_glow_c')
    step = (z1 - z0 - 0.1) / 6
    for k in range(6):
        z = z0 + 0.06 + k * step
        m.box((w - 0.08, d - 0.06, 0.02), at=(cx, f - d / 2, z), mat='aw_steel')
        m.box((w - 0.16, d - 0.12, step * 0.62), at=(cx - 0.02, f - d / 2, z + 0.01 + step * 0.31), mat='aw_olive', bevel=0.012)
        art(m, 'icon%d' % (5 - k), step * 0.42, step * 0.42, at=(cx - 0.02, f - d / 2 - (d - 0.12) / 2 - 0.003, z + 0.01 + step * 0.31))
        m.box((0.025, 0.01, 0.015), at=(cx + w / 2 - 0.07, f - d + 0.03, z + 0.02), mat='aw_glow_a')
    m.box((w - 0.06, 0.012, z1 - z0 - 0.06), at=(cx, f - d + 0.01, zc), mat='aw_glass')


def aw_requisition():
    """The requisition station: on its screen what may be had; a card reader, a keypad, a dial, switches and a red
    button under a lid; a hatch at the foot where it comes out, on rollers, ringed in hazard stripes; and a locker of
    what it holds behind glass."""
    m = Mesh('aw_requisition')
    _feet(m, 2.0, 1.0)
    m.push(T(0, 0.5, 0))
    f, top = housing(m, 2.0, 2.2, 0.12, d=0.5, header='header1', cage=False)
    screen(m, 'req', 0.56, 0.35, (-0.28, f, 1.68))
    status(m, (0.18, f, 1.72))
    cage_lamp(m, (0.26, f - 0.08, 1.96), length=0.2)
    slab(m, 0.22, 0.2, 0.05, (-0.62, f, 1.22), c=0.04, mat='aw_steel2')                  # the card reader
    art(m, 'button', 0.16, 0.04, at=(-0.62, f - 0.052, 1.26), mat='aw_lit')
    m.box((0.14, 0.02, 0.012), at=(-0.62, f - 0.06, 1.17), mat='aw_glow_a')
    slab(m, 0.24, 0.24, 0.04, (-0.32, f, 1.22), c=0.04, mat='aw_dark')
    art(m, 'keypad', 0.2, 0.2, at=(-0.32, f - 0.042, 1.22), mat='aw_lit')
    m.cyl(0.08, 0.06, at=(-0.06, f - 0.03, 1.22), rot=(90, 0, 0), mat='aw_rust', seg=14)
    m.ring(0.085, 0.008, at=(-0.06, f - 0.01, 1.22), rot=(90, 0, 0), mat='aw_glow_c', seg=14, tseg=4)
    for k in range(3):
        m.box((0.03, 0.05, 0.08), at=(0.12 + k * 0.06, f - 0.03, 1.24), rot=(20, 0, 0), mat='aw_steel2')
        m.box((0.03, 0.01, 0.02), at=(0.12 + k * 0.06, f - 0.01, 1.32), mat='aw_glow_a')
    m.box((0.12, 0.06, 0.1), at=(0.36, f - 0.03, 1.22), mat='aw_glow_r', bevel=0.015)      # the red button, its lid
    m.box((0.15, 0.09, 0.13), at=(0.36, f - 0.04, 1.23), mat='aw_glass')
    art(m, 'stencil', 0.5, 0.125, at=(-0.2, f - 0.002, 0.98))
    x0, x1, z0, z1 = -0.78, 0.36, 0.16, 0.82                                             # the hatch
    cx, w = (x0 + x1) / 2, x1 - x0
    m.box((w - 0.06, 0.01, z1 - z0 - 0.06), at=(cx, f - 0.005, (z0 + z1) / 2), mat='aw_dark')
    art(m, 'emblem', 0.2, 0.2, at=(cx, f - 0.012, (z0 + z1) / 2 + 0.06))
    m.box((w, 0.5, 0.08), at=(cx, f - 0.25, z1), mat='aw_steel')
    art(m, 'hazard', w * 0.9, 0.06, at=(cx, f - 0.503, z1))
    for s in (-1, 1):
        m.box((0.08, 0.5, z1 - z0), at=(cx + s * (w / 2 - 0.04), f - 0.25, (z0 + z1) / 2), mat='aw_steel')
        m.box((0.012, 0.3, 0.025), at=(cx + s * (w / 2 - 0.085), f - 0.25, z1 - 0.08), mat='aw_glow_c')
        m.box((0.02, 0.02, 0.2), at=(cx + s * (w / 2 - 0.04), f - 0.505, (z0 + z1) / 2), mat='aw_glow_a')
    m.box((w, 0.56, 0.08), at=(cx, f - 0.28, z0 - 0.02), mat='aw_steel2')
    for k in range(9):
        m.cyl(0.03, w - 0.2, at=(cx, f - 0.06 - k * 0.05, z0 + 0.05), rot=(0, 90, 0), mat='aw_rust', seg=8)
    art(m, 'hazard', w * 0.9, 0.06, at=(cx, f - 0.563, z0 - 0.02))
    _locker(m, 0.7, f, 0.2, 1.98)
    art(m, 'arrows', 0.2, 0.05, at=(0.7, f - 0.002, 0.14), mat='aw_lit')
    m.pop()
    return P(m, 'Requisition Station', (2.0, 2.3, 1.0), light=LAMP((-0.2, -0.7, 1.5), (0.55, 1.0, 0.95), 0.5, 4.0))


def aw_crates():
    """Ammunition crates, stacked: olive boxes with rusted bands and rope handles, each stencilled with what it holds,
    on a pallet; the bunker's crate stack's footprint."""
    m = Mesh('aw_crates')
    m.box((2.0, 0.76, 0.1), at=(0, 0, 0.05), mat='aw_steel2')
    for i, (x, z, w, h, k) in enumerate(((-0.66, 0.1, 0.64, 0.42, 1), (0.0, 0.1, 0.64, 0.42, 4), (0.66, 0.1, 0.64, 0.42, 0),
                                          (-0.34, 0.52, 0.62, 0.36, 2), (0.36, 0.52, 0.56, 0.3, 5))):
        d = 0.7 if i < 3 else 0.6
        m.box((w, d, h), at=(x, 0, z + h / 2), mat='aw_olive', bevel=0.015)
        for dx in (-1, 1):
            m.box((0.04, d + 0.012, h + 0.012), at=(x + dx * (w / 2 - 0.08), 0, z + h / 2), mat='aw_rust')
        art(m, 'icon%d' % k, h * 0.55, h * 0.55, at=(x, -d / 2 - 0.004, z + h / 2))
        m.tube([(x - 0.1, -d / 2, z + h - 0.06), (x, -d / 2 - 0.04, z + h - 0.1), (x + 0.1, -d / 2, z + h - 0.06)], 0.01,
               mat='aw_cable', seg=4)
    art(m, 'stencil', 0.4, 0.1, at=(-0.34, -0.304, 0.82))
    return P(m, 'Ammunition Crates', (2.1, 1.0, 0.8))


PROPS2 = {'aw_drones': aw_drones, 'aw_intertain': aw_intertain, 'aw_requisition': aw_requisition, 'aw_crates': aw_crates}
