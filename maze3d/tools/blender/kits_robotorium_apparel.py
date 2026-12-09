"""kits_robotorium_apparel.py - the Robotorium's clothing-store fixtures (Eric, 9 Dec: "Let's create some collateral for
clothing stores -- display racks with hanging, high-end clothing for that environment"). Part of the Robotorium kit
(kits_robotorium.py's PROPS) and of the shop fixtures' family (robotorium_retail_parts.py): their navy, cream, steel,
chrome and lights are what a shop's colour scheme recolours (robotorium_schemes.py), and the clothes are the goods'
colours (robotorium_garments.py), so a boutique dresses its racks and its stock alike. High-end: few things, spaced,
lit, on brass and lacquer.

  rt_shop_gallery_rail   a cell of wall: a lit niche behind a long rail, five pieces fanned along it, a canopy with
                         its downlight and a header ("top")
  rt_shop_arch_rack      a free-standing arch of polished tube on a lit plinth, four pieces hung inside it
  rt_shop_waterfall      a face-out stand: two arms sloping down front and back, three pieces cascading on each, a
                         small sign on top ("top", "top_b")
  rt_shop_dress_forms    two dress forms on a lit plinth, a gown on one and a cocktail dress on the other
  rt_shop_wardrobe       a tall glass-fronted wardrobe for the wall, lit inside: five pieces hung, hat boxes and
                         folded things on its shelf, drawers below
  rt_shop_fitting_room   a round fitting room: a pleated curtain drawn back, a mirror and a bench inside, a canopy
                         with its sign ("top")
  rt_shop_mirror         a cheval mirror, oval, tilting in its frame
  rt_shop_poster_stand   a lookbook poster on a stand ("poster", 2:3; tools/pictures/robotorium_lookbook.py)
  rt_shop_lightbox       a window's worth of picture for the wall (Eric, 9 Dec: "concept art for other luxury windows
                         you can also use for Svelt's interior"): a deep lacquer frame, chrome round its face, the
                         picture lit from behind and set back in it, a light round its inside ("art", 3:2;
                         tools/pictures/robotorium_svelte_interior.py)
"""
import math
import random
from mz import Mesh, T, R, S
import kits_grand as G
import robotorium_goods_art as GA
from robotorium_retail_parts import plinth, header, pinstripe, stock, g
from robotorium_garments import hang, outfit, LENGTH

P = G.P
LOUD, DULL = GA.LOUD, GA.DULL


def _hang_row(m, rng, xs, at_y, at_z, turn, kinds, jitter=8.0):
    """Garments along a rail at height at_z, each a kind from `kinds` its hem clear of the floor, turned `turn`."""
    for x in xs:
        kind = rng.choice([k for k in kinds if at_z - LENGTH[k] > 0.12])
        c1, c2 = outfit(rng, LOUD, DULL)
        hang(m, kind, (x, at_y, at_z), c1, c2, turn=turn + rng.uniform(-jitter, jitter))


def gallery_rail():
    rng = random.Random('rt_shop_gallery_rail')
    m = Mesh('rt_shop_gallery_rail')
    w, d, h = 3.9, 0.8, 2.68
    back = d / 2 - 0.05
    m.box((w, 0.05, h - 0.08), at=(0, d / 2 - 0.025, (h - 0.08) / 2), mat='rt_cream')            # its backdrop
    m.box((w - 0.4, 0.03, 2.0), at=(0, back - 0.015, 1.2), mat='rt_navy')                      # the niche
    for x in (-(w - 0.4) / 2, (w - 0.4) / 2):
        m.box((0.03, 0.025, 2.0), at=(x, back - 0.04, 1.2), mat='glow_cyan')                  # its lit edges
    ry, rz = -0.02, 1.86
    m.push(T(0, ry, 0))
    plinth(m, -w / 2 + 0.25, w / 2 - 0.25, 0.62, h=0.1)                                         # the stage
    m.pop()
    m.box((w - 0.3, 0.5, 0.05), at=(0, back - 0.25, 2.27), mat='rt_navy')                       # the canopy
    m.box((w - 0.5, 0.26, 0.012), at=(0, back - 0.28, 2.24), mat='glow_cyan')                   # its downlight
    m.cyl(0.015, w - 0.5, at=(0, ry, rz), rot=(0, 90, 0), mat='chrome', seg=8)                 # the rail
    for x in (-(w - 0.6) / 2, (w - 0.6) / 2):
        m.box((0.03, back - ry, 0.03), at=(x, (back + ry) / 2, rz), mat='chrome')
    _hang_row(m, rng, (-1.4, -0.7, 0.0, 0.7, 1.4), ry, rz, 58, ('gown', 'dress', 'coat', 'trench', 'cape'))
    pics = header(m, 2.6, 0.3, (0, back - 0.45, 2.47), d=0.06, place='top')
    return P(m, 'Gallery Rail', (w, h, d), pictures=pics)


