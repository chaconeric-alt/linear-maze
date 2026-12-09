"""kits_robotorium_retail3.py - the Robotorium's shop machines (Eric, 9 Dec: "in HaveNot some of the items would be
things like 3D Printers / fabricators, check out kiosks (Rather than the counter) ... large bays might have additional
checkout areas"). Part of the Robotorium kit (kits_robotorium.py's PROPS); the family's parts and the goods are
robotorium_retail_parts.py.

  rt_shop_checkout      a self-checkout island: four kiosks back to back round a column, each with its scanner,
                        screen, palm reader and bagging shelf, a bagging arm reaching down over it from the column; a
                        lit crown on top saying so on all four faces ("top", "top_b", "top_e", "top_w")
  rt_shop_checkout_one  one kiosk on its own, its own little crown on a pole ("top"): a small shop's
  rt_shop_fabricator    a print-on-demand fabricator: a booth with a window on its build chamber, a half-printed
                        thing turning on the plate, its last layer glowing; a control panel ("screen") and the hatch
  rt_shop_print_bar     a counter of three desktop printers under a shelf of what they made: printing while you wait

The kiosks' screens and the fabricator's light themselves (the kit's "screen"); none of them runs on the level's power
yet (no "dark"): a draft's furniture.
"""
import math
import random
from mz import Mesh, T, R
import kits_grand as G
import robotorium_retail_parts as RP
from robotorium_retail_parts import plinth, header, pinstripe, stock, item, size, g

P = G.P
LAMP = G.LAMP
CYAN = (0.45, 0.95, 1.0)
AMBER = (1.0, 0.7, 0.35)


def _kiosk(m, rng, y0, arm_from=None):
    """One checkout kiosk, its front at y0 (facing -Y), x from -0.38 to 0.38: the body, the scanner on its top, the
    screen leaning back on its neck, the palm reader, the bagging shelf to its right with a bag on it, and the bagging
    arm reaching from `arm_from` down over the bag."""
    d = 0.55
    y = y0 + d / 2
    m.push(T(0, y, 0))
    plinth(m, -0.38, 0.38, d, back=False)
    m.box((0.76, d, 0.8), at=(0, 0, 0.52), mat='rt_cream')
    pinstripe(m, -0.38, 0.38, -d / 2 - 0.006, 0.82)
    m.box((0.5, 0.36, 0.03), at=(-0.05, -0.04, 0.935), mat='rt_navy')                     # the scanner's plate
    m.box((0.4, 0.012, 0.012), at=(-0.05, -0.1, 0.952), mat='glow_cyan')                 # its line of light
    m.box((0.06, 0.06, 0.4), at=(0, 0.2, 1.12), mat='rt_navy')                            # the screen's neck
    m.push(T(0, 0.17, 1.42) @ R(-18, 0, 0))
    m.box((0.5, 0.05, 0.38), at=(0, 0, 0), mat='rt_navy')
    m.box((0.44, 0.01, 0.32), at=(0, -0.028, 0), mat='screen')
    m.pop()
    m.cyl(0.03, 0.14, at=(-0.3, -0.18, 1.0), mat='rt_navy', seg=8)                       # the palm reader
    m.cyl(0.07, 0.02, at=(-0.3, -0.18, 1.08), rot=(-30, 0, 0), mat='glow_cyan', seg=12)
    m.box((0.36, 0.42, 0.04), at=(0.55, 0, 0.78), mat='rt_steel')                        # the bagging shelf
    m.box((0.04, 0.42, 0.76), at=(0.71, 0, 0.38), mat='rt_navy')
    m.box((0.26, 0.18, 0.28), at=(0.55, 0, 0.94), mat=g('kraft'))                         # a bag, goods in it
    for k in range(3):
        kind = rng.choice(('box', 'bottle', 'can'))
        s = size(kind, rng, 0.16, 0.08)
        item(m, kind, 0.47 + k * 0.08, 0.0, 1.04, s, rng.choice(RP.LOUD), rng.choice(RP.DULL))
    m.pop()
    if arm_from:                                                          # the bagging arm: shoulder, elbow, claw
        sx, sy, sz = arm_from
        elbow, wrist = (0.62, y0 + d / 2 + 0.25, 1.95), (0.56, y0 + d / 2, 1.38)
        m.tube([(sx, sy, sz), elbow], 0.035, mat='chrome', seg=6)
        m.tube([elbow, wrist], 0.03, mat='chrome', seg=6)
        for p, r in ((arm_from, 0.07), (elbow, 0.06), (wrist, 0.05)):
            m.ball(r, at=p, mat='rt_navy', seg=8)
        for s in (-1, 1):
            m.box((0.02, 0.02, 0.12), at=(wrist[0] + s * 0.04, wrist[1], wrist[2] - 0.08), rot=(0, s * 15, 0), mat='chrome')


