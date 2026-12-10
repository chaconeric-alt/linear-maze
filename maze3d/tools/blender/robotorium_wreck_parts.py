"""robotorium_wreck_parts.py - what the apocalypse did to the Robotorium's shops, as parts (Eric, 10 Dec: "Not all the
retail areas will be pristine -- let's create assets for looted shelves, damaged and completely smashed containers, trash
and fallen debris on the floors, broken panels and lighting fallen in or dangling from the ceiling, debris and decay").
The wrecked fixtures are kits_robotorium_wreck.py, the floor's and the ceiling's debris kits_robotorium_debris.py; the
recipe that wrecks a bay a little, badly or completely is tools/levels/retail_wreck.py.

Glass breaks into shards (flat polygons, a few millimetres thick, the kit's `pane`): standing in a frame, jagged edges
pointing in from its sides, or lying where they fell. Goods knocked off shelves lie on their sides at any angle, in the
goods' swatches, so a shop's colour scheme (robotorium_schemes.py) colours its mess too. Litter is crumpled paper,
sheets, curls of receipt, flattened cartons and crushed cans. A cable sags between its ends.

The ceiling these hang from is the mall's grid (the megaplex kit's ceil_mp_grid, on a storey of 4 m): its tiles' faces
are CEIL over the floor. A ceiling piece's origin is on the floor under it, like everything else, its top at CEIL.
"""
import math
from mz import T, R, S
from robotorium_retail_parts import item, size, g, LOUD, DULL

CEIL = 4.33                      # the underside of the mall's ceiling grid, over the floor (ceil_mp_grid at 4 m)
TILE = 0.94                      # a ceiling tile, square

MATS = {
    'rt_ceil_tile': dict(color=(0.80, 0.76, 0.66), metal=0.05, rough=0.9, shader='worn', grime=0.7),   # the mall's tiles
    'rt_void':      dict(color=(0.008, 0.008, 0.01), metal=0.0, rough=1.0),       # the dark over a hole in the ceiling
    'rt_dust':      dict(color=(0.52, 0.5, 0.46), metal=0.0, rough=1.0, shader='worn', grime=0.8),     # plaster, dust
    'rt_duct':      dict(color=(0.62, 0.64, 0.66), metal=0.8, rough=0.45, shader='worn', grime=0.8),
    'rt_insul':     dict(color=(0.86, 0.66, 0.48), metal=0.0, rough=1.0, shader='worn', grime=0.6),   # insulation
    'rt_lamp_dead': dict(color=(0.7, 0.72, 0.74), metal=0.1, rough=0.3),          # a tube or a light strip gone out
    'rt_glow_fail': dict(color=(0.85, 0.95, 1.0), emit=(0.8, 0.92, 1.0), energy=2.6, shader='glow', flicker=0.75),
}


# ---------------------------------------------------------------------------------------------------- glass
def shard(m, pts, at=(0, 0, 0), rot=(0, 0, 0), mat='pane', t=0.006):
    """A flat piece of glass, the polygon `pts` (counter-clockwise, in its own XY), `t` thick."""
    m.prism(pts, t, at=at, rot=rot, mat=mat)


def jagged(m, rng, x0, x1, z0, z1, y=0.0, reach=0.35, mat='pane', t=0.008):
    """What is left of a pane between x0..x1 and z0..z1 (in the plane y, facing -Y) once it is smashed: jagged teeth
    pointing in from its four edges, the middle gone."""
    def teeth(a, b, n):
        return [a + (b - a) * (k + rng.uniform(0.1, 0.9)) / n for k in range(n)]
    w, h = x1 - x0, z1 - z0
    for side in range(4):
        n = max(2, int((w if side < 2 else h) / 0.22))
        xs = teeth(x0, x1, n) if side < 2 else teeth(z0, z1, n)
        for k, c in enumerate(xs):
            half = (x1 - x0 if side < 2 else z1 - z0) / n * rng.uniform(0.35, 0.6)
            r = rng.uniform(0.25, 1.0) * reach
            if side == 0:            # foot: teeth pointing up
                pts = [(c - half, z0), (c + half, z0), (c + rng.uniform(-half, half), z0 + r)]
            elif side == 1:          # head: pointing down
                pts = [(c + half, z1), (c - half, z1), (c + rng.uniform(-half, half), z1 - r)]
            elif side == 2:          # left: pointing right
                pts = [(x0, c + half), (x0, c - half), (x0 + r, c + rng.uniform(-half, half))]
            else:                    # right: pointing left
                pts = [(x1, c - half), (x1, c + half), (x1 - r, c + rng.uniform(-half, half))]
            if _cw(pts):
                pts = pts[::-1]
            shard(m, pts, at=(0, y + t / 2, 0), rot=(90, 0, 0), mat=mat, t=t)


def _cw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return a < 0


def glass_floor(m, rng, x0, x1, y0, y1, n, mat='pane', z=0.0):
    """`n` shards lying on the floor (or on a deck at height z) between x0..x1 and y0..y1, flat or tipped."""
    for _ in range(n):
        r = rng.uniform(0.04, 0.16)
        k = rng.randint(3, 5)
        pts = [(r * rng.uniform(0.5, 1.0) * math.cos(2 * math.pi * j / k + rng.uniform(-0.3, 0.3)),
                r * rng.uniform(0.5, 1.0) * math.sin(2 * math.pi * j / k + rng.uniform(-0.3, 0.3))) for j in range(k)]
        shard(m, pts, at=(rng.uniform(x0, x1), rng.uniform(y0, y1), z + 0.004 + rng.uniform(0, 0.01)),
              rot=(rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(0, 360)), mat=mat, t=0.005)


