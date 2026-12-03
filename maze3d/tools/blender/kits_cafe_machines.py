"""kits_cafe_machines.py - the Exalted Cup's counters and machines (kit `cafe`; see cafe_parts.py).

The counter and the till keep the footprints of the Anomalous Structure's (an_counter, an_till), the Stim-Coffee
station the vending machine's (mp_vendor), the order machine the auto-chef's (mp_autochef) and the cookie dispenser the
water cooler's (an_cooler), so the Exalted Cup look can stand in for them where they were placed (game.json "looks").
Each has one focal point: the counter's terminal, the till's tip jar, the station's three green canisters, the order
machine's red eye between its arms, the dispenser's lit window of cookies, the jukebox's neon arch."""
import math
from mz import Mesh, T, R
from cafe_parts import art, block, side, underglow, P, LAMP


def _run(m, x0, x1):
    """A length of counter: a cherry kick set back under a teal front (it seems to float on its glow), a cream top with
    a chamfered nose and a cherry pinstripe under it, cream end caps."""
    side(m, [(-0.4, 0.0), (0.42, 0.0), (0.42, 0.16), (-0.4, 0.16)], x0 + 0.03, x1 - 0.03, mat='cf_red')
    side(m, [(-0.46, 0.16), (0.42, 0.16), (0.42, 0.96), (-0.46, 0.96)], x0 + 0.03, x1 - 0.03, mat='cf_teal')
    side(m, [(-0.52, 0.96), (0.46, 0.96), (0.46, 1.03), (-0.49, 1.03), (-0.52, 1.0)], x0, x1, mat='cf_cream')
    for x in (x0 + 0.015, x1 - 0.015):
        m.box((0.03, 0.88, 0.8), at=(x, -0.02, 0.56), mat='cf_cream', bevel=0.01)
    c = (x0 + x1) / 2
    m.box((x1 - x0 - 0.06, 0.006, 0.05), at=(c, -0.463, 0.9), mat='cf_red')
    m.box((x1 - x0 - 0.2, 0.02, 0.025), at=(c, -0.41, 0.03), mat='cf_glow_c')


def _terminal(m, x, y):
    """The order terminal: a cherry plinth, a cream case tipped back, its screen saying ORDER ACCEPTED."""
    block(m, 0.46, 0.34, 0.12, 0.04, at=(x, y, 1.03), mat='cf_red')
    m.box((0.07, 0.07, 0.16), at=(x, y + 0.04, 1.22), mat='cf_steel')
    m.push(T(x, y, 1.42) @ R(-20, 0, 0))
    block(m, 0.44, 0.26, 0.06, 0.03, at=(0, 0.03, 0), mat='cf_cream', rot=(90, 0, 0))
    art(m, 'order', 0.38, 0.19, at=(0, -0.034, 0), mat='cf_lit')
    m.pop()
    m.box((0.2, 0.12, 0.03), at=(x + 0.14, y - 0.12, 1.165), rot=(-10, 0, 0), mat='cf_steel')


def cf_counter():
    """Marco's service counter: teal front with a cream stripe that steps up, the brand plaque, the terminal at one end
    and a cherry espresso machine with its gauge at the other, cups stacked on the raised back ledge."""
    m = Mesh('cf_counter')
    _run(m, -1.9, 1.9)
    for dz in (0.0, -0.09):                              # two cream stripes, stepping up together
        m.box((2.3, 0.006, 0.045), at=(-0.75 + dz, -0.463, 0.55 + dz), mat='cf_cream')
        m.box((0.42, 0.006, 0.045), at=(0.55 - dz, -0.463, 0.7 + dz), rot=(0, -45, 0), mat='cf_cream')
        m.box((1.2, 0.006, 0.045), at=(1.3 - dz, -0.463, 0.85 + dz), mat='cf_cream')
    for x in (-0.63, 0.63):
        m.box((0.012, 0.004, 0.76), at=(x, -0.461, 0.56), mat='cf_steel')
    art(m, 'brand', 1.0, 0.25, at=(-1.15, -0.466, 0.3))
    _terminal(m, -1.45, 0.0)
    m.box((1.5, 0.34, 0.12), at=(1.05, 0.26, 1.09), mat='cf_cream', bevel=0.012)                    # the back ledge
    block(m, 0.56, 0.38, 0.44, 0.06, at=(1.3, 0.12, 1.03), mat='cf_red')                           # the espresso machine
    m.box((0.5, 0.04, 0.06), at=(1.3, -0.08, 1.4), mat='cf_steel')
    for k in (-1, 1):
        m.cyl(0.04, 0.1, at=(1.3 + k * 0.13, -0.12, 1.24), mat='cf_steel', seg=8)
        m.cyl(0.04, 0.08, at=(1.3 + k * 0.13, -0.16, 1.07), mat='cf_cream', seg=10)
    m.box((0.46, 0.14, 0.02), at=(1.3, -0.14, 1.04), mat='cf_steel')
    art(m, 'gauge', 0.13, 0.13, at=(1.3, -0.072, 1.35), disc=16)
    for k in range(5):                                   # a stack of cups, cream and cherry
        m.cyl(0.05 - k * 0.002, 0.06, at=(0.55, 0.28, 1.18 + k * 0.055), mat='cf_cream' if k % 2 else 'cf_red', seg=10)
    return P(m, 'Coffee Counter', (3.8, 1.2, 1.0), light=LAMP((0, -0.9, 1.5), (1.0, 0.8, 0.5), 0.6, 4.5))


