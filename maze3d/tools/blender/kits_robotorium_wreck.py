"""kits_robotorium_wreck.py - the Robotorium's shop fixtures after the apocalypse got to them (Eric, 10 Dec: "Not all
the retail areas will be pristine -- let's create assets for looted shelves, damaged and completely smashed containers").
Part of the Robotorium kit (kits_robotorium.py's PROPS); the same family as the clean fixtures (robotorium_retail_parts.py)
and the same materials, so a shop's colour scheme dresses its wreckage too; the breakage is robotorium_wreck_parts.py.

  rt_shop_gondola_looted       the low gondola stripped: a few things left, one shelf come off its bracket at one end,
                               some price rails dark, what was knocked off lying at its feet; its headers still up
  rt_shop_gondola_tall_looted  the same, tall
  rt_shop_wall_bay_looted      wall shelving stripped: a shelf down at one end, a back panel torn out, half its
                               canopy light dead, goods at its foot
  rt_shop_gondola_fallen       a low gondola pushed over onto its face, its goods sprayed out beyond its top and its
                               header lying on the floor (it fills its cell, as a standing one does)
  rt_shop_cabinet_smashed      the glass cabinet: one door torn open, the other's glass smashed to teeth, a shelf
                               down, its lamp failing, glass across the floor; three places for loot still
  rt_shop_case_smashed         the glass counter: its lid and front smashed, glass on its deck and the floor; two
                               places for loot
  rt_shop_checkout_wrecked     the self-checkout island: one kiosk torn off and lying beside it, its cables hanging,
                               screens smashed or dead, an arm snapped, the crown's lights out, two of its signs left
  rt_shop_rail_fallen          a garment rail knocked flat, its clothes in a heap round it
  rt_window_smashed            a shop window cell (a level's {"window": "rt_window_smashed"}) smashed: teeth of glass
                               round its frame, a mullion snapped, glass across the floor both sides
"""
import math
import random
from mz import Mesh, T, R, S
from tiles import plates, C, H
import kits_grand as G
import robotorium_retail_parts as RP
from robotorium_retail_parts import plinth, shelf, header, pinstripe, item, size
from kits_robotorium_retail import L, D, LOW, TALL
from robotorium_wreck_parts import jagged, glass_floor, spill, lying, cable, litter, shard
from robotorium_garments import hang, outfit, KINDS as GARMENTS

P = G.P
DT = 0.7                                            # a window cell's frame, front to back (props.window_obs)
S_FLAT = S(1, 0.45, 1)                              # a garment lying flat: pressed front to back


def _lip(m, x0, x1, y, z, lit):
    """A shelf's price rail on its own: lit, or gone dark."""
    m.box((x1 - x0, 0.012, RP.LIP), at=((x0 + x1) / 2, y - 0.008, z - RP.SHELF_T + RP.LIP / 2 - 0.004),
          mat='glow_cyan' if lit else 'rt_lamp_dead')


def _remnants(m, rng, x0, x1, y, z, hmax, n):
    """What the looters left on a shelf: `n` things, most standing where they were, some knocked over."""
    for _ in range(n):
        x = rng.uniform(x0 + 0.1, x1 - 0.1)
        if rng.random() < 0.4:
            lying(m, rng, x, y + 0.12, z)
            continue
        kind = rng.choice(RP.KINDS)
        s = size(kind, rng, hmax, 0.25)
        item(m, kind, x, y + s['d'] / 2 + rng.uniform(0, 0.1), z, s, rng.choice(RP.LOUD), None)


def _fallen_shelf(m, x0, x1, y0, y1, z, drop, mat='rt_steel'):
    """A shelf come off its bracket at its +X end, its far end down `drop` on the shelf below."""
    ln = x1 - x0
    a = math.degrees(math.asin(min(0.95, drop / ln)))
    m.push(T(x0, (y0 + y1) / 2, z - RP.SHELF_T / 2) @ R(0, a, 0))
    m.box((ln, y1 - y0, RP.SHELF_T), at=(ln / 2, 0, 0), mat=mat)
    m.pop()