def arch_rack():
    rng = random.Random('rt_shop_arch_rack')
    m = Mesh('rt_shop_arch_rack')
    plinth(m, -1.0, 1.0, 0.6, h=0.1)
    pts = [(-0.9, 0, 0.1)] + [(0.9 * math.cos(t), 0, 1.55 + 0.45 * math.sin(t))
                              for t in (math.pi * (1 - k / 14) for k in range(15))] + [(0.9, 0, 0.1)]
    m.tube(pts, 0.022, mat='chrome', seg=8)
    m.cyl(0.013, 1.5, at=(0, 0, 1.77), rot=(0, 90, 0), mat='chrome', seg=8)                     # the bar inside it
    _hang_row(m, rng, (-0.56, -0.19, 0.19, 0.56), 0, 1.77, 72, ('gown', 'dress', 'coat', 'cape', 'puffer'))
    return P(m, 'Arch Rack', (2.0, 2.0, 0.6))


def waterfall():
    rng = random.Random('rt_shop_waterfall')
    m = Mesh('rt_shop_waterfall')
    m.cyl(0.34, 0.06, at=(0, 0, 0.03), mat='rt_navy', seg=16)
    m.cyl(0.345, 0.015, at=(0, 0, 0.045), mat='glow_cyan', seg=16)
    m.box((0.09, 0.09, 1.74), at=(0, 0, 0.93), mat='rt_navy')
    pinstripe(m, -0.046, 0.046, -0.047, 1.2)
    for side, turn in ((-1, 0), (1, 180)):                                                  # front arm, back arm
        m.tube([(0, side * 0.05, 1.64), (0, side * 0.52, 1.5)], 0.014, mat='chrome', seg=6)
        for k, t in enumerate((0.35, 0.67, 1.0)):
            y, z = side * (0.05 + 0.47 * t), 1.64 - 0.14 * t
            c1, c2 = outfit(rng, LOUD, DULL)
            kind = rng.choice([q for q in ('coat', 'dress', 'trench', 'puffer', 'cape') if z - LENGTH[q] > 0.15])
            hang(m, kind, (0, y, z), c1, c2, turn=turn)
    pics = header(m, 0.56, 0.2, (0, 0, 1.92), d=0.05, place='top', both=True)
    return P(m, 'Waterfall Stand', (0.7, 1.8, 1.2), pictures=pics)


def _form(m, rng, x, kind):
    """A dress form on its pole, a gown or a dress on it."""
    m.cyl(0.016, 0.85, at=(x, 0, 0.6), mat='chrome', seg=8)
    m.push(T(x, 0, 0) @ S(1, 0.66, 1))
    m.lathe([(0.0, 0.97), (0.13, 0.98), (0.15, 1.08), (0.11, 1.24), (0.15, 1.42), (0.16, 1.53), (0.06, 1.6),
             (0.04, 1.64), (0.0, 1.65)], mat='rt_cream', seg=14)
    c1, c2 = outfit(rng, LOUD, DULL)
    hem, flare = (0.22, 0.36) if kind == 'gown' else (0.78, 0.26)
    m.lathe([(0.0, hem - 0.01), (flare, hem), (0.2, (hem + 1.08) / 2 + 0.1), (0.165, 1.08), (0.123, 1.24),
             (0.162, 1.42), (0.168, 1.5), (0.0, 1.51)], mat=g(c1), seg=14)
    m.cyl(0.125, 0.05, at=(0, 0, 1.24), mat=g(c2), seg=14)                                  # its sash
    m.pop()
    m.ball(0.03, at=(x, 0, 1.68), mat='chrome', seg=8)