def cf_till():
    """The till: the counter's end with the terminal, the tip jar (a smiling cup: TIPS = TEAMWORK) and ORDER HERE."""
    m = Mesh('cf_till')
    _run(m, -0.62, 0.62)
    art(m, 'badge', 0.36, 0.36, at=(0, -0.466, 0.5))
    _terminal(m, -0.25, 0.08)
    m.cyl(0.1, 0.17, at=(0.3, -0.18, 1.115), mat='cf_cream', seg=14)                             # the tip jar
    m.ring(0.055, 0.014, at=(0.41, -0.18, 1.12), rot=(90, 0, 0), mat='cf_cream', seg=10, tseg=4)
    for s in (-1, 1):
        m.ball(0.012, at=(0.3 + s * 0.035, -0.276, 1.16), mat='cf_dark', seg=6)
    m.tube([(0.3 - 0.04 + 0.02 * k, -0.278, 1.1 - 0.012 * math.sin(math.pi * k / 4)) for k in range(5)], 0.006, mat='cf_red', seg=4)
    art(m, 'tips', 0.16, 0.053, at=(0.3, -0.283, 1.06))
    m.cyl(0.015, 0.5, at=(0.45, 0.28, 1.28), mat='cf_steel', seg=6)
    m.box((0.42, 0.04, 0.16), at=(0.45, 0.28, 1.56), mat='cf_steel', bevel=0.008)
    art(m, 'orderhere', 0.36, 0.12, at=(0.45, 0.257, 1.56))
    return P(m, 'Till and Tip Jar', (1.3, 1.5, 1.0))


def cf_stim():
    """The self-serve Stim-Coffee station (stands in for the vending machine): an ivory cabinet under a cherry header,
    three canisters of something green, nozzles, a bay with a cup in it, hazard stripes, three big buttons."""
    m = Mesh('cf_stim')
    block(m, 1.06, 0.7, 0.12, 0.04, at=(0, 0.02, 0), mat='cf_red')
    block(m, 1.1, 0.76, 1.76, 0.07, at=(0, 0, 0.12), mat='cf_cream')
    block(m, 1.14, 0.58, 0.26, 0.05, at=(0, -0.1, 1.84), mat='cf_red')                             # the header, cantilevered
    art(m, 'stim', 1.0, 0.2, at=(0, -0.393, 1.97), mat='cf_lit')
    m.box((0.96, 0.03, 0.64), at=(0, -0.39, 1.44), mat='cf_dark')
    for k in (-1, 0, 1):
        x = k * 0.29
        m.cyl(0.11, 0.48, at=(x, -0.43, 1.44), mat='cf_glow_g', seg=12)
        for z in (1.18, 1.7):
            m.cyl(0.125, 0.05, at=(x, -0.43, z), mat='cf_steel', seg=12)
        m.cyl(0.025, 0.1, at=(x, -0.43, 1.1), mat='cf_steel', seg=6)
    m.box((0.82, 0.03, 0.4), at=(0, -0.39, 0.86), mat='cf_dark')                                   # the bay
    m.box((0.8, 0.16, 0.02), at=(0, -0.45, 0.67), mat='cf_steel')
    m.cyl(0.045, 0.1, at=(-0.1, -0.44, 0.73), mat='cf_cream', seg=10)
    for k in range(3):
        art(m, 'hazard', 0.3, 0.1, at=(-0.3 + k * 0.3, -0.383, 0.56))
        m.cyl(0.05, 0.04, at=(-0.3 + k * 0.3, -0.39, 0.4), rot=(90, 0, 0), mat='cf_red' if k != 1 else 'cf_glow_g', seg=12)
    for k in range(5):
        m.box((0.02, 0.5, 0.04), at=(0.553, 0, 0.45 + k * 0.09), mat='cf_dark')                     # the side vents
    art(m, 'plate3', 0.56, 0.07, at=(0, -0.383, 0.24))
    return P(m, 'Stim-Coffee Station', (1.1, 2.1, 0.8), light=LAMP((0, -0.8, 1.45), (0.6, 1.0, 0.5), 0.5, 3.5))


