"""kits_cafe_machines2.py - the Exalted Cup's cookie dispenser, jukebox, wall utility unit and delivery drone
(kit `cafe`; see cafe_parts.py and kits_cafe_machines.py)."""
import math
from mz import Mesh, T, R
from cafe_parts import art, block, P


def cf_cookie():
    """The Reward Cookie dispenser (stands in for the water cooler): a cherry header, a window lit amber with two
    shelves of cookies, a slot where one drops, a big red button, a data plate."""
    m = Mesh('cf_cookie')
    block(m, 0.56, 0.48, 0.1, 0.03, at=(0, 0.02, 0), mat='cf_red')
    block(m, 0.6, 0.52, 1.28, 0.05, at=(0, 0, 0.1), mat='cf_cream')
    block(m, 0.62, 0.4, 0.15, 0.04, at=(0, -0.07, 1.36), mat='cf_red')
    art(m, 'cookie', 0.55, 0.11, at=(0, -0.273, 1.435), mat='cf_lit')
    m.box((0.46, 0.01, 0.44), at=(0, -0.262, 1.0), mat='cf_glow_a')
    for s in (-1, 1):                                    # the window's frame
        m.box((0.04, 0.06, 0.5), at=(s * 0.25, -0.29, 1.0), mat='cf_steel')
        m.box((0.54, 0.06, 0.04), at=(0, -0.29, 1.0 + s * 0.25), mat='cf_steel')
    for z in (0.84, 1.04):
        m.box((0.46, 0.08, 0.012), at=(0, -0.3, z), mat='cf_steel')
        for k in range(4):
            m.cyl(0.042, 0.016, at=(-0.16 + k * 0.105, -0.3, z + 0.014), mat='cf_cookie', seg=10)
    m.box((0.3, 0.04, 0.09), at=(0, -0.275, 0.62), mat='cf_steel')
    m.cyl(0.042, 0.016, at=(0.05, -0.3, 0.585), mat='cf_cookie', seg=10)
    m.cyl(0.055, 0.04, at=(0.18, -0.28, 0.76), rot=(90, 0, 0), mat='cf_red', seg=12)
    m.box((0.1, 0.02, 0.03), at=(-0.17, -0.27, 0.76), mat='cf_steel')
    art(m, 'plate4', 0.46, 0.058, at=(0, -0.263, 0.3))
    return P(m, 'Reward Cookie Dispenser', (0.6, 1.5, 0.55))


