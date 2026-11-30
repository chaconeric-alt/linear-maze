"""The Curios kit, first half: the very Have-Not things (Eric's list, 30 Nov; the grandeur design's step 7) that stand
in a room as furniture with something to do: vending machines and booths, boards, consoles, capsules, a hologram, a
bar. Its second half (kits_curios2.py) has the posters, cameras, pylons, pedestals and the things to pick up.

A piece stands on the floor (z = 0) centred on its cell and faces -Y; one that stands against a wall has its back at
+Y. Its shapes come from fixed numbers, so a rebuild makes the same model."""
import math
from mz import Mesh
import palette
import kits_grand as G

MATS = {k: palette.MATERIALS[k] for k in ('hull', 'hull_dark', 'trim', 'accent', 'accent2', 'hazard', 'rubber', 'copper',
                                          'gold', 'chrome', 'glass', 'screen', 'glow_cyan', 'glow_amber', 'glow_red',
                                          'glow_green', 'glow_violet', 'brass')}
MATS.update({
    'cu_white':   dict(color=(0.88, 0.88, 0.85), metal=0.1, rough=0.35, shader='worn', grime=0.35),
    'cu_pink':    dict(color=(0.95, 0.45, 0.65), metal=0.1, rough=0.3),
    'cu_yellow':  dict(color=(0.98, 0.82, 0.1), metal=0.1, rough=0.4),
    'cu_red':     dict(color=(0.75, 0.08, 0.06), metal=0.2, rough=0.4, shader='worn', grime=0.4),
    'cu_wood':    dict(color=(0.36, 0.22, 0.12), metal=0.0, rough=0.6, shader='worn', grime=0.3),
    'cu_felt':    dict(color=(0.08, 0.3, 0.14), metal=0.0, rough=0.95),
    'cu_plush':   dict(color=(0.55, 0.42, 0.62), metal=0.0, rough=1.0),
    'cu_holo':    dict(color=(0.4, 0.85, 1.0), alpha=0.3, shader='glass'),        # (glass: its rim lights up)
    'cu_neon_pk': dict(color=(1.0, 0.3, 0.7), emit=(1.0, 0.25, 0.65), energy=4.0, shader='glow'),
    'cu_gas':     dict(color=(0.45, 0.8, 0.2), alpha=0.3, shader='glass'),
    'cu_paper':   dict(color=(0.92, 0.9, 0.8), metal=0.0, rough=0.9),
    'cu_cork':    dict(color=(0.55, 0.4, 0.24), metal=0.0, rough=0.95),
    'cu_stone':   dict(color=(0.42, 0.42, 0.44), metal=0.0, rough=0.9, shader='worn', grime=0.6),
    'cu_flesh':   dict(color=(0.6, 0.15, 0.18), metal=0.0, rough=0.6),
    'cu_leaf':    dict(color=(0.2, 0.42, 0.14), metal=0.0, rough=0.7),
})
WARM = (1.0, 0.7, 0.4)
P, LAMP = G.P, G.LAMP


# ---------------------------------------------------------------- against a wall: machines with something to sell
def vend_nosleep():
    """NoSleep vending: a tall machine, its front a lit window of cans in rows, a sun-yellow stripe and a slot."""
    m = Mesh('cu_vend_nosleep')
    m.box((1.1, 0.8, 2.1), at=(0, 0, 1.05), mat='hull_dark', bevel=0.04)
    for x in (-0.48, 0.24):                                                    # the window's frame, standing out
        m.box((0.04, 0.16, 1.34), at=(x, -0.48, 1.25), mat='trim')
    for z in (0.58, 1.92):
        m.box((0.76, 0.16, 0.04), at=(-0.12, -0.48, z), mat='trim')
    for r in range(5):
        for c in range(4):
            m.cyl(0.05, 0.14, at=(-0.36 + c * 0.16, -0.47, 0.72 + r * 0.25), mat='cu_yellow' if (r + c) % 2 else 'glow_amber', seg=8)
    m.box((0.7, 0.02, 1.3), at=(-0.12, -0.55, 1.25), mat='glass')
    m.box((1.12, 0.06, 0.14), at=(0, -0.41, 1.98), mat='cu_yellow')
    m.box((0.22, 0.05, 0.5), at=(0.4, -0.41, 1.2), mat='screen')
    m.box((0.6, 0.06, 0.18), at=(-0.1, -0.41, 0.3), mat='rubber')
    return P(m, 'NoSleep Vending Machine', (1.1, 2.1, 0.95), light=LAMP((0, -0.7, 1.3), 0.5, 3.5, (1.0, 0.85, 0.4)))


