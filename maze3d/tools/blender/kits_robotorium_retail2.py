"""kits_robotorium_retail2.py - the Robotorium's shop floor pieces that are not shelving (Eric, 9 Dec: "display cases or
tables, etc."): what a free-flow, boutique or angular shop is furnished with, and the floor's way-finding. Part of the
Robotorium kit (kits_robotorium.py's PROPS); the family's parts and the goods are robotorium_retail_parts.py.

  rt_shop_case         a glass display counter, lit inside: goods on a tier at the back, three places for loot (slots)
  rt_shop_tower        a round glass tower, its carousel of shelves turning slowly inside
  rt_shop_table        nesting tables, a low one tucked under a tall one, folded goods and gadgets on them
  rt_shop_plinths      three plinths of three heights, lit at the edge, a turntable and a place for loot on each
  rt_shop_rail         a straight garment rail, things hanging on it; rt_shop_rail_round, a round one
  rt_shop_bin          a hexagonal dump bin heaped with goods, its sign on a pole ("top", "top_b")
  rt_shop_marker       an aisle marker: a lit panel on a pole ("top", "top_b": an aisle's number)
  rt_shop_queue        three stanchions and their belts: the line for the checkout
"""
import math
import random
from mz import Mesh, T, R
import kits_grand as G
import robotorium_retail_parts as RP
from robotorium_retail_parts import plinth, header, pinstripe, stock, item, size, g

P = G.P
LAMP = G.LAMP


def case():
    """A display counter: a navy base with the cream band, a glass box on it lit from inside, a stepped tier of goods
    at the back; the front of its deck left for the loot a level puts there (slots)."""
    rng = random.Random('rt_shop_case')
    m = Mesh('rt_shop_case')
    w, d, h0, h = 1.8, 0.7, 0.55, 1.05
    plinth(m, -w / 2, w / 2, d)
    m.box((w, d, h0 - 0.12), at=(0, 0, 0.12 + (h0 - 0.12) / 2), mat='rt_navy')
    m.box((w + 0.01, d + 0.01, 0.1), at=(0, 0, 0.42), mat='rt_cream')
    pinstripe(m, -w / 2, w / 2, -d / 2 - 0.008, 0.4)
    m.box((w - 0.04, d - 0.04, 0.02), at=(0, 0, h0 + 0.01), mat='rt_steel')                # its deck
    m.box((w - 0.1, d / 2 - 0.05, 0.16), at=(0, d / 4 - 0.01, h0 + 0.08), mat='rt_cream')     # the tier at the back
    stock(m, rng, -w / 2 + 0.08, w / 2 - 0.08, 0.04, h0 + 0.16, 0.26, depth=0.2, kinds=('gadget', 'jar', 'can'))
    for x in (-w / 2 + 0.015, w / 2 - 0.015):
        for y in (-d / 2 + 0.015, d / 2 - 0.015):
            m.box((0.03, 0.03, h - h0), at=(x, y, (h + h0) / 2), mat='chrome')
    for y in (-d / 2 + 0.015, d / 2 - 0.015):
        m.box((w - 0.03, 0.01, h - h0 - 0.02), at=(0, y, (h + h0) / 2), mat='pane')
    for x in (-w / 2 + 0.015, w / 2 - 0.015):
        m.box((0.01, d - 0.03, h - h0 - 0.02), at=(x, 0, (h + h0) / 2), mat='pane')
    m.box((w, d, 0.012), at=(0, 0, h), mat='pane')
    m.box((w - 0.06, 0.012, 0.015), at=(0, -d / 2 + 0.04, h - 0.03), mat='glow_cyan')        # its lamp, inside the lid
    slots = [[x, h0 + 0.02, 0.17] for x in (-0.55, 0.0, 0.55)]
    return P(m, 'Display Counter', (w, h, d), slots=slots)


def tower():
    """A round glass tower on a lit plinth: inside it a carousel of four round shelves on a pole, turning."""
    rng = random.Random('rt_shop_tower')
    m = Mesh('rt_shop_tower')
    m.cyl(0.5, 0.16, at=(0, 0, 0.08), mat='rt_navy', seg=20)
    m.cyl(0.505, 0.025, at=(0, 0, 0.09), mat='glow_cyan', seg=20)
    m.cyl(0.44, 1.98, at=(0, 0, 1.15), mat='pane', seg=20, caps=False)
    m.cyl(0.47, 0.14, at=(0, 0, 2.21), mat='chrome', seg=20)
    m.cyl(0.475, 0.025, at=(0, 0, 2.13), mat='glow_cyan', seg=20)
    m.cyl(0.46, 0.06, at=(0, 0, 0.19), mat='chrome', seg=20)
    car = Mesh('carousel')
    car.cyl(0.03, 2.0, at=(0, 0, 1.16), mat='chrome', seg=8)
    for z in (0.42, 0.84, 1.26, 1.68):
        car.cyl(0.38, 0.02, at=(0, 0, z - 0.01), mat='rt_steel', seg=16)
        kind = rng.choice(('box', 'bottle', 'jar', 'gadget', 'can'))
        s = size(kind, rng, 0.3, 0.12)
        c1, c2 = rng.choice(RP.LOUD), rng.choice(RP.DULL)
        n = 7
        for k in range(n):
            a = 2 * math.pi * k / n
            car.push(T(0.27 * math.cos(a), 0.27 * math.sin(a), z) @ R(0, 0, math.degrees(a) + 90))
            item(car, kind, 0, 0, 0, s, c1, c2)
            car.pop()
    objs = [m.to_object(), car.to_object(origin=(0, 0, 0))]
    return dict(objects=objs, meta=dict(type='prop', name='Display Tower', solid=(0.95, 2.3, 0.95), spin={'carousel': 14}))


