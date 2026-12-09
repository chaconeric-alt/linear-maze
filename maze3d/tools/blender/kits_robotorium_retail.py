"""kits_robotorium_retail.py - the Robotorium's shop shelving (Eric, 9 Dec: "create some generic, but high-tech,
have-not-looking assets for shelving units, end-units, display cases or tables, etc. ... so we can quickly create and test
various retail bays, understand spacing and distance and so-on, and then replace them with custom assets where
necessary"). Part of the Robotorium kit (kits_robotorium.py's PROPS); the family's parts and the goods on the shelves
are robotorium_retail_parts.py.

  rt_shop_gondola        an island run of shelving, a cell long (3.9 m, so runs of cells meet), double-sided, low
                         enough to see over (1.5 m): stocked both sides, a header blade on top ("top", "top_b")
  rt_shop_gondola_end    the same with an end unit built on at its +X end, facing out along the run ("end")
  rt_shop_gondola_tall   2.1 m, five shelves a side: aisles you cannot see over; _tall_end with its end unit
  rt_shop_gondola_picked the low one, picked over: runs of gaps, a box knocked over
  rt_shop_wall_bay       wall shelving a cell wide (3.9 m), 2.5 m tall, six shelves, a lit header ("top")
  rt_shop_wall_bay_short 3.2 m, for a corner (where two runs meet); rt_shop_wall_bay_picked, picked over
  rt_shop_endcap         a free-standing promotional unit: stepped shelves under a big header on two posts ("top")
  rt_shop_cabinet        a tall glass-doored cabinet, lit inside, goods on its shelves and places for loot (slots)

A gondola's long side is X: put it facing north or south for a run east to west, east or west for north to south. The
end unit is at local +X: for a run east to west, face "s" puts it at the east end, "n" at the west; for a run north to
south, "e" at the north end, "w" at the south. Each stands centred on its cell.
"""
import random
from mz import Mesh, T, R
import kits_grand as G
import robotorium_retail_parts as RP
from robotorium_retail_parts import plinth, shelf, header, pinstripe, stock

P = G.P
L = 3.9                         # a run's length: a cell, less a gap so runs of cells meet
D = 1.1                         # a gondola's depth, both sides
CAP = 0.5                       # an end unit's depth along the run
LOW = (0.12, 0.52, 0.92)        # a low gondola's shelves: the plinth's deck, then two
TALL = (0.12, 0.5, 0.88, 1.26, 1.64)


# ---------------------------------------------------------------------------------------------------- gondolas
def gondola(name, title, tall=False, end=False, fill=1.0):
    def make():
        rng = random.Random(name)
        m = Mesh(name)
        hg = 2.1 if tall else 1.5
        levels = TALL if tall else LOW
        x0, x1 = -L / 2, L / 2 - (CAP if end else 0)
        plinth(m, x0, x1, D)
        m.box((x1 - x0, 0.08, hg - 0.12), at=((x0 + x1) / 2, 0, 0.06 + hg / 2), mat='rt_cream')        # the spine
        for s in (-1, 1):
            pinstripe(m, x0, x1, s * 0.046, hg - 0.12)
        for k in range(4):                                                                          # its uprights
            m.box((0.05, 0.12, hg), at=(x0 + 0.03 + k * (x1 - x0 - 0.06) / 3, 0, hg / 2), mat='rt_steel')
        for turn in (0, 180):
            m.push(R(0, 0, turn))
            a, b = (x0, x1) if turn == 0 else (-x1, -x0)
            for i, z in enumerate(levels):
                if i:
                    shelf(m, a + 0.03, b - 0.03, -D / 2 + 0.03, -0.04, z)
                top = levels[i + 1] if i + 1 < len(levels) else hg
                stock(m, rng, a + 0.06, b - 0.06, -D / 2 + 0.06, z, top - z - 0.1, depth=D / 2 - 0.12, fill=fill)
            m.pop()
        pics = header(m, min(2.9, x1 - x0 - 0.3), 0.5, ((x0 + x1) / 2, 0, hg + 0.3), place='top', both=True)
        for x in ((x0 + x1) / 2 - 0.9, (x0 + x1) / 2 + 0.9):
            m.box((0.04, 0.04, 0.1), at=(x, 0, hg + 0.03), mat='rt_steel')
        if end:
            pics.update(_end_unit(m, rng, x1, hg, levels, fill))
        return P(m, title, (L, hg, D), pictures=pics)
    return make


