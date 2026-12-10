"""kits_robotorium_debris.py - what lies on the Robotorium's floors and hangs from its ceilings once the shops have been
looted and the building has started to come down (Eric, 10 Dec: "trash and fallen debris on the floors, broken panels and
lighting fallen in or dangling from the ceiling, debris and decay"). Part of the Robotorium kit (kits_robotorium.py's
PROPS); its parts are robotorium_wreck_parts.py. A bay is strewn with them by tools/levels/retail_wreck.py. None of them is
solid: they are put with "solid": false and walked over or under.

On the floor (each a patch about a cell's middle, its origin at the patch's middle):
  rt_wreck_trash, _b      litter: crumpled paper, sheets, curls of receipt, flattened cartons, crushed cans, a bag
  rt_wreck_spill          goods knocked off the shelves, sprayed across the floor, a jar smashed and spreading, a
                          carton torn open (the goods' colours: a shop's scheme colours them)
  rt_wreck_glass          broken glass, a bent piece of display frame, a pane leaning where it fell
  rt_wreck_rubble         what came down through the ceiling: broken tiles, lumps of concrete, a mound of dust,
                          bent grid bars, a tuft of insulation
  rt_wreck_tiles          ceiling tiles fallen out of the grid, flat and leaning, one broken across
  rt_wreck_lamp_fallen    a track light down on the floor, its cans scattered, its cable still running up to the ceiling
  rt_wreck_trolley        a shopping trolley on its side, its load spilled
  rt_wreck_boards         shelf boards, brackets and a header brought down in a heap

Hanging from the ceiling (the mall's grid, CEIL over the floor; their origin on the floor under them):
  rt_wreck_ceiling_hole   a hole where the grid and its tiles came down: the dark above it, broken tiles and bent
                          bars hanging from its edges, a duct sagging out of it, cables and insulation dangling
  rt_wreck_lamp_dangling  a track light torn down at one end, hanging by the other and its cable, one can still lit
                          and failing
  rt_wreck_tiles_hanging  tiles dropped out of the grid, each hanging by an edge over the dark where it was
  rt_wreck_cables         cables pulled down in loops, a conduit hanging off its clips, a junction box swinging
"""
import math
import random
from mz import Mesh, T, R
import kits_grand as G
from robotorium_retail_parts import g, LOUD
from robotorium_wreck_parts import (CEIL, TILE, glass_floor, spill, smashed_jar, litter, carton_flat, cable, hanging,
                                    shard)

P = G.P


def _bag(m, rng, x, y):
    m.ball(0.16, at=(x, y, 0.06), mat=g(rng.choice(('white', 'kraft'))), seg=6, scale=(1.2, 0.9, 0.4),
           rot=(0, 0, rng.uniform(0, 180)))


# ---------------------------------------------------------------------------------------------------- the floor
def trash(name, n, seed_extra=0):
    def make():
        rng = random.Random(name)
        m = Mesh(name)
        litter(m, rng, -1.2, 1.2, -1.2, 1.2, n)
        for _ in range(2 + seed_extra):
            carton_flat(m, rng, rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0))
        _bag(m, rng, rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8))
        if seed_extra:                                              # an open carton on its side, its goods out
            m.push(T(0.5, -0.3, 0.18) @ R(0, 0, 30) @ R(90, 0, 0))
            m.box((0.5, 0.36, 0.02), at=(0, 0, -0.17), mat='rt_kraft')
            for sx in (-1, 1):
                m.box((0.02, 0.36, 0.34), at=(sx * 0.25, 0, 0), mat='rt_kraft')
            m.box((0.5, 0.02, 0.34), at=(0, 0.18, 0), mat='rt_kraft')
            m.pop()
            spill(m, rng, 0.3, 1.2, -0.5, -1.2, 5)
        return P(m, 'Litter', (2.4, 0.15, 2.4))
    return make


