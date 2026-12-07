"""kits_robotorium_lz1.py - Landing Zone 1's own pieces (the Robotorium design's "2. Landing Zone 1"; Eric, 7 Dec:
"build out landing zone 1"). Part of the Robotorium kit (kits_robotorium.py's PROPS).

  rt_fountain     the Welcome Atrium's dry fountain: a faceted marble basin, a tiered bowl gone dry, and on a plinth
                  the gilt statue of Management's avatar, mid-wink, one finger levelled at whoever comes in.
  rt_totem        the directory totem: a navy slab, gold-trimmed, an upside-down gold pyramid on its crown, four lit
                  panels that take pictures (its meta's "pictures": "head", "a", "b", "c").
  rt_greeter      the Greeter, still working: a cream mall robot on a navy pedestal, waving, a tray of free samples in
                  its other hand, its face a dark screen with a pink smile. An actor's model (defs: rt_greeter).
  rt_cctv_bank    the Security Office's monitors: a console desk under a bank of four screens, each a place for a
                  picture ("cam1" to "cam4"), which a level can cycle (PropCycle). It hangs back to a wall.
  rt_wall_map     the plate's plan, a lit board in a frame ("map"). It hangs on a wall.
  rt_captcha      the turnstiles' verification kiosk: a cream post, a screen leaning back with its box to tick, a camera
                  eye that watches you answer. An actor's model (defs: rt_captcha): it talks, and can be smashed.
  rt_dragged      a dead scavenger on its back, one ankle held up in the hook of something long and dark that runs back
                  4.8 m behind it: a Landing Zone 1 body that is dragged off into Concourse C (its "glide").

A piece stands on the floor (z = 0) centred on its cell and faces -Y; one that hangs on a wall has its back at +Y.
"""
import math
from mz import Mesh, T as G_T, R as G_R, S as G_S
import kits_grand as G

P, LAMP = G.P, G.LAMP
MATS = {
    'rt_marble':    dict(color=(0.9, 0.88, 0.83), metal=0.0, rough=0.22, shader='worn', grime=0.35),
    'rt_canvas':    dict(color=(0.45, 0.4, 0.3), metal=0.0, rough=0.9, shader='worn', grime=0.6),
    'rt_olive':     dict(color=(0.3, 0.33, 0.2), metal=0.1, rough=0.7, shader='worn', grime=0.5),
    'rt_chitin':    dict(color=(0.07, 0.06, 0.06), metal=0.35, rough=0.22, shader='flesh'),
    'rt_chitin_hi': dict(color=(0.22, 0.12, 0.09), metal=0.3, rough=0.18, shader='flesh'),
}


# ---------------------------------------------------------------- the fountain and its statue
FOUNTAIN = 1.3                              # the whole fountain made this much bigger: the atrium is two storeys high


def rt_fountain():
    m = Mesh('rt_fountain')
    m.push(G_S(FOUNTAIN, FOUNTAIN, FOUNTAIN))
    n, R = 20, 1.65
    for k in range(n):                                                         # the basin wall, a ring of slabs
        a = 2 * math.pi * k / n
        m.box((2 * math.pi * R / n + 0.06, 0.22, 0.58), at=(R * math.cos(a), R * math.sin(a), 0.29),
              rot=(0, 0, math.degrees(a) + 90), mat='rt_marble')
    m.ring(R, 0.12, at=(0, 0, 0.6), mat='rt_marble', seg=40, tseg=8)          # its lip
    m.cyl(R - 0.05, 0.12, at=(0, 0, 0.06), mat='rt_teal', seg=40)              # the dry floor, its tiles
    m.cyl(R - 0.3, 0.01, at=(0, 0, 0.125), mat='rt_concrete_d', seg=40)       # where the water stood, a stain
    for k in range(14):                                                        # what was thrown in, for luck
        a, r = k * 2.4, 0.7 + (k % 4) * 0.2
        m.cyl(0.035, 0.012, at=(r * math.cos(a), r * math.sin(a), 0.137), rot=(k * 7 % 20, 0, 0), mat='gold', seg=10)
    m.cyl(0.4, 0.9, at=(0, 0, 0.57), mat='rt_marble', seg=20)                 # the column
    m.lathe([(0.2, 0.95), (0.85, 1.12), (0.98, 1.22), (0.92, 1.26)], mat='rt_marble', seg=28)    # the bowl, dry
    m.ring(0.95, 0.04, at=(0, 0, 1.24), mat='gold', seg=32, tseg=6)
    m.box((0.9, 0.9, 0.36), at=(0, 0, 1.44), mat='rt_marble', bevel=0.04)    # the plinth
    m.box((0.94, 0.94, 0.05), at=(0, 0, 1.6), mat='gold')
    m.box((0.5, 0.02, 0.16), at=(0, -0.455, 1.42), mat='gold')                # its plaque
    _avatar(m, 1.63)
    m.pop()
    k = FOUNTAIN
    return P(m, 'The Welcome Fountain', (3.6 * k, 4.4 * k, 3.6 * k), light=LAMP((0, -1.8 * k, 4.6 * k), 1.1, 8.0, (1.0, 0.85, 0.6)))


