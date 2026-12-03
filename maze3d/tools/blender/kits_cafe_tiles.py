"""kits_cafe_tiles.py - the Exalted Cup's walls, floors and ceilings (kit `cafe`; materials and shapes in cafe_parts.py).

From Marco's tile sheet: ivory tiles above a teal glazed dado and a cherry band; a cup laid into teal tiles; a cherry and
ivory checkerboard floor; ivory ceiling panels in a teal grid, a vent, and a ring of neon on cables. The plain wall is
the room's area of rest (about 900 triangles); the feature walls each carry one picture (the cup mural, the posters, the
menu, the slogan) and never more, so a room of them is busy only where it means to be."""
import math, random
from mz import Mesh
from tiles import C, H, cable
from cafe_parts import art, block

DADO = 1.02                       # the top of the teal tiles; the cherry band sits on it


def _wall(m, band='cf_red'):
    """Every Exalted Cup wall: grout behind, teal glazed tiles to the dado, a cherry band, ivory tiles above, a cornice."""
    m.box((C, 0.3, H), at=(0, 0.15, H / 2), mat='cf_cream2')
    m.box((C, 0.06, 0.12), at=(0, -0.03, 0.06), mat='cf_teal2')                                    # the kick
    for i in range(8):
        for j in range(3):
            m.box((0.49, 0.02, 0.29), at=(-1.75 + i * 0.5, -0.01, 0.27 + j * 0.3), mat='cf_teal')
    m.box((C, 0.06, 0.12), at=(0, -0.03, DADO + 0.06), mat=band, bevel=0.015)
    for i in range(8):
        for j in range(5):
            m.box((0.49, 0.014, 0.49), at=(-1.75 + i * 0.5, -0.007, DADO + 0.375 + j * 0.5), mat='cf_cream')
    m.box((C, 0.1, 0.16), at=(0, -0.05, H - 0.08), mat='cf_cream', bevel=0.02)                     # the cornice, stepped
    m.box((C, 0.07, 0.04), at=(0, -0.1, H - 0.2), mat='cf_red')


def wall_cf_tile():
    m = Mesh('wall')
    _wall(m)
    return m


def wall_cf_cup():
    """The cup laid into teal tiles, framed, with a neon bar either side and a ledge of cups under it."""
    m = Mesh('wall')
    _wall(m)
    m.box((1.84, 0.08, 1.84), at=(0, -0.04, 2.3), mat='cf_cream', bevel=0.04)
    m.box((1.7, 0.02, 1.7), at=(0, -0.085, 2.3), mat='cf_red')
    art(m, 'tile_cup', 1.6, 1.6, at=(0, -0.1, 2.3))
    for s in (-1, 1):                                    # Marco's wall sconces: a tube of light in a steel case
        block(m, 0.18, 0.14, 0.9, 0.04, at=(s * 1.45, -0.07, 1.85), mat='cf_steel')
        m.box((0.07, 0.02, 0.76), at=(s * 1.45, -0.145, 2.3), mat='cf_glow_c')
    m.box((1.6, 0.22, 0.05), at=(0, -0.11, 1.33), mat='cf_cream', bevel=0.012)
    for k in range(4):
        m.cyl(0.045, 0.09, at=(-0.45 + k * 0.3, -0.12, 1.4), mat='cf_cream' if k % 2 else 'cf_red', seg=10)
    return m


def wall_cf_posters():
    """Two posters in steel frames under a cherry rail: the Exalted Cup, and Sleep Is for the Weak."""
    m = Mesh('wall')
    _wall(m)
    for x, pic in ((-0.95, 'poster_cup'), (0.95, 'poster_sleep')):
        block(m, 1.06, 1.42, 0.06, 0.06, at=(x, 0, 2.31), mat='cf_steel', rot=(90, 0, 0))
        art(m, pic, 0.96, 1.28, at=(x, -0.065, 2.31))
    m.box((3.6, 0.05, 0.05), at=(0, -0.05, 3.2), mat='cf_red')
    return m


