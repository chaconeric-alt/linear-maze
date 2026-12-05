"""kits_warbunker_props.py - the War Bunker's wall machines, from Marco's sheet: the wall scanner, the CRT wall screen,
the access port, the security station, the message terminal and the bunker light (kit `warbunker`).

Each is drawn by a function that takes the mesh and the height of its foot (`z0`), on the wall's face (y = 0), so the
wall tiles that carry one (kits_warbunker_tiles.py) draw the same machine; the prop of the same name hangs alone."""
import math
from mz import Mesh, T, R
from cafe_parts import LAMP
from warbunker_parts import (art, slab, bolts, screen, tube_lamp, cage_lamp, status, grille, vent, cables, hazard,
                             housing)

Z0 = 0.8                         # a wall machine's foot: its middle at eye height


def scanner(m, z0=Z0):
    """The wall scanner: the face it wants on its screen, its lights, a card slot with an amber line, a hand plate."""
    f, top = housing(m, 1.3, 1.4, z0, header='header1')
    screen(m, 'idscan', 0.5, 0.31, (-0.08, f, z0 + 0.88))
    status(m, (0.33, f, z0 + 0.76))
    slab(m, 0.44, 0.3, 0.06, (-0.18, f, z0 + 0.4), c=0.05, mat='aw_steel2')            # the card slot
    m.box((0.3, 0.02, 0.05), at=(-0.18, f - 0.065, z0 + 0.36), mat='aw_dark')
    m.box((0.26, 0.02, 0.014), at=(-0.18, f - 0.075, z0 + 0.36), mat='aw_glow_a')
    art(m, 'stencil', 0.3, 0.075, at=(-0.18, f - 0.062, z0 + 0.47))
    slab(m, 0.34, 0.34, 0.08, (0.3, f, z0 + 0.42), c=0.06, mat='aw_steel2')             # the hand plate
    art(m, 'hand', 0.26, 0.26, at=(0.3, f - 0.082, z0 + 0.42), mat='aw_lit')
    vent(m, (0.06, f, z0 + 0.42), w=0.08, h=0.2)
    grille(m, (0.3, f, z0 + 0.14), w=0.36, h=0.14)
    hazard(m, 0.28, 0.07, (-0.22, f - 0.002, z0 + 0.13))


def crt(m, z0=Z0):
    """The CRT wall screen: the citadel and the cameras on a big curved tube, the radar, buttons and a knob, a speaker,
    pipes going down into the floor."""
    f, top = housing(m, 1.4, 1.5, z0, header='header2')
    slab(m, 0.84, 0.66, 0.1, (-0.12, f, z0 + 0.88), c=0.1, mat='aw_steel2')            # the tube's surround
    slab(m, 0.74, 0.54, 0.04, (-0.12, f - 0.1, z0 + 0.88), c=0.08, mat='aw_dark')
    art(m, 'map', 0.66, 0.46, at=(-0.12, f - 0.142, z0 + 0.88), mat='aw_lit')
    m.box((0.66, 0.01, 0.46), at=(-0.12, f - 0.16, z0 + 0.88), mat='aw_glass')          # the bulge of glass
    status(m, (0.37, f, z0 + 0.96), legend=False)
    slab(m, 0.32, 0.32, 0.06, (0.47, f, z0 + 0.66), c=0.08, mat='aw_steel2')
    art(m, 'radar', 0.24, 0.24, at=(0.47, f - 0.062, z0 + 0.66), mat='aw_lit', disc=16)
    for k, mat in enumerate(('aw_glow_a', 'aw_glow_c', 'aw_glow_c', 'aw_glow_a')):       # buttons, a knob
        m.box((0.07, 0.03, 0.07), at=(0.2 + k * 0.09, f - 0.02, z0 + 0.4), mat='aw_steel2', bevel=0.01)
        m.box((0.04, 0.01, 0.04), at=(0.2 + k * 0.09, f - 0.037, z0 + 0.4), mat=mat)
    m.cyl(0.05, 0.05, at=(0.58, f - 0.025, z0 + 0.4), rot=(90, 0, 0), mat='aw_rust', seg=10)
    m.cyl(0.03, 0.02, at=(0.58, f - 0.06, z0 + 0.4), rot=(90, 0, 0), mat='aw_glow_a', seg=8)
    vent(m, (-0.34, f, z0 + 0.36), w=0.28, h=0.14)
    m.box((0.18, 0.02, 0.16), at=(-0.04, f - 0.01, z0 + 0.36), mat='aw_steel2', bevel=0.01)
    for k in range(4):
        m.box((0.02, 0.02, 0.12), at=(-0.1 + k * 0.04, f - 0.022, z0 + 0.36), mat='aw_glow_c')
    for k in range(3):                                                                    # pipes, down and out
        x = 0.2 + k * 0.09
        m.tube([(x, f + 0.02, z0 + 0.3), (x, f - 0.06, z0 + 0.24), (x, f - 0.06, z0 - 0.1), (x, f + 0.04, -0.02)], 0.03,
               mat='aw_rust', seg=8)
    hazard(m, 0.3, 0.075, (-0.3, f - 0.002, z0 + 0.14))
    grille(m, (0.52, f, z0 + 0.16), w=0.2, h=0.18, n=4)