def automat():
    """The Automat: a wall of little glass doors, each with something odd behind it, chrome frames and a coin slot."""
    m = Mesh('cu_automat')
    m.box((2.2, 0.6, 2.2), at=(0, 0, 1.1), mat='chrome', bevel=0.03)
    for r in range(4):
        for c in range(5):
            x, z = -0.82 + c * 0.41, 0.55 + r * 0.42
            m.box((0.34, 0.05, 0.34), at=(x, -0.31, z), mat='glass')
            col = ('cu_flesh', 'cu_leaf', 'cu_yellow', 'cu_pink', 'glow_green')[(r * 5 + c * 3) % 5]
            m.ball(0.09, at=(x, -0.24, z - 0.04), mat=col, seg=8, scale=(1.3, 1, 0.7))
    m.box((2.2, 0.08, 0.2), at=(0, -0.3, 2.1), mat='cu_red')
    m.box((0.2, 0.05, 0.3), at=(0.95, -0.32, 0.25), mat='rubber')
    return P(m, 'The Automat', (2.2, 2.2, 0.6), light=LAMP((0, -0.6, 1.2), 0.6, 4.0, WARM))


def soylent_tube():
    """The Soylent-Service tube: a glass tube a man could climb into, blades at its foot, and a cheerful vending hatch
    on its side."""
    m = Mesh('cu_soylent')
    m.cyl(0.55, 0.15, at=(0, 0, 0.075), mat='hull_dark', seg=24)
    m.cyl(0.5, 2.0, at=(0, 0, 1.1), mat='glass', seg=24, caps=False)
    m.cyl(0.55, 0.2, at=(0, 0, 2.2), mat='hull_dark', seg=24)
    for k in range(4):
        m.box((0.7, 0.06, 0.02), at=(0, 0, 0.25), rot=(0, 0, k * 45), mat='chrome')
    m.box((0.5, 0.4, 0.7), at=(0.72, -0.05, 0.9), mat='cu_white', bevel=0.04)
    m.box((0.3, 0.05, 0.2), at=(0.72, -0.27, 1.0), mat='screen')
    m.box((0.32, 0.05, 0.12), at=(0.72, -0.27, 0.7), mat='glow_green')
    return P(m, 'Soylent-Service Tube', (1.6, 2.3, 1.1), light=LAMP((0, 0, 1.6), 0.4, 3.0, (0.6, 1.0, 0.6)))


def autobar():
    """Mix-Master 8000: a bar counter with a robot arm on a rail over it, bottles in racks behind, a lit sign."""
    m = Mesh('cu_autobar')
    m.box((3.0, 0.7, 1.05), at=(0, -0.2, 0.525), mat='cu_wood', bevel=0.03)
    m.box((3.1, 0.8, 0.06), at=(0, -0.2, 1.08), mat='chrome')
    m.box((3.0, 0.3, 1.6), at=(0, 0.3, 1.9), mat='hull_dark')
    for r in range(2):
        for c in range(9):
            m.cyl(0.04, 0.26, at=(-1.2 + c * 0.3, 0.2, 1.4 + r * 0.45), mat=('glow_amber', 'glass', 'glow_green')[(r + c) % 3], seg=8)
    m.box((3.0, 0.06, 0.05), at=(0, 0.0, 2.6), mat='trim')
    m.cyl(0.08, 0.6, at=(0.4, 0.0, 2.3), mat='trim', seg=10)                               # the arm
    m.tube([(0.4, 0.0, 2.0), (0.4, -0.3, 1.7), (0.3, -0.45, 1.45)], 0.04, mat='hull', seg=8)
    m.ball(0.1, at=(0.3, -0.48, 1.4), mat='glow_red', seg=10)
    m.box((1.2, 0.05, 0.28), at=(0, 0.13, 2.85), mat='cu_neon_pk')
    return P(m, 'Mix-Master 8000', (3.0, 3.0, 1.0), light=LAMP((0, -0.6, 2.2), 0.7, 5.0, (1.0, 0.4, 0.7)))