def spilled():
    rng = random.Random('rt_wreck_spill')
    m = Mesh('rt_wreck_spill')
    spill(m, rng, -1.3, 1.3, 0.6, -0.8, 26)
    smashed_jar(m, rng, -0.5, 0.1, rng.choice(LOUD))
    smashed_jar(m, rng, 0.7, -0.4, rng.choice(LOUD))
    carton_flat(m, rng, 0.2, 0.4)
    return P(m, 'Spilled Goods', (2.6, 0.3, 1.6))


def glass():
    rng = random.Random('rt_wreck_glass')
    m = Mesh('rt_wreck_glass')
    glass_floor(m, rng, -1.1, 1.1, -1.0, 1.0, 34)
    m.box((1.2, 0.03, 0.03), at=(0.2, 0.3, 0.06), rot=(0, 4, 18), mat='chrome')            # a bit of display frame,
    m.box((0.7, 0.03, 0.03), at=(-0.25, 0.55, 0.04), rot=(0, -6, 70), mat='chrome')         # bent
    shard(m, [(0, 0), (0.7, 0), (0.55, 0.5), (0.1, 0.62)], at=(-0.6, -0.2, 0.0), rot=(70, 0, 15), t=0.008)  # leaning
    return P(m, 'Broken Glass', (2.2, 0.5, 2.0))


def _tile(m, rng, at, rot, broken=False):
    """A ceiling tile, whole or snapped across, at `at` turned `rot`."""
    if broken:
        m.prism([(-TILE / 2, -TILE / 2), (TILE / 2, -TILE / 2), (TILE / 2, 0.05), (-TILE / 2, -0.12)], 0.02, at=at, rot=rot,
                mat='rt_ceil_tile')
    else:
        m.box((TILE, TILE, 0.02), at=at, rot=rot, mat='rt_ceil_tile')


def rubble():
    rng = random.Random('rt_wreck_rubble')
    m = Mesh('rt_wreck_rubble')
    m.lathe([(0.0, 0.0), (1.0, 0.0), (0.7, 0.08), (0.35, 0.2), (0.0, 0.26)], at=(0, 0, 0), mat='rt_dust', seg=12)
    for _ in range(14):                                         # lumps of the concrete above
        r = rng.uniform(0.06, 0.2)
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0, 0.95)
        m.ball(r, at=(d * math.cos(a), d * math.sin(a), 0.26 * (1 - d) + r * 0.4), seg=5,
               mat=rng.choice(('rt_concrete', 'rt_concrete_d')), scale=(1.2, 0.9, 0.7),
               rot=(rng.uniform(0, 90), rng.uniform(0, 90), 0))
    for _ in range(5):                                          # broken tiles on it and round it
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0.3, 1.1)
        _tile(m, rng, (d * math.cos(a), d * math.sin(a), 0.2 * (1 - d / 1.1) + 0.05),
              (rng.uniform(-25, 25), rng.uniform(-25, 25), rng.uniform(0, 360)), broken=rng.random() < 0.6)
    for _ in range(3):                                          # bent grid bars
        m.push(R(0, 0, rng.uniform(0, 360)))
        m.tube([(0, 0, 0.3), (0.5, 0.1, 0.15), (1.1, rng.uniform(-0.3, 0.3), 0.02)], 0.018, mat='chrome', seg=4)
        m.pop()
    m.ball(0.22, at=(-0.4, 0.5, 0.2), mat='rt_insul', seg=6, scale=(1.4, 1.0, 0.5))
    return P(m, 'Rubble', (2.2, 0.5, 2.2))


