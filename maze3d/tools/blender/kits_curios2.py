"""The Curios kit, second half (the first is kits_curios.py): the very Have-Not things that hang on a wall (a plaque, a
board of trouble tickets, a complaints hatch, the system AI's speaker, cameras, propaganda posters, a reward monitor
with a spear behind it, the three doors of a Monty Haul), the machinery that stands about (an obelisk, a block of
machinery, the pylons that come down from the ceiling and up from the floor, a treasure pedestal, a fabricator, a
pump with a part missing) and the things to pick up (a can of NoSleep, a Null-Sphere, an ink cartridge, cards, an NDA,
food). The two halves are one kit, `curios`, the high-tech palette's names and its own.

A wall piece is built like a wall tile: its face on y = 0 looking at -Y, from the floor (z = 0) up; it says
"mount": "wall". An item stands on its own middle. Shapes come from fixed numbers, so a rebuild makes the same model."""
import math
from mz import Mesh
import kits_curios as C

MATS = dict(C.MATS)
MATS.update({
    'cu_brass_pl': dict(color=(0.78, 0.6, 0.25), metal=0.9, rough=0.3),
    'cu_olive':    dict(color=(0.3, 0.33, 0.18), metal=0.1, rough=0.8),
    'cu_navy':     dict(color=(0.1, 0.14, 0.3), metal=0.1, rough=0.7),
    'cu_ink':      dict(color=(0.04, 0.04, 0.05), metal=0.3, rough=0.25),
    'cu_foil':     dict(color=(0.6, 0.65, 0.6), metal=0.9, rough=0.35),
    'cu_bread':    dict(color=(0.8, 0.62, 0.35), metal=0.0, rough=0.9),
    'cu_green':    dict(color=(0.25, 0.6, 0.2), metal=0.0, rough=0.5),
    'cu_glow_gold': dict(color=(1.0, 0.8, 0.3), emit=(1.0, 0.75, 0.2), energy=3.5, shader='glow', pulse=0.9, flicker=0.3),
})
P, LAMP = C.P, C.LAMP


def W(m, name, solid, **meta):
    """A wall piece: hung on the wall, it blocks no way through."""
    return dict(objects=[m.to_object()], meta=dict(type='prop', name=name, solid=solid, mount='wall', blocks=False, **meta))


def ITEM(m):
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def frame(m, w, h, z, mat='trim', d=0.05, t=0.05):
    """A frame w by h round a picture whose middle is at height z, on the wall."""
    for x in (-w / 2, w / 2):
        m.box((t, d, h + t), at=(x, -d / 2, z), mat=mat)
    for zz in (z - h / 2, z + h / 2):
        m.box((w + t, d, t), at=(0, -d / 2, zz), mat=mat)


# ---------------------------------------------------------------- on the wall
def plaque():
    """The Soldier of the Month plaque: walnut, a brass plate, a dark photograph, a star, a little lamp over it."""
    m = Mesh('cu_plaque')
    m.box((0.8, 0.05, 1.0), at=(0, -0.025, 1.7), mat='cu_wood', bevel=0.02)
    m.box((0.42, 0.02, 0.5), at=(0, -0.06, 1.85), mat='hull_dark')
    m.ball(0.12, at=(0, -0.07, 1.88), mat='cu_olive', seg=10, scale=(0.8, 0.2, 1))          # the face in the photograph
    m.box((0.6, 0.02, 0.16), at=(0, -0.06, 1.42), mat='cu_brass_pl')
    m.prism([(0.06 * math.cos(a), 0.06 * math.sin(a)) if k % 2 else (0.14 * math.cos(a), 0.14 * math.sin(a))
             for k, a in enumerate(math.pi / 2 + i * math.pi / 5 for i in range(10))], 0.02, at=(0, -0.05, 2.06), rot=(90, 0, 0), mat='gold')
    m.box((0.3, 0.12, 0.04), at=(0, -0.08, 2.3), mat='cu_brass_pl')
    return W(m, 'Soldier of the Month', (0.9, 1.2, 0.2), light=LAMP((0, -0.4, 2.2), 0.25, 2.5, (1.0, 0.8, 0.5)))