def dress_forms():
    rng = random.Random('rt_shop_dress_forms')
    m = Mesh('rt_shop_dress_forms')
    plinth(m, -0.75, 0.75, 0.75, h=0.18)
    for x, kind in ((-0.38, 'gown'), (0.38, 'dress')):
        _form(m, rng, x, kind)
    return P(m, 'Dress Forms', (1.5, 1.75, 0.75))


def wardrobe():
    rng = random.Random('rt_shop_wardrobe')
    m = Mesh('rt_shop_wardrobe')
    w, d, h = 1.6, 0.65, 2.4
    plinth(m, -w / 2, w / 2, d, back=False)
    for x in (-w / 2 + 0.03, w / 2 - 0.03):
        m.box((0.06, d, h), at=(x, 0, h / 2), mat='rt_navy')
    m.box((w, d, 0.1), at=(0, 0, h - 0.05), mat='rt_navy')
    m.box((w, 0.04, h), at=(0, d / 2 - 0.02, h / 2), mat='rt_cream')
    m.box((w - 0.08, d - 0.06, 0.32), at=(0, 0.0, 0.28), mat='rt_navy')                         # drawers
    for z in (0.21, 0.36):
        m.box((0.3, 0.025, 0.02), at=(0, -d / 2 + 0.02, z), mat='chrome')
    m.box((w - 0.16, 0.012, 0.02), at=(0, -d / 2 + 0.1, h - 0.14), mat='glow_cyan')            # its lamp inside
    m.box((w - 0.12, d - 0.1, 0.025), at=(0, 0.02, 2.0), mat='rt_steel')                       # the shelf
    stock(m, rng, -w / 2 + 0.12, w / 2 - 0.12, -d / 2 + 0.12, 2.0125, 0.22, depth=0.4, kinds=('jar', 'fold', 'box'))
    m.cyl(0.013, w - 0.14, at=(0, 0.02, 1.9), rot=(0, 90, 0), mat='chrome', seg=8)              # the rail
    _hang_row(m, rng, (-0.56, -0.28, 0.0, 0.28, 0.56), 0.02, 1.9, 90, ('coat', 'dress', 'trench', 'puffer', 'cape'), 6)
    for x in (-w / 4 + 0.015, w / 4 - 0.015):                                                  # the glass doors
        m.box((w / 2 - 0.09, 0.012, h - 0.56), at=(x, -d / 2 + 0.02, 0.44 + (h - 0.56) / 2), mat='pane')
        for xx in (x - w / 4 + 0.05, x + w / 4 - 0.05):
            m.box((0.03, 0.03, h - 0.56), at=(xx, -d / 2 + 0.02, 0.44 + (h - 0.56) / 2), mat='chrome')
    return P(m, 'Wardrobe', (w, h, d))


def fitting_room():
    m = Mesh('rt_shop_fitting_room')
    m.cyl(0.76, 0.06, at=(0, 0, 0.03), mat='rt_navy', seg=24)
    m.cyl(0.765, 0.015, at=(0, 0, 0.045), mat='glow_cyan', seg=24)
    m.cyl(0.78, 0.16, at=(0, 0, 2.32), mat='rt_navy', seg=24)                                    # its canopy
    m.ring(0.74, 0.012, at=(0, 0, 2.21), mat='chrome', seg=24, tseg=5)
    m.cyl(0.7, 0.012, at=(0, 0, 2.235), mat='glow_cyan', seg=24)
    n = 30                                                                                   # the curtain's pleats,
    for k in range(n):                                                                       # drawn back from the front
        a = 2 * math.pi * k / n
        if abs(math.degrees(a) - 270) < 38:
            continue
        r = 0.7 if k % 2 else 0.665
        m.push(T(r * math.cos(a), r * math.sin(a), 1.12) @ R(0, 0, math.degrees(a) + 90))
        m.box((0.16, 0.035, 2.12), mat='rt_cream')
        m.pop()
    m.box((0.6, 0.02, 1.6), at=(0, 0.62, 1.15), mat='mirror')                                # inside: the mirror
    m.box((0.66, 0.03, 1.66), at=(0, 0.635, 1.15), mat='chrome')
    m.box((0.5, 0.3, 0.42), at=(0.25, 0.3, 0.27), mat='rt_navy')                                # and a bench
    pics = header(m, 0.72, 0.22, (0, -0.8, 2.32), d=0.04, place='top')
    return P(m, 'Fitting Room', (1.55, 2.4, 1.55), pictures=pics)