# ---------------------------------------------------------------------------------------------------- shelving, looted
def gondola_looted(name, title, tall=False):
    def make():
        rng = random.Random(name)
        m = Mesh(name)
        hg = 2.1 if tall else 1.5
        levels = TALL if tall else LOW
        x0, x1 = -L / 2, L / 2
        plinth(m, x0, x1, D)
        m.box((x1 - x0, 0.08, hg - 0.12), at=(0, 0, 0.06 + hg / 2), mat='rt_cream')
        for s in (-1, 1):
            pinstripe(m, x0, x1, s * 0.046, hg - 0.12)
        for k in range(4):
            m.box((0.05, 0.12, hg), at=(x0 + 0.03 + k * (x1 - x0 - 0.06) / 3, 0, hg / 2), mat='rt_steel')
        down = rng.randrange(1, len(levels))                       # the shelf that came down, on the front
        for turn in (0, 180):
            m.push(R(0, 0, turn))
            for i, z in enumerate(levels):
                y0 = -D / 2 + 0.03
                if i and turn == 0 and i == down:
                    _fallen_shelf(m, x0 + 0.03, x1 - 0.03, y0, -0.04, z, z - levels[i - 1] - 0.05)
                elif i:
                    shelf(m, x0 + 0.03, x1 - 0.03, y0, -0.04, z, lip=False)
                    _lip(m, x0 + 0.03, x1 - 0.03, y0, z, rng.random() < 0.5)
                top = levels[i + 1] if i + 1 < len(levels) else hg
                _remnants(m, rng, x0, x1, y0 + 0.03, z, top - z - 0.1, rng.randint(0, 2))
            m.pop()
        for s in (-1, 1):                                          # what was knocked off, at its feet
            spill(m, rng, x0 + 0.2, x1 - 0.2, s * (D / 2 + 0.05), s * (D / 2 + 0.75), 6 if s < 0 else 4)
        pics = header(m, 2.9, 0.5, (0, 0, hg + 0.3), place='top', both=True)
        for x in (-0.9, 0.9):
            m.box((0.04, 0.04, 0.1), at=(x, 0, hg + 0.03), mat='rt_steel')
        return P(m, title, (L, hg, D), pictures=pics)
    return make


def wall_bay_looted():
    rng = random.Random('rt_shop_wall_bay_looted')
    m = Mesh('rt_shop_wall_bay_looted')
    w, d, hb = L, 0.6, 2.5
    plinth(m, -w / 2, w / 2, d, back=False)
    hole = (rng.uniform(-1.2, 0.2), 0.9)                       # where a back panel was torn out: x, width
    for (a, b) in ((-w / 2, hole[0]), (hole[0] + hole[1], w / 2)):
        m.box((b - a, 0.05, hb - 0.12), at=((a + b) / 2, d / 2 - 0.025, 0.06 + hb / 2), mat='rt_cream')
    m.box((hole[1], 0.02, hb - 0.12), at=(hole[0] + hole[1] / 2, d / 2 - 0.01, 0.06 + hb / 2), mat='rt_void')
    m.box((hole[1], 0.03, 1.2), at=(hole[0] + 0.6, -d / 2 - 0.35, 0.12), rot=(80, 0, 20), mat='rt_cream')   # the panel
    for x in (-w / 2 + 0.03, w / 2 - 0.03):
        m.box((0.06, d, hb), at=(x, 0, hb / 2), mat='rt_navy')
    levels = (0.12, 0.48, 0.84, 1.2, 1.56, 1.92)
    down = rng.choice((2, 3, 4))
    for i, z in enumerate(levels):
        y0, y1 = -d / 2 + 0.05, d / 2 - 0.05
        if i == down:
            _fallen_shelf(m, -w / 2 + 0.06, w / 2 - 0.06, y0, y1, z, z - levels[i - 1] - 0.05)
        elif i:
            shelf(m, -w / 2 + 0.06, w / 2 - 0.06, y0, y1, z, lip=False)
            _lip(m, -w / 2 + 0.06, w / 2 - 0.06, y0, z, rng.random() < 0.4)
        top = levels[i + 1] if i + 1 < len(levels) else 2.12
        _remnants(m, rng, -w / 2, w / 2, y0 + 0.03, z, top - z - 0.09, rng.randint(0, 2))
    m.box((w, d, 0.04), at=(0, 0, 2.14), mat='rt_steel')
    m.box((w / 2 - 0.06, 0.012, 0.02), at=(-w / 4, -d / 2 + 0.05, 2.11), mat='glow_cyan')     # half its light still on
    m.box((w / 2 - 0.06, 0.012, 0.02), at=(w / 4, -d / 2 + 0.05, 2.11), mat='rt_lamp_dead')
    spill(m, rng, -w / 2 + 0.2, w / 2 - 0.2, -d / 2 - 0.05, -d / 2 - 0.85, 9)
    pics = header(m, w, 0.36, (0, -0.06, 2.34), d=d - 0.12, place='top')
    return P(m, 'Wall Shelving, Looted', (w, hb, d), pictures=pics)