def checkout():
    rng = random.Random('rt_shop_checkout')
    m = Mesh('rt_shop_checkout')
    m.cyl(0.36, 2.55, at=(0, 0, 1.275), mat='rt_navy', seg=8)
    m.cyl(0.365, 0.16, at=(0, 0, 1.0), mat='rt_cream', seg=8)
    for z in (0.93, 1.07):
        m.cyl(0.37, 0.012, at=(0, 0, z), mat='rt_teal', seg=8)
    for k in range(4):
        m.push(R(0, 0, 90 * k))
        _kiosk(m, rng, -1.25, arm_from=(0.25, -0.25, 2.2))
        m.pop()
    m.ring(0.5, 0.03, at=(0, 0, 2.55), mat='glow_cyan', seg=24, tseg=6)
    pics = {}
    for place, turn in (('top', 0), ('top_e', 90), ('top_b', 180), ('top_w', 270)):
        m.push(R(0, 0, turn))
        sp = header(m, 0.92, 0.34, (0, -0.42, 2.82), d=0.06, place='top')['top']
        m.pop()
        a = math.radians(turn)
        x, y, z = sp['at']
        sp['at'] = (round(x * math.cos(a) - y * math.sin(a), 4), round(x * math.sin(a) + y * math.cos(a), 4), z)
        sp['turn'] = turn
        pics[place] = sp
    m.box((0.9, 0.9, 0.04), at=(0, 0, 3.0), mat='chrome')
    return P(m, 'Self-Checkout Island', (2.5, 1.2, 2.5), solids=[[0, 1.9, 0, 0.8, 1.4, 0.8]], pictures=pics,
             light=LAMP((0, 0, 2.4), 0.6, 6.0, CYAN))


def checkout_one():
    rng = random.Random('rt_shop_checkout_one')
    m = Mesh('rt_shop_checkout_one')
    m.push(T(-0.17, 0, 0))                                                                  # (its bagging shelf in the box)
    _kiosk(m, rng, -0.3, arm_from=(0.15, 0.36, 2.2))
    m.box((0.12, 0.12, 2.3), at=(0.15, 0.36, 1.15), mat='rt_navy')                         # the arm's post
    pics = header(m, 0.7, 0.24, (-0.2, 0.33, 2.25), d=0.05, place='top')
    m.box((0.04, 0.04, 1.2), at=(-0.2, 0.33, 1.6), mat='chrome')
    m.pop()
    pics['top']['at'] = (pics['top']['at'][0] - 0.17,) + tuple(pics['top']['at'][1:])
    return P(m, 'Self-Checkout Kiosk', (1.15, 1.2, 0.75), pictures=pics)


def fabricator():
    """A print-on-demand booth: a navy base and crown, cream sides, a window on the build chamber; the plate turns, a
    vase (or a spare head) half printed on it, its newest layer glowing amber under the print head on its gantry."""
    rng = random.Random('rt_shop_fabricator')
    m = Mesh('rt_shop_fabricator')
    w, d, h = 1.6, 1.2, 2.5
    plinth(m, -w / 2, w / 2, d, h=0.35)
    m.box((w, d, 0.4), at=(0, 0, h - 0.2), mat='rt_navy')
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        m.box((0.1, d, h - 0.75), at=(x, 0, 0.35 + (h - 0.75) / 2), mat='rt_cream')
    m.box((w, 0.08, h - 0.75), at=(0, d / 2 - 0.04, 0.35 + (h - 0.75) / 2), mat='rt_cream')
    m.box((0.5, 0.08, h - 0.75), at=(0.5, -d / 2 + 0.04, 0.35 + (h - 0.75) / 2), mat='rt_navy')   # the panel's side
    m.box((0.98, 0.012, 1.6), at=(-0.25, -d / 2 + 0.05, 1.2), mat='pane')                          # the window
    for x in (-0.74, 0.24):
        m.box((0.04, 0.05, 1.7), at=(x, -d / 2 + 0.03, 1.2), mat='chrome')
    for z in (0.37, 2.07):
        m.box((1.0, 0.05, 0.04), at=(-0.25, -d / 2 + 0.03, z), mat='chrome')
    m.box((0.36, 0.01, 0.27), at=(0.5, -d / 2 - 0.006, 1.5), mat='screen')                          # the control panel
    for k, mat in enumerate(('glow_cyan', 'glow_cyan', 'glow_amber')):
        m.cyl(0.025, 0.02, at=(0.4 + k * 0.1, -d / 2 - 0.006, 1.24), rot=(90, 0, 0), mat=mat, seg=8)
    m.box((0.38, 0.03, 0.3), at=(0.5, -d / 2 - 0.004, 0.75), mat='rt_steel')                        # the hatch
    m.box((0.3, 0.012, 0.02), at=(0.5, -d / 2 - 0.02, 0.95), mat='glow_amber')
    for y in (-0.3, 0.3):                                                                          # the gantry
        m.box((1.0, 0.04, 0.04), at=(-0.25, y, 1.95), mat='chrome')
    m.box((0.06, 0.66, 0.05), at=(-0.25, 0, 1.92), mat='chrome')
    m.box((0.14, 0.14, 0.16), at=(-0.25, 0, 1.82), mat='rt_navy')                                  # the print head
    m.cyl(0.02, 0.1, at=(-0.25, 0, 1.7), mat='glow_amber', seg=6)
    for k, c in enumerate(('pink', 'cyan', 'yellow')):                                            # its spools, on top
        m.cyl(0.13, 0.08, at=(0.32 + k * 0.14, 0.2, 2.63), rot=(0, 90, 0), mat=g(c), seg=12)
    m.cyl(0.03, 0.46, at=(0.46, 0.2, 2.63), rot=(0, 90, 0), mat='chrome', seg=6)
    plate = Mesh('plate')
    plate.push(T(-0.25, 0, 0))
    plate.cyl(0.34, 0.04, at=(0, 0, 0.42), mat='rt_steel', seg=20)
    prof = [(0.0, 0.44), (0.16, 0.44), (0.2, 0.6), (0.13, 0.8), (0.15, 0.95), (0.19, 1.08)]      # a vase, half made
    plate.lathe(prof, mat=g(rng.choice(('white', 'silver', 'mint'))), seg=12)
    plate.cyl(0.19, 0.03, at=(0, 0, 1.1), mat='glow_amber', seg=12)
    objs = [m.to_object(), plate.to_object(origin=(-0.25, 0, 0))]
    return dict(objects=objs, meta=dict(type='prop', name='Fabricator', solid=(w, h, d), spin={'plate': 25},
                                        pictures={'screen': dict(at=(0.5, -d / 2 - 0.012, 1.5), size=(0.34, 0.255),
                                                                 tilt=0, glow=1.0)},
                                        light=LAMP((-0.25, -0.1, 1.6), 0.5, 4.0, AMBER)))