def medicare():
    """The Medicare station: a white cabinet with a red cross, a card slot that wants insurance, and a hose with a
    needle on a hook."""
    m = Mesh('cu_medicare')
    m.box((1.0, 0.5, 1.9), at=(0, 0, 0.95), mat='cu_white', bevel=0.04)
    m.box((0.5, 0.05, 0.14), at=(0, -0.26, 1.55), mat='cu_red')
    m.box((0.14, 0.05, 0.5), at=(0, -0.26, 1.55), mat='cu_red')
    m.box((0.36, 0.05, 0.26), at=(0, -0.26, 1.1), mat='screen')
    m.box((0.2, 0.05, 0.03), at=(0.25, -0.26, 0.85), mat='glow_amber')                      # the card slot
    m.tube([(-0.4, -0.27, 1.3), (-0.48, -0.35, 0.9), (-0.42, -0.32, 0.6)], 0.02, mat='rubber', seg=6)
    return P(m, 'Medicare Station', (1.0, 1.9, 0.5), light=LAMP((0, -0.5, 1.4), 0.3, 3.0, (1.0, 0.6, 0.6)))


def dial_monster():
    """Dial-A-Monster: a kiosk with a big dial of pictures, a speaker horn and a vending tube with something in it."""
    m = Mesh('cu_dial_monster')
    m.box((1.2, 0.7, 2.0), at=(0, 0, 1.0), mat='cu_red', bevel=0.04)
    m.cyl(0.36, 0.06, at=(-0.18, -0.36, 1.35), rot=(90, 0, 0), mat='cu_yellow', seg=24)
    for k in range(8):
        a = k * math.pi / 4
        m.cyl(0.06, 0.03, at=(-0.18 + 0.25 * math.cos(a), -0.4, 1.35 + 0.25 * math.sin(a)), rot=(90, 0, 0), mat='hull_dark', seg=10)
    m.box((0.04, 0.03, 0.26), at=(-0.18, -0.42, 1.45), mat='hull_dark')
    m.cyl(0.18, 0.9, at=(0.35, -0.2, 0.75), mat='glass', seg=16, caps=False)
    m.ball(0.14, at=(0.35, -0.2, 0.55), mat='cu_flesh', seg=10, scale=(1, 1, 1.4))
    m.cyl(0.08, 0.2, at=(0.35, -0.38, 1.85), rot=(70, 0, 0), mat='brass', seg=10, r2=0.16)
    return P(m, 'Dial-A-Monster', (1.2, 2.0, 0.7), light=LAMP((0, -0.6, 1.4), 0.4, 3.0, (1.0, 0.9, 0.3)))


