"""The Curios kit, third part (with kits_curios.py and kits_curios2.py, one kit, `curios`): what the set pieces among
the very Have-Not things need (the grandeur design's step 7): a bulkhead speaker (two of them argue about which one
tells the truth), the broken containment cell at the end of the three-chamber lab, a Smile-Or-Else that pulses, and
the part a pump is missing.

A wall piece is built like a wall tile: its face on y = 0 looking at -Y, from the floor up; it says "mount": "wall". A
floor piece faces -Y with its back at +Y. An item stands on its own middle. Fixed numbers: a rebuild makes the same."""
import math
from mz import Mesh
import palette
import kits_curios2 as C2

MATS = dict(C2.MATS)
MATS.update({
    'cu_rivet':  dict(color=(0.42, 0.43, 0.42), metal=0.8, rough=0.5, shader='worn', grime=0.7),
    'cu_gore':   dict(color=(0.35, 0.03, 0.04), metal=0.0, rough=0.4),
})
# what the very Have-Not monsters are made of (tools/blender/actors_havenot.py; their defs say "kit": "curios")
MATS.update({k: palette.MATERIALS[k] for k in ('eye_red', 'glow_pink', 'glow_white', 'flesh_pale')})
MATS.update({
    'cu_leather': dict(color=(0.35, 0.2, 0.1), metal=0.0, rough=0.8, shader='worn', grime=0.4),
    'cu_fur':     dict(color=(0.86, 0.6, 0.34), metal=0.0, rough=1.0),
    'cu_slime':   dict(color=(0.35, 0.78, 0.22), metal=0.0, rough=0.2, shader='flesh'),
    'cu_nurse':   dict(color=(0.02, 0.01, 0.02), emit=(1.0, 0.45, 0.62), advert=(1.0, 0.85, 0.9), shader='feed',
                       panel=(0.66, 1.52), offset=(-0.33, 0.49), energy=1.3),
    'cu_happy':   dict(color=(0.02, 0.02, 0.03), emit=(0.3, 0.9, 1.0), advert=(1.0, 0.9, 0.2), shader='feed',
                       panel=(0.72, 0.52), offset=(-0.36, 1.29), energy=1.5),
})
P, LAMP, W, ITEM = C2.P, C2.LAMP, C2.W, C2.ITEM


def speaker():
    """A bulkhead speaker: a riveted plate, a round grille, a little lamp that lights when it talks."""
    m = Mesh('cu_speaker')
    m.box((0.8, 0.06, 1.0), at=(0, -0.03, 2.1), mat='cu_rivet', bevel=0.02)
    for x in (-0.33, 0.33):
        for z in (1.66, 2.54):
            m.ball(0.02, at=(x, -0.07, z), mat='trim', seg=6)
    m.cyl(0.26, 0.05, at=(0, -0.08, 2.15), rot=(90, 0, 0), mat='hull_dark', seg=24)
    for k in range(6):
        m.box((0.4, 0.02, 0.02), at=(0, -0.11, 2.0 + k * 0.06), mat='trim')
    m.ball(0.04, at=(0, -0.1, 2.5), mat='glow_amber', seg=8)
    return W(m, 'Bulkhead Speaker', (0.8, 1.0, 0.2), light=LAMP((0, -0.4, 2.4), 0.2, 2.5, (1.0, 0.7, 0.3)))


def cage():
    """The containment cell the perfect organism broke out of: a steel frame, its bars bent outward, a hole torn in
    its glass, something dark on the floor of it."""
    m = Mesh('cu_cage')
    m.box((1.8, 1.8, 0.15), at=(0, 0, 0.075), mat='hull_dark')
    m.box((1.8, 1.8, 0.15), at=(0, 0, 2.6), mat='hull_dark')
    for x in (-0.86, 0.86):
        for y in (-0.86, 0.86):
            m.box((0.08, 0.08, 2.5), at=(x, y, 1.3), mat='trim')
    for k in range(9):
        x = -0.72 + k * 0.18
        bend = 0.5 * math.exp(-((x - 0.1) / 0.3) ** 2)                     # bent out round the gap
        m.tube([(x, -0.86, 0.15), (x * (1 + bend), -0.86 - bend, 1.2), (x, -0.86, 2.55)], 0.018, mat='chrome', seg=5)
    for side in (-1, 1):
        m.box((0.04, 1.6, 2.4), at=(side * 0.86, 0, 1.3), mat='glass')
    m.box((1.6, 0.04, 2.4), at=(0, 0.86, 1.3), mat='glass')
    m.prism([(0.6 * math.cos(a) * (1 + 0.2 * math.sin(5 * a)), 0.5 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))],
            0.01, at=(0.1, 0, 0.16), mat='cu_gore')
    return P(m, 'Broken Containment Cell', (1.9, 2.7, 1.9))


def smile():
    """Smile-Or-Else: a great yellow smiley face bulging out of the wall, its grin a little too wide, a faint glow round
    it (some of them pulse)."""
    m = Mesh('cu_smile')
    m.ball(0.75, at=(0, 0, 2.0), mat='cu_yellow', seg=28, scale=(1, 0.45, 1))
    for x in (-0.25, 0.25):
        m.ball(0.1, at=(x, -0.3, 2.2), mat='cu_ink', seg=12, scale=(0.8, 0.5, 1.3))
    for k in range(9):
        a = math.radians(-160 + k * 17.5)
        m.ball(0.05, at=(0.45 * math.cos(a), -0.3 + 0.08 * abs(math.cos(a)), 2.0 + 0.4 * math.sin(a)), mat='cu_ink', seg=8)
    m.ring(0.76, 0.03, at=(0, -0.02, 2.0), rot=(90, 0, 0), mat='glow_green', seg=32, tseg=6)
    return W(m, 'Smile-Or-Else', (1.6, 1.6, 0.4), light=LAMP((0, -0.6, 2.0), 0.35, 3.0, (0.8, 1.0, 0.3)))


def pump_part():
    """The pump's missing part: an impeller, its vanes curved round a hub, on a flanged shaft."""
    m = Mesh('item_pump_part')
    m.cyl(0.05, 0.3, mat='chrome', seg=10)
    m.cyl(0.12, 0.03, at=(0, 0, -0.12), mat='trim', seg=16)
    m.cyl(0.08, 0.08, at=(0, 0, 0.05), mat='copper', seg=12)
    for k in range(6):
        a = k * math.pi / 3
        m.box((0.16, 0.02, 0.08), at=(0.1 * math.cos(a), 0.1 * math.sin(a), 0.05), rot=(0, 0, math.degrees(a) + 30), mat='copper')
    return ITEM(m)


PROPS = dict(C2.PROPS)
PROPS.update({'cu_speaker': speaker, 'cu_cage': cage, 'cu_smile': smile, 'item_pump_part': pump_part})

KITS = {'curios': dict(mats=MATS, tiles={}, meta={}, props=PROPS)}