def gondola_fallen():
    """A low gondola pushed over onto its face: it lies across its cell, its back up, its top toward -Y."""
    rng = random.Random('rt_shop_gondola_fallen')
    m = Mesh('rt_shop_gondola_fallen')
    hg, x0, x1 = 1.5, -L / 2, L / 2
    m.push(T(0, hg / 2, D / 2) @ R(90, 0, 0))                  # standing up = -Y here; its back (+Y) = up
    plinth(m, x0, x1, D)
    m.box((x1 - x0, 0.08, hg - 0.12), at=(0, 0, 0.06 + hg / 2), mat='rt_cream')
    pinstripe(m, x0, x1, 0.046, hg - 0.12)
    for k in range(4):
        m.box((0.05, 0.12, hg), at=(x0 + 0.03 + k * (x1 - x0 - 0.06) / 3, 0, hg / 2), mat='rt_steel')
    for turn in (0, 180):
        m.push(R(0, 0, turn))
        for i, z in enumerate(LOW):
            if i:
                shelf(m, x0 + 0.03, x1 - 0.03, -D / 2 + 0.03, -0.04, z, lip=False)
                _lip(m, x0 + 0.03, x1 - 0.03, -D / 2 + 0.03, z, False)
        m.pop()
    m.pop()
    for _ in range(6):                                         # what is left in the troughs facing up
        lying(m, rng, rng.uniform(x0 + 0.2, x1 - 0.2), rng.uniform(-0.5, 0.5), D + 0.02)
    spill(m, rng, x0, x1, -hg / 2 - 0.1, -hg / 2 - 1.1, 16)    # thrown out beyond its top as it went over
    spill(m, rng, x0 + 0.4, x1 - 0.4, hg / 2 + 0.1, hg / 2 + 0.4, 3)
    m.push(T(0.3, -hg / 2 - 0.45, 0.035) @ R(0, 0, 7))         # its header, on the floor
    m.box((2.9, 0.5, 0.06), mat='rt_navy')
    for y in (-0.262, 0.262):
        m.box((2.92, 0.024, 0.08), at=(0, y, 0), mat='rt_steel')
    m.pop()
    return P(m, 'Fallen Gondola', (L, D, hg))


# ---------------------------------------------------------------------------------------------------- glass, smashed
def cabinet_smashed():
    rng = random.Random('rt_shop_cabinet_smashed')
    m = Mesh('rt_shop_cabinet_smashed')
    w, d, h = 1.3, 0.55, 2.3
    plinth(m, -w / 2, w / 2, d, back=False)
    for x in (-w / 2 + 0.03, w / 2 - 0.03):
        m.box((0.06, d, h), at=(x, 0, h / 2), mat='rt_navy')
    m.box((w, d, 0.12), at=(0, 0, h - 0.06), mat='rt_navy')
    m.box((w, 0.04, h), at=(0, d / 2 - 0.02, h / 2), mat='rt_cream')
    m.box((w - 0.16, 0.012, 0.02), at=(0, -d / 2 + 0.08, h - 0.14), mat='rt_glow_fail')       # its lamp, failing
    levels = (0.12, 0.56, 1.0, 1.44, 1.86)
    for i, z in enumerate(levels):
        if i == 3:
            _fallen_shelf(m, -w / 2 + 0.06, w / 2 - 0.06, -d / 2 + 0.08, d / 2 - 0.04, z, 0.3)
        elif i:
            shelf(m, -w / 2 + 0.06, w / 2 - 0.06, -d / 2 + 0.08, d / 2 - 0.04, z, lip=False)
            _lip(m, -w / 2 + 0.06, w / 2 - 0.06, -d / 2 + 0.08, z, i != 1)
        if i != 2:
            top = levels[i + 1] if i + 1 < len(levels) else h - 0.14
            _remnants(m, rng, -w / 2, w / 2, -d / 2 + 0.1, z, top - z - 0.1, rng.randint(0, 2))
    slots = [[x, 1.0, 0.0] for x in (-0.38, 0.0, 0.38)]                                   # the loot's shelf
    zc, zh = 0.12 + (h - 0.3) / 2, h - 0.3
    m.push(T(-w / 2 + 0.06, -d / 2 + 0.02, 0) @ R(0, 0, -78))                            # the left door, torn open
    for xx in (0.02, w / 2 - 0.1):
        m.box((0.03, 0.03, zh), at=(xx, 0, zc), mat='chrome')
    jagged(m, rng, 0.035, w / 2 - 0.115, 0.12, h - 0.18, reach=0.18)
    m.pop()
    for xx in (0.04, w / 2 - 0.04):                                                         # the right one, its glass
        m.box((0.03, 0.03, zh), at=(xx, -d / 2 + 0.02, zc), mat='chrome')
    jagged(m, rng, 0.055, w / 2 - 0.055, 0.12, h - 0.18, y=-d / 2 + 0.02, reach=0.3)
    glass_floor(m, rng, -w / 2 - 0.2, w / 2 + 0.3, -d / 2 - 0.05, -d / 2 - 1.0, 18)
    spill(m, rng, -w / 2, w / 2, -d / 2 - 0.1, -d / 2 - 0.7, 3)
    return P(m, 'Display Cabinet, Smashed', (w, h, d), slots=slots)