def gumball():
    """The bubblegum machine: a red base and a great glass globe of coloured balls; each ball is a small robot."""
    m = Mesh('cu_gumball')
    m.cyl(0.32, 0.9, at=(0, 0, 0.45), mat='cu_red', seg=16, r2=0.24)
    m.ball(0.5, at=(0, 0, 1.35), mat='glass', seg=20)
    for k in range(22):
        a, b = k * 2.4, k * 0.7
        m.ball(0.08, at=(0.3 * math.cos(a) * math.cos(b), 0.3 * math.sin(a) * math.cos(b), 1.2 + 0.25 * math.sin(b)),
               mat=('cu_yellow', 'cu_pink', 'glow_cyan', 'glow_green')[k % 4], seg=8)
    m.cyl(0.08, 0.06, at=(0, -0.26, 0.6), rot=(90, 0, 0), mat='chrome', seg=12)
    m.cyl(0.12, 0.05, at=(0, 0, 1.87), mat='cu_red', seg=12)
    return P(m, 'Bubblegum Machine', (1.0, 1.9, 1.0))


def kiosk_shop():
    """The shopping kiosk: a pedestal with a tall glass tube where a hologram of what it might print turns, a screen
    and a printer mouth."""
    m = Mesh('cu_kiosk_shop')
    m.box((1.0, 0.8, 1.0), at=(0, 0, 0.5), mat='cu_white', bevel=0.05)
    m.cyl(0.35, 1.3, at=(0, 0, 1.65), mat='glass', seg=20, caps=False)
    m.cyl(0.36, 0.08, at=(0, 0, 2.34), mat='chrome', seg=20)
    m.box((0.28, 0.12, 0.5), at=(0, 0, 1.55), mat='cu_holo')
    m.ball(0.1, at=(0, 0, 1.9), mat='cu_holo', seg=10)
    m.box((0.5, 0.05, 0.3), at=(0, -0.41, 0.7), mat='screen')
    m.box((0.5, 0.05, 0.08), at=(0, -0.41, 0.3), mat='rubber')
    return P(m, 'Shopping Kiosk', (1.0, 2.4, 0.8), light=LAMP((0, 0, 1.6), 0.5, 3.5, (0.4, 0.85, 1.0)))


# ---------------------------------------------------------------- booths, capsules and chairs
def eval_booth():
    """The Employee Evaluation Station: a glass booth for one with a stool, a screen that grades you, and gas nozzles
    in its ceiling; green haze pooled in its floor."""
    m = Mesh('cu_eval_booth')
    m.box((1.4, 1.4, 0.1), at=(0, 0, 0.05), mat='hull_dark')
    m.box((1.4, 1.4, 0.2), at=(0, 0, 2.5), mat='hull_dark')
    for x in (-0.68, 0.68):
        m.box((0.06, 1.4, 2.4), at=(x, 0, 1.25), mat='glass')
    m.box((1.4, 0.06, 2.4), at=(0, 0.68, 1.25), mat='hull_dark')
    for x in (-0.68, 0.68):
        m.box((0.08, 0.08, 2.4), at=(x, -0.68, 1.25), mat='trim')
    m.box((0.6, 0.05, 0.4), at=(0, 0.64, 1.6), mat='screen')
    for k in range(3):
        m.cyl(0.05, 0.12, at=(-0.4 + k * 0.4, 0, 2.36), mat='hazard', seg=8)
    m.cyl(0.18, 0.5, at=(0, 0.1, 0.35), mat='trim', seg=12)
    m.box((1.3, 1.3, 0.12), at=(0, 0, 0.16), mat='cu_gas')
    return P(m, 'Employee Evaluation Station', (1.4, 2.6, 1.4), light=LAMP((0, 0, 2.0), 0.4, 3.0, (0.6, 1.0, 0.3)))


def pleasure_pill():
    """A pleasure capsule for soldiers who fought well: a giant pink and white pill stood on end, a door in its side."""
    m = Mesh('cu_pleasure_pill')
    m.cyl(0.6, 1.1, at=(0, 0, 1.05), mat='cu_pink', seg=24)
    m.cyl(0.6, 0.9, at=(0, 0, 1.9), mat='cu_white', seg=24)
    m.ball(0.6, at=(0, 0, 2.35), mat='cu_white', seg=24, scale=(1, 1, 0.6))
    m.ball(0.6, at=(0, 0, 0.6), mat='cu_pink', seg=24, scale=(1, 1, 0.6))
    m.box((0.5, 0.05, 1.3), at=(0, -0.6, 1.3), mat='hull_dark', bevel=0.03)
    m.box((0.36, 0.05, 0.06), at=(0, -0.63, 1.9), mat='cu_neon_pk')
    return P(m, 'Pleasure Capsule', (1.2, 2.7, 1.2), light=LAMP((0, -0.8, 1.9), 0.35, 3.0, (1.0, 0.4, 0.7)))


