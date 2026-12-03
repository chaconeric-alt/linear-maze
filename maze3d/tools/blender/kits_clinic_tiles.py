"""kits_clinic_tiles.py - the Age of War Clinic's walls, floors and ceilings (kit `clinic`; see clinic_parts.py).

Marco's six swatches made into tiles: ivory ceramic with a sage band; a modular service panel (a coral stripe that
steps up, a service channel with cyan lights); an ivory and sage checkerboard; studded graphite rubber with a sage
way-finding band; a speckled acoustic grid; a vented service panel with a cyan strip. The lamp is his octagonal
ceiling light. The rubber and the acoustic panels are pictures on flat cards (clinic_art.py), not modelled studs."""
from mz import Mesh, T, R
from tiles import C, H
from cafe_parts import block
from clinic_parts import art

ROW = (H - 0.12) / 8                     # eight courses of tile above the kick


def _tiles(m, band=(2, 3)):
    """Ivory ceramic tiles over grout, a sage band two courses deep, a graphite kick, a sage cap."""
    m.box((C, 0.3, H), at=(0, 0.15, H / 2), mat='md_ivory2')
    m.box((C, 0.05, 0.12), at=(0, -0.025, 0.06), mat='md_graphite')
    for i in range(8):
        for j in range(8):
            m.box((0.49, 0.014, ROW - 0.01), at=(-1.75 + i * 0.5, -0.007, 0.12 + (j + 0.5) * ROW), mat='md_sage' if j in band else 'md_ivory')
    m.box((C, 0.05, 0.06), at=(0, -0.025, H - 0.03), mat='md_sage2')


def sconce(m, at):
    """Marco's cyan wall sconce: a sage back plate, an ivory hood with a coral cheek, a tube of cyan light, a steel tip."""
    x, y, z = at
    m.box((0.16, 0.04, 0.5), at=(x, y - 0.02, z), mat='md_sage2', bevel=0.01)
    block(m, 0.2, 0.18, 0.2, 0.05, at=(x, y - 0.12, z + 0.12), mat='md_ivory')
    m.box((0.06, 0.12, 0.16), at=(x - 0.1, y - 0.11, z + 0.08), mat='md_coral')
    m.cyl(0.045, 0.34, at=(x, y - 0.14, z - 0.06), mat='md_glow_c', seg=10)
    m.cyl(0.03, 0.06, at=(x, y - 0.14, z - 0.26), mat='md_steel', seg=8, r2=0.01)


def wall_md_tile():
    m = Mesh('wall')
    _tiles(m)
    return m


def wall_md_panel():
    """The modular service panel: big ivory panels, a coral stripe stepping up along the top, a graphite service
    channel across the middle with vents, two sage boxes and three cyan lights."""
    m = Mesh('wall')
    m.box((C, 0.3, H), at=(0, 0.15, H / 2), mat='md_ivory2')
    m.box((C, 0.05, 0.12), at=(0, -0.025, 0.06), mat='md_graphite')
    for x in (-1.0, 1.0):
        m.box((1.97, 0.03, 1.5), at=(x, -0.015, 0.9), mat='md_ivory', bevel=0.01)
        m.box((1.97, 0.03, 1.66), at=(x, -0.015, 3.06), mat='md_ivory', bevel=0.01)
    m.box((C, 0.06, 0.4), at=(0, -0.03, 1.9), mat='md_graphite')
    for k in range(5):
        m.box((0.7, 0.012, 0.03), at=(-1.4, -0.065, 1.78 + k * 0.06), mat='md_ivory2')
    for x in (0.0, 0.5):
        m.box((0.4, 0.1, 0.26), at=(x - 0.4, -0.08, 1.9), mat='md_sage', bevel=0.02)
    for k in range(3):
        m.box((0.05, 0.02, 0.22), at=(1.0 + k * 0.12, -0.065, 1.9), mat='md_glow_c')
    for q in (((-2.0, 3.34), (0.1, 3.34), (0.1, 3.56), (-2.0, 3.56)),                                # the stripe, stepping up
              ((0.1, 3.34), (0.5, 3.58), (0.5, 3.8), (0.1, 3.56)), ((0.5, 3.58), (2.0, 3.58), (2.0, 3.8), (0.5, 3.8))):
        m.prism(q, 0.008, at=(0, -0.03, 0), rot=(90, 0, 0), mat='md_coral')
    return m


def wall_md_cross():
    """The tiled wall with the ward's sign (MANDATORY WELLNESS) between two cyan sconces."""
    m = Mesh('wall')
    _tiles(m)
    m.box((1.72, 0.05, 0.9), at=(0, -0.025, 2.75), mat='md_sage2', bevel=0.01)
    art(m, 'sign', 1.6, 0.8, at=(0, -0.053, 2.75))
    for x in (-1.35, 1.35):
        sconce(m, (x, 0, 2.6))
    return m