def _avatar(m, z0):
    """Management's avatar, gilt, mid-wink: a chubby mascot robot, one hand on its hip, the other pointing a finger
    at you. Its face is blackened inlay: one round eye under a cocked brow, the other shut in a wink, a lopsided grin."""
    for s in (-1, 1):
        m.tube([(s * 0.2, 0, z0), (s * 0.19, 0, z0 + 0.4), (s * 0.17, 0, z0 + 0.75)], 0.12, mat='gold', seg=10)   # legs
        m.box((0.26, 0.4, 0.14), at=(s * 0.2, -0.06, z0 + 0.07), mat='gold', bevel=0.05)                         # feet
    m.ball(0.48, at=(0, 0, z0 + 1.08), mat='gold', seg=20, scale=(1.0, 0.78, 1.1))                             # the body
    m.ring(0.47, 0.035, at=(0, 0, z0 + 0.85), rot=(0, 0, 0), mat='hull_dark', seg=28, tseg=6)                   # its belt
    m.box((0.18, 0.04, 0.12), at=(0, -0.36, z0 + 0.86), mat='hull_dark', bevel=0.02)                          # buckle
    sh = z0 + 1.35
    m.tube([(0.42, 0, sh), (0.7, 0.05, sh - 0.3), (0.45, -0.08, sh - 0.55)], 0.09, mat='gold', seg=10)        # hand on hip
    m.ball(0.11, at=(0.45, -0.08, sh - 0.55), mat='gold', seg=10)
    m.tube([(-0.42, 0, sh), (-0.66, -0.12, sh + 0.2), (-0.55, -0.42, sh + 0.42)], 0.09, mat='gold', seg=10)    # the point
    m.ball(0.11, at=(-0.55, -0.44, sh + 0.43), mat='gold', seg=10)
    m.cyl(0.035, 0.24, at=(-0.53, -0.62, sh + 0.46), rot=(90, 0, 0), mat='gold', seg=8)                       # the finger
    m.cyl(0.03, 0.12, at=(-0.47, -0.5, sh + 0.55), rot=(0, 0, 0), mat='gold', seg=8)                          # the thumb up
    m.cyl(0.12, 0.16, at=(0, 0, z0 + 1.62), mat='gold', seg=12)                                               # neck
    hz = z0 + 2.02
    m.ball(0.44, at=(0, 0, hz), mat='gold', seg=22, scale=(1.08, 0.92, 1.0))                                  # the head
    for s in (-1, 1):
        m.cyl(0.1, 0.12, at=(s * 0.47, 0, hz), rot=(0, 90, 0), mat='gold', seg=12)                            # ear bolts
    m.cyl(0.025, 0.3, at=(0, 0, hz + 0.55), mat='gold', seg=8)                                                # antenna
    m.ball(0.07, at=(0, 0, hz + 0.72), mat='gold', seg=10)
    f = lambda x, z: -0.405 * math.sqrt(max(0.0, 1 - (x / 0.475) ** 2 - ((z - hz) / 0.44) ** 2)) - 0.012
    m.ball(0.075, at=(0.16, f(0.16, hz + 0.08) + 0.03, hz + 0.08), mat='hull_dark', seg=12, scale=(1, 0.6, 1.2))   # the eye
    m.tube([(x, f(x, hz + 0.24 + 0.05 * math.sin(math.pi * (x - 0.05) / 0.22)), hz + 0.24 + 0.05 * math.sin(math.pi * (x - 0.05) / 0.22))
            for x in (0.05, 0.11, 0.16, 0.21, 0.27)], 0.022, mat='hull_dark', seg=6)                          # its brow, cocked
    m.tube([(x, f(x, hz + 0.06 + 0.06 * math.sin(math.pi * (x + 0.28) / 0.22)), hz + 0.06 + 0.06 * math.sin(math.pi * (x + 0.28) / 0.22))
            for x in (-0.28, -0.23, -0.17, -0.11, -0.06)], 0.026, mat='hull_dark', seg=6)                     # the wink
    grin = [(x, hz - 0.16 - 0.1 * (1 - ((x - 0.04) / 0.27) ** 2) + 0.05 * (x + 0.23)) for x in
            (-0.23, -0.16, -0.08, 0.0, 0.08, 0.16, 0.24, 0.3)]
    m.tube([(x, f(x, z), z) for (x, z) in grin], 0.03, mat='hull_dark', seg=6)                                # the grin