def print_bar():
    """A counter along a wall with three desktop printers on it, a shelf over them of what they made."""
    rng = random.Random('rt_shop_print_bar')
    m = Mesh('rt_shop_print_bar')
    w, d = 3.6, 0.7
    plinth(m, -w / 2, w / 2, d, back=False)
    m.box((w, d, 0.82), at=(0, 0, 0.53), mat='rt_cream')
    m.box((w + 0.04, d + 0.04, 0.05), at=(0, 0, 0.965), mat='rt_navy')
    pinstripe(m, -w / 2, w / 2, -d / 2 - 0.006, 0.86)
    for x in (-1.2, 0.0, 1.2):                                                                     # the printers
        m.box((0.6, 0.5, 0.06), at=(x, 0.05, 1.02), mat='rt_navy')
        m.box((0.6, 0.5, 0.06), at=(x, 0.05, 1.58), mat='rt_navy')
        for xx in (x - 0.28, x + 0.28):
            m.box((0.04, 0.5, 0.5), at=(xx, 0.05, 1.3), mat='rt_navy')
        m.box((0.52, 0.01, 0.5), at=(x, -0.2, 1.3), mat='pane')
        m.box((0.48, 0.012, 0.02), at=(x, -0.21, 1.56), mat='glow_cyan')
        kind = rng.choice(('jar', 'bottle', 'gadget'))
        item(m, kind, x, 0.05, 1.05, size(kind, rng, 0.3, 0.2), rng.choice(RP.LOUD), 'white')
        m.cyl(0.015, 0.06, at=(x + 0.05, 0.05, 1.5), mat='glow_amber', seg=6)
    m.box((w, 0.3, 0.03), at=(0, d / 2 - 0.15, 2.0), mat='rt_steel')                              # the shelf
    for x in (-w / 2 + 0.1, w / 2 - 0.1):
        m.box((0.03, 0.3, 0.25), at=(x, d / 2 - 0.15, 1.88), mat='chrome')
    m.box((w - 0.1, 0.012, 0.03), at=(0, d / 2 - 0.305, 1.99), mat='glow_cyan')
    stock(m, rng, -w / 2 + 0.15, w / 2 - 0.15, d / 2 - 0.28, 2.015, 0.3, depth=0.22, kinds=('jar', 'bottle', 'gadget'))
    pics = header(m, 2.6, 0.38, (0, d / 2 - 0.05, 2.35), d=0.06, place='top')
    return P(m, 'Print Bar', (w, 1.0, d), pictures=pics)


PROPS = {'rt_shop_checkout': checkout, 'rt_shop_checkout_one': checkout_one, 'rt_shop_fabricator': fabricator,
         'rt_shop_print_bar': print_bar}