def table():
    """Nesting tables: a tall one, and a low one slid half under it; folded goods on the low, boxed on the tall."""
    rng = random.Random('rt_shop_table')
    m = Mesh('rt_shop_table')
    for (w, y0, y1, z, legs) in ((1.5, -0.55, 0.3, 0.55, 'rt_navy'), (1.95, -0.05, 0.55, 0.95, 'chrome')):
        d, y = y1 - y0, (y0 + y1) / 2
        m.box((w, d, 0.05), at=(0, y, z - 0.025), mat='rt_cream')
        m.box((w - 0.1, 0.012, 0.02), at=(0, y0 + 0.03, z - 0.06), mat='glow_cyan')          # light under its lip
        pinstripe(m, -w / 2, w / 2, y0 - 0.007, z - 0.025)
        for x in (-w / 2 + 0.04, w / 2 - 0.04):
            m.box((0.06, d - 0.06, z - 0.05), at=(x, y, (z - 0.05) / 2), mat=legs)
    stock(m, rng, -0.68, 0.68, -0.5, 0.55, 0.18, depth=0.3, kinds=('fold',))
    stock(m, rng, -0.9, 0.9, 0.02, 0.95, 0.3, depth=0.4, kinds=('box', 'gadget', 'bottle'))
    return P(m, 'Nesting Tables', (1.95, 0.95, 1.1))


def plinths():
    """Three square plinths, 0.4, 0.7 and 1.0 m, in an L: cream with a navy foot, a lit edge round each top, a
    turntable on each, and a place for something on each (slots): a boutique's heroes."""
    m = Mesh('rt_shop_plinths')
    slots = []
    for (x, y, h, s) in ((-0.45, 0.2, 0.7, 0.6), (0.25, 0.25, 1.0, 0.5), (0.2, -0.4, 0.4, 0.55)):
        m.box((s, s, h - 0.1), at=(x, y, 0.1 + (h - 0.1) / 2), mat='rt_cream', bevel=0.01)
        m.box((s + 0.02, s + 0.02, 0.1), at=(x, y, 0.05), mat='rt_navy')
        for (dx, dy, sx, sy) in ((0, -1, 1, 0), (0, 1, 1, 0), (-1, 0, 0, 1), (1, 0, 0, 1)):
            m.box((sx * s + 0.012, sy * s + 0.012, 0.015), at=(x + dx * s / 2, y + dy * s / 2, h - 0.03), mat='glow_cyan')
        m.cyl(0.16, 0.025, at=(x, y, h + 0.012), mat='chrome', seg=16)
        slots.append([x, h + 0.03, -y])
    return P(m, 'Display Plinths', (1.2, 1.0, 1.2), slots=slots)


def _garment(m, rng, w, length, c1, c2):
    """A thing hanging: its hanger, its shoulders and its body, flat, the wide way along local X."""
    m.box((0.012, 0.012, 0.08), at=(0, 0, -0.04), mat='chrome')
    m.box((w * 0.8, 0.05, 0.08), at=(0, 0, -0.12), mat=g(c2))
    m.box((w, 0.04, length), at=(0, 0, -0.16 - length / 2), mat=g(c1))