# ---------------------------------------------------------------- the directory totem
TW, TD, TH = 1.5, 0.45, 3.4                 # its slab
PANELS = {'head': (3.37, 0.38), 'a': (2.66, 0.92), 'b': (1.68, 0.92), 'c': (0.78, 0.76)}     # centre height, height


def rt_totem():
    m = Mesh('rt_totem')
    m.box((TW + 0.24, TD + 0.2, 0.25), at=(0, 0, 0.125), mat='gold', bevel=0.04)          # the foot
    m.box((TW, TD, TH), at=(0, 0, 0.25 + TH / 2), mat='rt_navy', bevel=0.05)              # the slab
    m.box((TW + 0.1, TD + 0.1, 0.18), at=(0, 0, 0.25 + TH + 0.09), mat='gold', bevel=0.03)
    m.cyl(0.02, 0.5, r2=0.38, at=(0, 0, 0.25 + TH + 0.43), rot=(0, 0, 45), mat='gold', seg=4)   # the pyramid, point down
    w = TW - 0.14
    pictures = {}
    for name, (z, h) in PANELS.items():
        m.box((w + 0.06, 0.03, h + 0.06), at=(0, -TD / 2 - 0.005, z), mat='gold')         # its frame
        m.box((w, 0.03, h), at=(0, -TD / 2 - 0.012, z), mat='screen')                     # its blank
        pictures[name] = dict(at=(0, -TD / 2 - 0.03, z), size=(w, h), tilt=0, glow=0.9)
    m.box((w, 0.02, 0.1), at=(0, TD / 2 + 0.005, 3.0), mat='gold')                       # the back's one stripe
    return P(m, 'Directory', (TW + 0.24, TH + 0.9, TD + 0.2), pictures=pictures,
             light=LAMP((0, -0.9, 2.2), 0.55, 4.5, (0.6, 0.8, 1.0)))