def ticket_board():
    """The trouble-ticket board: cork in a steel frame under a lit header, tickets pinned all over it at angles, some
    stamped red."""
    m = Mesh('cu_ticket_board')
    m.box((2.4, 0.04, 1.3), at=(0, -0.02, 1.65), mat='cu_cork')
    frame(m, 2.4, 1.3, 1.65)
    m.box((2.4, 0.08, 0.22), at=(0, -0.05, 2.45), mat='hull_dark')
    m.box((2.1, 0.02, 0.1), at=(0, -0.1, 2.45), mat='glow_amber')
    for k in range(17):
        x, z = -1.0 + (k * 0.37) % 2.0, 1.15 + (k * 0.61) % 1.0
        m.box((0.24, 0.01, 0.17), at=(x, -0.05, z), rot=(0, (k * 23) % 30 - 15, 0), mat='cu_paper')
        if k % 3 == 0:
            m.box((0.12, 0.012, 0.05), at=(x + 0.03, -0.06, z - 0.03), rot=(0, (k * 23) % 30 - 15, 0), mat='cu_red')
        m.ball(0.015, at=(x, -0.065, z + 0.06), mat='cu_red' if k % 2 else 'cu_yellow', seg=6)
    return W(m, 'Trouble-Ticket Board', (2.4, 1.4, 0.15))


def complaints():
    """The complaints hatch: a steel window with a grille and a speaking hole, a bell on its ledge, a red header."""
    m = Mesh('cu_complaints')
    m.box((1.5, 0.1, 2.5), at=(0, -0.05, 1.25), mat='hull_dark')
    m.box((1.0, 0.04, 0.8), at=(0, -0.11, 1.55), mat='glass')
    for k in range(7):
        m.box((0.02, 0.03, 0.8), at=(-0.45 + k * 0.15, -0.13, 1.55), mat='trim')
    m.ring(0.07, 0.012, at=(0, -0.14, 1.35), rot=(90, 0, 0), mat='chrome', seg=16, tseg=6)
    m.box((1.2, 0.35, 0.06), at=(0, -0.2, 1.1), mat='trim')
    m.ball(0.06, at=(0.35, -0.25, 1.16), mat='chrome', seg=10, scale=(1, 1, 0.6))
    m.box((1.5, 0.12, 0.25), at=(0, -0.08, 2.2), mat='cu_red')
    m.box((1.2, 0.02, 0.08), at=(0, -0.15, 2.2), mat='glow_white')
    return W(m, 'Complaints Window', (1.5, 2.5, 0.3), light=LAMP((0, -0.6, 2.0), 0.3, 3.0, (1.0, 0.5, 0.4)))


def loyalty():
    """The system AI's speaker: a round grille with a red eye in its middle, cables down to a little console."""
    m = Mesh('cu_loyalty')
    m.cyl(0.42, 0.12, at=(0, -0.06, 2.3), rot=(90, 0, 0), mat='hull_dark', seg=28)
    for k in range(5):
        m.ring(0.12 + k * 0.06, 0.01, at=(0, -0.13, 2.3), rot=(90, 0, 0), mat='trim', seg=28, tseg=4)
    m.ball(0.09, at=(0, -0.14, 2.3), mat='glow_red', seg=14)
    for x in (-0.2, 0.0, 0.2):
        m.tube([(x, -0.03, 1.9), (x * 1.3, -0.05, 1.55), (x * 0.6, -0.05, 1.3)], 0.018, mat='rubber', seg=6)
    m.box((0.7, 0.3, 0.35), at=(0, -0.15, 1.15), mat='hull', bevel=0.03)
    m.box((0.5, 0.02, 0.22), at=(0, -0.31, 1.18), rot=(-15, 0, 0), mat='screen')
    return W(m, 'System Speaker', (1.0, 1.8, 0.35), light=LAMP((0, -0.5, 2.3), 0.35, 3.5, (1.0, 0.15, 0.1)),
             screen=dict(at=[0, 1.18, 0.32], size=[0.46, 0.2], tilt=-15))


def camera_dome():
    """A dome camera high on the wall: a bracket, a smoked hemisphere, a red light."""
    m = Mesh('cu_camera_dome')
    m.box((0.2, 0.3, 0.06), at=(0, -0.15, 3.55), mat='hull_dark')
    m.ball(0.14, at=(0, -0.28, 3.5), mat='cu_ink', seg=14, scale=(1, 1, 0.8))
    m.ball(0.02, at=(0.06, -0.4, 3.46), mat='glow_red', seg=6)
    return W(m, 'Camera', (0.4, 0.4, 0.45))