def rail(round_=False):
    def make():
        name = 'rt_shop_rail_round' if round_ else 'rt_shop_rail'
        rng = random.Random(name)
        m = Mesh(name)
        cols = [rng.choice(RP.LOUD + RP.DULL) for _ in range(4)]
        if round_:
            m.cyl(0.55, 0.08, at=(0, 0, 0.04), mat='rt_navy', seg=16)
            m.cyl(0.555, 0.02, at=(0, 0, 0.05), mat='glow_cyan', seg=16)
            m.cyl(0.025, 1.4, at=(0, 0, 0.7), mat='chrome', seg=8)
            m.ring(0.55, 0.016, at=(0, 0, 1.38), mat='chrome', seg=24, tseg=6)
            for k in range(4):
                m.box((1.1, 0.025, 0.025), at=(0, 0, 1.38), rot=(0, 0, 45 * k), mat='chrome')
            for k in range(16):
                a = 2 * math.pi * k / 16
                m.push(T(0.55 * math.cos(a), 0.55 * math.sin(a), 1.38) @ R(0, 0, math.degrees(a)))
                _garment(m, rng, 0.42, rng.uniform(0.55, 0.85), cols[k // 4], rng.choice(RP.DULL))
                m.pop()
            return P(m, 'Round Rail', (1.4, 1.4, 1.4))
        for x in (-0.8, 0.8):
            m.box((0.08, 0.55, 0.05), at=(x, 0, 0.025), mat='rt_navy')
            m.cyl(0.022, 1.55, at=(x, 0, 0.8), mat='chrome', seg=8)
        m.cyl(0.018, 1.64, at=(0, 0, 1.56), rot=(0, 90, 0), mat='chrome', seg=8)
        m.box((1.5, 0.012, 0.02), at=(0, -0.27, 0.06), mat='glow_cyan')
        for k in range(12):
            m.push(T(-0.66 + k * 0.12, 0, 1.56) @ R(0, 0, 90))
            _garment(m, rng, 0.44, rng.uniform(0.6, 1.0), cols[k // 3], rng.choice(RP.DULL))
            m.pop()
        return P(m, 'Garment Rail', (1.7, 1.6, 0.55))
    return make


def bin_():
    """A hexagonal dump bin heaped with goods every which way, its sign on a pole at the back."""
    rng = random.Random('rt_shop_bin')
    m = Mesh('rt_shop_bin')
    m.cyl(0.5, 0.7, at=(0, 0, 0.35), mat='rt_navy', seg=6)
    m.cyl(0.505, 0.12, at=(0, 0, 0.45), mat='rt_cream', seg=6)
    m.cyl(0.515, 0.02, at=(0, 0, 0.06), mat='glow_cyan', seg=6)
    m.cyl(0.52, 0.04, at=(0, 0, 0.7), mat='chrome', seg=6)
    for k in range(26):
        a, r = rng.uniform(0, 2 * math.pi), 0.38 * math.sqrt(rng.random())
        kind = rng.choice(('box', 'can', 'gadget', 'jar'))
        s = size(kind, rng, 0.2, 0.15)
        m.push(T(r * math.cos(a), r * math.sin(a), 0.66 + 0.12 * (1 - r / 0.38) + rng.uniform(0, 0.06)) @
               R(rng.uniform(-50, 50), rng.uniform(-50, 50), rng.uniform(0, 360)))
        item(m, kind, 0, 0, -s['h'] / 2, s, rng.choice(RP.LOUD), rng.choice(RP.DULL))
        m.pop()
    m.cyl(0.02, 0.95, at=(0, 0.42, 1.12), mat='chrome', seg=8)
    pics = header(m, 0.7, 0.28, (0, 0.42, 1.68), d=0.04, place='top', both=True)
    return P(m, 'Dump Bin', (1.0, 0.8, 1.0), pictures=pics)


def marker():
    """An aisle marker: a lit panel high on a pole, the aisle's number on both faces."""
    m = Mesh('rt_shop_marker')
    m.box((0.45, 0.3, 0.08), at=(0, 0, 0.04), mat='rt_navy')
    m.box((0.38, 0.012, 0.02), at=(0, -0.156, 0.04), mat='glow_cyan')
    m.cyl(0.03, 2.5, at=(0, 0, 1.3), mat='chrome', seg=8)
    pics = header(m, 0.82, 0.58, (0, 0, 2.8), d=0.08, place='top', both=True)
    for k in pics:
        pics[k]['size'] = (0.7, 0.5)
    return P(m, 'Aisle Marker', (0.45, 2.0, 0.3), pictures=pics)


def queue():
    """Three stanchions in a row and the belts between: the line for the checkout."""
    m = Mesh('rt_shop_queue')
    for x in (-1.4, 0.0, 1.4):
        m.cyl(0.16, 0.03, at=(x, 0, 0.015), mat='rt_navy', seg=12)
        m.cyl(0.024, 0.92, at=(x, 0, 0.47), mat='chrome', seg=8)
        m.cyl(0.04, 0.06, at=(x, 0, 0.93), mat='chrome', seg=8)
    for x in (-0.7, 0.7):
        m.box((1.36, 0.008, 0.05), at=(x, 0, 0.88), mat='rt_teal')
    return P(m, 'Queue Line', (2.9, 0.95, 0.12))


PROPS = {
    'rt_shop_case': case, 'rt_shop_tower': tower, 'rt_shop_table': table, 'rt_shop_plinths': plinths,
    'rt_shop_rail': rail(), 'rt_shop_rail_round': rail(True), 'rt_shop_bin': bin_, 'rt_shop_marker': marker,
    'rt_shop_queue': queue,
}