def _arch(r, z0, z1, n=12):
    """A path up one side, over a half-circle of radius r centred at z1, and down the other: the jukebox's neon."""
    return ([(-r, 0, z0)] + [(-r * math.cos(math.pi * i / n), 0, z1 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
            + [(r, 0, z0)])


def cf_jukebox():
    """The jukebox: an arched ivory cabinet edged with magenta and amber neon, a record behind its dark dome, the
    selection card lit, a row of buttons, a steel grille over the speaker, a cherry foot."""
    m = Mesh('cf_jukebox')
    m.box((1.02, 0.64, 0.1), at=(0, 0, 0.05), mat='cf_red', bevel=0.02)
    outline = [(-0.5, 0.1), (0.5, 0.1)] + [(0.5 * math.cos(math.pi * i / 12), 1.2 + 0.5 * math.sin(math.pi * i / 12)) for i in range(13)]
    m.prism(outline, 0.6, at=(0, 0.3, 0), rot=(90, 0, 0), mat='cf_cream')
    for path, r, mat in ((_arch(0.47, 0.15, 1.2), 0.035, 'cf_glow_p'), (_arch(0.38, 0.2, 1.2), 0.025, 'cf_glow_a')):
        m.tube([(x, -0.31, z) for x, _, z in path], r, mat=mat, seg=6)
    dome = [(0.3 * math.cos(math.pi * i / 10), 1.2 + 0.3 * math.sin(math.pi * i / 10)) for i in range(11)]
    m.prism(dome, 0.02, at=(0, -0.3, 0), rot=(90, 0, 0), mat='cf_dark')
    m.cyl(0.2, 0.01, at=(0, -0.325, 1.26), rot=(90, 0, 0), mat='cf_dark', seg=20)
    m.cyl(0.06, 0.012, at=(0, -0.327, 1.26), rot=(90, 0, 0), mat='cf_red', seg=12)
    m.box((0.58, 0.04, 0.32), at=(0, -0.31, 0.98), mat='cf_steel', bevel=0.01)
    art(m, 'juke', 0.5, 0.25, at=(0, -0.333, 0.98), mat='cf_lit')
    for k in range(6):
        m.box((0.06, 0.04, 0.04), at=(-0.2 + k * 0.08, -0.31, 0.78), mat='cf_red' if k % 3 else 'cf_cream2')
    m.box((0.66, 0.02, 0.46), at=(0, -0.305, 0.44), mat='cf_dark')
    for k in range(6):
        m.box((0.025, 0.03, 0.46), at=(-0.27 + k * 0.108, -0.32, 0.44), mat='cf_steel')
    for k in range(4):
        m.box((0.66, 0.03, 0.025), at=(0, -0.322, 0.26 + k * 0.12), mat='cf_steel')
    return P(m, 'Jukebox', (1.0, 1.75, 0.65))


def cf_utility():
    """The wall utility unit: a vent grille, an amber light bar, a cherry panel with the brand's badge, two gauges,
    a service hatch with red latches, pipes down the side to a small teal tank, a data plate."""
    m = Mesh('cf_utility')
    block(m, 1.1, 0.42, 0.1, 0.03, at=(-0.2, 0.02, 0), mat='cf_red')
    block(m, 1.1, 0.46, 1.7, 0.05, at=(-0.2, 0, 0.1), mat='cf_cream')
    m.box((0.42, 0.02, 0.52), at=(-0.48, -0.235, 1.38), mat='cf_dark')
    for k in range(6):
        m.box((0.4, 0.05, 0.02), at=(-0.48, -0.25, 1.16 + k * 0.088), rot=(25, 0, 0), mat='cf_steel')
    m.box((0.42, 0.03, 0.56), at=(0.06, -0.24, 1.38), mat='cf_red')
    art(m, 'badge', 0.3, 0.3, at=(0.06, -0.258, 1.42))
    m.box((0.68, 0.05, 0.1), at=(-0.25, -0.25, 0.97), mat='cf_steel', bevel=0.01)
    m.box((0.6, 0.02, 0.05), at=(-0.25, -0.276, 0.97), mat='cf_glow_a')
    for k, z in enumerate((0.78, 0.62)):
        art(m, 'gauge', 0.13, 0.13, at=(0.2, -0.235, z), disc=16)
    for x in (-0.68, 0.0):                               # the service hatch's seams, and its latches
        m.box((0.012, 0.006, 0.62), at=(x, -0.232, 0.5), mat='cf_steel')
    m.box((0.68, 0.006, 0.012), at=(-0.34, -0.232, 0.81), mat='cf_steel')
    for z in (0.3, 0.7):
        m.box((0.04, 0.03, 0.08), at=(-0.04, -0.245, z), mat='cf_red')
    art(m, 'plate2', 0.5, 0.0625, at=(-0.34, -0.236, 0.2))
    for x in (0.42, 0.52):
        m.tube([(x - 0.08, 0.0, 1.6), (x, -0.08, 1.6), (x, -0.08, 0.42)], 0.03, mat='cf_steel', seg=6)
    m.cyl(0.11, 0.36, at=(0.47, -0.08, 0.24), mat='cf_teal', seg=12)
    m.box((0.03, 0.02, 0.22), at=(0.47, -0.19, 0.24), mat='cf_glow_a')
    return P(m, 'Wall Utility Unit', (1.6, 1.9, 0.5))


def cf_drone():
    """The coffee delivery drone, hovering: a cream body with a teal band and the chain's livery, a red eye, four rotors
    in magenta-lit hoops (they turn: separate objects), a claw holding a cup. Nothing to bump into: it is overhead."""
    m = Mesh('cf_drone')
    Z = 2.25
    block(m, 0.5, 0.42, 0.2, 0.08, at=(0, 0, Z - 0.1), mat='cf_cream')
    block(m, 0.52, 0.44, 0.05, 0.085, at=(0, 0, Z - 0.02), mat='cf_teal')
    m.ball(0.17, at=(0, 0.02, Z + 0.1), mat='cf_cream', seg=12, scale=(1, 1, 0.5))
    art(m, 'eye', 0.13, 0.13, at=(0, -0.214, Z - 0.0), mat='cf_lit', disc=14)
    for s in (-1, 1):
        art(m, 'drone', 0.36, 0.09, at=(s * 0.252, 0, Z - 0.05), rot=(0, 0, 90 * s))
    hubs = [(sx * 0.5, sy * 0.42, Z + 0.08) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y, z in hubs:
        m.tube([(x * 0.4, y * 0.4, Z), (x, y, z)], 0.025, mat='cf_steel', seg=6)
        m.ring(0.2, 0.025, at=(x, y, z), mat='cf_steel', seg=16, tseg=4)
        m.ring(0.2, 0.012, at=(x, y, z - 0.03), mat='cf_glow_p', seg=16, tseg=4)
        m.cyl(0.03, 0.06, at=(x, y, z), mat='cf_dark', seg=6)
    for s in (-1, 1):
        m.box((0.03, 0.03, 0.16), at=(s * 0.07, 0, Z - 0.18), mat='cf_steel')
    m.cyl(0.055, 0.11, at=(0, 0, Z - 0.26), mat='cf_cream', seg=10)
    m.cyl(0.057, 0.025, at=(0, 0, Z - 0.25), mat='cf_red', seg=10)
    objs = [m.to_object()]
    for i, (x, y, z) in enumerate(hubs):                 # the rotors: each its own object, turning on its own hub
        r = Mesh('spin%d' % i)
        for a in (0, 90):
            r.box((0.34, 0.035, 0.008), at=(0, 0, 0.035), rot=(0, 0, a + 20 * i), mat='cf_dark')
        objs.append(r.to_object(origin=(0, 0, 0)))
        objs[-1].location = (x, y, z)
    return dict(objects=objs, meta=dict(type='prop', name='Coffee Delivery Drone', spin={'spin%d' % i: 900 for i in range(4)}))


MACHINES2 = {'cf_cookie': cf_cookie, 'cf_jukebox': cf_jukebox, 'cf_utility': cf_utility, 'cf_drone': cf_drone}