def camera_arm():
    """A box camera on an arm, its lens on the room, a cable looping down the wall."""
    m = Mesh('cu_camera_arm')
    m.box((0.12, 0.05, 0.2), at=(0, -0.025, 3.4), mat='trim')
    m.tube([(0, -0.05, 3.4), (0, -0.3, 3.45)], 0.025, mat='trim', seg=6)
    m.box((0.18, 0.4, 0.18), at=(0, -0.45, 3.4), rot=(-15, 0, 10), mat='cu_white', bevel=0.02)
    m.cyl(0.06, 0.06, at=(0.04, -0.66, 3.35), rot=(75, 0, 10), mat='glass', seg=12)
    m.tube([(0.05, -0.03, 3.3), (0.12, -0.02, 2.7), (0.0, -0.02, 2.2)], 0.012, mat='rubber', seg=5)
    return W(m, 'Camera', (0.4, 0.4, 0.7))


def poster(name, back, fig):
    """A propaganda poster, framed: its ground `back`, and `fig`, which draws its picture with its middle at z 1.75."""
    def build():
        m = Mesh(name)
        m.box((1.0, 0.02, 1.4), at=(0, -0.012, 1.75), mat=back)
        frame(m, 1.0, 1.4, 1.75, mat='hull_dark', d=0.03, t=0.04)
        fig(m)
        return W(m, 'Poster', (1.0, 1.4, 0.1))
    return build


def _warlord(m):
    """The warlord: a heavy-jawed head and shoulders in a peaked cap with medals, red behind him."""
    m.box((0.6, 0.02, 0.4), at=(0, -0.025, 1.3), mat='cu_olive')
    m.ball(0.17, at=(0, -0.03, 1.72), mat='cu_bread', seg=12, scale=(1, 0.2, 1.25))
    m.box((0.42, 0.02, 0.08), at=(0, -0.035, 1.95), mat='cu_olive')
    m.box((0.3, 0.02, 0.1), at=(0, -0.035, 2.02), mat='cu_olive')
    for k in range(4):
        m.cyl(0.025, 0.01, at=(-0.18 + k * 0.08, -0.04, 1.4), rot=(90, 0, 0), mat='gold', seg=8)
    m.box((0.8, 0.02, 0.12), at=(0, -0.025, 2.3), mat='cu_yellow')


def _weapon(m):
    """A weapons system: a missile climbing on a plume, stars about it."""
    m.cyl(0.07, 0.6, at=(0.05, -0.03, 1.85), rot=(0, 25, 0), mat='cu_white', seg=10)
    m.cyl(0.07, 0.16, at=(0.18, -0.03, 2.13), rot=(0, 25, 0), mat='cu_red', seg=10, r2=0.0)
    m.ball(0.16, at=(-0.12, -0.03, 1.45), mat='cu_yellow', seg=10, scale=(1, 0.2, 1.4))
    for k in range(5):
        m.ball(0.03, at=(-0.35 + k * 0.17, -0.03, 2.25 - (k % 2) * 0.12), mat='cu_white', seg=6)
    m.box((0.8, 0.02, 0.12), at=(0, -0.025, 1.18), mat='cu_white')


def _glorph(m):
    """The Glorph Spore advertisement: a grinning amoeba bursting through a line of tiny soldiers."""
    for k in range(5):
        m.box((0.06, 0.02, 0.16), at=(-0.36 + k * 0.18, -0.03, 1.3), mat='cu_olive')
    m.ball(0.3, at=(0, -0.03, 1.85), mat='cu_green', seg=14, scale=(1.1, 0.15, 0.85))
    for x in (-0.1, 0.1):
        m.ball(0.05, at=(x, -0.05, 1.93), mat='cu_white', seg=8, scale=(1, 0.4, 1))
    m.box((0.28, 0.02, 0.04), at=(0, -0.05, 1.75), mat='cu_white')
    m.box((0.8, 0.02, 0.12), at=(0, -0.025, 2.3), mat='cu_pink')