def case_smashed():
    rng = random.Random('rt_shop_case_smashed')
    m = Mesh('rt_shop_case_smashed')
    w, d, h0, h = 1.8, 0.7, 0.55, 1.05
    plinth(m, -w / 2, w / 2, d)
    m.box((w, d, h0 - 0.12), at=(0, 0, 0.12 + (h0 - 0.12) / 2), mat='rt_navy')
    m.box((w + 0.01, d + 0.01, 0.1), at=(0, 0, 0.42), mat='rt_cream')
    pinstripe(m, -w / 2, w / 2, -d / 2 - 0.008, 0.4)
    m.box((w - 0.04, d - 0.04, 0.02), at=(0, 0, h0 + 0.01), mat='rt_steel')
    m.box((w - 0.1, d / 2 - 0.05, 0.16), at=(0, d / 4 - 0.01, h0 + 0.08), mat='rt_cream')
    _remnants(m, rng, -w / 2, w / 2, 0.04, h0 + 0.16, 0.24, 2)
    for x in (-w / 2 + 0.015, w / 2 - 0.015):
        for y in (-d / 2 + 0.015, d / 2 - 0.015):
            m.box((0.03, 0.03, h - h0), at=(x, y, (h + h0) / 2), mat='chrome')
    m.box((w - 0.03, 0.01, h - h0 - 0.02), at=(0, d / 2 - 0.015, (h + h0) / 2), mat='pane')     # the back, whole
    m.box((0.01, d - 0.03, h - h0 - 0.02), at=(w / 2 - 0.015, 0, (h + h0) / 2), mat='pane')     # one end, whole
    jagged(m, rng, -w / 2 + 0.03, w / 2 - 0.03, h0 + 0.01, h - 0.01, y=-d / 2 + 0.015, reach=0.16)   # the front
    for pts in ([(-w / 2, d / 2), (-w / 2, 0.05), (-0.35, d / 2)], [(0.4, d / 2), (w / 2, -0.1), (w / 2, d / 2)]):
        shard(m, pts, at=(0, 0, h - 0.006))                                                    # what is left of its lid
    glass_floor(m, rng, -w / 2 + 0.1, w / 2 - 0.1, -d / 2 + 0.08, -0.05, 10, z=h0 + 0.02)      # on its deck ...
    glass_floor(m, rng, -w / 2 - 0.2, w / 2 + 0.2, -d / 2 - 0.05, -d / 2 - 0.9, 16)             # ... and the floor
    slots = [[x, h0 + 0.02, 0.17] for x in (-0.55, 0.55)]
    return P(m, 'Display Counter, Smashed', (w, h, d), slots=slots)