def med_capsule():
    """The med capsule: a giant blue and white pill lying on a cradle, its upper half a lid that lifts."""
    m = Mesh('cu_med_capsule')
    m.box((2.2, 0.7, 0.4), at=(0, 0, 0.2), mat='hull_dark', bevel=0.04)
    m.cyl(0.48, 1.0, at=(-0.5, 0, 0.85), rot=(0, 90, 0), mat='accent2', seg=24)
    m.cyl(0.48, 1.0, at=(0.5, 0, 0.85), rot=(0, 90, 0), mat='cu_white', seg=24)
    m.ball(0.48, at=(-1.0, 0, 0.85), mat='accent2', seg=20, scale=(0.6, 1, 1))
    m.ball(0.48, at=(1.0, 0, 0.85), mat='cu_white', seg=20, scale=(0.6, 1, 1))
    m.box((1.6, 0.05, 0.1), at=(0, -0.48, 1.0), mat='glow_cyan')
    return P(m, 'Med Capsule', (2.5, 1.4, 1.0), light=LAMP((0, -0.8, 1.0), 0.3, 3.0, (0.5, 0.9, 1.0)))


def sleep_pod():
    """A Sleep Bar tube: a capsule for one on legs, a window over the sleeper's face, a kiosk screen at its head with
    kinds of sleep for sale."""
    m = Mesh('cu_sleep_pod')
    m.cyl(0.5, 2.0, at=(0, 0.1, 0.9), rot=(90, 0, 0), mat='cu_white', seg=20)
    for y in (-0.9, 1.1):
        m.ball(0.5, at=(0, y, 0.9), mat='cu_white', seg=16, scale=(1, 0.4, 1))
    m.box((0.5, 1.0, 0.05), at=(0, -0.1, 1.38), mat='glass')
    for x in (-0.35, 0.35):
        for y in (-0.6, 0.8):
            m.box((0.08, 0.08, 0.45), at=(x, y, 0.22), mat='trim')
    m.box((0.6, 0.12, 0.5), at=(0, 1.3, 1.4), mat='hull_dark', bevel=0.03)
    m.box((0.46, 0.05, 0.34), at=(0, 1.23, 1.42), mat='screen')
    m.box((0.5, 0.04, 0.05), at=(0, -0.1, 1.42), mat='glow_violet')
    return P(m, 'Sleep Bar Tube', (1.1, 1.9, 2.9), light=LAMP((0, 0, 1.6), 0.3, 3.0, (0.6, 0.4, 1.0)))


def recliner():
    """The recliner: deep, fluffy, lilac plush on a swivel, a console on an arm swung round in front of it."""
    m = Mesh('cu_recliner')
    m.cyl(0.3, 0.2, at=(0, 0, 0.1), mat='chrome', seg=16)
    m.box((0.9, 0.9, 0.4), at=(0, 0, 0.45), mat='cu_plush', bevel=0.06)
    m.box((0.9, 0.3, 0.9), at=(0, 0.4, 1.0), rot=(-12, 0, 0), mat='cu_plush', bevel=0.06)
    for x in (-0.48, 0.48):
        m.box((0.2, 0.8, 0.35), at=(x, 0, 0.75), mat='cu_plush', bevel=0.05)
    m.box((0.7, 0.4, 0.2), at=(0, -0.6, 0.35), rot=(20, 0, 0), mat='cu_plush', bevel=0.05)
    m.tube([(0.55, 0.0, 0.9), (0.6, -0.4, 1.2), (0.2, -0.6, 1.25)], 0.03, mat='chrome', seg=6)
    m.box((0.4, 0.08, 0.3), at=(0.1, -0.62, 1.25), rot=(-20, 0, 0), mat='screen')
    return P(m, 'Recliner', (1.2, 1.3, 1.3))