def tiles():
    rng = random.Random('rt_wreck_tiles')
    m = Mesh('rt_wreck_tiles')
    for k in range(6):
        x, y = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
        tilt = (rng.uniform(-6, 6), rng.uniform(-6, 6)) if k < 4 else (rng.uniform(20, 35), 0)
        _tile(m, rng, (x, y, 0.012 + 0.025 * k + (0.15 if k >= 4 else 0)), (tilt[0], tilt[1], rng.uniform(0, 360)),
              broken=k in (1, 5))
    for _ in range(2):
        m.box((1.0, 0.05, 0.03), at=(rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0.03),
              rot=(0, rng.uniform(-6, 6), rng.uniform(0, 180)), mat='chrome')
    for _ in range(18):                                         # dust and crumbs of tile
        m.box((0.05, 0.04, 0.015), at=(rng.uniform(-1.1, 1.1), rng.uniform(-1.1, 1.1), 0.008),
              rot=(0, 0, rng.uniform(0, 90)), mat='rt_ceil_tile')
    return P(m, 'Fallen Ceiling Tiles', (2.4, 0.4, 2.4))


def _track(m, ln, lit=None):
    """A track light along local +X from its origin, `ln` long, three cans under it; `lit` the can still lit (an index)."""
    m.box((ln, 0.06, 0.05), at=(ln / 2, 0, 0), mat='hull_dark')
    for k, x in enumerate((0.25, ln / 2, ln - 0.25)):
        m.cyl(0.02, 0.1, at=(x, 0, -0.07), mat='hull_dark', seg=5)
        m.cyl(0.09, 0.2, r2=0.13, at=(x, 0, -0.2), mat='hull_dark', seg=10)
        m.cyl(0.11, 0.015, at=(x, 0, -0.305), mat='rt_glow_fail' if k == lit else 'rt_lamp_dead', seg=10)


def lamp_fallen():
    rng = random.Random('rt_wreck_lamp_fallen')
    m = Mesh('rt_wreck_lamp_fallen')
    m.push(T(-0.8, 0.1, 0.06) @ R(90, 0, 14))                  # on its side across the floor
    _track(m, 1.6)
    m.pop()
    cable(m, (-0.7, 0.2, 0.05), (-0.2, 0.9, CEIL), sag=-0.35, r=0.012)               # still up to the ceiling
    glass_floor(m, rng, -0.9, 0.9, -0.6, 0.6, 12)
    return P(m, 'Fallen Light', (2.0, CEIL, 1.6))


def trolley():
    rng = random.Random('rt_wreck_trolley')
    m = Mesh('rt_wreck_trolley')
    m.push(T(0, 0, 0.29) @ R(0, -90, 20))                        # on its side: its right side down
    bw, bl, z0, z1 = 0.56, 0.9, 0.45, 0.95
    for x in (-bw / 2, bw / 2):                                  # the basket's frame
        for z in (z0, z1):
            m.box((0.014, bl, 0.014), at=(x, 0, z), mat='chrome')
        for k in range(9):
            m.box((0.007, 0.007, z1 - z0), at=(x, -bl / 2 + 0.05 + k * 0.1, (z0 + z1) / 2), mat='chrome')
    for y in (-bl / 2, bl / 2):
        for z in (z0, z1):
            m.box((bw, 0.014, 0.014), at=(0, y, z), mat='chrome')
        for k in range(5):
            m.box((0.007, 0.007, z1 - z0), at=(-bw / 2 + 0.06 + k * 0.11, y, (z0 + z1) / 2), mat='chrome')
    for k in range(6):
        m.box((bw, 0.007, 0.007), at=(0, -bl / 2 + 0.1 + k * 0.14, z0), mat='chrome')
    for x in (-0.22, 0.22):                                      # the chassis and its casters
        m.box((0.025, bl, 0.025), at=(x, 0, 0.12), mat='chrome')
        for y in (-0.38, 0.38):
            m.cyl(0.012, 0.3, at=(x, y, 0.28), mat='chrome', seg=4)
            m.cyl(0.05, 0.03, at=(x, y, 0.05), rot=(0, 90, 0), mat='rubber', seg=8)
    m.tube([(-bw / 2, bl / 2, z1), (-bw / 2, bl / 2 + 0.18, z1 + 0.12), (bw / 2, bl / 2 + 0.18, z1 + 0.12),
            (bw / 2, bl / 2, z1)], 0.012, mat='chrome', seg=5)                          # its handle
    m.cyl(0.02, bw - 0.1, at=(0, bl / 2 + 0.18, z1 + 0.12), rot=(0, 90, 0), mat='rt_navy', seg=6)
    m.pop()
    spill(m, rng, -0.4, 0.9, -0.2, -1.0, 9)
    return P(m, 'Shopping Trolley, Tipped', (1.2, 0.6, 1.0))