def port(m, z0=Z0):
    """The access port: a round hatch clamped four ways, ringed in cyan, its own screen in the middle, two gauges and
    four couplings below, a cap on a chain hanging from each."""
    f, top = housing(m, 1.4, 1.5, z0, header='header3')
    cx, cz = 0.02, z0 + 0.66
    m.cyl(0.52, 0.06, at=(cx, f - 0.03, cz), rot=(90, 0, 0), mat='aw_steel2', seg=28)
    m.ring(0.5, 0.035, at=(cx, f - 0.07, cz), rot=(90, 0, 0), mat='aw_rust', seg=28, tseg=6)
    m.cyl(0.42, 0.03, at=(cx, f - 0.075, cz), rot=(90, 0, 0), mat='aw_dark', seg=24)
    for k in range(12):                                                                   # the cyan ring
        a = 2 * math.pi * (k + 0.5) / 12
        if k % 3 != 1:
            m.box((0.07, 0.02, 0.02), at=(cx + 0.455 * math.cos(a), f - 0.07, cz + 0.455 * math.sin(a)),
                  rot=(0, -math.degrees(a) + 90, 0), mat='aw_glow_c')
    for a in (0, 90, 180, 270):                                                           # the clamps
        x, z = cx + 0.5 * math.cos(math.radians(a)), cz + 0.5 * math.sin(math.radians(a))
        m.box((0.16, 0.1, 0.16), at=(x, f - 0.08, z), mat='aw_steel', bevel=0.02)
        if a in (0, 180):
            art(m, 'arrows', 0.12, 0.03, at=(x, f - 0.132, z), mat='aw_lit')
    screen(m, 'port', 0.36, 0.22, (cx, f - 0.09, cz + 0.18), rim=0.03)
    for s in (-1, 1):
        m.cyl(0.08, 0.04, at=(cx + s * 0.26, f - 0.1, cz + 0.2), rot=(90, 0, 0), mat='aw_steel2', seg=14)
        art(m, 'radar', 0.11, 0.11, at=(cx + s * 0.26, f - 0.122, cz + 0.2), mat='aw_lit', disc=12)
    for k, (dx, mat) in enumerate(zip((-0.27, -0.09, 0.09, 0.27), ('aw_glow_c', 'aw_glow_a', 'aw_glow_c', 'aw_glow_r'))):
        x, z = cx + dx, cz - 0.16
        m.cyl(0.065, 0.1, at=(x, f - 0.12, z), rot=(90, 0, 0), mat='aw_rust', seg=12)    # a coupling
        m.cyl(0.035, 0.02, at=(x, f - 0.175, z), rot=(90, 0, 0), mat='aw_dark', seg=10)
        m.box((0.04, 0.01, 0.025), at=(x, f - 0.085, z + 0.11), mat=mat)
        m.ring(0.03, 0.006, at=(x, f - 0.14, z - 0.13), rot=(90, 0, 0), mat='aw_rust', seg=10, tseg=4)
        m.cyl(0.04, 0.04, at=(x, f - 0.14, z - 0.2), rot=(90, 0, 0), mat='aw_steel2', seg=10)
    for k, mat in enumerate(('aw_glow_c', 'aw_glow_a', 'aw_glow_r')):
        m.box((0.035, 0.01, 0.02), at=(cx - 0.06 + k * 0.06, f - 0.092, cz + 0.02), mat=mat)
    hazard(m, 0.3, 0.075, (-0.4, f - 0.002, z0 + 0.12))
    grille(m, (0.48, f, z0 + 0.14), w=0.26, h=0.16, n=5)