# ---------------------------------------------------------------- the Greeter
def rt_greeter():
    m = Mesh('rt_greeter')
    m.cyl(0.66, 0.08, at=(0, 0, 0.04), mat='gold', seg=28)                               # the pedestal
    m.cyl(0.58, 0.5, at=(0, 0, 0.33), mat='rt_navy', seg=28)
    m.ring(0.58, 0.03, at=(0, 0, 0.58), mat='gold', seg=28, tseg=6)
    m.box((0.5, 0.02, 0.14), at=(0, -0.585, 0.33), mat='gold')                           # its plate
    m.lathe([(0.2, 0.58), (0.24, 0.8), (0.17, 1.1), (0.27, 1.45), (0.33, 1.7), (0.26, 1.9), (0.0, 1.95)],
            mat='rt_cream', seg=20)                                                     # the body, on its column
    m.ring(0.19, 0.035, at=(0, 0, 1.1), mat='rt_teal', seg=20, tseg=6)                  # its waist
    m.ring(0.3, 0.02, at=(0, 0, 1.6), mat='rt_teal', seg=20, tseg=6)                    # a pinstripe
    for s in (-1, 1):                                                                   # the bow tie
        m.prism([(0, 0), (0.15, 0.07), (0.15, -0.07)], 0.05, at=(0, -0.24, 1.9), rot=(90, 0, 90 + 90 * s), mat='rt_red')
    m.ball(0.04, at=(0, -0.27, 1.9), mat='rt_red', seg=8)
    m.box((0.12, 0.02, 0.07), at=(0.13, -0.3, 1.62), mat='gold')                        # its name badge
    m.cyl(0.07, 0.16, at=(0, 0, 2.0), mat='chrome', seg=10)                             # the neck
    m.box((0.58, 0.44, 0.44), at=(0, 0, 2.3), mat='rt_cream', bevel=0.11)               # the head
    m.box((0.46, 0.02, 0.31), at=(0, -0.222, 2.31), mat='screen', bevel=0.02)           # its face, a screen
    for s in (-1, 1):                                                                   # its eyes, happy arcs
        m.tube([(s * 0.1 + dx, -0.236, 2.37 + 0.035 * (1 - (dx / 0.05) ** 2)) for dx in (-0.05, -0.025, 0, 0.025, 0.05)],
               0.012, mat='rt_glow_pk', seg=6)
    m.tube([(x, -0.236, 2.24 - 0.06 * (1 - (x / 0.13) ** 2)) for x in (-0.13, -0.08, -0.03, 0.03, 0.08, 0.13)],
           0.015, mat='rt_glow_pk', seg=6)                                              # the smile
    m.cyl(0.02, 0.2, at=(0, 0, 2.6), mat='chrome', seg=6)                               # antenna
    m.ball(0.05, at=(0, 0, 2.72), mat='rt_glow_pk', seg=10)
    for s in (-1, 1):
        m.ball(0.1, at=(s * 0.36, 0, 1.78), mat='chrome', seg=10)                       # shoulders
    m.tube([(-0.36, 0, 1.78), (-0.62, -0.05, 2.0), (-0.58, -0.1, 2.42)], 0.055, mat='rt_cream', seg=8)   # waving
    m.ball(0.08, at=(-0.58, -0.1, 2.46), mat='rt_cream', seg=10)
    for k in range(4):
        a = math.radians(-30 + k * 20)
        m.cyl(0.02, 0.13, at=(-0.58 + 0.08 * math.sin(a), -0.1, 2.53 + 0.06 * math.cos(a)), rot=(0, math.degrees(a), 0),
              mat='rt_cream', seg=6)
    m.tube([(0.36, 0, 1.78), (0.5, -0.15, 1.45), (0.38, -0.42, 1.5)], 0.055, mat='rt_cream', seg=8)      # the tray hand
    m.cyl(0.22, 0.025, at=(0.38, -0.5, 1.53), mat='chrome', seg=18)                     # the tray
    for k in range(5):                                                                  # free samples: lubricant shots
        a = 2 * math.pi * k / 5
        m.cyl(0.026, 0.09, at=(0.38 + 0.12 * math.cos(a), -0.5 + 0.12 * math.sin(a), 1.585), mat='glow_amber', seg=8)
    return P(m, 'The Greeter', (1.3, 2.8, 1.3), light=LAMP((0, -0.7, 2.3), 0.45, 3.5, (1.0, 0.5, 0.8)))


# ---------------------------------------------------------------- the Security Office's monitors, the plate's plan
CAMS = {'cam1': (-0.47, 1.98), 'cam2': (0.47, 1.98), 'cam3': (-0.47, 1.32), 'cam4': (0.47, 1.32)}
CW, CH = 0.86, 0.58                         # a screen (3:2)


BACK = 0.44                                # how far the bank stands out from its wall (a wall piece's back is at y = 0)