def wall_cf_menu():
    """The menu board: a lit screen in a chunky teal bezel, held off the wall on two arms, an amber bar under it."""
    m = Mesh('wall')
    _wall(m)
    for s in (-1, 1):
        m.box((0.1, 0.24, 0.1), at=(s * 0.8, -0.12, 2.5), mat='cf_steel')
    block(m, 2.5, 1.5, 0.16, 0.1, at=(0, -0.24, 2.5), mat='cf_teal2', rot=(90, 0, 0))
    art(m, 'menu', 2.24, 1.28, at=(0, -0.405, 2.5), mat='cf_lit')
    m.box((1.6, 0.06, 0.05), at=(0, -0.36, 1.68), mat='cf_glow_a')
    art(m, 'brand', 1.2, 0.3, at=(0, -0.016, 1.34))
    return m


def wall_cf_slogan():
    """A slogan banner along the top, two pennants under it, hazard stripes for the band."""
    m = Mesh('wall')
    _wall(m, band='cf_cream')
    for k in range(12):                                  # the stripes as twelve short cards, so they keep their slope
        art(m, 'hazard', 0.33, 0.11, at=(-1.815 + k * 0.33, -0.064, DADO + 0.06))
    art(m, 'slogan', 3.4, 0.68, at=(0, -0.06, 3.2))
    for s in (-1, 1):
        m.cyl(0.015, 0.7, at=(s * 1.1, -0.1, 2.72), rot=(0, 90, 0), mat='cf_steel', seg=6)
        art(m, 'wake', 0.5, 1.0, at=(s * 1.1, -0.1, 2.2))
    return m


# ---------------------------------------------------------------- floors (top at z=0)
def _fl(m):
    m.box((C, C, 0.2), at=(0, 0, -0.106), mat='cf_dark')     # its top 6 mm under the tiles: nothing from below shows in the joints


def _checks(m, skip=lambda x, y: False, rnd=None):
    for i in range(8):
        for j in range(8):
            x, y = -1.75 + i * 0.5, -1.75 + j * 0.5
            if skip(x, y):
                continue
            mat = 'cf_tile_r' if (i + j) % 2 else 'cf_tile_c'
            if rnd and rnd.random() < 0.06:
                mat = 'cf_cream2'                        # a replaced tile that never matched
            m.box((0.49, 0.49, 0.03), at=(x, y, -0.015), mat=mat)


def floor_cf_check():
    m = Mesh('floor')
    _fl(m)
    _checks(m)
    return m


def floor_cf_check2(seed=4):
    """The checkerboard, worn: odd tiles replaced, and a drain grate where four were."""
    m = Mesh('floor')
    _fl(m)
    _checks(m, skip=lambda x, y: abs(x - 1.0) < 0.3 and abs(y + 1.0) < 0.3, rnd=random.Random(seed))
    m.box((0.98, 0.98, 0.02), at=(1.0, -1.0, -0.06), mat='cf_dark')
    for s in (-1, 1):                                    # the grate's frame, and its bars over the dark
        m.box((1.0, 0.07, 0.03), at=(1.0, -1.0 + s * 0.465, -0.015), mat='cf_steel')
        m.box((0.07, 0.86, 0.03), at=(1.0 + s * 0.465, -1.0, -0.015), mat='cf_steel')
    for k in range(7):
        m.box((0.05, 0.86, 0.03), at=(0.64 + k * 0.12, -1.0, -0.018), mat='cf_steel')
    return m


def floor_cf_medallion():
    """The brand let into the floor: the medallion, with ivory round it and the checks beyond."""
    m = Mesh('floor')
    _fl(m)
    _checks(m, skip=lambda x, y: x * x + y * y < 1.45 ** 2)
    m.cyl(1.5, 0.03, at=(0, 0, -0.015), mat='cf_tile_c', seg=24, smooth=False)
    art(m, 'medallion', 2.6, 2.6, at=(0, 0, 0.002), rot=(-90, 0, 0), disc=24)
    return m