def security(m, z0=Z0):
    """The security station: the lock and its cameras on screen, a heavy lever, a keypad, a fingerprint plate."""
    f, top = housing(m, 1.3, 1.4, z0, header='header2')
    screen(m, 'lock', 0.5, 0.31, (-0.08, f, z0 + 0.88))
    status(m, (0.33, f, z0 + 0.76))
    slab(m, 0.4, 0.38, 0.07, (-0.22, f, z0 + 0.4), c=0.06, mat='aw_steel2')            # the lever
    m.cyl(0.05, 0.08, at=(-0.26, f - 0.1, z0 + 0.42), rot=(90, 0, 0), mat='aw_rust', seg=10)
    m.push(T(-0.26, f - 0.12, z0 + 0.42) @ R(0, -35, 0))
    m.box((0.24, 0.06, 0.06), at=(0.12, 0, 0), mat='aw_steel', bevel=0.015)
    m.box((0.08, 0.07, 0.07), at=(0.26, 0, 0), mat='aw_cable_y', bevel=0.015)
    m.pop()
    art(m, 'stencil', 0.24, 0.06, at=(-0.22, f - 0.072, z0 + 0.27))
    slab(m, 0.3, 0.3, 0.05, (0.1, f, z0 + 0.42), c=0.05, mat='aw_dark')
    art(m, 'keypad', 0.26, 0.26, at=(0.1, f - 0.052, z0 + 0.42), mat='aw_lit')
    slab(m, 0.16, 0.24, 0.06, (0.4, f, z0 + 0.44), c=0.04, mat='aw_steel2')
    art(m, 'finger', 0.11, 0.15, at=(0.4, f - 0.062, z0 + 0.45), mat='aw_lit')
    grille(m, (0.28, f, z0 + 0.13), w=0.4, h=0.14)
    hazard(m, 0.26, 0.065, (-0.22, f - 0.002, z0 + 0.13))


def _handset(m, x, f, z):
    """The handset in its cradle, and its coiled cord down into the box below."""
    slab(m, 0.24, 0.66, 0.08, (x, f, z), c=0.06, mat='aw_steel2')
    m.box((0.1, 0.1, 0.46), at=(x, f - 0.13, z), mat='aw_steel', bevel=0.03)
    for dz in (-0.25, 0.25):
        m.box((0.14, 0.12, 0.12), at=(x, f - 0.14, z + dz), mat='aw_steel', bevel=0.03)
    art(m, 'emblem', 0.07, 0.07, at=(x, f - 0.182, z + 0.08))
    pts = [(x + 0.04 * math.cos(k * 1.3), f - 0.13 + 0.04 * math.sin(k * 1.3), z - 0.33 - k * 0.022) for k in range(18)]
    m.tube(pts + [(x + 0.06, f - 0.1, z - 0.8), (x + 0.2, f - 0.06, z - 0.82)], 0.012, mat='aw_cable', seg=5)