def theory_console():
    """The Game Theory console: a podium for three, each place with a dial of numbers and a glass button, a scoreboard
    over them."""
    m = Mesh('cu_theory')
    m.box((2.0, 0.7, 1.0), at=(0, 0, 0.5), mat='hull_dark', bevel=0.04)
    for k in range(3):
        x = -0.65 + k * 0.65
        m.cyl(0.16, 0.05, at=(x, -0.2, 1.03), mat='cu_yellow', seg=16)
        m.box((0.03, 0.12, 0.02), at=(x, -0.24, 1.06), mat='hull_dark')
        m.cyl(0.07, 0.05, at=(x, -0.32, 1.03), mat='glow_red', seg=12)
    m.box((2.0, 0.1, 0.6), at=(0, 0.3, 1.7), mat='hull_dark')
    m.box((1.8, 0.05, 0.4), at=(0, 0.24, 1.7), mat='screen')
    for x in (-0.95, 0.95):
        m.box((0.06, 0.06, 0.7), at=(x, 0.3, 1.25), mat='trim')
    return P(m, 'Game Theory Console', (2.0, 2.0, 0.7), light=LAMP((0, -0.5, 1.6), 0.4, 3.5, (1.0, 0.85, 0.3)))


def assessor():
    """The Employee Assessor: a platform with footprints painted on it under a scanner on a gantry, a screen beside."""
    m = Mesh('cu_assessor')
    m.cyl(0.8, 0.12, at=(0, 0, 0.06), mat='hull_dark', seg=24)
    for x in (-0.18, 0.18):
        m.box((0.16, 0.32, 0.01), at=(x, 0, 0.125), mat='cu_yellow')
    for x in (-0.85, 0.85):
        m.box((0.12, 0.2, 2.5), at=(x, 0, 1.25), mat='trim')
    m.box((1.82, 0.3, 0.2), at=(0, 0, 2.5), mat='trim')
    m.box((1.4, 0.2, 0.06), at=(0, 0, 2.37), mat='glow_cyan')
    m.box((0.5, 0.1, 0.8), at=(1.15, 0, 1.1), mat='hull_dark')
    m.box((0.42, 0.05, 0.6), at=(1.15, -0.06, 1.15), mat='screen')
    return P(m, 'Employee Assessor', (2.6, 2.6, 1.6), light=LAMP((0, 0, 2.2), 0.5, 3.5, (0.4, 0.9, 1.0)))


def hologram():
    """The welcome hologram: a projector disc on the floor and over it a woman of light, tall and translucent,
    standing with one arm raised in welcome."""
    m = Mesh('cu_hologram')
    m.cyl(0.5, 0.1, at=(0, 0, 0.05), mat='hull_dark', seg=24)
    m.ring(0.42, 0.03, at=(0, 0, 0.11), mat='glow_cyan', seg=24, tseg=6)
    m.cyl(0.26, 1.2, at=(0, 0, 0.75), mat='cu_holo', seg=16, r2=0.12)                         # the gown
    m.cyl(0.13, 0.5, at=(0, 0, 1.55), mat='cu_holo', seg=12, r2=0.16)                         # the body
    m.ball(0.12, at=(0, 0, 1.95), mat='cu_holo', seg=12, scale=(1, 1, 1.2))
    m.tube([(0.14, 0, 1.72), (0.3, -0.05, 1.95), (0.36, -0.1, 2.2)], 0.035, mat='cu_holo', seg=6)
    m.tube([(-0.14, 0, 1.72), (-0.22, -0.05, 1.45)], 0.035, mat='cu_holo', seg=6)
    for k, z in enumerate((0.45, 0.9, 1.3, 1.7)):                                            # scan bands rising through her
        m.ring(0.27 - 0.05 * k, 0.006, at=(0, 0, z), mat='glow_cyan', seg=20, tseg=4)
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Welcome Hologram', blocks=False,     # walked through
                light=LAMP((0, -0.4, 1.6), 0.6, 4.0, (0.4, 0.85, 1.0))))