def _work(m):
    """WORK IS FREEDOM: a fist with a wrench raised against a sunburst."""
    for k in range(9):
        m.box((0.03, 0.02, 0.55), at=(0, -0.022, 1.85), rot=(0, k * 20, 0), mat='cu_yellow')
    m.box((0.18, 0.02, 0.16), at=(0, -0.035, 1.75), mat='cu_bread', bevel=0.02)
    m.box((0.06, 0.02, 0.45), at=(0, -0.035, 1.5), mat='cu_bread')
    m.box((0.05, 0.02, 0.4), at=(0.02, -0.04, 2.0), rot=(0, 20, 0), mat='trim')
    m.box((0.8, 0.02, 0.12), at=(0, -0.025, 1.18), mat='cu_red')


def reward():
    """The reward monitor: a big screen in a frame of chasing gold bulbs, CLAIM YOUR PRIZE, and a dark slot under it
    where the spear waits."""
    m = Mesh('cu_reward')
    m.box((1.6, 0.12, 1.1), at=(0, -0.06, 1.75), mat='hull_dark', bevel=0.03)
    m.box((1.3, 0.02, 0.78), at=(0, -0.125, 1.75), mat='screen')
    for k in range(14):
        a = k / 14.0
        x, z = (-0.75 + 1.5 * (a * 4 % 1), 2.27) if a < 0.25 else (0.75, 2.27 - 1.04 * (a * 4 % 1)) if a < 0.5 else \
            (0.75 - 1.5 * (a * 4 % 1), 1.23) if a < 0.75 else (-0.75, 1.23 + 1.04 * (a * 4 % 1))
        m.ball(0.035, at=(x, -0.13, z), mat='cu_glow_gold', seg=6)
    m.box((0.5, 0.06, 0.06), at=(0, -0.1, 1.05), mat='cu_ink')
    return W(m, 'Reward Monitor', (1.6, 1.2, 0.2), light=LAMP((0, -0.5, 1.8), 0.5, 3.5, (1.0, 0.8, 0.3)),
             screen=dict(at=[0, 1.75, 0.13], size=[1.25, 0.72], tilt=0))


def monty():
    """The three doors of a Monty Haul: red, yellow and blue, one, two and three dots over them, under a marquee."""
    m = Mesh('cu_monty')
    m.box((3.6, 0.1, 3.0), at=(0, -0.05, 1.5), mat='cu_navy')
    for k, col in enumerate(('cu_red', 'cu_yellow', 'accent2')):
        x = -1.15 + k * 1.15
        m.box((0.9, 0.06, 2.1), at=(x, -0.12, 1.05), mat=col, bevel=0.02)
        m.ball(0.05, at=(x + 0.32, -0.17, 1.05), mat='gold', seg=8)
        for j in range(k + 1):
            m.ball(0.06, at=(x + (j - k / 2) * 0.16, -0.12, 2.35), mat='cu_glow_gold', seg=8)
    m.box((3.6, 0.14, 0.3), at=(0, -0.08, 2.8), mat='hull_dark')
    for k in range(16):
        m.ball(0.04, at=(-1.65 + k * 0.22, -0.16, 2.8), mat='cu_glow_gold', seg=6)
    return W(m, 'Three Doors', (3.6, 3.0, 0.2), light=LAMP((0, -0.8, 2.6), 0.6, 5.0, (1.0, 0.8, 0.4)))


# ---------------------------------------------------------------- standing machinery
def obelisk():
    """A historical marker: a stone obelisk on a stepped plinth, a bronze plate let into its face, a lamp before it."""
    m = Mesh('cu_obelisk')
    m.box((1.2, 1.2, 0.2), at=(0, 0, 0.1), mat='cu_stone', bevel=0.02)
    m.box((0.9, 0.9, 0.25), at=(0, 0, 0.32), mat='cu_stone', bevel=0.02)
    m.prism([(-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3)], 2.6, at=(0, 0, 0.45), mat='cu_stone')
    m.cyl(0.42, 0.25, at=(0, 0, 3.17), mat='cu_stone', seg=4, r2=0.0, rot=(0, 0, 45))
    m.box((0.44, 0.02, 0.6), at=(0, -0.31, 1.4), mat='cu_brass_pl')
    m.cyl(0.04, 0.6, at=(0.55, -0.55, 0.3), mat='trim', seg=8)
    m.ball(0.08, at=(0.55, -0.55, 0.65), mat='glow_amber', seg=10)
    return P(m, 'Historical Marker', (1.2, 3.3, 1.2), light=LAMP((0.55, -0.55, 0.8), 0.35, 4.0, (1.0, 0.75, 0.45)))


