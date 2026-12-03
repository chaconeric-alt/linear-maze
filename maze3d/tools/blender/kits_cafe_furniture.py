"""kits_cafe_furniture.py - the Exalted Cup's seating, tables, lights and wall graphics (kit `cafe`; see cafe_parts.py).

Every piece stands at the origin with its front to -Y; a wall-hung piece (`mount`: wall) has its back at the origin.
Seating follows Marco's sheets: a pedestal table with an octagonal teal top, a shell chair on splayed legs, a counter
stool, a two-sided diner booth, a teal sofa on an ivory frame, and the gel lounger (opaque: glossy orange that glows a
little, so no transparency to sort)."""
import math
from mz import Mesh, T, R
from cafe_parts import art, block, octagon, side, underglow, P


def _table(m):
    """The pedestal table: octagonal teal top with a cream stripe, amber lights in its rim, a steel column with a
    cherry vent panel, a stepped octagonal foot (Marco's third sheet)."""
    block(m, 0.98, 0.98, 0.06, 0.29, at=(0, 0, 0.68), mat='cf_steel')
    block(m, 0.94, 0.94, 0.04, 0.27, at=(0, 0, 0.735), mat='cf_teal')
    for k in (0, 1):                                     # two cream stripes across one corner of the top
        m.box((0.44 - k * 0.16, 0.045, 0.006), at=(0.1 + k * 0.09, 0.1 + k * 0.09, 0.777), rot=(0, 0, -45), mat='cf_cream')
    for a in (0, 90, 180, 270):
        m.push(R(0, 0, a))
        m.box((0.2, 0.012, 0.025), at=(0, -0.49, 0.71), mat='cf_glow_a')
        m.pop()
    block(m, 0.2, 0.16, 0.62, 0.04, at=(0, 0, 0.08), mat='cf_steel')
    m.box((0.1, 0.012, 0.3), at=(0, -0.085, 0.4), mat='cf_red')
    for k in range(3):
        m.box((0.06, 0.004, 0.018), at=(0, -0.093, 0.32 + k * 0.05), mat='cf_dark')
    block(m, 0.62, 0.62, 0.06, 0.18, at=(0, 0, 0.0), mat='cf_steel')
    block(m, 0.46, 0.46, 0.03, 0.13, at=(0, 0, 0.06), mat='cf_red')


def cf_table():
    m = Mesh('cf_table')
    _table(m)
    return P(m, 'Exalted Cup Table', (1.0, 0.8, 1.0))


def _chair(m):
    """The shell chair: a tangerine bucket seat with a cream stripe and a teal cushion, on four splayed steel legs."""
    side(m, [(-0.25, 0.42), (0.17, 0.42), (0.28, 0.96), (0.22, 0.97), (0.11, 0.48), (-0.25, 0.48)], -0.25, 0.25, mat='cf_orange')
    for s in (-1, 1):                                    # the shell's wings, so it reads as a bucket from the front
        side(m, [(-0.05, 0.47), (0.12, 0.47), (0.24, 0.86), (0.2, 0.88)], s * 0.25 - 0.02, s * 0.25 + 0.02, mat='cf_orange')
    m.box((0.44, 0.34, 0.05), at=(0, -0.05, 0.5), mat='cf_vinyl2', bevel=0.018)
    m.box((0.5, 0.03, 0.05), at=(0, 0.25, 0.93), rot=(-12, 0, 0), mat='cf_cream')
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.tube([(sx * 0.19, sy * 0.15, 0.42), (sx * 0.25, sy * 0.21, 0.02)], 0.018, mat='cf_steel', seg=6)
        m.tube([(sx * 0.225, -0.18, 0.18), (sx * 0.225, 0.18, 0.18)], 0.012, mat='cf_steel', seg=5)


def cf_chair():
    m = Mesh('cf_chair')
    _chair(m)
    return P(m, 'Exalted Cup Chair', (0.55, 0.95, 0.55))


def cf_table_set():
    """A table for two: the pedestal table with a shell chair either side, as one piece (as the food-court table it
    stands in for came with its stools)."""
    m = Mesh('cf_table_set')
    _table(m)
    for y, yaw in ((-0.72, 180), (0.72, 0)):                    # each chair facing the table
        m.push(T(0, y, 0) @ R(0, 0, yaw))
        _chair(m)
        m.pop()
    return P(m, 'Table for Two', (1.0, 0.95, 2.0))


def cf_stool():
    """The counter stool: a mustard cushion in a steel band, a column with a cherry panel, a foot ring, amber lights in
    its foot."""
    m = Mesh('cf_stool')
    block(m, 0.4, 0.4, 0.09, 0.12, at=(0, 0, 0.72), mat='cf_mustard')
    block(m, 0.44, 0.44, 0.05, 0.13, at=(0, 0, 0.68), mat='cf_steel')
    block(m, 0.12, 0.12, 0.6, 0.03, at=(0, 0, 0.08), mat='cf_steel')
    m.box((0.06, 0.01, 0.2), at=(0, -0.064, 0.5), mat='cf_red')
    m.ring(0.2, 0.014, at=(0, 0, 0.3), mat='cf_steel', seg=10, tseg=4)
    for a in (0, 180):
        m.tube([(0.05 * math.cos(math.radians(a)), 0, 0.3), (0.19 * math.cos(math.radians(a)), 0, 0.3)], 0.012, mat='cf_steel', seg=4)
    block(m, 0.4, 0.4, 0.08, 0.12, at=(0, 0, 0.0), mat='cf_cream2')
    m.box((0.14, 0.01, 0.025), at=(0, -0.205, 0.04), mat='cf_glow_a')
    return P(m, 'Counter Stool', (0.45, 0.8, 0.45))