def message(m, z0=Z0):
    """The message terminal: the leader's broadcast on a wide screen, a telephone handset on its cord to the left, a
    speaker, the buttons to answer with, a cage lamp each side."""
    f, top = housing(m, 1.5, 1.5, z0, header='header2')
    _handset(m, -0.38, f, z0 + 0.86)
    cage_lamp(m, (-0.38, f - 0.08, z0 + 1.3), length=0.2)
    screen(m, 'leader', 0.56, 0.39, (0.08, f, z0 + 0.86))
    status(m, (0.55, f, z0 + 0.96), legend=False)
    for k in range(4):
        m.box((0.03, 0.01, 0.12), at=(0.5 + (k % 2) * 0.08, f - 0.005, z0 + 0.68 - (k // 2) * 0.16), mat='aw_dark')
    for k, (x, wd) in enumerate(((-0.16, 0.12), (0.08, 0.3), (0.32, 0.12), (0.5, 0.12))):
        slab(m, wd + 0.04, 0.14, 0.05, (x, f, z0 + 0.4), c=0.03, mat='aw_steel2')
        if wd > 0.2:
            art(m, 'button', wd, wd / 4, at=(x, f - 0.052, z0 + 0.4), mat='aw_lit')
        else:
            m.box((wd * 0.5, 0.01, 0.05), at=(x, f - 0.055, z0 + 0.4), mat=('aw_glow_c', 'aw_glow_c', 'aw_glow_a')[k % 3])
    vent(m, (0.08, f, z0 + 0.16), w=0.22, h=0.1, n=4)
    grille(m, (0.48, f, z0 + 0.14), w=0.26, h=0.14, n=5)
    hazard(m, 0.28, 0.07, (-0.2, f - 0.002, z0 + 0.14))


def light(m, z=2.75):
    """The bunker light: a riveted housing held out from the wall on a bracket, a broad cyan lens underneath behind
    bars, an amber lamp at one end, its words and lights on the front; cables over the bracket into it."""
    slab(m, 0.36, 0.5, 0.08, (-0.55, 0, z + 0.3), c=0.06, mat='aw_steel2')               # the wall plate
    bolts(m, [(-0.55 + sx * 0.12, z + 0.3 + sz * 0.18) for sx in (-1, 1) for sz in (-1, 1)], y=-0.08)
    m.push(T(-0.55, -0.08, z + 0.42) @ R(0, -24, 0))                                      # the arm
    m.box((0.9, 0.16, 0.12), at=(0.42, -0.1, 0), mat='aw_steel', bevel=0.03)
    art(m, 'hazard', 0.6, 0.08, at=(0.42, -0.182, 0))
    m.pop()
    y = -0.62
    slab(m, 1.3, 0.34, 0.5, (0.1, y + 0.25, z), c=0.08, mat='aw_steel')                  # the housing
    m.box((1.36, 0.56, 0.06), at=(0.1, y, z - 0.18), mat='aw_steel2', bevel=0.02)
    m.box((1.1, 0.4, 0.03), at=(0.1, y, z - 0.215), mat='aw_glow_c')
    for k in range(5):
        m.box((0.04, 0.46, 0.04), at=(-0.4 + k * 0.25, y, z - 0.24), mat='aw_rust')
    for s in (-1, 1):
        for k in range(3):
            m.box((0.012, 0.03, 0.12), at=(0.1 + s * 0.66, y - 0.06 + k * 0.06, z - 0.04), mat='aw_glow_c')
    cage_lamp(m, (0.55, y - 0.27, z + 0.05), length=0.22)
    art(m, 'header1', 0.6, 0.1125, at=(-0.05, y - 0.253, z + 0.06))
    for k, mat in enumerate(('aw_glow_c', 'aw_glow_a', 'aw_glow_r')):
        m.box((0.035, 0.01, 0.035), at=(0.32, y - 0.255, z + 0.1 - k * 0.06), mat=mat)
    for k, mat in enumerate(('aw_cable', 'aw_cable_r', 'aw_cable_y')):
        m.tube([(-0.6 + k * 0.04, -0.1, z + 0.55), (-0.3 + k * 0.04, -0.3, z + 0.48), (-0.2 + k * 0.04, -0.45, z + 0.22)],
               0.016, mat=mat, seg=6)


def lever():
    """The emergency release (the Carbon House's Staff Egress, 5 Dec): a red lever on a hub, standing up out of a
    hazard-striped plate on the wall, a red lamp over it and a stencil under it. The lever is a part of its own,
    turning on its hub: pulled, it swings out and down (meta "parts")."""
    m = Mesh('aw_lever')
    z = 1.35                                                                       # the hub, at shoulder height
    slab(m, 0.56, 0.84, 0.08, (0, 0, z), c=0.05, mat='aw_steel2')
    hazard(m, 0.5, 0.09, (0, -0.082, z - 0.35))
    art(m, 'stencil', 0.3, 0.075, at=(0, -0.082, z - 0.22))
    m.ball(0.035, at=(0.2, -0.1, z + 0.33), mat='aw_glow_r', seg=8)
    m.cyl(0.075, 0.07, at=(0, -0.115, z), rot=(0, 90, 0), mat='aw_rust', seg=12)     # the hub, across the lever
    for s in (-1, 1):
        m.box((0.03, 0.06, 0.16), at=(s * 0.06, -0.11, z), mat='aw_steel')         # its cheeks
    g = Mesh('lever')
    g.box((0.045, 0.045, 0.36), at=(0, -0.115, z + 0.18), mat='aw_steel', bevel=0.01)
    g.box((0.17, 0.065, 0.065), at=(0, -0.115, z + 0.39), mat='aw_cable_r', bevel=0.02)   # the grip
    return dict(objects=[m.to_object(), g.to_object(origin=(0, -0.115, z))],
                meta=dict(type='prop', name='Emergency Release', mount='wall', solid=(0.6, 0.9, 0.3), blocks=False,
                          time=0.5, parts={'lever': dict(rot_axis=(1, 0, 0), rot_deg=140)}))


def _mounted(name, title, draw, **more):
    def make():
        m = Mesh(name)
        draw(m)
        return dict(objects=[m.to_object()], meta=dict(type='prop', name=title, mount='wall', **more))
    return make


PROPS = {'aw_scanner': _mounted('aw_scanner', 'Wall Scanner', scanner), 'aw_crt': _mounted('aw_crt', 'CRT Wall Screen', crt),
         'aw_port': _mounted('aw_port', 'Access Port', port), 'aw_security': _mounted('aw_security', 'Security Station', security),
         'aw_lever': lever,
         'aw_message': _mounted('aw_message', 'Message Terminal', message), 'aw_light': _mounted('aw_light', 'Bunker Light', light, light=LAMP((0.1, -0.62, 2.45), (0.55, 1.0, 0.95), 1.2, 7.0))}