def machine_block():
    """A block of machinery: a housing with gears, a conveyor belt, pipes and a hopper sticking out of it."""
    m = Mesh('cu_machine_block')
    m.box((1.6, 1.4, 1.5), at=(0, 0, 0.75), mat='hull_dark', bevel=0.03)
    for k, (x, z, r) in enumerate(((-0.5, 1.1, 0.32), (0.1, 0.9, 0.22), (0.5, 1.25, 0.18))):
        m.cyl(r, 0.08, at=(x, -0.74, z), rot=(90, 0, 0), mat='copper' if k % 2 else 'brass', seg=12 + 2 * k)
    m.box((2.0, 0.5, 0.08), at=(0.2, -0.5, 0.45), mat='rubber')
    for x in (-0.75, 1.15):
        m.cyl(0.08, 0.5, at=(x, -0.5, 0.45), rot=(90, 0, 0), mat='trim', seg=10)
    m.tube([(0.6, 0.4, 1.5), (0.6, 0.4, 1.9), (0.0, 0.4, 2.0), (-0.4, 0.6, 1.7)], 0.07, mat='copper', seg=8)
    m.cyl(0.35, 0.5, at=(-0.4, 0.2, 1.75), mat='trim', seg=12, r2=0.15)
    m.box((0.3, 0.05, 0.2), at=(0.55, -0.72, 0.4), mat='glow_amber')
    return P(m, 'Machinery', (1.8, 2.0, 1.6))


def stalactite():
    """A machine stalactite: a pylon of monitors, cables and pipes coming down from the ceiling, its tip well over a
    head (walked under)."""
    m = Mesh('cu_stalactite')
    m.cyl(0.55, 0.2, at=(0, 0, 3.9), mat='hull_dark', seg=12)
    m.cyl(0.42, 1.1, at=(0, 0, 3.25), mat='trim', seg=10, r2=0.18)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        m.box((0.36, 0.06, 0.26), at=(0.36 * math.cos(a), 0.36 * math.sin(a), 3.25), rot=(0, -10, math.degrees(a) + 90), mat='screen')
    for k in range(6):
        a = k * 1.05
        m.tube([(0.3 * math.cos(a), 0.3 * math.sin(a), 3.9), (0.45 * math.cos(a + 0.3), 0.45 * math.sin(a + 0.3), 3.0),
                (0.15 * math.cos(a), 0.15 * math.sin(a), 2.6)], 0.025, mat='rubber' if k % 2 else 'copper', seg=5)
    m.cyl(0.1, 0.2, at=(0, 0, 2.6), mat='glow_cyan', seg=10, r2=0.0)
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Machine Stalactite', blocks=False,
                light=LAMP((0, 0, 2.5), 0.4, 4.0, (0.4, 0.85, 1.0))))


def stalagmite():
    """A machine stalagmite: the same, up from the floor, chest-high and wider at the foot."""
    m = Mesh('cu_stalagmite')
    m.cyl(0.6, 0.25, at=(0, 0, 0.125), mat='hull_dark', seg=12)
    m.cyl(0.48, 1.4, at=(0, 0, 0.95), mat='trim', seg=10, r2=0.2)
    for k in range(3):
        a = k * 2.1
        m.box((0.4, 0.06, 0.28), at=(0.38 * math.cos(a), 0.38 * math.sin(a), 0.8), rot=(0, 12, math.degrees(a) + 90), mat='screen')
    for k in range(5):
        a = k * 1.25
        m.tube([(0.5 * math.cos(a), 0.5 * math.sin(a), 0.05), (0.35 * math.cos(a + 0.4), 0.35 * math.sin(a + 0.4), 1.0),
                (0.12 * math.cos(a), 0.12 * math.sin(a), 1.6)], 0.03, mat='copper' if k % 2 else 'rubber', seg=5)
    m.ball(0.12, at=(0, 0, 1.72), mat='glow_amber', seg=10)
    return P(m, 'Machine Stalagmite', (1.2, 1.8, 1.2), light=LAMP((0, 0, 1.9), 0.35, 3.5, (1.0, 0.7, 0.3)))