def mirror():
    m = Mesh('rt_shop_mirror')
    for x in (-0.38, 0.38):
        m.box((0.08, 0.5, 0.05), at=(x, 0, 0.025), mat='rt_navy')
        m.box((0.035, 0.035, 1.55), at=(x, 0, 0.8), mat='chrome')
        m.ball(0.035, at=(x, 0, 1.6), mat='chrome', seg=8)
    m.cyl(0.02, 0.8, at=(0, 0, 1.05), rot=(0, 90, 0), mat='chrome', seg=6)                       # its pivot
    m.push(T(0, 0, 1.05) @ R(6, 0, 0) @ S(0.3, 1, 0.68))
    m.cyl(1.0, 0.02, rot=(90, 0, 0), mat='mirror', seg=28)
    m.cyl(1.07, 0.035, at=(0, 0.012, 0), rot=(90, 0, 0), mat='chrome', seg=28)
    m.pop()
    return P(m, 'Cheval Mirror', (0.85, 1.8, 0.5))


def poster_stand():
    m = Mesh('rt_shop_poster_stand')
    m.box((0.7, 0.4, 0.06), at=(0, 0, 0.03), mat='rt_navy')
    m.box((0.62, 0.41, 0.012), at=(0, 0, 0.045), mat='glow_cyan')
    for x in (-0.3, 0.3):
        m.box((0.03, 0.03, 1.9), at=(x, 0.03, 0.95), mat='chrome')
    m.box((0.88, 0.03, 1.28), at=(0, 0.03, 1.22), mat='rt_navy')                                # the poster's board
    for (sx, sz, ax, az) in ((0.9, 0.025, 0, 0.64), (0.9, 0.025, 0, -0.64), (0.025, 1.3, 0.44, 0), (0.025, 1.3, -0.44, 0)):
        m.box((sx, 0.04, sz), at=(ax, 0.02, 1.22 + az), mat='chrome')
    pics = {'poster': dict(at=(0, 0.013, 1.22), size=(0.8, 1.2), tilt=0, glow=0.5)}
    return P(m, 'Poster Stand', (0.9, 1.9, 0.45), pictures=pics)


def lightbox():
    m = Mesh('rt_shop_lightbox')
    w, h, d, z = 2.7, 1.8, 0.22, 1.7                                      # the picture: its size, the frame's depth
    m.box((w + 0.1, 0.12, h + 0.1), at=(0, d / 2 - 0.06, z), mat='rt_navy')             # the back, the picture's ground
    b = 0.12
    for (sx, sz, ax, az) in ((w + 2 * b, b, 0, (h + b) / 2), (w + 2 * b, b, 0, -(h + b) / 2),
                             (b, h, (w + b) / 2, 0), (b, h, -(w + b) / 2, 0)):
        m.box((sx, d, sz), at=(ax, 0, z + az), mat='rt_navy')                            # the frame
        m.box((sx + 0.02, 0.02, sz + 0.02), at=(ax, -d / 2 - 0.006, z + az), mat='chrome')
    for (sx, sz, ax, az) in ((w, 0.02, 0, h / 2 - 0.01), (w, 0.02, 0, -h / 2 + 0.01), (0.02, h, w / 2 - 0.01, 0),
                             (0.02, h, -w / 2 + 0.01, 0)):
        m.box((sx, 0.04, sz), at=(ax, -d / 2 + 0.03, z + az), mat='glow_cyan')               # its light inside
    m.box((w + 0.3, d + 0.06, 0.06), at=(0, -0.03, z - h / 2 - b - 0.03), mat='chrome')      # a sill
    pics = {'art': dict(at=(0, -0.012, z), size=(w, h), tilt=0, glow=0.9)}
    return P(m, 'Lightbox', (w + 2 * b + 0.06, z + h / 2 + b, d + 0.06), pictures=pics)


PROPS = {'rt_shop_gallery_rail': gallery_rail, 'rt_shop_arch_rack': arch_rack, 'rt_shop_waterfall': waterfall,
         'rt_shop_dress_forms': dress_forms, 'rt_shop_wardrobe': wardrobe, 'rt_shop_fitting_room': fitting_room,
         'rt_shop_mirror': mirror, 'rt_shop_poster_stand': poster_stand, 'rt_shop_lightbox': lightbox}