def _end_unit(m, rng, x1, hg, levels, fill):
    """The end of a run: shelves facing out along it (+X), a header of its own ("end")."""
    m.push(T(x1 + CAP / 2, 0, 0) @ R(0, 0, 90))                     # its front, -Y here, looks +X
    plinth(m, -D / 2, D / 2, CAP, back=False)
    m.box((D, 0.06, hg - 0.12), at=(0, CAP / 2 - 0.03, 0.06 + hg / 2), mat='rt_cream')     # its back, on the spine's end
    for s in (-1, 1):
        m.box((0.05, CAP, hg), at=(s * (D / 2 - 0.025), 0, hg / 2), mat='rt_navy')          # its sides
    pinstripe(m, -D / 2 + 0.05, D / 2 - 0.05, CAP / 2 - 0.064, hg - 0.12)
    for i, z in enumerate(levels):
        if i:
            shelf(m, -D / 2 + 0.05, D / 2 - 0.05, -CAP / 2 + 0.03, CAP / 2 - 0.06, z)
        top = levels[i + 1] if i + 1 < len(levels) else hg
        stock(m, rng, -D / 2 + 0.08, D / 2 - 0.08, -CAP / 2 + 0.06, z, top - z - 0.1, depth=CAP - 0.16, fill=fill)
    pics = header(m, D - 0.1, 0.22, (0, 0, hg + 0.05), d=CAP - 0.1, place='end')
    m.pop()
    sp = pics['end']                                                 # (the place, written back in the piece's frame)
    sp['at'] = (x1 + CAP / 2 + (CAP - 0.1) / 2 + 0.002, 0, hg + 0.05)
    sp['turn'] = 90
    return pics


# ---------------------------------------------------------------------------------------------------- along the wall
def wall_bay(name, title, w=L, fill=1.0):
    def make():
        rng = random.Random(name)
        m = Mesh(name)
        d, hb = 0.6, 2.5
        plinth(m, -w / 2, w / 2, d, back=False)
        m.box((w, 0.05, hb - 0.12), at=(0, d / 2 - 0.025, 0.06 + hb / 2), mat='rt_cream')           # its back
        for x in (-w / 2 + 0.03, w / 2 - 0.03):
            m.box((0.06, d, hb), at=(x, 0, hb / 2), mat='rt_navy')                                  # its ends
        for x in (-w / 6, w / 6):
            m.box((0.04, 0.03, hb - 0.5), at=(x, d / 2 - 0.065, 0.12 + (hb - 0.5) / 2), mat='rt_steel')
        levels = (0.12, 0.48, 0.84, 1.2, 1.56, 1.92)
        for i, z in enumerate(levels):
            if i:
                shelf(m, -w / 2 + 0.06, w / 2 - 0.06, -d / 2 + 0.05, d / 2 - 0.05, z)
            top = levels[i + 1] if i + 1 < len(levels) else 2.12
            stock(m, rng, -w / 2 + 0.1, w / 2 - 0.1, -d / 2 + 0.08, z, top - z - 0.09, depth=d - 0.18, fill=fill)
        m.box((w, d, 0.04), at=(0, 0, 2.14), mat='rt_steel')                                       # the canopy over them
        m.box((w - 0.12, 0.012, 0.02), at=(0, -d / 2 + 0.05, 2.11), mat='glow_cyan')               # lighting them
        pics = header(m, w, 0.36, (0, -0.06, 2.34), d=d - 0.12, place='top')
        return P(m, title, (w, hb, d), pictures=pics)
    return make