def _arm(m, s):
    """One of the order machine's arms: shoulder, elbow and wrist on steel limbs, a gripper holding a cup."""
    pts = [(s * 0.45, -0.05, 1.42), (s * 0.78, -0.3, 1.6), (s * 0.95, -0.42, 1.16)]
    for a, b in zip(pts, pts[1:]):
        m.tube([a, b], 0.045, mat='cf_steel', seg=8)
    for p in pts:
        m.ball(0.075, at=p, mat='cf_dark', seg=10)
    x, y, z = pts[-1]
    for k in (-1, 1):
        m.box((0.03, 0.03, 0.12), at=(x + k * 0.06, y, z - 0.1), mat='cf_dark')
    m.cyl(0.05, 0.1, at=(x, y, z - 0.13), mat='cf_cream', seg=10)


def _tank(m, x, glow):
    m.cyl(0.17, 0.06, at=(x, 0.12, 0.99), mat='cf_steel', seg=14)
    m.cyl(0.14, 0.5, at=(x, 0.12, 1.27), mat=glow, seg=14)
    m.cyl(0.16, 0.06, at=(x, 0.12, 1.55), mat='cf_steel', seg=14)
    for z in (1.13, 1.41):
        m.ring(0.145, 0.012, at=(x, 0.12, z), mat='cf_steel', seg=14, tseg=4)
    m.tube([(x, 0.12, 1.58), (x, 0.12, 1.78), (x * 0.65, 0.12, 1.84)], 0.025, mat='cf_steel', seg=6)


def cf_barista():
    """The order machine (stands in for the auto-chef): a steel-topped base with hazard stripes, a cabinet with one
    great red eye, a green tank and a violet one, two arms that hold out cups, cups stacked at the ends."""
    m = Mesh('cf_barista')
    block(m, 2.2, 0.8, 0.92, 0.06, at=(0, 0.02, 0), mat='cf_cream')
    m.box((2.24, 0.84, 0.04), at=(0, 0.02, 0.94), mat='cf_steel', bevel=0.01)
    for k in range(6):
        art(m, 'hazard', 0.33, 0.1, at=(-0.825 + k * 0.33, -0.383, 0.11))
    m.box((2.1, 0.006, 0.07), at=(0, -0.383, 0.76), mat='cf_red')
    art(m, 'plate1', 0.62, 0.078, at=(-0.62, -0.383, 0.52))
    m.box((0.44, 0.03, 0.24), at=(0.62, -0.385, 0.52), mat='cf_dark')
    art(m, 'order', 0.38, 0.19, at=(0.62, -0.402, 0.52), mat='cf_lit')
    block(m, 0.86, 0.6, 1.0, 0.1, at=(0, 0.05, 0.96), mat='cf_cream')
    block(m, 0.92, 0.36, 0.2, 0.05, at=(0, -0.06, 1.94), mat='cf_red')
    art(m, 'brand', 0.8, 0.2, at=(0, -0.243, 2.04))
    m.cyl(0.25, 0.04, at=(0, -0.26, 1.5), rot=(90, 0, 0), mat='cf_dark', seg=20)
    m.ring(0.25, 0.04, at=(0, -0.28, 1.5), rot=(90, 0, 0), mat='cf_steel', seg=20, tseg=6)
    art(m, 'eye', 0.4, 0.4, at=(0, -0.284, 1.5), mat='cf_lit', disc=20)
    for k in range(4):
        m.box((0.4, 0.02, 0.025), at=(0, -0.256, 1.1 + k * 0.05), mat='cf_dark')
    _tank(m, -0.68, 'cf_glow_g')
    _tank(m, 0.68, 'cf_glow_v')
    for s in (-1, 1):
        _arm(m, s)
        for k in range(5):
            m.cyl(0.05, 0.06, at=(s * 0.98, 0.26, 0.99 + k * 0.055), mat='cf_cream' if k % 2 else 'cf_red', seg=10)
    return P(m, 'Order Machine', (2.2, 2.2, 0.85), light=LAMP((0, -0.7, 1.6), (1.0, 0.5, 0.4), 0.6, 4.0))