# ---------------------------------------------------------------- floors (top at z=0)
def _fl(m):
    m.box((C, C, 0.2), at=(0, 0, -0.106), mat='md_graphite')


def floor_md_check():
    m = Mesh('floor')
    _fl(m)
    for i in range(8):
        for j in range(8):
            m.box((0.49, 0.49, 0.03), at=(-1.75 + i * 0.5, -1.75 + j * 0.5, -0.015), mat='md_sage' if (i + j) % 2 else 'md_ivory')
    return m


def _rubber(m):
    """Sixteen metre-square cards of the studded picture: at two metres a card, the studs looked twice Marco's size."""
    m.box((C, C, 0.03), at=(0, 0, -0.015), mat='md_graphite')
    for i in range(4):
        for j in range(4):
            art(m, 'studs', 0.997, 0.997, at=(-1.5 + i, -1.5 + j, 0.002), rot=(-90, 0, 0))


def floor_md_rubber():
    """Studded rubber with a sage way-finding band edged in graphite: theatres and service corridors."""
    m = Mesh('floor')
    _fl(m)
    _rubber(m)
    m.box((C, 0.44, 0.008), at=(0, 0, 0.008), mat='md_sage')
    for s in (-1, 1):
        m.box((C, 0.04, 0.008), at=(0, s * 0.26, 0.008), mat='md_sage2')
    return m


def floor_md_rubber2():
    m = Mesh('floor')
    _fl(m)
    _rubber(m)
    return m


# ---------------------------------------------------------------- ceilings (underside at z=0)
def _grid(m, gone=()):
    """Nine acoustic panels (the speckled picture) in an ivory T-bar grid."""
    m.box((C, C, 0.2), at=(0, 0, 0.5), mat='md_graphite')
    s = C / 3
    for i in range(3):
        for j in range(3):
            if (i, j) not in gone:
                art(m, 'acoustic', s - 0.05, s - 0.05, at=(-s + i * s, -s + j * s, 0.06), rot=(90, 0, 0))
    for k in range(4):
        m.box((0.05, C, 0.04), at=(-2 + k * s, 0, 0.04), mat='md_ivory2')
        m.box((C, 0.05, 0.04), at=(0, -2 + k * s, 0.04), mat='md_ivory2')


def ceil_md_acoustic():
    m = Mesh('ceil')
    _grid(m)
    return m


def ceil_md_vent():
    """The vented service panel: ivory plates, a louvred vent, a strip of cyan light."""
    m = Mesh('ceil')
    m.box((C, C, 0.2), at=(0, 0, 0.5), mat='md_graphite')
    for y in (-1.33, 0.0, 1.33):
        m.box((C - 0.04, 1.29, 0.04), at=(0, y, 0.06), mat='md_ivory')
    for k in range(4):
        m.box((1.4, 0.06, 0.02), at=(0, -1.6 + k * 0.14, 0.035), mat='md_graphite')
    m.box((2.2, 0.16, 0.02), at=(0, 0, 0.035), mat='md_glow_c')
    m.box((2.3, 0.22, 0.02), at=(0, 0, 0.042), mat='md_graphite')
    for k in range(3):
        m.box((0.9, 0.06, 0.02), at=(0.9, 1.2 + k * 0.14, 0.035), mat='md_graphite')
    return m


def ceil_md_light():
    """The lamp: Marco's octagonal ceiling light, an ivory shade with coral vent slots round it and a segmented amber
    diffuser under it, in the acoustic grid."""
    m = Mesh('ceil')
    _grid(m, gone={(1, 1)})
    block(m, 1.3, 1.3, 0.2, 0.38, at=(0, 0, -0.2), mat='md_ivory')
    for a in (0, 90, 180, 270):
        m.push(R(0, 0, a))
        m.box((0.4, 0.012, 0.07), at=(0, -0.651, -0.1), mat='md_coral')
        m.pop()
    block(m, 1.1, 1.1, 0.02, 0.32, at=(0, 0, -0.215), mat='md_glow_a')
    for a in (0, 45, 90, 135):
        m.box((1.1, 0.025, 0.012), at=(0, 0, -0.222), rot=(0, 0, a), mat='md_ivory2')
    m.cyl(0.18, 0.025, at=(0, 0, -0.225), mat='md_ivory2', seg=8)
    return m


TILES = {'wall_md_tile': wall_md_tile, 'wall_md_panel': wall_md_panel, 'wall_md_cross': wall_md_cross,
         'floor_md_check': floor_md_check, 'floor_md_rubber': floor_md_rubber, 'floor_md_rubber2': floor_md_rubber2,
         'ceil_md_acoustic': ceil_md_acoustic, 'ceil_md_vent': ceil_md_vent, 'ceil_md_light': ceil_md_light}
META = {'ceil_md_light': dict(light=dict(color=[1.0, 0.92, 0.8], energy=1.5, range=10, at=[0, -0.45, 0]))}