def plant_case():
    """A broken specimen case of carnivorous plants: a glass box on a plinth, one pane smashed out, the plant leaning
    through the gap with its jaws open."""
    m = Mesh('cu_plant_case')
    m.box((1.4, 1.0, 0.5), at=(0, 0, 0.25), mat='cu_wood', bevel=0.03)
    for x in (-0.68, 0.68):
        m.box((0.04, 1.0, 1.2), at=(x, 0, 1.1), mat='glass')
    m.box((1.4, 0.04, 1.2), at=(0, 0.48, 1.1), mat='glass')
    m.box((1.4, 1.0, 0.04), at=(0, 0, 1.72), mat='glass')
    for k in range(5):
        m.prism([(0, 0), (0.12, 0.02), (0.05, 0.18)], 0.01, at=(-0.4 + k * 0.2, -0.5, 0.55 + 0.1 * (k % 2)), rot=(90, 0, k * 30), mat='glass')
    m.tube([(0, 0.1, 0.5), (0.05, -0.1, 0.9), (0.0, -0.45, 1.05)], 0.04, mat='cu_leaf', seg=6)
    m.ball(0.16, at=(0.0, -0.55, 1.12), mat='cu_flesh', seg=10, scale=(1, 0.7, 0.5))
    m.ball(0.16, at=(0.0, -0.55, 0.98), mat='cu_leaf', seg=10, scale=(1, 0.7, 0.5))
    return P(m, 'Broken Plant Case', (1.4, 1.75, 1.0))


def poker_table():
    """The poker table: green felt on a round table, cards and chips in front of each place, a pot in the middle."""
    m = Mesh('cu_poker_table')
    m.cyl(0.12, 0.7, at=(0, 0, 0.35), mat='trim', seg=10)
    m.cyl(0.85, 0.08, at=(0, 0, 0.76), mat='cu_wood', seg=28)
    m.cyl(0.78, 0.02, at=(0, 0, 0.81), mat='cu_felt', seg=28)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        for j in range(3):
            m.cyl(0.03, 0.012, at=(0.55 * math.cos(a) + 0.05 * j, 0.55 * math.sin(a), 0.83 + 0.012 * j), mat=('cu_red', 'cu_white', 'gold')[j], seg=10)
        m.box((0.09, 0.13, 0.004), at=(0.4 * math.cos(a), 0.4 * math.sin(a), 0.825), rot=(0, 0, math.degrees(a)), mat='cu_paper')
    for j in range(6):
        m.cyl(0.03, 0.012, at=(0.04 * (j % 2), 0.03 * (j // 2), 0.83 + 0.012 * j), mat=('cu_red', 'gold')[j % 2], seg=10)
    return P(m, 'Poker Table', (1.7, 0.85, 1.7))


PROPS = {'cu_vend_nosleep': vend_nosleep, 'cu_automat': automat, 'cu_soylent': soylent_tube, 'cu_autobar': autobar,
         'cu_medicare': medicare, 'cu_dial_monster': dial_monster, 'cu_gumball': gumball, 'cu_kiosk_shop': kiosk_shop,
         'cu_eval_booth': eval_booth, 'cu_pleasure_pill': pleasure_pill, 'cu_med_capsule': med_capsule,
         'cu_sleep_pod': sleep_pod, 'cu_recliner': recliner, 'cu_theory': theory_console, 'cu_assessor': assessor,
         'cu_hologram': hologram, 'cu_plant_case': plant_case, 'cu_poker_table': poker_table}
