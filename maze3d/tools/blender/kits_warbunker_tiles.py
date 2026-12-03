"""kits_warbunker_tiles.py - the War Bunker's walls, floors and ceilings (kit `warbunker`; see warbunker_parts.py).

Marco's sheet has the machines and no surfaces, so these are made in their vocabulary: rusted plate in riveted
steel frames over a hazard-striped kick, pipes in clamps, stencils and warnings; walls that carry one of his machines
(the scanner, the CRT, the port, the security station, the message terminal, the bunker light), so the rooms have them
where the level has walls; rusted diamond plate, a grating over pipes, a deck hatch; plated ceilings on riveted
beams, a duct, and a fitting of two cyan tubes for the lamp."""
import math
from mz import Mesh, T, R
from tiles import C, H
from warbunker_parts import art, slab, bolts, tube_lamp, hazard
import kits_warbunker_props as machines


def _plates(m, mid=True):
    """The plain wall: rusted plates in two rows between riveted posts, a beam along the top, a hazard-striped kick."""
    m.box((C, 0.3, H), at=(0, 0.15, H / 2), mat='aw_steel2')
    for x in (-1.0, 1.0):
        slab(m, 1.9, 1.6, 0.04, (x, 0, 1.2), c=0.08, mat='aw_steel')
        slab(m, 1.9, 1.62, 0.04, (x, 0, 2.86), c=0.08, mat='aw_steel')
    m.box((C, 0.08, 0.1), at=(0, -0.04, 2.03), mat='aw_rust', bevel=0.02)
    for x in ((-2.0, 0.0, 2.0) if mid else (-2.0, 2.0)):
        m.box((0.2, 0.1, H), at=(x, -0.05, H / 2), mat='aw_steel2')
        for k in range(9):
            m.box((0.035, 0.03, 0.035), at=(x + (0.06 if x < 2 else -0.06), -0.11, 0.3 + k * 0.42), mat='aw_rust')
    m.box((C, 0.14, 0.26), at=(0, -0.07, H - 0.13), mat='aw_steel2')
    m.box((C, 0.06, 0.36), at=(0, -0.03, 0.18), mat='aw_dark')
    for k in range(4):
        hazard(m, 0.96, 0.24, (-1.5 + k, -0.062, 0.18))


def wall_aw_plate():
    m = Mesh('wall')
    _plates(m)
    return m


def wall_aw_pipes():
    """Plate with three pipes along it in clamps, and a valve on a riser."""
    m = Mesh('wall')
    _plates(m)
    for k, (z, r) in enumerate(((2.55, 0.07), (2.75, 0.05), (2.95, 0.08))):
        m.cyl(r, C, at=(0, -0.22, z), rot=(0, 90, 0), mat='aw_rust', seg=10)
    for x in (-1.5, -0.5, 0.5, 1.5):
        m.box((0.08, 0.2, 0.6), at=(x, -0.18, 2.75), mat='aw_steel2', bevel=0.02)
    m.cyl(0.05, 1.2, at=(1.2, -0.22, 1.95), mat='aw_rust', seg=10)
    m.ring(0.16, 0.02, at=(1.2, -0.34, 1.6), rot=(90, 0, 0), mat='aw_cable_r', seg=16, tseg=5)
    for a in (0, 60, 120):
        m.box((0.3, 0.02, 0.025), at=(1.2, -0.34, 1.6), rot=(0, a, 0), mat='aw_cable_r')
    m.cyl(0.04, 0.12, at=(1.2, -0.28, 1.6), rot=(90, 0, 0), mat='aw_steel2', seg=8)
    return m


def wall_aw_stencil():
    """Plate stencilled with the sector's name, the emblem and a warning."""
    m = Mesh('wall')
    _plates(m)
    art(m, 'stencil', 1.6, 0.4, at=(0.6, -0.042, 2.5))
    art(m, 'emblem', 0.64, 0.64, at=(-1.05, -0.042, 2.6))
    art(m, 'warn', 0.42, 0.42, at=(1.0, -0.042, 1.3))
    return m


def _machine(draw, **more):
    """A wall carrying one of the machines, in the middle (no post there)."""
    def make():
        m = Mesh('wall')
        _plates(m, mid=False)
        draw(m, **more)
        return m
    return make


def _fl(m):
    m.box((C, C, 0.2), at=(0, 0, -0.106), mat='aw_steel2')


def _deck(m, gone=()):
    for i in (-1, 1):
        for j in (-1, 1):
            if (i, j) not in gone:
                art(m, 'deck', 1.97, 1.97, at=(i, j, 0.002), rot=(-90, 0, 0))
    m.box((C, 0.05, 0.01), at=(0, 0, 0.004), mat='aw_dark')
    m.box((0.05, C, 0.01), at=(0, 0, 0.004), mat='aw_dark')


def floor_aw_deck():
    m = Mesh('floor')
    _fl(m)
    _deck(m)
    return m