def boards():
    rng = random.Random('rt_wreck_boards')
    m = Mesh('rt_wreck_boards')
    for k in range(5):                                           # shelf boards, crossed
        m.box((1.8, 0.5, 0.025), at=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 0.02 + 0.03 * k),
              rot=(rng.uniform(-5, 5), rng.uniform(-8, 8), rng.uniform(0, 180)), mat='rt_steel')
    for k in range(4):                                           # brackets
        m.box((0.3, 0.03, 0.05), at=(rng.uniform(-0.8, 0.8), rng.uniform(-0.6, 0.6), 0.03),
              rot=(0, 0, rng.uniform(0, 180)), mat='rt_steel')
    m.box((1.6, 0.012, 0.035), at=(0.1, -0.6, 0.02), rot=(90, 0, 8), mat='rt_lamp_dead')       # a price rail
    m.push(T(-0.3, 0.55, 0.22) @ R(68, 0, -10))                  # a header, leaning on the heap
    m.box((2.2, 0.06, 0.45), mat='rt_navy')
    m.pop()
    spill(m, rng, -0.9, 0.9, -0.5, -1.0, 5)
    return P(m, 'Fallen Shelving', (2.2, 0.5, 1.8))


# ---------------------------------------------------------------------------------------------------- the ceiling
def _dark(m, pts):
    """The dark over a hole: a polygon just under the grid (so the grid and tiles there are hidden)."""
    m.prism(pts, 0.01, at=(0, 0, CEIL - 0.016), mat='rt_void')


def ceiling_hole():
    rng = random.Random('rt_wreck_ceiling_hole')
    m = Mesh('rt_wreck_ceiling_hole')
    n = 11
    pts = [(1.15 * rng.uniform(0.75, 1.1) * math.cos(2 * math.pi * k / n), 1.0 * rng.uniform(0.75, 1.1) * math.sin(2 * math.pi * k / n))
           for k in range(n)]
    _dark(m, pts)
    for k in range(0, n, 2):                                    # broken tiles hanging from its edge
        x, y = pts[k]
        a = math.degrees(math.atan2(y, x))
        m.push(T(x, y, CEIL - 0.02) @ R(0, 0, a + 90) @ R(rng.uniform(40, 75), 0, 0))
        m.prism([(-0.3, 0), (0.3, 0), (0.22, -0.4), (-0.1, -0.5)], 0.02, at=(0, 0, 0), rot=(90, 0, 0), mat='rt_ceil_tile')
        m.pop()
    for _ in range(3):                                          # bent grid bars
        x, y = pts[rng.randrange(n)]
        m.tube([(x, y, CEIL - 0.01), (x * 0.7, y * 0.7, CEIL - 0.4), (x * 0.4 + rng.uniform(-0.3, 0.3), y * 0.4, CEIL - 1.0)],
               0.016, mat='chrome', seg=4)
    m.cyl(0.18, 1.8, at=(0.1, 0.15, CEIL - 0.45), rot=(0, 62, 25), mat='rt_duct', seg=10)   # a duct sagging out of it
    m.ring(0.19, 0.02, at=(0.86, 0.5, CEIL - 0.85), rot=(0, 62, 25), mat='rt_duct', seg=10, tseg=4)
    for _ in range(5):                                          # cables
        x, y = rng.uniform(-0.6, 0.6), rng.uniform(-0.5, 0.5)
        hanging(m, (x, y, CEIL), rng.uniform(0.6, 1.7), sway=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))
    for _ in range(3):                                          # insulation hanging in tufts
        x, y = rng.uniform(-0.7, 0.7), rng.uniform(-0.6, 0.6)
        m.ball(0.2, at=(x, y, CEIL - 0.2), mat='rt_insul', seg=6, scale=(1.0, 0.8, 1.4))
    return P(m, 'Hole in the Ceiling', (2.4, CEIL, 2.2))