# ---------------------------------------------------------------------------------------------------- checkout, wrecked
def _kiosk(m, rng, y0, screen='dead', arm=True):
    """A checkout kiosk as kits_robotorium_retail3's, its screen dead or smashed, its light out, its arm whole or
    snapped (the stump left, the rest on the floor)."""
    d = 0.55
    m.push(T(0, y0 + d / 2, 0))
    plinth(m, -0.38, 0.38, d, back=False)
    m.box((0.76, d, 0.8), at=(0, 0, 0.52), mat='rt_cream')
    pinstripe(m, -0.38, 0.38, -d / 2 - 0.006, 0.82)
    m.box((0.5, 0.36, 0.03), at=(-0.05, -0.04, 0.935), mat='rt_navy')
    m.box((0.4, 0.012, 0.012), at=(-0.05, -0.1, 0.952), mat='rt_lamp_dead')
    m.box((0.06, 0.06, 0.4), at=(0, 0.2, 1.12), mat='rt_navy')
    m.push(T(0, 0.17, 1.42) @ R(-18, 0, 0))
    m.box((0.5, 0.05, 0.38), mat='rt_navy')
    m.box((0.44, 0.01, 0.32), at=(0, -0.028, 0), mat='rt_void')
    if screen == 'smashed':
        jagged(m, rng, -0.22, 0.22, -0.16, 0.16, y=-0.034, reach=0.1)
    m.pop()
    m.cyl(0.03, 0.14, at=(-0.3, -0.18, 1.0), mat='rt_navy', seg=8)
    m.box((0.36, 0.42, 0.04), at=(0.55, 0, 0.78), mat='rt_steel')
    m.box((0.04, 0.42, 0.76), at=(0.71, 0, 0.38), mat='rt_navy')
    m.pop()
    if arm:
        m.tube([(0.25, -0.25, 2.2), (0.5, y0 + 0.6, 1.85)], 0.035, mat='chrome', seg=6)
        m.ball(0.07, at=(0.25, -0.25, 2.2), mat='rt_navy', seg=8)


def checkout_wrecked():
    rng = random.Random('rt_shop_checkout_wrecked')
    m = Mesh('rt_shop_checkout_wrecked')
    m.cyl(0.36, 2.55, at=(0, 0, 1.275), mat='rt_navy', seg=8)
    m.cyl(0.365, 0.16, at=(0, 0, 1.0), mat='rt_cream', seg=8)
    for k, (screen, arm) in enumerate((('smashed', True), (None, False), ('dead', False), ('smashed', True))):
        m.push(R(0, 0, 90 * k))
        if screen:
            _kiosk(m, rng, -1.25, screen, arm)
        else:                                                      # torn off: its bolts, its cables hanging
            for x in (-0.2, 0.2):
                cable(m, (x, -0.36, 0.9), (x * 1.5, -0.9, 0.02), sag=-0.1, r=0.014)
            m.box((0.5, 0.04, 0.4), at=(0, -0.36, 0.6), mat='rt_steel')
        m.pop()
    m.push(T(1.15, -0.55, 0.38) @ R(0, 0, -35) @ R(0, -90, 0))      # the kiosk torn off, on its side beside the island
    _kiosk(m, rng, -0.275, 'smashed', False)
    m.pop()
    m.tube([(-0.5, 0.25, 0.04), (-1.1, 0.6, 0.04), (-1.25, 0.2, 0.04)], 0.03, mat='chrome', seg=6)  # a snapped arm
    m.ring(0.5, 0.03, at=(0, 0, 2.55), mat='rt_lamp_dead', seg=24, tseg=6)
    pics = {}
    for place, turn in (('top', 0), ('top_b', 180)):                # two of the crown's four signs left
        m.push(R(0, 0, turn))
        sp = header(m, 0.92, 0.34, (0, -0.42, 2.82), d=0.06, place='top')['top']
        m.pop()
        a = math.radians(turn)
        x, y, z = sp['at']
        sp['at'] = (round(x * math.cos(a) - y * math.sin(a), 4), round(x * math.sin(a) + y * math.cos(a), 4), z)
        sp['turn'] = turn
        sp['glow'] = 0.35
        pics[place] = sp
    for turn in (90, 270):                                          # the other two: their frames, empty
        m.push(R(0, 0, turn))
        m.box((0.95, 0.024, 0.024), at=(0, -0.42, 3.0), mat='rt_steel')
        m.pop()
    m.box((0.9, 0.9, 0.04), at=(0, 0, 3.0), mat='chrome')
    litter(m, rng, -1.8, 1.8, -1.8, 1.8, 14)
    return P(m, 'Self-Checkout Island, Wrecked', (2.5, 1.2, 2.5), solids=[[0, 1.9, 0, 0.8, 1.4, 0.8]], pictures=pics)