# ---------------------------------------------------------------------------------------------------- goods, spilled
def lying(m, rng, x, y, z=0.0, kinds=('box', 'box', 'can', 'bottle', 'jar', 'gadget'), cols=None):
    """One piece of goods knocked down: a carton on its face or its side, a can or bottle rolled on its side."""
    kind = rng.choice(kinds)
    s = size(kind, rng, 0.3, 0.2)
    c1 = rng.choice(cols or LOUD)
    c2 = None if rng.random() < 0.5 else rng.choice(DULL + LOUD)
    yaw = rng.uniform(0, 360)
    if kind in ('can', 'bottle', 'jar') and rng.random() < 0.8:          # rolled over: its axis along the floor
        m.push(T(x, y, z + s['w'] / 2) @ R(0, 0, yaw) @ R(0, 90, 0) @ T(0, 0, -s['h'] / 2))
    elif kind in ('box', 'gadget') and rng.random() < 0.6:               # on its face or its back
        m.push(T(x, y, z + s['d'] / 2) @ R(0, 0, yaw) @ R(rng.choice((90, -90)), 0, 0) @ T(0, 0, -s['h'] / 2))
    else:                                                                # upright where it landed
        m.push(T(x, y, z) @ R(0, 0, yaw))
    item(m, kind, 0, 0, 0, s, c1, c2)
    m.pop()


def spill(m, rng, x0, x1, y0, y1, n, z=0.0, kinds=('box', 'box', 'can', 'bottle', 'jar', 'gadget')):
    """`n` pieces of goods knocked down and scattered over x0..x1, y0..y1 (thicker toward y0, where they fell from)."""
    for _ in range(n):
        t = rng.random() ** 1.6
        lying(m, rng, rng.uniform(x0, x1), y0 + (y1 - y0) * t, z, kinds)


def smashed_jar(m, rng, x, y, colour):
    """A jar or bottle broken where it fell: its foot, shards of it, a dark stain spreading."""
    m.cyl(rng.uniform(0.18, 0.32), 0.003, at=(x, y, 0.0015), mat='rt_concrete_d', seg=10)
    m.cyl(0.05, 0.03, at=(x, y, 0.017), mat=g(colour), seg=6)
    for _ in range(4):
        shard(m, [(0, 0), (0.05, 0.01), (0.02, 0.04)], at=(x + rng.uniform(-0.15, 0.15), y + rng.uniform(-0.15, 0.15), 0.005),
              rot=(0, 0, rng.uniform(0, 360)), mat=g(colour), t=0.006)


# ---------------------------------------------------------------------------------------------------- litter
def paper_ball(m, rng, x, y):
    r = rng.uniform(0.03, 0.06)
    m.ball(r, at=(x, y, r * 0.8), mat='rt_paper', seg=5, scale=(rng.uniform(0.8, 1.2), rng.uniform(0.8, 1.2), 0.8),
           rot=(rng.uniform(0, 90), rng.uniform(0, 90), 0))


def sheet(m, rng, x, y, z=0.0):
    m.box((0.21, 0.29, 0.002), at=(x, y, z + 0.004 + rng.uniform(0, 0.006)),
          rot=(rng.uniform(-4, 4), rng.uniform(-4, 4), rng.uniform(0, 360)), mat=rng.choice(('rt_paper', 'rt_paper', 'rt_card')))


def receipt(m, rng, x, y):
    """A curl of receipt paper, a loop or two unrolled across the floor (the Receipt Worms' kin)."""
    yaw = rng.uniform(0, 2 * math.pi)
    n = rng.randint(10, 16)
    pts = []
    for k in range(n):
        t = k / (n - 1)
        a = yaw + t * rng.uniform(1.5, 3.0)
        pts.append((x + math.cos(a) * t * 0.6, y + math.sin(a) * t * 0.6, 0.012 + 0.03 * abs(math.sin(t * 9))))
    m.tube(pts, 0.008, mat='rt_paper', seg=4)


def carton_flat(m, rng, x, y):
    w, d = rng.uniform(0.35, 0.6), rng.uniform(0.3, 0.5)
    m.box((w, d, 0.012), at=(x, y, 0.008), rot=(rng.uniform(-3, 3), 0, rng.uniform(0, 360)), mat='rt_kraft')


def crushed_can(m, rng, x, y):
    m.cyl(0.035, 0.05, r2=0.045, at=(x, y, 0.035), rot=(rng.choice((0, 90)), 0, rng.uniform(0, 360)),
          mat=g(rng.choice(LOUD)), seg=6)


def litter(m, rng, x0, x1, y0, y1, n):
    """`n` bits of litter over x0..x1, y0..y1."""
    kinds = (paper_ball, paper_ball, paper_ball, sheet, sheet, receipt, carton_flat, crushed_can)
    for _ in range(n):
        rng.choice(kinds)(m, rng, rng.uniform(x0, x1), rng.uniform(y0, y1))


# ---------------------------------------------------------------------------------------------------- cables
def cable(m, a, b, sag=0.3, r=0.012, mat='rubber', n=8):
    """A cable from a to b, sagging `sag` metres at its middle."""
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(3))[:2] +
                   (a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t),))
    m.tube(pts, r, mat=mat, seg=5)


def hanging(m, top, length, sway=(0.0, 0.0), r=0.012, mat='rubber'):
    """A cable hanging from `top` (on the ceiling), `length` down, its end swung aside by `sway`."""
    x, y, z = top
    pts = [(x + sway[0] * (k / 6) ** 2, y + sway[1] * (k / 6) ** 2, z - length * k / 6) for k in range(7)]
    m.tube(pts, r, mat=mat, seg=5)