def rt_cctv_bank():
    m = Mesh('rt_cctv_bank')
    m.push(G_T(0, -BACK, 0))
    m.box((2.1, 0.62, 0.78), at=(0, 0.12, 0.39), mat='hull_dark', bevel=0.03)          # the desk
    m.box((2.2, 0.82, 0.06), at=(0, 0.02, 0.81), mat='trim', bevel=0.02)
    m.box((0.62, 0.2, 0.03), at=(0, -0.2, 0.855), mat='hull_dark', bevel=0.01)         # the keyboard
    for k in range(6):
        m.box((0.05, 0.03, 0.02), at=(0.55 + (k % 3) * 0.08, -0.18 + (k // 3) * 0.07, 0.85), mat=('glow_amber', 'glow_green', 'glow_red')[k % 3])
    m.cyl(0.03, 0.18, at=(-0.6, -0.15, 0.93), mat='chrome', seg=8)                     # a microphone
    m.ball(0.04, at=(-0.6, -0.15, 1.03), mat='hull_dark', seg=8)
    m.box((2.02, 0.26, 1.36), at=(0, 0.29, 1.65), mat='hull_dark', bevel=0.03)         # the bank
    pictures = {}
    for name, (x, z) in CAMS.items():
        m.box((CW + 0.06, 0.02, CH + 0.06), at=(x, 0.155, z), mat='trim')             # its bezel
        m.box((CW, 0.02, CH), at=(x, 0.148, z), mat='screen')                          # its blank
        pictures[name] = dict(at=(x, 0.135 - BACK, z), size=(CW, CH), tilt=0, glow=1.0)
    m.ball(0.035, at=(0.92, 0.15, 2.38), mat='glow_red', seg=8)                       # REC
    m.pop()
    return P(m, 'Security Monitors', (2.2, 2.4, 0.84), mount='wall', pictures=pictures,
             light=LAMP((0, -0.8 - BACK, 1.7), 0.45, 4.0, (0.55, 0.8, 1.0)))


def rt_wall_map():
    m = Mesh('rt_wall_map')
    w, h, z = 2.6, 1.75, 1.85
    m.box((w, 0.08, h), at=(0, -0.04, z), mat='rt_navy', bevel=0.02)          # its back on the wall (y = 0)
    for (sx, sz, ax, az) in ((w, 0.06, 0, z + h / 2), (w, 0.06, 0, z - h / 2), (0.06, h, -w / 2, z), (0.06, h, w / 2, z)):
        m.box((sx, 0.1, sz), at=(ax, -0.06, az), mat='gold')
    return P(m, 'Plan of the Plate', (w, 2.8, 0.12), mount='wall', blocks=False,
             pictures={'map': dict(at=(0, -0.115, z), size=(w - 0.16, h - 0.14), tilt=0, glow=0.7)})


# ---------------------------------------------------------------- the turnstiles' kiosk
def rt_captcha():
    m = Mesh('rt_captcha')
    m.box((0.62, 0.5, 0.08), at=(0, 0, 0.04), mat='trim', bevel=0.02)                  # its foot
    m.box((0.42, 0.34, 1.2), at=(0, 0.02, 0.68), mat='rt_cream', bevel=0.08)            # the post
    m.box((0.43, 0.02, 0.02), at=(0, -0.155, 1.0), mat='rt_teal')                       # a pinstripe
    m.push(G_T(0, -0.02, 1.38) @ G_R(-25, 0, 0))                                        # the screen, leaning back
    m.box((0.6, 0.12, 0.44), at=(0, 0, 0), mat='rt_cream', bevel=0.04)
    m.box((0.5, 0.02, 0.34), at=(0, -0.06, 0), mat='screen', bevel=0.01)
    m.box((0.1, 0.022, 0.1), at=(-0.15, -0.065, 0.02), mat='glow_cyan')                 # the box to tick
    m.box((0.08, 0.024, 0.08), at=(-0.15, -0.066, 0.02), mat='screen')
    for k in range(3):                                                                  # what it says beside it
        m.box((0.2 - k * 0.04, 0.022, 0.018), at=(0.05 - k * 0.02, -0.065, 0.06 - k * 0.04), mat='glow_cyan')
    m.box((0.3, 0.022, 0.03), at=(0, -0.065, -0.12), mat='glow_amber')
    m.pop()
    m.cyl(0.03, 0.2, at=(0, 0.08, 1.72), mat='chrome', seg=8)                          # the eye on its stalk
    m.ball(0.07, at=(0, 0.08, 1.84), mat='hull_dark', seg=12)
    m.ball(0.035, at=(0, 0.025, 1.85), mat='glow_red', seg=8)
    return P(m, 'Verification Kiosk', (0.7, 1.95, 0.6), light=LAMP((0, -0.6, 1.45), 0.35, 3.0, (0.5, 0.9, 1.0)))


# ---------------------------------------------------------------- the body dragged into the dark
def rt_dragged():
    m = Mesh('rt_dragged')
    m.box((0.48, 0.62, 0.26), at=(0, -0.2, 0.18), mat='rt_canvas', bevel=0.08)          # on its back
    m.box((0.44, 0.42, 0.1), at=(0, -0.18, 0.05), mat='rt_olive', bevel=0.03)           # the pack under it
    m.ball(0.13, at=(0, -0.66, 0.15), mat='rt_flesh_pale', seg=10)
    m.ball(0.16, at=(0, -0.69, 0.17), mat='rt_olive', seg=12, scale=(1, 0.8, 0.75))     # the helmet, askew
    for s in (-1, 1):                                                                   # arms flung back over the head
        m.tube([(s * 0.26, -0.42, 0.2), (s * 0.4, -0.72, 0.12), (s * 0.44, -1.0, 0.08)], 0.05, mat='rt_canvas', seg=6)
        m.ball(0.05, at=(s * 0.44, -1.04, 0.07), mat='rt_flesh_pale', seg=8)
    m.tube([(-0.14, 0.08, 0.15), (-0.18, 0.5, 0.1), (-0.2, 0.88, 0.08)], 0.07, mat='rt_canvas', seg=7)   # one leg flat
    m.box((0.12, 0.24, 0.12), at=(-0.2, 0.98, 0.08), mat='hull_dark', bevel=0.03)
    m.tube([(0.13, 0.08, 0.17), (0.15, 0.5, 0.25), (0.12, 0.9, 0.42)], 0.07, mat='rt_canvas', seg=7)     # one held up
    m.box((0.12, 0.12, 0.24), at=(0.12, 0.98, 0.46), mat='hull_dark', bevel=0.03)
    path = [(0.12, 1.06, 0.5), (0.1, 1.5, 0.62), (0.02, 2.1, 0.6), (-0.08, 2.8, 0.46), (-0.14, 3.5, 0.32),
            (-0.12, 4.2, 0.24), (-0.06, 4.8, 0.2)]
    m.tube(path, lambda t: 0.05 + 0.1 * t, mat='rt_chitin', seg=10)                     # the thing that has it
    for k in range(1, 12):                                                              # its joints, ringed
        t = k / 12.0
        i = min(int(t * (len(path) - 1)), len(path) - 2)
        u = t * (len(path) - 1) - i
        p = [path[i][c] + (path[i + 1][c] - path[i][c]) * u for c in range(3)]
        m.ball(0.065 + 0.1 * t, at=tuple(p), mat='rt_chitin_hi', seg=10, scale=(1.15, 0.5, 1.15))
        if k % 2 == 0:
            m.cyl(0.02, 0.18 + 0.1 * t, at=(p[0] + 0.06, p[1], p[2] + 0.1 + 0.08 * t), rot=(-30, 25, 0), r2=0.002,
                  mat='rt_chitin_hi', seg=6)                                            # spines
    for a in (-50, 10, 70):                                                             # the hook round the ankle
        r = math.radians(a)
        m.tube([(0.12 + 0.1 * math.cos(r), 1.02, 0.46 + 0.1 * math.sin(r)),
                (0.12 + 0.13 * math.cos(r + 0.9), 0.98, 0.46 + 0.13 * math.sin(r + 0.9)),
                (0.12 + 0.08 * math.cos(r + 1.8), 0.95, 0.46 + 0.08 * math.sin(r + 1.8))],
               lambda t: 0.035 * (1 - t) + 0.006, mat='rt_chitin_hi', seg=6)
    return P(m, 'Dead Scavenger', (0.9, 0.6, 2.2), blocks=False)


PROPS = {'rt_fountain': rt_fountain, 'rt_totem': rt_totem, 'rt_greeter': rt_greeter, 'rt_cctv_bank': rt_cctv_bank,
         'rt_wall_map': rt_wall_map, 'rt_dragged': rt_dragged, 'rt_captcha': rt_captcha}