def _bench(m, y, turn):
    """One side of a booth: a cream frame, a red vinyl seat and three buttoned back cushions, a cherry band, the glow."""
    m.push(T(0, y, 0) @ R(0, 0, turn))
    side(m, [(-0.28, 0.0), (0.3, 0.0), (0.3, 1.22), (0.16, 1.26), (0.14, 0.44), (-0.28, 0.4)], -0.72, 0.72, mat='cf_cream')
    m.box((1.36, 0.46, 0.1), at=(0, -0.06, 0.46), mat='cf_vinyl', bevel=0.035)
    for k in range(3):
        m.box((0.43, 0.1, 0.62), at=(-0.45 + k * 0.45, 0.09, 0.86), rot=(-8, 0, 0), mat='cf_vinyl', bevel=0.04)
    m.box((1.44, 0.006, 0.07), at=(0, -0.283, 0.2), mat='cf_red')
    m.box((1.3, 0.02, 0.025), at=(0, -0.29, 0.03), mat='cf_glow_c')
    for z, h in ((0.62, 0.1), (0.78, 0.04)):             # its outer back: cherry bands, so the room sees more than a slab
        m.box((1.46, 0.006, h), at=(0, 0.303, z), mat='cf_red')
    m.box((1.3, 0.02, 0.025), at=(0, 0.31, 0.03), mat='cf_glow_c')
    m.box((1.48, 0.2, 0.05), at=(0, 0.22, 1.25), mat='cf_red', bevel=0.015)
    m.pop()


def cf_booth():
    """The diner booth (Marco's first sheet): two benches face to face across a cream table with a cherry edge."""
    m = Mesh('cf_booth')
    for y, turn in ((-0.86, 180), (0.86, 0)):
        _bench(m, y, turn)
    m.box((1.2, 0.62, 0.05), at=(0, 0, 0.74), mat='cf_cream', bevel=0.015)
    m.box((1.24, 0.66, 0.03), at=(0, 0, 0.7), mat='cf_red')
    block(m, 0.16, 0.16, 0.68, 0.04, at=(0, 0, 0.0), mat='cf_steel')
    art(m, 'badge', 0.22, 0.22, at=(0.35, 0.05, 0.768), rot=(-90, 0, 0))
    return P(m, 'Diner Booth', (1.5, 1.3, 2.3))