def floor_cf_band():
    """Ivory tiles with a teal way-finding band and cherry pinstripes: for a counter's approach, laid by hand."""
    m = Mesh('floor')
    _fl(m)
    for i in range(4):
        for j in range(4):
            m.box((0.985, 0.985, 0.03), at=(-1.5 + i, -1.5 + j, -0.015), mat='cf_tile_c')
    m.box((C, 0.6, 0.004), at=(0, 0, 0.002), mat='cf_teal')
    for s in (-1, 1):
        m.box((C, 0.05, 0.004), at=(0, s * 0.4, 0.002), mat='cf_tile_r')
    return m


# ---------------------------------------------------------------- ceilings (underside at z=0)
def _ceil(m, gone=()):
    m.box((C, C, 0.2), at=(0, 0, 0.5), mat='cf_dark')
    for i in range(4):
        for j in range(4):
            if (i, j) not in gone:
                m.box((0.94, 0.94, 0.04), at=(-1.5 + i, -1.5 + j, 0.06), mat='cf_cream2')         # putty: a cream ceiling glares
    for k in range(5):
        m.box((0.06, C, 0.05), at=(-2 + k, 0, 0.03), mat='cf_teal2')
        m.box((C, 0.06, 0.05), at=(0, -2 + k, 0.03), mat='cf_teal2')


def ceil_cf_grid():
    m = Mesh('ceil')
    _ceil(m)
    return m


def ceil_cf_vent():
    """Four panels out for a square vent: a steel frame and louvres over the dark."""
    m = Mesh('ceil')
    _ceil(m, gone={(1, 1), (1, 2), (2, 1), (2, 2)})
    m.box((1.8, 1.8, 0.01), at=(0, 0, -0.005), mat='cf_dark')                                       # hangs below the grid
    for s in (-1, 1):
        m.box((1.96, 0.1, 0.06), at=(0, s * 0.93, -0.03), mat='cf_steel', bevel=0.01)
        m.box((0.1, 1.76, 0.06), at=(s * 0.93, 0, -0.03), mat='cf_steel', bevel=0.01)
    for k in range(9):
        m.box((1.76, 0.05, 0.1), at=(0, -0.8 + k * 0.2, -0.04), rot=(30, 0, 0), mat='cf_steel')
    return m


def ceil_cf_ring():
    """The lamp: a steel hoop hung on three cables with a ring of magenta neon under it (Marco's ring light)."""
    m = Mesh('ceil')
    _ceil(m)
    m.ring(1.05, 0.07, at=(0, 0, -0.85), mat='cf_steel', seg=28, tseg=6)
    m.ring(1.05, 0.035, at=(0, 0, -0.93), mat='cf_glow_p', seg=28, tseg=5)
    m.ring(0.9, 0.03, at=(0, 0, -0.86), mat='cf_glow_a', seg=24, tseg=5)
    for k in range(3):
        a = k * 2.0944
        x, y = 1.05 * math.cos(a), 1.05 * math.sin(a)
        m.cyl(0.012, 0.8, at=(x, y, -0.42), mat='cf_dark', seg=5)
    m.cyl(0.18, 0.06, at=(0, 0, 0.0), mat='cf_steel', seg=12)
    return m


TILES = {'wall_cf_tile': wall_cf_tile, 'wall_cf_cup': wall_cf_cup, 'wall_cf_posters': wall_cf_posters,
         'wall_cf_menu': wall_cf_menu, 'wall_cf_slogan': wall_cf_slogan,
         'floor_cf_check': floor_cf_check, 'floor_cf_check2': floor_cf_check2, 'floor_cf_medallion': floor_cf_medallion,
         'floor_cf_band': floor_cf_band, 'ceil_cf_grid': ceil_cf_grid, 'ceil_cf_vent': ceil_cf_vent, 'ceil_cf_ring': ceil_cf_ring}
META = {'ceil_cf_ring': dict(light=dict(color=[1.0, 0.8, 0.7], energy=1.8, range=10, at=[0, -0.9, 0]))}