def pedestal():
    """A treasure pedestal: a stepped plinth of black stone, a gold cushion on top, a red security lamp at each
    corner of its foot."""
    m = Mesh('cu_pedestal')
    m.box((1.0, 1.0, 0.15), at=(0, 0, 0.075), mat='cu_ink', bevel=0.02)
    m.box((0.6, 0.6, 0.9), at=(0, 0, 0.6), mat='cu_ink', bevel=0.03)
    m.box((0.75, 0.75, 0.08), at=(0, 0, 1.08), mat='gold', bevel=0.02)
    m.box((0.4, 0.4, 0.06), at=(0, 0, 1.15), mat='cu_red', bevel=0.03)
    for x in (-0.42, 0.42):
        for y in (-0.42, 0.42):
            m.ball(0.04, at=(x, y, 0.17), mat='glow_red', seg=8)
    return P(m, 'Treasure Pedestal', (0.9, 1.2, 0.9), slots=[[0, 1.32, 0]], light=LAMP((0, 0, 1.8), 0.4, 3.5, (1.0, 0.85, 0.5)))


def fabricator():
    """A fabricator: a boxy machine with a lit print chamber behind a window, a card slot, two hoppers on top."""
    m = Mesh('cu_fabricator')
    m.box((1.6, 0.9, 1.7), at=(0, 0, 0.85), mat='cu_white', bevel=0.04)
    m.box((0.9, 0.05, 0.6), at=(-0.2, -0.46, 1.0), mat='glass')
    m.box((0.8, 0.4, 0.04), at=(-0.2, -0.2, 0.75), mat='trim')
    m.box((0.06, 0.06, 0.4), at=(-0.2, -0.2, 1.1), mat='glow_cyan')
    m.box((0.3, 0.05, 0.25), at=(0.55, -0.46, 1.25), mat='screen')
    m.box((0.18, 0.05, 0.03), at=(0.55, -0.46, 0.95), mat='glow_amber')
    for x in (-0.4, 0.3):
        m.cyl(0.22, 0.4, at=(x, 0.1, 1.9), mat='trim', seg=10, r2=0.1)
    return P(m, 'Fabricator', (1.6, 2.1, 0.9), light=LAMP((-0.2, -0.6, 1.0), 0.35, 3.0, (0.4, 0.85, 1.0)))


def pump():
    """A pump with a part missing: a squat cylinder, a flywheel, pipes into the wall behind, and an empty socket with
    a red ring round it where the part goes."""
    m = Mesh('cu_pump')
    m.box((1.8, 1.1, 0.3), at=(0, 0, 0.15), mat='hull_dark')
    m.cyl(0.45, 1.2, at=(-0.35, 0, 0.9), mat='accent2', seg=16)
    m.cyl(0.5, 0.12, at=(-0.35, 0, 1.56), mat='trim', seg=16)
    m.ring(0.38, 0.05, at=(0.5, -0.1, 1.0), rot=(0, 90, 0), mat='trim', seg=20, tseg=6)
    m.cyl(0.06, 0.4, at=(0.5, -0.1, 1.0), rot=(0, 90, 0), mat='chrome', seg=8)
    for z in (0.6, 1.2):
        m.tube([(-0.35, 0.3, z), (-0.35, 0.55, z)], 0.1, mat='copper', seg=10)
    m.cyl(0.13, 0.06, at=(0.2, -0.56, 0.6), rot=(90, 0, 0), mat='cu_ink', seg=14)
    m.ring(0.15, 0.02, at=(0.2, -0.59, 0.6), rot=(90, 0, 0), mat='glow_red', seg=16, tseg=4)
    return P(m, 'Pump', (1.8, 1.7, 1.1), screen=dict(at=[0.5, 1.4, 0.35], size=[0.5, 0.3], tilt=0))


# ---------------------------------------------------------------- things to pick up
def nosleep():
    """A can of NoSleep: black, a sun-yellow band, a ring pull."""
    m = Mesh('item_nosleep')
    m.cyl(0.07, 0.24, mat='cu_ink', seg=14)
    m.cyl(0.071, 0.08, at=(0, 0, 0.02), mat='cu_yellow', seg=14)
    m.ring(0.02, 0.005, at=(0.02, 0, 0.123), mat='chrome', seg=10, tseg=4)
    return ITEM(m)