# ---------------------------------------------------------------------------------------------------- clothes, floor
def rail_fallen():
    rng = random.Random('rt_shop_rail_fallen')
    m = Mesh('rt_shop_rail_fallen')
    m.push(T(0, 0.6, 0.05) @ R(84, 0, 12))                     # the rail on its back
    for x in (-0.8, 0.8):
        m.box((0.08, 0.55, 0.05), at=(x, 0, 0.025), mat='rt_navy')
        m.cyl(0.022, 1.55, at=(x, 0, 0.8), mat='chrome', seg=8)
    m.cyl(0.018, 1.64, at=(0, 0, 1.56), rot=(0, 90, 0), mat='chrome', seg=8)
    m.pop()
    kinds = sorted(GARMENTS)
    for k in range(9):                                         # its clothes, in a heap on the floor
        c1, c2 = outfit(rng, RP.LOUD, RP.DULL)
        x, y = rng.uniform(-1.0, 1.0), rng.uniform(-1.3, 0.4)
        m.push(T(x, y, 0.05 + 0.03 * k) @ R(0, 0, rng.uniform(0, 360)) @ R(-90, 0, 0) @ T(0, 0, 0.5) @ S_FLAT)
        hang(m, rng.choice(kinds), (0, 0, 0), c1, c2)
        m.pop()
    return P(m, 'Garment Rail, Knocked Down', (2.0, 0.4, 2.0))



# ---------------------------------------------------------------------------------------------------- the shop front
def window_smashed():
    rng = random.Random('rt_window_smashed')
    m = Mesh('rt_window_smashed')
    WW, Z0, Z1 = 3.0, 0.95, 2.85                               # as props.window_obs
    side = (C - WW) / 2
    for s in (-1, 1):
        m.box((side, DT, H), at=(s * (WW / 2 + side / 2), 0, H / 2), mat='hull_dark')
        m.box((0.12, DT + 0.14, Z1 - Z0 + 0.2), at=(s * (WW / 2 + 0.06), 0, (Z0 + Z1) / 2), mat='trim', bevel=0.03)
    m.box((WW, DT, Z0), at=(0, 0, Z0 / 2), mat='hull_dark')
    m.box((WW, DT, H - Z1), at=(0, 0, Z1 + (H - Z1) / 2), mat='hull_dark')
    for f in (-1, 1):
        m.push(T(0, f * DT / 2, 0) @ R(90, 0, 0 if f < 0 else 180))
        plates(m, rng, -C / 2, 0.05, C / 2, Z0 - 0.08, min_size=0.4, thick=(0.03, 0.07))
        plates(m, rng, -C / 2, Z1 + 0.1, C / 2, H - 0.05, min_size=0.4, thick=(0.03, 0.07))
        m.pop()
        m.box((WW + 0.3, 0.1, 0.12), at=(0, f * (DT / 2 + 0.03), Z0 - 0.02), mat='trim', bevel=0.03)
        m.box((WW + 0.3, 0.1, 0.12), at=(0, f * (DT / 2 + 0.03), Z1 + 0.02), mat='trim', bevel=0.03)
        m.box((0.9, 0.02, 0.06), at=(0, f * (DT / 2 + 0.085), Z1 + 0.02), mat='rt_lamp_dead')
    m.box((0.07, 0.16, Z1 - Z0), at=(-0.5, 0, (Z0 + Z1) / 2), mat='trim')                 # one mullion standing,
    m.box((0.07, 0.16, 0.7), at=(0.5, 0, Z1 - 0.35), mat='trim')                            # the other snapped,
    m.box((0.07, 0.16, 1.1), at=(0.62, -0.25, Z0 + 0.45), rot=(14, -10, 0), mat='trim')    # its foot bent out
    for (a, b) in ((-WW / 2, -0.535), (-0.465, WW / 2)):
        jagged(m, rng, a, b, Z0, Z1, reach=0.45, t=0.01)
    glass_floor(m, rng, -1.7, 1.7, -0.5, -1.8, 26)                                          # glass both sides
    glass_floor(m, rng, -1.5, 1.5, 0.5, 1.5, 14)
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


PROPS = {'rt_shop_gondola_looted': gondola_looted('rt_shop_gondola_looted', 'Gondola, Looted'),
         'rt_shop_gondola_tall_looted': gondola_looted('rt_shop_gondola_tall_looted', 'Tall Gondola, Looted', tall=True),
         'rt_shop_wall_bay_looted': wall_bay_looted, 'rt_shop_gondola_fallen': gondola_fallen,
         'rt_shop_cabinet_smashed': cabinet_smashed, 'rt_shop_case_smashed': case_smashed,
         'rt_shop_checkout_wrecked': checkout_wrecked, 'rt_shop_rail_fallen': rail_fallen,
         'rt_window_smashed': window_smashed}
