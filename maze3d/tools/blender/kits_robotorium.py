"""kits_robotorium.py - the Robotorium kit's own pieces (the Ground Floor program spec, "Content: code-built now";
Eric, 6 Dec): the Balance Engine under the pyramid's point (its ring turns), the inclined lift car (in a lobby, and in
the ride's show), the bunker door bent half open, the caved-in drop-off, the Cooling Plant's master valve, the breaker
board, the Stockroom Returns hopper, the Rewards sign-up kiosk, the mall kiosk (kits_robotorium_kiosk.py), and the things to pick up: the Reward Card, the Bus
Jumper, the hard hat, the Wet Floor sign, the Mall Watch Stunner and the floor's treasures; and the shop fixtures (kits_robotorium_retail*.py,
their goods' colours one picture: the kit's atlas). Every other look of the floor is borrowed
(kits/robotorium/kit.json "uses").

A piece stands on the floor (z = 0) centred on its cell and faces -Y; one that stands against a wall has its back at
+Y. Its shapes come from fixed numbers, so a rebuild makes the same model. Built with build_all.py
(MZ_KITS=robotorium python3 build_all.py, with `pip install bpy`), which writes kits/robotorium/models/*.glb,
generated.json and materials.json.
"""
import math
from mz import Mesh
import palette
import kits_grand as G
from kits_curios2 import ITEM, W
import kits_robotorium_kiosk as KIOSK
import kits_robotorium_atelier as ATELIER
import kits_robotorium_lz1 as LZ1
import kits_robotorium_vitrine as VITRINE
import kits_robotorium_retail as RETAIL
import kits_robotorium_retail2 as RETAIL2
import kits_robotorium_retail3 as RETAIL3
import kits_robotorium_apparel as APPAREL
import kits_robotorium_wreck as WRECK
import kits_robotorium_debris as DEBRIS
import robotorium_wreck_parts as WRECK_PARTS
import robotorium_retail_parts as RETAIL_PARTS
import robotorium_schemes as SCHEMES

MATS = {k: palette.MATERIALS[k] for k in ('hull', 'hull_dark', 'trim', 'accent', 'accent2', 'hazard', 'rubber', 'copper',
                                          'gold', 'chrome', 'glass', 'screen', 'glow_cyan', 'glow_amber', 'glow_red',
                                          'glow_green', 'brass', 'pane', 'mirror')}
MATS.update({
    'rt_cream':   dict(color=(0.93, 0.88, 0.76), metal=0.1, rough=0.4, shader='worn', grime=0.4),
    'rt_teal':    dict(color=(0.12, 0.55, 0.55), metal=0.2, rough=0.4, shader='worn', grime=0.3),
    'rt_pink':    dict(color=(0.95, 0.42, 0.68), metal=0.1, rough=0.35),
    'rt_navy':    dict(color=(0.1, 0.14, 0.32), metal=0.3, rough=0.45, shader='worn', grime=0.4),
    'rt_steel':   dict(color=(0.5, 0.52, 0.55), metal=0.85, rough=0.35, shader='worn', grime=0.5),
    'rt_yellow':  dict(color=(0.98, 0.8, 0.12), metal=0.1, rough=0.45),
    'rt_red':     dict(color=(0.78, 0.1, 0.08), metal=0.2, rough=0.4),
    'rt_glow_pk': dict(color=(1.0, 0.35, 0.75), emit=(1.0, 0.3, 0.7), energy=3.5, shader='glow'),
    'rt_card':    dict(color=(0.95, 0.9, 0.8), metal=0.0, rough=0.5),
    # the floor's living things (actors_robotorium.py)
    'rt_fur':        dict(color=(0.28, 0.24, 0.2), metal=0.0, rough=0.85, shader='flesh'),
    'rt_flesh_pk':   dict(color=(0.78, 0.48, 0.48), metal=0.0, rough=0.4, shader='flesh'),
    'rt_flesh_pale': dict(color=(0.86, 0.8, 0.68), metal=0.0, rough=0.35, shader='flesh'),
    'rt_eye_red':    dict(color=(1.0, 0.15, 0.1), emit=(1.0, 0.15, 0.08), energy=3.0, shader='glow'),
    'rt_paper':      dict(color=(0.95, 0.93, 0.86), metal=0.0, rough=0.7),
    'rt_ink':        dict(color=(0.35, 0.3, 0.55), metal=0.0, rough=0.6),
    'rt_nest':       dict(color=(0.45, 0.4, 0.22), metal=0.1, rough=0.6, shader='flesh'),
    'rt_cicada':     dict(color=(0.32, 0.36, 0.14), metal=0.45, rough=0.3, shader='flesh'),
    # the caved-in drop-off
    'rt_concrete':   dict(color=(0.42, 0.42, 0.40), metal=0.0, rough=0.92, shader='worn', grime=0.6),
    'rt_concrete_d': dict(color=(0.24, 0.24, 0.23), metal=0.0, rough=0.95, shader='worn', grime=0.7),
    'rt_kraft':      dict(color=(0.62, 0.48, 0.3), metal=0.0, rough=0.85, shader='worn', grime=0.5),
    'rt_rebar':      dict(color=(0.3, 0.13, 0.06), metal=0.4, rough=0.8, shader='worn', grime=0.9),
})
P, LAMP = G.P, G.LAMP
WARM = (1.0, 0.72, 0.4)