def null_sphere():
    """A Null-Sphere: a pearly ball in a clear plastic sleeve sealed at both ends (a Div/0 looks the same)."""
    m = Mesh('item_null_sphere')
    m.ball(0.12, mat='cu_white', seg=16)
    m.cyl(0.14, 0.3, mat='glass', seg=16)
    for z in (-0.155, 0.155):
        m.cyl(0.08, 0.02, at=(0, 0, z), mat='glass', seg=12)
    return ITEM(m)


def ink():
    """An ink cartridge, black and genuine, as precious as a gold bar: a tapered block, a gold label, a chip."""
    m = Mesh('item_ink')
    m.cyl(0.2, 0.12, mat='cu_ink', seg=4, r2=0.15, rot=(0, 0, 45))
    m.box((0.18, 0.005, 0.07), at=(0, -0.11, 0), mat='gold')
    m.box((0.06, 0.005, 0.04), at=(0.1, 0.11, 0), mat='copper')
    return ITEM(m)


def card(name, stripe, mark):
    """A card: a stripe across it and a mark on it."""
    def build():
        m = Mesh(name)
        m.box((0.24, 0.015, 0.15), mat='cu_white', bevel=0.01)
        m.box((0.24, 0.018, 0.035), at=(0, 0, 0.04), mat=stripe)
        m.box((0.05, 0.018, 0.04), at=(-0.06, 0, -0.03), mat=mark)
        return ITEM(m)
    return build


def nda():
    """A non-disclosure agreement: a stiff folder, a ribbon, a gold seal."""
    m = Mesh('item_nda')
    m.box((0.3, 0.03, 0.22), mat='cu_navy', bevel=0.01)
    m.box((0.28, 0.035, 0.03), at=(0, 0, -0.03), mat='cu_red')
    m.cyl(0.045, 0.02, at=(0.07, -0.02, -0.03), rot=(90, 0, 0), mat='gold', seg=12)
    return ITEM(m)


def sandwich():
    """Something from the Automat in its wedge of plastic: bread, and a filling no one has a name for."""
    m = Mesh('item_sandwich')
    m.prism([(-0.12, -0.08), (0.12, -0.08), (-0.12, 0.1)], 0.1, at=(0, 0.05, -0.05), rot=(90, 0, 0), mat='cu_bread')
    m.prism([(-0.11, -0.07), (0.1, -0.07), (-0.11, 0.08)], 0.03, at=(0, 0.015, -0.04), rot=(90, 0, 0), mat='cu_flesh')
    m.prism([(-0.13, -0.09), (0.13, -0.09), (-0.13, 0.11)], 0.11, at=(0, 0.055, -0.055), rot=(90, 0, 0), mat='glass')
    return ITEM(m)


def ration():
    """A Soylent-Service ration: a green bar half out of its foil."""
    m = Mesh('item_ration')
    m.box((0.26, 0.06, 0.06), at=(0.03, 0, 0), mat='cu_green', bevel=0.01)
    m.box((0.16, 0.07, 0.07), at=(-0.06, 0, 0), mat='cu_foil')
    return ITEM(m)


PROPS = dict(C.PROPS)
PROPS.update({'cu_plaque': plaque, 'cu_ticket_board': ticket_board, 'cu_complaints': complaints, 'cu_loyalty': loyalty,
              'cu_camera_dome': camera_dome, 'cu_camera_arm': camera_arm,
              'cu_poster_warlord': poster('cu_poster_warlord', 'cu_red', _warlord),
              'cu_poster_weapon': poster('cu_poster_weapon', 'cu_navy', _weapon),
              'cu_poster_glorph': poster('cu_poster_glorph', 'cu_yellow', _glorph),
              'cu_poster_work': poster('cu_poster_work', 'cu_navy', _work),
              'cu_reward': reward, 'cu_monty': monty, 'cu_obelisk': obelisk, 'cu_machine_block': machine_block,
              'cu_stalactite': stalactite, 'cu_stalagmite': stalagmite, 'cu_pedestal': pedestal,
              'cu_fabricator': fabricator, 'cu_pump': pump,
              'item_nosleep': nosleep, 'item_null_sphere': null_sphere, 'item_ink': ink,
              'item_recipe': card('item_recipe', 'glow_cyan', 'gold'), 'item_insurance': card('item_insurance', 'cu_red', 'accent2'),
              'item_nda': nda, 'item_sandwich': sandwich, 'item_ration': ration})

KITS = {'curios': dict(mats=MATS, tiles={}, meta={}, props=PROPS)}