def cf_sofa():
    """The lounge sofa: three teal cushions on an ivory frame with rounded arms, a cherry band, cyan light under it."""
    m = Mesh('cf_sofa')
    block(m, 2.36, 0.86, 0.34, 0.06, at=(0, 0, 0.06), mat='cf_cream')
    block(m, 2.0, 0.24, 0.52, 0.05, at=(0, 0.3, 0.38), mat='cf_cream')
    for s in (-1, 1):
        side(m, [(-0.43, 0.06), (0.43, 0.06), (0.43, 0.66), (0.3, 0.72), (-0.36, 0.72), (-0.43, 0.65)], s * 1.18 - 0.11, s * 1.18 + 0.11, mat='cf_cream')
        m.box((0.006, 0.8, 0.06), at=(s * 1.293, 0, 0.5), mat='cf_red')
    for k in range(3):
        m.box((0.66, 0.6, 0.14), at=(-0.68 + k * 0.68, -0.08, 0.47), mat='cf_vinyl2', bevel=0.04)
        m.box((0.64, 0.15, 0.44), at=(-0.68 + k * 0.68, 0.16, 0.74), rot=(-10, 0, 0), mat='cf_vinyl2', bevel=0.05)
    m.box((2.36, 0.006, 0.06), at=(0, -0.433, 0.24), mat='cf_red')
    underglow(m, 2.1, -0.43, z=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.cyl(0.04, 0.06, at=(sx * 1.05, sy * 0.33, 0.03), mat='cf_steel', seg=6)
    return P(m, 'Lounge Sofa', (2.6, 0.95, 0.95))


def cf_lounger():
    """The gel lounger: an S of glossy tangerine gel, quilted, on an ivory plinth with a cherry band and a glow."""
    m = Mesh('cf_lounger')
    top = [(-0.9, 0.42), (-0.62, 0.52), (-0.35, 0.5), (-0.05, 0.4), (0.25, 0.46), (0.5, 0.72), (0.66, 0.98), (0.74, 1.06)]
    under = [(y + 0.06, z - 0.13) for y, z in top]
    side(m, list(reversed(top)) + under, -0.38, 0.38, mat='cf_gel')
    for k in (1, 3, 5):                                  # quilting: seams across the gel
        y, z = top[k]
        m.box((0.74, 0.05, 0.02), at=(0, y, z + 0.004), mat='cf_orange')
    block(m, 0.62, 1.36, 0.3, 0.1, at=(0, -0.12, 0.0), mat='cf_cream')
    m.box((0.64, 0.006, 0.06), at=(0, -0.803, 0.18), mat='cf_red')
    m.box((0.5, 0.02, 0.025), at=(0, -0.805, 0.03), mat='cf_glow_c')
    side(m, [(0.4, 0.28), (0.56, 0.28), (0.62, 0.7), (0.5, 0.66)], -0.2, 0.2, mat='cf_teal')
    return P(m, 'Gel Lounger', (0.8, 1.1, 1.8))


def cf_lamp():
    """The table lamp: a glowing amber mushroom on a cream foot with a cherry ring (no lamp of its own: it glows)."""
    m = Mesh('cf_lamp')
    m.cyl(0.11, 0.06, at=(0, 0, 0.03), mat='cf_cream', seg=12)
    m.cyl(0.112, 0.015, at=(0, 0, 0.05), mat='cf_red', seg=12)
    m.cyl(0.03, 0.2, at=(0, 0, 0.16), mat='cf_steel', seg=8)
    m.ball(0.15, at=(0, 0, 0.3), mat='cf_glow_a', seg=14, scale=(1, 1, 0.62))
    return P(m, 'Mood Lamp', (0.3, 0.42, 0.3))


def _hung(name, title, fn):
    """A piece hung on a wall: its back at the origin, its middle 2.2 m up."""
    def make():
        m = Mesh(name)
        m.push(T(0, 0, 2.2))
        fn(m)
        m.pop()
        return dict(objects=[m.to_object()], meta=dict(type='prop', name=title, mount='wall'))
    return make


def _poster(pic):
    def draw(m):
        block(m, 1.06, 1.42, 0.05, 0.06, at=(0, 0, 0), mat='cf_steel', rot=(90, 0, 0))
        art(m, pic, 0.96, 1.28, at=(0, -0.054, 0))
    return draw


def _menu(m):
    for s in (-1, 1):
        m.box((0.1, 0.2, 0.1), at=(s * 0.7, -0.1, 0.3), mat='cf_steel')
    block(m, 2.2, 1.32, 0.14, 0.09, at=(0, -0.2, 0), mat='cf_teal2', rot=(90, 0, 0))
    art(m, 'menu', 1.96, 1.12, at=(0, -0.345, 0), mat='cf_lit')
    m.box((1.4, 0.05, 0.05), at=(0, -0.3, -0.72), mat='cf_glow_a')


def _sign(m):
    """COFFEE in light: a dark box with the sign's face and a cyan tube round it."""
    m.box((2.3, 0.14, 0.7), at=(0, -0.07, 0), mat='cf_dark', bevel=0.03)
    art(m, 'sign', 2.16, 0.62, at=(0, -0.143, 0), mat='cf_lit')
    for z in (-0.34, 0.34):
        m.box((2.26, 0.03, 0.03), at=(0, -0.16, z), mat='cf_glow_c')
    for x in (-1.14, 1.14):
        m.box((0.03, 0.03, 0.7), at=(x, -0.16, 0), mat='cf_glow_c')


def _hang(m):
    """The blade sign: a steel arm off the wall, the Exalted Cup's lozenge hung from it, lit, readable both ways."""
    m.box((0.2, 0.06, 0.3), at=(0, -0.03, 0.9), mat='cf_steel', bevel=0.01)
    m.box((0.06, 1.2, 0.06), at=(0, -0.6, 0.95), mat='cf_steel')
    m.tube([(0, -0.05, 0.7), (0, -0.6, 0.93)], 0.02, mat='cf_steel', seg=5)
    for y in (-0.25, -0.95):
        m.cyl(0.008, 0.18, at=(0, y, 0.84), mat='cf_dark', seg=4)
    m.box((0.08, 1.06, 0.74), at=(0, -0.6, 0.38), mat='cf_dark', bevel=0.015)
    for s in (-1, 1):
        art(m, 'hang', 1.0, 0.667, at=(s * 0.043, -0.6, 0.38), rot=(0, 0, 90 * s), mat='cf_lit')


FURNITURE = {'cf_table': cf_table, 'cf_chair': cf_chair, 'cf_table_set': cf_table_set, 'cf_stool': cf_stool,
             'cf_booth': cf_booth, 'cf_sofa': cf_sofa, 'cf_lounger': cf_lounger, 'cf_lamp': cf_lamp,
             'cf_poster_cup': _hung('cf_poster_cup', 'Poster: The Exalted Cup', _poster('poster_cup')),
             'cf_poster_sleep': _hung('cf_poster_sleep', 'Poster: Sleep Is for the Weak', _poster('poster_sleep')),
             'cf_menu': _hung('cf_menu', 'Menu Screen', _menu), 'cf_sign': _hung('cf_sign', 'Coffee Sign', _sign),
             'cf_hang': _hung('cf_hang', 'Hanging Sign', _hang)}