# ---------------------------------------------------------------------------------------------------- promotions
def endcap():
    """A free-standing promotional unit: three stepped shelves rising to the back under a big lit header on two posts,
    pink light under each step (what is on offer)."""
    rng = random.Random('rt_shop_endcap')
    m = Mesh('rt_shop_endcap')
    w, d = 1.3, 0.7
    plinth(m, -w / 2, w / 2, d)
    for k, (y0, z) in enumerate(((-0.33, 0.42), (-0.14, 0.78), (0.05, 1.14))):
        m.box((w - 0.08, d / 2 - y0, z - 0.12), at=(0, (y0 + d / 2) / 2, 0.12 + (z - 0.12) / 2), mat='rt_cream')
        m.box((w - 0.12, 0.012, 0.03), at=(0, y0 - 0.006, z - 0.03), mat='rt_glow_pk')
        stock(m, rng, -w / 2 + 0.08, w / 2 - 0.08, y0 + 0.03, z, 0.3, depth=0.16)
    pinstripe(m, -w / 2 + 0.04, w / 2 - 0.04, -0.33 - 0.002, 0.2)
    for x in (-w / 2 + 0.06, w / 2 - 0.06):
        m.cyl(0.025, 2.3, at=(x, d / 2 - 0.08, 1.15), mat='chrome', seg=8)
    pics = header(m, w, 0.46, (0, d / 2 - 0.08, 2.2), d=0.08, place='top', both=True)
    pics['top']['size'] = (w - 0.1, 0.4)                                                           # its own: 3:1
    pics['top_b']['size'] = (w - 0.1, 0.4)
    return P(m, 'Promotional End Unit', (w, 1.4, d), pictures=pics)


def cabinet():
    """A tall cabinet with glass doors, lit inside: goods on its shelves, and places on the middle two for loot."""
    rng = random.Random('rt_shop_cabinet')
    m = Mesh('rt_shop_cabinet')
    w, d, h = 1.3, 0.55, 2.3
    plinth(m, -w / 2, w / 2, d, back=False)
    for x in (-w / 2 + 0.03, w / 2 - 0.03):
        m.box((0.06, d, h), at=(x, 0, h / 2), mat='rt_navy')
    m.box((w, d, 0.12), at=(0, 0, h - 0.06), mat='rt_navy')
    m.box((w, 0.04, h), at=(0, d / 2 - 0.02, h / 2), mat='rt_cream')
    m.box((w - 0.16, 0.012, 0.02), at=(0, -d / 2 + 0.08, h - 0.14), mat='glow_cyan')               # its lamp inside
    levels = (0.12, 0.56, 1.0, 1.44, 1.86)
    slots = []
    for i, z in enumerate(levels):
        if i:
            shelf(m, -w / 2 + 0.06, w / 2 - 0.06, -d / 2 + 0.08, d / 2 - 0.04, z)
        if i in (2, 3):                                                                           # the loot's shelves
            slots += [[x, z, 0.0] for x in (-0.38, 0.0, 0.38)]
            continue
        top = levels[i + 1] if i + 1 < len(levels) else h - 0.14
        stock(m, rng, -w / 2 + 0.1, w / 2 - 0.1, -d / 2 + 0.1, z, top - z - 0.1, depth=d - 0.2)
    for x in (-w / 4 + 0.015, w / 4 - 0.015):                                                     # the doors
        m.box((w / 2 - 0.09, 0.012, h - 0.3), at=(x, -d / 2 + 0.02, 0.12 + (h - 0.3) / 2), mat='pane')
        for xx in (x - w / 4 + 0.05, x + w / 4 - 0.05):
            m.box((0.03, 0.03, h - 0.3), at=(xx, -d / 2 + 0.02, 0.12 + (h - 0.3) / 2), mat='chrome')
        m.box((0.02, 0.04, 0.3), at=(x + (0.2 if x < 0 else -0.2), -d / 2 - 0.01, 1.1), mat='chrome')   # handles
    return P(m, 'Display Cabinet', (w, h, d), slots=slots)


PROPS = {
    'rt_shop_gondola': gondola('rt_shop_gondola', 'Gondola Shelving'),
    'rt_shop_gondola_end': gondola('rt_shop_gondola_end', 'Gondola Shelving (End)', end=True),
    'rt_shop_gondola_tall': gondola('rt_shop_gondola_tall', 'Tall Gondola Shelving', tall=True),
    'rt_shop_gondola_tall_end': gondola('rt_shop_gondola_tall_end', 'Tall Gondola Shelving (End)', tall=True, end=True),
    'rt_shop_gondola_picked': gondola('rt_shop_gondola_picked', 'Gondola Shelving (Picked Over)', fill=0.45),
    'rt_shop_wall_bay': wall_bay('rt_shop_wall_bay', 'Wall Shelving'),
    'rt_shop_wall_bay_short': wall_bay('rt_shop_wall_bay_short', 'Wall Shelving (Short)', w=3.2),
    'rt_shop_wall_bay_picked': wall_bay('rt_shop_wall_bay_picked', 'Wall Shelving (Picked Over)', fill=0.4),
    'rt_shop_endcap': endcap, 'rt_shop_cabinet': cabinet,
}