def lamp_dangling():
    m = Mesh('rt_wreck_lamp_dangling')
    m.box((0.12, 0.12, 0.05), at=(-0.8, 0, CEIL - 0.03), mat='hull_dark')              # its last bracket
    m.push(T(-0.8, 0, CEIL - 0.05) @ R(0, 58, 0))                # hanging by it, its far end down
    _track(m, 1.6, lit=1)
    m.pop()
    cable(m, (0.35, 0.1, CEIL), (0.05, 0, CEIL - 1.4), sag=0.0, r=0.01)
    hanging(m, (0.2, -0.2, CEIL), 1.1, sway=(0.15, 0.05))
    return P(m, 'Dangling Light', (1.8, CEIL, 0.6))


def tiles_hanging():
    rng = random.Random('rt_wreck_tiles_hanging')
    m = Mesh('rt_wreck_tiles_hanging')
    for (cx, cy) in ((-0.5, -0.5), (0.5, 0.5), (1.5, -0.5), (-1.5, 0.5)):               # grid squares, 1 m apart
        h = TILE / 2 - 0.02
        _dark(m, [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)])
        a = rng.uniform(55, 85)
        m.push(T(cx, cy - h, CEIL - 0.02) @ R(-a, 0, 0))         # hanging by its near edge
        m.box((TILE - 0.04, TILE - 0.04, 0.02), at=(0, (TILE - 0.04) / 2, 0), mat='rt_ceil_tile')
        m.pop()
    for _ in range(3):
        hanging(m, (rng.uniform(-1.6, 1.6), rng.uniform(-0.6, 0.6), CEIL), rng.uniform(0.4, 1.0))
    return P(m, 'Hanging Ceiling Tiles', (3.6, CEIL, 1.8))


def cables():
    rng = random.Random('rt_wreck_cables')
    m = Mesh('rt_wreck_cables')
    for k in range(6):                                          # loops pulled down
        a = (rng.uniform(-1.6, 1.6), rng.uniform(-1.0, 1.0), CEIL)
        b = (a[0] + rng.uniform(-1.2, 1.2), a[1] + rng.uniform(-0.8, 0.8), CEIL)
        cable(m, a, b, sag=rng.uniform(0.6, 1.6), r=0.011, mat='rubber' if k % 3 else 'copper')
    m.push(T(-1.2, 0.4, CEIL - 0.02) @ R(0, 52, 10))             # a conduit hanging off its clips
    m.cyl(0.025, 1.8, at=(0.9, 0, 0), rot=(0, 90, 0), mat='rt_duct', seg=6)
    m.pop()
    m.box((0.22, 0.12, 0.22), at=(0.6, -0.3, CEIL - 1.5), rot=(0, 12, 20), mat='rt_steel')   # a junction box
    hanging(m, (0.6, -0.3, CEIL), 1.4)
    return P(m, 'Cables Pulled Down', (3.6, CEIL, 2.2))


PROPS = {'rt_wreck_trash': trash('rt_wreck_trash', 26), 'rt_wreck_trash_b': trash('rt_wreck_trash_b', 16, 1),
         'rt_wreck_spill': spilled, 'rt_wreck_glass': glass, 'rt_wreck_rubble': rubble, 'rt_wreck_tiles': tiles,
         'rt_wreck_lamp_fallen': lamp_fallen, 'rt_wreck_trolley': trolley, 'rt_wreck_boards': boards,
         'rt_wreck_ceiling_hole': ceiling_hole, 'rt_wreck_lamp_dangling': lamp_dangling,
         'rt_wreck_tiles_hanging': tiles_hanging, 'rt_wreck_cables': cables}