def floor_aw_grate():
    """A grating over a sump: pipes under it, the bars on two beams, a frame."""
    m = Mesh('floor')
    m.box((C, C, 0.2), at=(0, 0, -0.5), mat='aw_rust')
    for x in (-0.9, 0.7):
        m.cyl(0.12, C, at=(x, 0, -0.28), rot=(90, 0, 0), mat='aw_steel2', seg=10)
    for s in (-1, 1):
        m.box((C, 0.2, 0.4), at=(0, s * 1.9, -0.2), mat='aw_steel2')
        m.box((0.2, C, 0.4), at=(s * 1.9, 0, -0.2), mat='aw_steel2')
        m.box((0.12, C - 0.4, 0.1), at=(s * 0.9, 0, -0.07), mat='aw_steel2')
    for k in range(18):
        m.box((0.035, C - 0.4, 0.04), at=(-1.7 + k * 0.2, 0, -0.02), mat='aw_steel')
    return m


def floor_aw_hatch():
    """Diamond plate with a round hatch let into it: a rim, a wheel, hazard paint round it."""
    m = Mesh('floor')
    _fl(m)
    _deck(m)
    m.cyl(0.7, 0.02, at=(0, 0, 0.006), mat='aw_dark', seg=20)
    m.ring(0.62, 0.05, at=(0, 0, 0.03), mat='aw_rust', seg=24, tseg=6)
    m.cyl(0.55, 0.03, at=(0, 0, 0.02), mat='aw_steel', seg=20)
    m.ring(0.22, 0.025, at=(0, 0, 0.09), mat='aw_cable_y', seg=16, tseg=5)
    for a in (0, 60, 120):
        m.box((0.44, 0.03, 0.025), at=(0, 0, 0.09), rot=(0, 0, a), mat='aw_cable_y')
    m.cyl(0.05, 0.08, at=(0, 0, 0.06), mat='aw_steel2', seg=8)
    return m


def _ceil(m):
    """Plated ceiling on two riveted beams."""
    m.box((C, C, 0.2), at=(0, 0, 0.5), mat='aw_steel2')
    for i in (-1, 1):
        for j in (-1, 1):
            m.box((1.94, 1.94, 0.04), at=(i, j, 0.04), mat='aw_steel', bevel=0.02)
    for x in (-1.0, 1.0):
        m.box((0.24, C, 0.06), at=(x, 0, -0.03), mat='aw_steel2')
        m.box((0.06, C, 0.24), at=(x, 0, -0.12), mat='aw_steel2')
        m.box((0.24, C, 0.06), at=(x, 0, -0.21), mat='aw_steel2')
        for k in range(8):
            m.box((0.03, 0.03, 0.03), at=(x + 0.08, -1.75 + k * 0.5, -0.255), mat='aw_rust')


def ceil_aw_plate():
    m = Mesh('ceil')
    _ceil(m)
    return m


def ceil_aw_duct():
    """A rusted duct across the ceiling, banded, with a louvred vent in it."""
    m = Mesh('ceil')
    _ceil(m)
    m.box((0.7, C, 0.5), at=(0, 0, -0.25), mat='aw_rust', bevel=0.04)
    for y in (-1.5, -0.5, 0.5, 1.5):
        m.box((0.74, 0.06, 0.54), at=(0, y, -0.25), mat='aw_steel2')
    for k in range(5):
        m.box((0.5, 0.04, 0.01), at=(0, 0.8 + k * 0.08, -0.505), mat='aw_dark')
    return m


def ceil_aw_light():
    """The lamp: a riveted fitting hung between the beams, two cyan tubes under it in clamps."""
    m = Mesh('ceil')
    _ceil(m)
    m.box((0.3, 1.9, 0.14), at=(0, 0, -0.07), mat='aw_steel2', bevel=0.03)
    m.box((0.4, 1.7, 0.06), at=(0, 0, -0.17), mat='aw_steel', bevel=0.02)
    m.push(R(0, 0, 90))
    for x in (-0.1, 0.1):
        tube_lamp(m, (0, x, -0.26), 1.5, 0.06)
    m.pop()
    return m


TILES = {'wall_aw_plate': wall_aw_plate, 'wall_aw_pipes': wall_aw_pipes, 'wall_aw_stencil': wall_aw_stencil,
         'wall_aw_scanner': _machine(machines.scanner), 'wall_aw_crt': _machine(machines.crt),
         'wall_aw_port': _machine(machines.port), 'wall_aw_security': _machine(machines.security),
         'wall_aw_message': _machine(machines.message), 'wall_aw_lamp': _machine(machines.light),
         'floor_aw_deck': floor_aw_deck, 'floor_aw_grate': floor_aw_grate, 'floor_aw_hatch': floor_aw_hatch,
         'ceil_aw_plate': ceil_aw_plate, 'ceil_aw_duct': ceil_aw_duct, 'ceil_aw_light': ceil_aw_light}
META = {'ceil_aw_light': dict(light=dict(color=[0.75, 0.95, 1.0], energy=2.4, range=10, at=[0, -0.45, 0])),
        'wall_aw_lamp': dict(light=dict(color=[0.55, 1.0, 0.95], energy=1.2, range=7, at=[0.1, 2.45, 0.62]))}