# ---------------------------------------------------------------- big pieces
def balance_engine():
    """The Balance Engine: the pyramid's point, a steel spire as wide as a truck coming down through the ceiling into a
    cradle, on a ring that turns in a well; a guard rail round it, open towards the hall's door. Two storeys tall. Its
    ring is a part that spins; only the cradle and spire are solid, so the well can be reached (and the ring, a trap,
    hits whoever does)."""
    m = Mesh('rt_balance_engine')
    m.cyl(1.7, 0.4, at=(0, 0, 0.2), mat='hull_dark', seg=32)                      # the well's lip
    m.cyl(1.35, 0.42, at=(0, 0, 0.22), mat='rubber', seg=32)                      # the well, dark
    rail = [math.radians(d) for d in range(120, 421, 15)]                        # the guard rail, open to the north (+Y)
    for a in rail[::2]:                                                           # for the way to the well (the ring, E13)
        m.cyl(0.04, 1.1, at=(1.9 * math.cos(a), 1.9 * math.sin(a), 0.55), mat='hazard', seg=6)
    m.tube([(1.9 * math.cos(a), 1.9 * math.sin(a), 1.08) for a in rail], 0.035, mat='hazard', seg=6)
    m.cyl(0.9, 0.5, at=(0, 0, 0.65), mat='rt_steel', seg=24)                      # the cradle
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        m.box((0.35, 0.35, 1.2), at=(0.95 * math.cos(a), 0.95 * math.sin(a), 1.2), mat='hull', bevel=0.04)
    m.cyl(0.9, 7.2, at=(0, 0, 4.6), r2=0.08, mat='rt_steel', seg=4, smooth=False)  # the spire: the pyramid's point, inverted
    m.cyl(0.95, 0.15, at=(0, 0, 7.9), mat='hull_dark', seg=4)
    m.box((0.5, 0.06, 0.3), at=(0, -1.95, 0.8), mat='brass')                      # its plaque
    ring = Mesh('ring')
    ring.ring(1.25, 0.16, at=(0, 0, 0.5), mat='chrome', seg=36, tseg=8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        ring.box((0.4, 0.08, 0.12), at=(1.25 * math.cos(a), 1.25 * math.sin(a), 0.5), rot=(0, 0, math.degrees(a)), mat='glow_amber')
    objs = [m.to_object(), ring.to_object(origin=(0, 0, 0))]
    objs[1].name = 'ring'
    return dict(objects=objs, meta=dict(type='prop', name='The Balance Engine', solid=(2.0, 8.0, 2.0), spin={'ring': 90},
                                        light=LAMP((0, -2.2, 1.0), 1.2, 8.0, (1.0, 0.7, 0.3))))


def lift_car():
    """The inclined lift car: a cream and teal cabin with a brass rail; its doors at the front (-Y, onto the lobby), a
    bench before them, and at the back (+Y: the way the ride's show looks, -Z in the game) the window up the pyramid's
    edge, left open for the ride's picture, with a cracked inner panel beside it. In the ride's show."""
    m = Mesh('rt_lift_car')
    m.box((2.6, 2.4, 0.12), at=(0, 0, 0.06), mat='rubber')                       # the floor
    m.box((2.6, 2.4, 0.12), at=(0, 0, 2.6), mat='rt_cream', bevel=0.03)          # the roof
    for s in (-1, 1):
        m.box((0.1, 2.4, 2.5), at=(s * 1.3, 0, 1.3), mat='rt_cream', bevel=0.02)  # the sides
        m.box((0.12, 2.42, 0.25), at=(s * 1.3, 0, 0.9), mat='rt_teal')
        m.cyl(0.025, 2.2, at=(s * 1.22, 0, 1.05), rot=(90, 0, 0), mat='brass', seg=8)
    m.box((2.6, 0.1, 0.8), at=(0, 1.2, 0.4), mat='rt_cream')                     # below the window
    m.box((2.6, 0.1, 0.5), at=(0, 1.2, 2.35), mat='rt_cream')                    # above it
    m.box((0.12, 0.1, 1.5), at=(0, 1.2, 1.55), mat='rt_teal')                    # the window's mullion
    for s in (-1, 1):                                                             # the doors, shut
        m.box((1.28, 0.1, 2.5), at=(s * 0.65, -1.2, 1.3), mat='rt_teal')
        m.box((0.04, 0.12, 2.3), at=(s * 0.02, -1.2, 1.3), mat='trim')
    m.box((1.8, 0.45, 0.45), at=(0, -0.85, 0.3), mat='rt_teal', bevel=0.04)       # the bench, facing the window
    m.box((0.6, 0.04, 0.9), at=(1.25, 0.6, 1.4), rot=(0, 0, 90), mat='glass')     # the cracked panel
    m.box((0.3, 0.05, 0.2), at=(-1.24, 0.9, 1.4), rot=(0, 0, 90), mat='screen')
    return P(m, 'Lift 1', (2.6, 2.7, 2.4), light=LAMP((0, 0, 2.3), 0.8, 5.0, WARM))


def collapse():
    """The drop-off that caved in (Eric's testers, 7 Dec: "the conveyor belts in the entry way should vanish into a caved
    in region where material drop offs would have occurred in the past"): one cell wide and three long, its back to the
    west wall. Where the mall's deliveries once came down a chute from above, the ceiling has come in: a mound of
    concrete, highest against the wall, sloping to the belts; the drop chute broken off and driven into it at a slant,
    DROP ZONE banding at its mouth; two slabs of the ceiling hanging by their rebar; crushed parcels in the rubble; and
    the feed belt running out from under it below the chute, its last rollers showing, into the loop round Receiving
    (Eric, 7 Dec: the loop stays out of the rubble, the feed comes from it). A dusty light where the roof opened."""
    import random
    rnd = random.Random(31)
    m = Mesh('rt_collapse')
    for k in range(170):                                                         # the mound: chunks, high at the wall
        x = rnd.uniform(-1.95, 1.7)
        y = rnd.uniform(-5.9, 5.9)
        h = 3.3 * ((1.85 - x) / 3.8) ** 0.9 * (1.0 - 0.35 * (abs(y) / 6.0) ** 2)
        z = rnd.uniform(0.15, max(0.3, h))
        sz = rnd.uniform(0.35, 1.0)
        m.box((sz, sz * rnd.uniform(0.6, 1.3), sz * rnd.uniform(0.4, 0.9)), at=(x, y, z),
              rot=(rnd.uniform(-40, 40), rnd.uniform(-40, 40), rnd.uniform(0, 90)), mat='rt_concrete' if k % 3 else 'rt_concrete_d')
    for k in range(9):                                                           # crushed parcels in it
        x, y = rnd.uniform(-0.4, 1.6), rnd.uniform(-5.0, 5.0)
        m.box((0.6, 0.45, rnd.uniform(0.2, 0.45)), at=(x, y, rnd.uniform(0.3, 1.6) * (1.6 - x) / 2.0 + 0.2),
              rot=(rnd.uniform(-30, 30), rnd.uniform(-25, 25), rnd.uniform(0, 90)), mat='rt_kraft')
    for y in (0.0,):                                                             # the feed, running out from under it
        m.box((1.6, 1.3, 0.12), at=(1.2, y, 0.35), rot=(0, 8, 0), mat='rubber')
        for k in range(4):
            m.cyl(0.07, 1.34, at=(0.6 + k * 0.4, y, 0.28), rot=(90, 0, 0), mat='rt_steel', seg=8)
    m.box((1.1, 1.1, 3.4), at=(-0.35, 0.6, 2.4), rot=(0, -32, 6), mat='rt_steel', bevel=0.03)   # the chute, driven in
    m.box((1.25, 1.25, 0.3), at=(0.45, 0.62, 1.15), rot=(0, -32, 6), mat='hazard')             # DROP ZONE banding
    m.box((1.3, 1.3, 0.12), at=(-1.25, 0.55, 3.85), mat='hull_dark')                          # its collar at the roof
    for y, tilt in ((-2.4, 28), (2.9, -22)):                                     # slabs of the ceiling, hanging
        m.box((2.2, 1.6, 0.25), at=(0.4, y, 3.15), rot=(tilt, 18, 0), mat='rt_concrete')
        for k in range(4):
            m.cyl(0.018, 0.9, at=(-0.5 + k * 0.3, y + (0.5 if tilt > 0 else -0.5), 3.65), rot=(rnd.uniform(-20, 20), 15, 0), mat='rt_rebar', seg=5)
    for k in range(6):                                                           # dust over the floor at its foot
        m.box((rnd.uniform(0.6, 1.2), rnd.uniform(0.8, 1.6), 0.02), at=(rnd.uniform(1.4, 1.9), rnd.uniform(-5, 5), 0.01),
              rot=(0, 0, rnd.uniform(0, 90)), mat='rt_concrete')
    return P(m, 'Caved-in Drop-off', (4.0, 3.6, 12.0), light=LAMP((0.6, 0.0, 3.5), 0.9, 7.0, (1.0, 0.85, 0.62)))


def broken_door():
    """The bunker door, bent half open (Eric, 7 Dec: a broken door of its own, not the blast door tipped over): an
    upright frame, chevrons up its posts, one red lamp still lit and the other smashed on its wire; the roller curtain
    has dropped out of its housing on one side and hangs crooked in its guides, its slats fanning from the roller to a
    bottom edge that sits on the floor at the right and a man's height up at the left, the dark outside under it. A
    slat and the locking wheel lie torn off in front."""
    m = Mesh('rt_door_broken')
    half, top = 1.96, 2.95                                                       # the opening's half width; the roller
    m.box((4.6, 0.42, 0.5), at=(0, -0.21, 3.5), mat='hull_dark', bevel=0.05)     # the lintel
    m.box((2.4, 0.01, 0.26), at=(0, -0.43, 3.5), mat='hazard')                   # its BLAST DOOR plate
    for k in range(10):
        m.box((0.15, 0.012, 0.15), at=(-0.95 + k * 0.21, -0.44, 3.5), mat='hull_dark')
    m.box((2 * half, 0.5, 0.35), at=(0, -0.3, 3.08), mat='hull_dark', bevel=0.03)   # the roller's housing
    m.box((2 * half, 0.04, 3.25), at=(0, -0.02, 1.62), mat='rubber')             # the dark beyond it
    m.box((1.1, 0.05, 0.03), at=(-1.2, -0.05, 0.02), mat='glow_amber')           # a line of the day outside
    for s in (-1, 1):
        m.box((0.34, 0.42, 3.75), at=(s * 2.13, -0.21, 1.87), mat='hull_dark', bevel=0.05)  # the posts
        m.box((0.08, 0.14, 3.25), at=(s * 1.99, -0.16, 1.62), mat='rt_steel')    # the curtain's guides
        for k in range(6):
            m.prism([(-0.13, 0.0), (0.13, 0.0), (0.0, 0.22)], 0.02, at=(s * 2.13, -0.43, 0.35 + k * 0.55), rot=(90, 0, 0),
                    mat='hazard')
    m.cyl(0.14, 0.12, at=(-2.13, -0.5, 3.25), rot=(90, 0, 0), mat='glow_red', seg=12)    # the lamp still lit
    m.cyl(0.14, 0.12, at=(2.13, -0.5, 3.25), rot=(90, 0, 0), mat='hull_dark', seg=12)    # the one smashed
    m.tube([(2.13, -0.52, 3.15), (2.1, -0.56, 2.9), (2.02, -0.55, 2.62)], 0.012, mat='rubber', seg=5)
    m.box((0.16, 0.1, 0.1), at=(2.02, -0.55, 2.56), mat='hull_dark')
    left, right, n = 1.35, 0.04, 11                                              # the curtain's bottom edge, each end
    for k in range(n):
        hl, hr = (top - left) / n, (top - right) / n
        lo_l, lo_r = left + k * hl, right + k * hr
        m.prism([(-half, lo_l), (half, lo_r), (half, lo_r + 0.9 * hr), (-half, lo_l + 0.9 * hl)], 0.06,
                at=(0, -0.11 - (0.025 if k % 2 else 0.0), 0), rot=(90, 0, 0), mat='rt_steel' if k % 3 else 'hull')
    m.prism([(1.2, 0.04), (half, 0.04), (half, 0.55)], 0.22, at=(0, -0.16, 0), rot=(90, 0, 0), mat='rt_steel')  # buckled
    m.box((1.6, 0.26, 0.05), at=(0.7, -0.95, 0.04), rot=(0, 0, 24), mat='rt_steel')     # a slat, torn off
    m.box((1.0, 0.26, 0.05), at=(-0.4, -1.35, 0.1), rot=(8, 6, -38), mat='hull')
    m.ring(0.45, 0.06, at=(-1.0, -1.15, 0.07), mat='rt_steel', seg=24, tseg=6)  # the locking wheel, on the floor
    for k in range(4):
        m.box((0.86, 0.05, 0.05), at=(-1.0, -1.15, 0.07), rot=(0, 0, k * 45), mat='rt_steel')
    m.cyl(0.1, 0.1, at=(-1.0, -1.15, 0.08), mat='hull_dark', seg=10)
    return P(m, 'Broken Blast Door', (4.6, 3.75, 0.55), mount='wall',
             light=LAMP((-2.13, -0.9, 3.2), 0.7, 6.0, (1.0, 0.2, 0.15)))


def valve():
    """The Cooling Plant's master valve (Eric, 7 Dec: the lever standing in for it floated and never moved): a fat
    coolant pipe down the wall through a valve body on a hazard-striped plate, a gauge reading high, and a red handwheel
    on its spindle. Hauled shut, the wheel turns nearly a turn and a half, slowly (meta "parts", "time")."""
    m = Mesh('rt_valve')
    z = 1.25                                                                     # the wheel's middle, at chest height
    m.box((0.9, 0.06, 2.0), at=(0, -0.03, 1.2), mat='hull_dark', bevel=0.02)     # the plate
    m.box((0.86, 0.065, 0.12), at=(0, -0.035, 0.32), mat='hazard')
    m.cyl(0.13, 2.6, at=(0, -0.24, 1.3), mat='rt_steel', seg=14)                 # the pipe, floor to head height
    m.cyl(0.13, 0.26, at=(0, -0.12, 2.48), rot=(90, 0, 0), mat='rt_steel', seg=14)   # ... and into the wall
    for dz in (-0.3, 0.3):
        m.cyl(0.19, 0.06, at=(0, -0.24, z + dz), mat='hull_dark', seg=14)       # flanges
    m.ball(0.24, at=(0, -0.24, z), mat='rt_red', seg=14)                         # the valve body
    m.cyl(0.035, 0.34, at=(0, -0.5, z), rot=(90, 0, 0), mat='chrome', seg=8)    # the spindle
    m.cyl(0.1, 0.05, at=(0.34, -0.1, 1.85), rot=(90, 0, 0), mat='hull_dark', seg=14)     # the gauge
    m.cyl(0.085, 0.052, at=(0.34, -0.1, 1.85), rot=(90, 0, 0), mat='rt_cream', seg=14)
    m.box((0.012, 0.01, 0.07), at=(0.37, -0.13, 1.87), rot=(0, 40, 0), mat='rt_red')  # its needle, in the red
    m.ball(0.04, at=(-0.3, -0.08, 1.95), mat='glow_red', seg=8)                 # the lamp
    m.box((0.36, 0.01, 0.12), at=(0, -0.065, 0.62), mat='rt_card')               # MASTER plate
    w = Mesh('wheel')
    w.ring(0.32, 0.035, at=(0, -0.68, z), rot=(90, 0, 0), mat='rt_red', seg=24, tseg=6)
    for k in range(3):
        w.box((0.62, 0.03, 0.03), at=(0, -0.68, z), rot=(0, k * 60, 0), mat='rt_red')
    w.cyl(0.06, 0.08, at=(0, -0.68, z), rot=(90, 0, 0), mat='hull_dark', seg=10)
    w.cyl(0.025, 0.1, at=(0.32, -0.74, z), rot=(90, 0, 0), mat='chrome', seg=6)  # the knob on its rim
    return dict(objects=[m.to_object(), w.to_object(origin=(0, -0.68, z))],
                meta=dict(type='prop', name='Master Valve', mount='wall', solid=(0.9, 2.6, 0.8), blocks=False, time=3.0,
                          parts={'wheel': dict(rot_axis=(0, 1, 0), rot_deg=510)}))


def breakers():
    """The breaker board: a steel cabinet on the wall, three big levers (LIGHTS, LIFTS, SECURITY) and a socket with a
    red surround, a hazard band, a placard. A caged work lamp on an arm over it and a row of red POWER OFF lamps light it
    in the dark room (Eric, 7 Dec: it was easy to miss before the lights were on)."""
    m = Mesh('rt_breakers')
    m.box((0.06, 0.5, 0.06), at=(0, -0.25, 2.62), mat='hull_dark')                # the lamp's arm, out of the wall
    m.cyl(0.2, 0.16, at=(0, -0.5, 2.6), r2=0.08, mat='hull_dark', seg=12)        # its shade
    m.ball(0.09, at=(0, -0.5, 2.48), mat='glow_amber', seg=10)                   # its bulb
    for k in range(4):                                                            # its cage
        a = k * math.pi / 2
        m.box((0.012, 0.012, 0.16), at=(0.11 * math.cos(a), -0.5 + 0.11 * math.sin(a), 2.44), mat='hull_dark')
    for k in range(5):
        m.cyl(0.035, 0.03, at=(-0.8 + k * 0.12, -0.17, 2.05), rot=(90, 0, 0), mat='glow_red', seg=8)   # POWER OFF lamps
    m.box((2.2, 0.35, 1.9), at=(0, 0.02, 1.35), mat='hull_dark', bevel=0.04)
    m.box((2.24, 0.37, 0.12), at=(0, 0.02, 2.33), mat='hazard')
    for k, x in enumerate((-0.7, -0.15, 0.4)):
        m.box((0.32, 0.08, 0.5), at=(x, -0.18, 1.45), mat='trim', bevel=0.02)
        m.box((0.08, 0.32, 0.08), at=(x, -0.36, 1.55), rot=(30, 0, 0), mat='rt_red' if k == 2 else 'rt_yellow')
        m.box((0.24, 0.03, 0.08), at=(x, -0.23, 1.8), mat='glow_amber')
    m.box((0.3, 0.06, 0.3), at=(0.85, -0.18, 1.3), mat='rt_red')                 # the socket
    m.box((0.14, 0.06, 0.14), at=(0.85, -0.21, 1.3), mat='rubber')
    m.box((0.9, 0.02, 0.25), at=(0.2, -0.17, 0.75), mat='rt_card')               # the placard
    return W(m, 'The Breaker Board', (2.2, 2.4, 0.4), light=LAMP((0, -0.7, 2.3), 1.6, 6.0, (1.0, 0.72, 0.38)))


def hopper():
    """The Stockroom Returns hopper: a steel funnel on legs under a hatch sealed from above."""
    m = Mesh('rt_hopper')
    m.cyl(1.2, 1.2, at=(0, 0, 2.4), r2=0.45, mat='rt_steel', seg=16)
    m.cyl(0.45, 0.6, at=(0, 0, 1.5), mat='rt_steel', seg=12)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        m.cyl(0.06, 2.4, at=(0.85 * math.cos(a), 0.85 * math.sin(a), 1.2), mat='hull_dark', seg=6)
    m.box((1.6, 1.6, 0.2), at=(0, 0, 3.85), mat='hazard')                       # the hatch over it
    m.box((1.2, 0.4, 0.5), at=(0, 0, 0.25), mat='hull_dark', bevel=0.04)        # the catch tray
    return P(m, 'Stockroom Returns', (2.4, 3.9, 2.4))


def signup_kiosk():
    """The Rewards Sign-Up kiosk: chirpy and white, a pink screen with a smile, a slot for your frequency."""
    m = Mesh('rt_signup_kiosk')
    m.box((0.9, 0.6, 1.4), at=(0, 0, 0.7), mat='rt_cream', bevel=0.12)
    m.box((0.8, 0.55, 0.6), at=(0, 0, 1.7), mat='rt_cream', bevel=0.1)
    m.box((0.6, 0.04, 0.4), at=(0, -0.29, 1.72), mat='rt_glow_pk')
    m.box((0.5, 0.05, 0.08), at=(0, -0.31, 1.0), mat='rubber')
    m.cyl(0.04, 0.4, at=(0, 0, 2.2), mat='chrome', seg=6)
    m.ball(0.08, at=(0, 0, 2.42), mat='rt_glow_pk', seg=10)
    return P(m, 'Rewards Sign-Up Kiosk', (0.9, 2.5, 0.6), light=LAMP((0, -0.6, 1.7), 0.5, 3.0, (1.0, 0.4, 0.8)))


# ---------------------------------------------------------------- things to pick up
def card():
    m = Mesh('rt_reward_card')
    m.box((0.32, 0.01, 0.2), mat='rt_card', bevel=0.005)
    m.box((0.32, 0.012, 0.03), at=(0, 0, -0.04), mat='rubber')
    m.box((0.06, 0.013, 0.06), at=(0.1, 0, 0.05), mat='rt_pink')
    return ITEM(m)


def jumper():
    m = Mesh('rt_bus_jumper')
    m.box((0.3, 0.08, 0.1), mat='copper', bevel=0.02)
    for s in (-1, 1):
        m.cyl(0.02, 0.16, at=(s * 0.1, 0, -0.12), mat='chrome', seg=8)
    m.box((0.32, 0.09, 0.03), at=(0, 0, 0.065), mat='rt_red')
    return ITEM(m)


def hard_hat():
    m = Mesh('rt_hard_hat')
    m.ball(0.17, at=(0, 0, 0), mat='rt_yellow', seg=16, scale=(1.0, 1.15, 0.8))
    m.cyl(0.2, 0.02, at=(0, -0.02, -0.04), mat='rt_yellow', seg=20)
    m.box((0.03, 0.3, 0.04), at=(0, 0, 0.12), mat='rt_yellow')
    return ITEM(m)


def wet_floor_sign():
    m = Mesh('rt_wet_floor_sign')
    for s in (-1, 1):
        m.box((0.32, 0.02, 0.6), at=(0, s * 0.1, 0), rot=(s * 12, 0, 0), mat='rt_yellow')
        m.box((0.26, 0.025, 0.12), at=(0, s * 0.11, 0.08), rot=(s * 12, 0, 0), mat='rubber')
    return ITEM(m)


def small(name, *parts):
    """A small treasure from boxes: (size, at, mat)."""
    def make():
        m = Mesh(name)
        for size, at, mat in parts:
            m.box(size, at=at, mat=mat, bevel=min(size) * 0.2)
        return ITEM(m)
    return make


def coins():
    m = Mesh('rt_coins')
    for k in range(7):
        a = k * 2.4
        m.cyl(0.04, 0.01, at=(0.08 * math.cos(a), 0.08 * math.sin(a), k * 0.004), mat='gold' if k % 2 else 'brass', seg=12)
    return ITEM(m)


def locket():
    m = Mesh('rt_locket')
    m.cyl(0.05, 0.015, rot=(90, 0, 0), mat='gold', seg=14)
    m.ring(0.05, 0.004, at=(0, 0, 0.09), rot=(90, 0, 0), mat='gold', seg=12, tseg=4)
    return ITEM(m)


def stunner():
    """The Mall Watch Stunner: a stubby navy pistol with twin prongs and a blue cell."""
    m = Mesh('rt_stunner')
    m.box((0.045, 0.1, 0.15), at=(0, 0.02, -0.07), rot=(-12, 0, 0), mat='rubber', bevel=0.012)
    m.box((0.06, 0.26, 0.08), at=(0, -0.08, 0.03), mat='rt_navy', bevel=0.012)
    for s in (-1, 1):
        m.cyl(0.008, 0.08, at=(s * 0.018, -0.24, 0.04), rot=(90, 0, 0), mat='chrome', seg=6)
    m.cyl(0.024, 0.1, at=(0, -0.05, 0.08), rot=(90, 0, 0), mat='glow_cyan', seg=10)
    m.box((0.062, 0.05, 0.02), at=(0, -0.02, 0.075), mat='rt_cream')
    return dict(objects=[m.to_object()], meta=dict(type='weapon', muzzle=(0, -0.29, 0.04)))


PROPS = {
    'rt_balance_engine': balance_engine, 'rt_lift_car': lift_car, 'rt_breakers': breakers, 'rt_hopper': hopper,
    'rt_door_broken': broken_door, 'rt_valve': valve, 'rt_collapse': collapse,
    'rt_signup_kiosk': signup_kiosk, 'rt_mall_kiosk': KIOSK.mall_kiosk, 'rt_volt_cola': KIOSK.can,
    'rt_reward_card': card, 'rt_bus_jumper': jumper, 'rt_hard_hat': hard_hat, 'rt_wet_floor_sign': wet_floor_sign,
    'rt_boombox': small('rt_boombox', ((0.5, 0.16, 0.26), (0, 0, 0), 'hull_dark'), ((0.14, 0.17, 0.14), (-0.15, 0, 0), 'chrome'),
                        ((0.14, 0.17, 0.14), (0.15, 0, 0), 'chrome'), ((0.4, 0.04, 0.03), (0, 0, 0.16), 'trim')),
    'rt_spine': small('rt_spine', *[((0.12, 0.1, 0.07), (0, 0, -0.3 + k * 0.1), 'rt_cream') for k in range(7)]),
    'rt_scanner': small('rt_scanner', ((0.12, 0.04, 0.2), (0, 0, 0), 'rt_yellow'), ((0.09, 0.045, 0.08), (0, 0, 0.04), 'screen')),
    'rt_drive': small('rt_drive', ((0.3, 0.1, 0.06), (0, 0, 0), 'chrome'), ((0.08, 0.11, 0.02), (0.1, 0, 0.03), 'glow_cyan')),
    'rt_plaque': small('rt_plaque', ((0.3, 0.03, 0.22), (0, 0, 0), 'copper'), ((0.22, 0.035, 0.14), (0, 0, 0), 'gold')),
    'rt_cap': small('rt_cap', ((0.22, 0.24, 0.1), (0, 0, 0), 'rt_navy'), ((0.22, 0.12, 0.02), (0, -0.16, -0.04), 'rt_navy'),
                    ((0.06, 0.02, 0.05), (0, -0.12, 0.02), 'gold')),
    'rt_blade': small('rt_blade', ((0.4, 0.3, 0.04), (0, 0, 0), 'hull_dark'), ((0.36, 0.26, 0.045), (0, 0, 0), 'glow_green')),
    'rt_chit': small('rt_chit', ((0.18, 0.01, 0.1), (0, 0, 0), 'rt_card'), ((0.05, 0.012, 0.05), (0.05, 0, 0), 'gold')),
    'rt_multitool': small('rt_multitool', ((0.2, 0.04, 0.05), (0, 0, 0), 'rt_red'), ((0.08, 0.02, 0.02), (0.13, 0, 0.01), 'chrome')),
    'rt_toolbox': small('rt_toolbox', ((0.5, 0.22, 0.22), (0, 0, 0), 'rt_red'), ((0.3, 0.04, 0.06), (0, 0, 0.14), 'chrome')),
    'rt_capsule': small('rt_capsule', ((0.12, 0.12, 0.3), (0, 0, 0), 'chrome'), ((0.13, 0.13, 0.08), (0, 0, 0.12), 'rt_teal')),
    'rt_coins': coins, 'rt_locket': locket, 'rt_stunner': stunner,
}

PROPS.update(ATELIER.PROPS)                     # SVELTE's body booth and the High Fashion Monoids' mannequins
PROPS.update(LZ1.PROPS)                         # Landing Zone 1's fountain, totem, Greeter, monitors, plan, dragged body
MATS.update(LZ1.MATS)
PROPS.update(VITRINE.PROPS)                     # SVELTE's shop windows, and the display behind one that looks deep
MATS.update(VITRINE.MATS)
for _r in (RETAIL, RETAIL2, RETAIL3, APPAREL):  # the shop fixtures, their goods on one picture (kits_robotorium_retail*.py;
    PROPS.update(_r.PROPS)                      # the clothing stores' racks and their clothes, kits_robotorium_apparel.py)
PROPS.update(WRECK.PROPS)                       # and after the apocalypse: looted, smashed, fallen (kits_robotorium_wreck.py)
PROPS.update(DEBRIS.PROPS)                      # with the floors' debris and the ceilings' (kits_robotorium_debris.py)
MATS.update(WRECK_PARTS.MATS)
MATS.update(RETAIL_PARTS.MATS)
MATS.update(SCHEMES.materials())                # the shops' colour schemes: their materials, and the kit's `schemes`

KITS = {'robotorium': dict(mats=MATS, tiles={}, meta={}, props=PROPS, atlas=RETAIL_PARTS.ATLAS,
                           schemes=SCHEMES.kit_schemes())}
