"""actors_robotorium.py - the Robotorium Ground Floor's own monsters (the Ground Floor program spec, "Content: code-built
now"): the Mall Rat, the Receipt Worm, the Muzak Cicadas and the Mall Watch's light drone. Its other machines (the
Mall Watch Arachnos, Brace, the Scrubbers) wear robots already built; the kiosk is the kit's own model.

Rigged like the rest (actors2.Build; the Cicadas as the ceiling turret is, hanging from z = 0 with base, yaw and gun, so
the turret behaviour drives it). All face -Y; sizes are real metres. Their materials are the Robotorium kit's
(kits_robotorium.MATS; their defs say "kit": "robotorium").
"""
import math
import mz
from mz import Mesh, Rig
from actors import cyc, sn, lifted
from actors2 import Build, K
import kits_robotorium as RT


def _mats():
    mz.define_materials(RT.MATS)


# ---------------------------------------------------------------- the Mall Rat
def rat():
    """A rat the size of a terrier, mangy, a pink naked tail as long again as it is; its fur matted with shredded
    shopping bag and a twist of copper wire; yellow incisors; red eyes that catch the light."""
    _mats()
    b = Build('rt_rat')
    b.bone('body', (0, 0.22, 0.24), (0, -0.14, 0.26))
    b.bone('head', (0, -0.16, 0.27), (0, -0.4, 0.22), 'body')
    b.bone('jaw', (0, -0.24, 0.2), (0, -0.4, 0.17), 'head')
    m = b.on('body')
    m.ball(0.17, at=(0, 0.12, 0.24), mat='rt_fur', seg=10, scale=(1.0, 1.35, 0.9))           # the haunch
    m.ball(0.13, at=(0, -0.08, 0.26), mat='rt_fur', seg=10, scale=(1.0, 1.2, 0.95))          # the shoulders
    for k in range(7):                                                                       # tufts, matted
        a = k * 0.9
        m.lathe([(0.0, 0), (0.025, 0.02), (0.0, 0.07)], at=(0.08 * math.cos(a), 0.15 - k * 0.04, 0.38), rot=(-30, 20 * math.sin(a), 0),
                mat='rt_fur', seg=4, smooth=False)
    m.box((0.12, 0.004, 0.08), at=(0.11, 0.1, 0.3), rot=(0, 30, 70), mat='rt_pink')          # a shred of shopping bag
    m.ring(0.15, 0.006, at=(0, -0.04, 0.26), rot=(0, 90, 0), mat='copper', seg=14, tseg=4)  # wire round its middle
    m = b.on('head')
    m.ball(0.09, at=(0, -0.26, 0.26), mat='rt_fur', seg=10, scale=(0.9, 1.4, 0.85))
    m.ball(0.035, at=(0, -0.39, 0.23), mat='rt_flesh_pk', seg=8)                             # the nose
    for s in (-1, 1):
        m.ball(0.045, at=(s * 0.06, -0.2, 0.34), mat='rt_flesh_pk', seg=8, scale=(1.0, 0.35, 1.2))   # ears
        m.ball(0.016, at=(s * 0.05, -0.33, 0.28), mat='rt_eye_red', seg=6)
        for w in range(3):                                                                   # whiskers
            m.tube([(s * 0.03, -0.37, 0.23), (s * 0.12, -0.4 + w * 0.02, 0.24 - w * 0.015)], 0.002, mat='bone', seg=3)
    m.box((0.03, 0.012, 0.045), at=(0, -0.385, 0.19), mat='rt_yellow')                       # the incisors
    m = b.on('jaw')
    m.ball(0.04, at=(0, -0.32, 0.18), mat='rt_fur', seg=8, scale=(0.9, 1.4, 0.6))
    m.box((0.026, 0.01, 0.03), at=(0, -0.37, 0.18), mat='rt_yellow')
    b.chain('tail', [(0, 0.34, 0.24), (0.03, 0.5, 0.18), (0.08, 0.66, 0.1), (0.04, 0.82, 0.05), (-0.06, 0.94, 0.04)],
            lambda t: 0.028 * (1 - t * 0.85), 'rt_flesh_pk', seg=6, sway=18)
    for s, ln in ((1, 'l'), (-1, 'r')):
        b.leg('front_' + ln, (s * 0.07, -0.1, 0.2), (s * 0.1, -0.16, 0.1), (s * 0.09, -0.2, 0.0), r=(0.03, 0.016),
              mats=('rt_fur', 'rt_flesh_pk'), joint='rt_fur', kind='under', phase=0.0 if s > 0 else 0.5, seg=5)
        b.leg('hind_' + ln, (s * 0.1, 0.16, 0.2), (s * 0.12, 0.24, 0.12), (s * 0.1, 0.16, 0.0), r=(0.045, 0.018),
              mats=('rt_fur', 'rt_flesh_pk'), joint='rt_fur', kind='under', phase=0.5 if s > 0 else 0.0, seg=5)
    bite = {'head': K((0, (0, 0, 0)), (0.12, (14, 0, 0)), (0.22, (-18, 0, 0)), (0.4, (0, 0, 0))),
            'jaw': K((0, (0, 0, 0)), (0.12, (-30, 0, 0)), (0.2, (4, 0, 0)), (0.4, (0, 0, 0))),
            'body': K((0, (0, 0, 0), (0, 0, 0)), (0.12, (6, 0, 0), (0, 0.04, 0)), (0.22, (-6, 0, 0), (0, -0.12, 0)), (0.4, (0, 0, 0), (0, 0, 0)))}
    sniff = {'head': cyc(1.6, 8, lambda p: (6 * sn(p * 3), 0, 10 * sn(p))), 'jaw': cyc(1.6, 8, lambda p: (-6 * lifted(p * 2), 0, 0))}
    return b.finish(idle=1.6, walk=0.32, bob=0.02, swing=34, lift=26, attack=bite, attack_len=0.4, die='roll', drop=0.12,
                    die_len=0.7, idle_extra=sniff)


# ---------------------------------------------------------------- the Receipt Worm
def worm():
    """A worm as long as your arm that nests in the till rolls: its pale rings wrapped in curling receipt paper (that
    is what it eats, and what it sheds), a round mouth of little teeth that it opens like a purse."""
    _mats()
    b = Build('rt_worm')
    b.bone('body', (0, 0.42, 0.1), (0, -0.1, 0.12))
    b.bone('head', (0, -0.12, 0.12), (0, -0.34, 0.13), 'body')
    m = b.on('body')
    for i in range(6):
        y = 0.4 - i * 0.1
        r = 0.08 + 0.025 * math.sin(i * 0.8)
        m.ball(r, at=(0, y, 0.09), mat='rt_flesh_pale', seg=8, scale=(1.0, 0.8, 0.9))
        m.cyl(r * 1.05, 0.05, at=(0, y, 0.09), rot=(90, 0, 0), mat='rt_paper', seg=10)       # the paper, wound round
        m.box((0.002, 0.07, 0.035), at=(r * 0.9, y + 0.02, 0.12), rot=(0, 0, 10), mat='rt_ink')
        m.box((0.12, 0.002, 0.09), at=(0.04 * (1 if i % 2 else -1), y - 0.03, 0.2), rot=(0, 25 * (1 if i % 2 else -1), 10),
              mat='rt_paper')                                                                # a curl of it, standing up
    m = b.on('head')
    m.ball(0.09, at=(0, -0.2, 0.12), mat='rt_flesh_pale', seg=10, scale=(1.0, 0.9, 1.0))
    m.cyl(0.07, 0.04, at=(0, -0.29, 0.12), rot=(90, 0, 0), mat='rt_flesh_pk', seg=12)         # the mouth's ring
    for k in range(10):                                                                      # its teeth, in a circle
        a = 2 * math.pi * k / 10
        p = (0.05 * math.cos(a), -0.31, 0.12 + 0.05 * math.sin(a))
        m.tube([p, (p[0] * 0.4, -0.33, 0.12 + (p[2] - 0.12) * 0.4)], lambda t: 0.01 * (1 - t), mat='bone', seg=3)
    m.cyl(0.03, 0.02, at=(0, -0.3, 0.12), rot=(90, 0, 0), mat='rubber', seg=8)               # the throat
    crawl = {'body': cyc(1.2, 8, lambda p: ((0, 0, 4 * sn(p)), (0, 0.02 * sn(p), 0), (1.0 - 0.05 * sn(p), 1.0 + 0.12 * sn(p), 1.0 - 0.05 * sn(p))))}
    feed = {'head': K((0, (0, 0, 0)), (0.3, (-25, 0, 0), (0, 0.04, 0)), (0.45, (15, 0, 0), (0, -0.12, 0)), (0.8, (0, 0, 0), (0, 0, 0)))}
    pulse = {'head': cyc(2.2, 8, lambda p: ((0, 0, 8 * sn(p)), (0, 0, 0), (1.0 + 0.08 * lifted(p), 1.0, 1.0 + 0.08 * lifted(p))))}
    return b.finish(idle=2.2, walk=1.2, bob=0.0, swing=0, lift=0, attack=feed, attack_len=0.8, die='collapse', drop=0.04,
                    die_len=0.8, walk_extra=crawl, idle_extra=pulse)


# ---------------------------------------------------------------- the Muzak Cicadas
def cicadas():
    """A ceiling speaker that has gone wrong: its cream grille bulges and splits, and out of it crowd fat bronze-green
    cicadas, wings folded like glass, crawling over each other; their song is the mall's music, stretched. Hangs from
    the ceiling (z = 0 downward); its turret bones turn the swarm toward a sound. It hangs on a conduit that runs up
    into the ceiling: a ceiling is modelled up from its face, its planks and coffers up to half a metre above it, and
    without one the speaker hung in the air under them (Eric, 7 Dec)."""
    _mats()
    m = Mesh('rt_cicadas')
    m.bone = 'base'
    m.cyl(0.045, 0.6, at=(0, 0, 0.3), mat='hull_dark', seg=8)                                 # the conduit, up into the ceiling
    m.cyl(0.07, 0.05, at=(0, 0, 0.025), mat='hull_dark', seg=8)                               # its gland on the ring
    m.cyl(0.34, 0.05, at=(0, 0, -0.025), mat='rt_cream', seg=20)                             # the ceiling ring
    m.cyl(0.3, 0.16, at=(0, 0, -0.12), r2=0.24, mat='rt_cream', seg=20)                       # the can
    m.bone = 'yaw'
    m.cyl(0.26, 0.03, at=(0, 0, -0.21), mat='trim', seg=20)                                   # the grille, split
    for k in range(9):
        a = 2 * math.pi * k / 9
        m.box((0.02, 0.2, 0.012), at=(0.13 * math.cos(a), 0.13 * math.sin(a), -0.24), rot=(0, 0, math.degrees(a) + 90), mat='hull_dark')
    m.ball(0.2, at=(0, 0, -0.3), mat='rt_nest', seg=12, scale=(1.0, 1.0, 0.7))                # the nest bulging out
    m.bone = 'gun'
    spots = [(0.0, -0.12, -0.42, 0), (0.12, -0.05, -0.4, 50), (-0.12, -0.06, -0.39, -40), (0.08, 0.1, -0.41, 140),
             (-0.1, 0.08, -0.43, 210), (0.0, -0.2, -0.33, 10), (0.18, 0.06, -0.32, 90)]
    for x, y, z, rz in spots:                                                                 # the cicadas, crawling
        M = mz.T(x, y, z) @ mz.R(0, 0, rz)
        m.push(M)
        m.ball(0.035, at=(0, 0, 0), mat='rt_cicada', seg=8, scale=(0.9, 1.6, 0.7))
        m.ball(0.025, at=(0, -0.055, 0.0), mat='rt_cicada', seg=6)
        for s in (-1, 1):
            m.ball(0.008, at=(s * 0.022, -0.065, 0.006), mat='rt_eye_red', seg=4)
            m.box((0.035, 0.09, 0.003), at=(s * 0.022, 0.02, 0.02), rot=(0, s * 12, s * 8), mat='glass')
        m.pop()
    ob = m.to_object()
    r = Rig('rt_cicadas_rig')
    r.bone('base', (0, 0, 0), (0, 0, -0.2))
    r.bone('yaw', (0, 0, -0.2), (0, 0, -0.32), 'base')
    r.bone('gun', (0, 0, -0.32), (0, -0.2, -0.4), 'yaw')
    r.build(ob)
    seethe = lambda L, a: {'gun': cyc(L, 8, lambda p: ((a * sn(p * 3), 0, a * 1.5 * sn(p * 2)), (0, 0, 0), (1.0 + 0.06 * lifted(p * 2), 1.0, 1.0 + 0.06 * lifted(p * 2))))}
    r.clip('idle-loop', 2.0, seethe(2.0, 4))
    r.clip('walk-loop', 1.0, seethe(1.0, 8))
    r.clip('attack', 0.5, {'gun': [(0, (0, 0, 0), (0, 0, 0)), (0.15, (-12, 0, 0), (0, 0, -0.05), (1.15, 1.15, 1.15)),
                                   (0.5, (0, 0, 0), (0, 0, 0), (1, 1, 1))]})
    r.clip('hurt', 0.25, {'yaw': [(0, (0, 0, 0)), (0.08, (10, 0, 20)), (0.25, (0, 0, 0))]})
    r.clip('die', 0.8, {'gun': [(0, (0, 0, 0), (0, 0, 0), (1, 1, 1)), (0.5, (30, 0, 0), (0, 0, -0.1), (0.7, 0.7, 0.4)),
                                (0.8, (40, 0, 0), (0, 0, -0.12), (0.5, 0.5, 0.2))]})
    return ob, r


# ---------------------------------------------------------------- the Mall Watch drone
def watch_drone():
    """The Mall Watch's light drone (Eric, 6 Dec: "Build a light drone"): a navy saucer the width of a shopping trolley on
    four small ducted fans, a cream band round its rim, a light bar on top (red and blue), and underneath its camera
    dome, a cyan lens that never stops looking, with one short stun barrel. Rigged as the Heavy Security Drone is (its
    body at the height its def aims at, fans that spin, a dormant pose low in its cradle), so it flies the same way."""
    _mats()
    b = Build('rt_watch_drone')
    Z = 1.6
    b.bone('body', (0, 0.25, Z), (0, -0.3, Z))
    m = b.on('body')
    m.cyl(0.36, 0.16, at=(0, 0, Z), r2=0.3, mat='rt_navy', seg=20)                     # the saucer
    m.cyl(0.37, 0.05, at=(0, 0, Z - 0.02), mat='rt_cream', seg=20)                     # its band
    m.cyl(0.2, 0.06, at=(0, 0, Z + 0.1), mat='hull_dark', seg=16)
    m.box((0.26, 0.07, 0.05), at=(0, 0.02, Z + 0.15), mat='hull_dark', bevel=0.015)   # the light bar
    m.box((0.1, 0.075, 0.04), at=(-0.065, 0.02, Z + 0.17), mat='glow_red')
    m.box((0.1, 0.075, 0.04), at=(0.065, 0.02, Z + 0.17), mat='glow_cyan')
    m.ball(0.13, at=(0, 0, Z - 0.1), mat='glass', seg=12, scale=(1, 1, 0.8))          # the camera dome
    m.ball(0.05, at=(0, -0.08, Z - 0.13), mat='glow_cyan', seg=8)                       # its lens
    m.cyl(0.025, 0.22, at=(0, -0.3, Z - 0.08), rot=(90, 0, 0), mat='chrome', seg=8)     # the stun barrel
    m.box((0.06, 0.04, 0.04), at=(0, -0.42, Z - 0.08), mat='glow_cyan')
    rot = {}
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        cx, cy = sx * 0.42, sy * 0.42
        m = b.on('body')
        m.tube([(sx * 0.24, sy * 0.24, Z + 0.02), (cx, cy, Z + 0.03)], 0.03, mat='trim', seg=6)
        m.ring(0.15, 0.025, at=(cx, cy, Z + 0.03), mat='rt_navy', seg=14, tseg=5)
        n = 'fan%d' % (i + 1)
        b.bone(n, (cx, cy, Z), (cx, cy, Z + 0.1), 'body')
        m = b.on(n)
        for k in range(3):
            m.box((0.26, 0.04, 0.008), at=(cx, cy, Z + 0.03), rot=(10, 0, k * 60), mat='chrome')
        rot[n] = 1 if i % 2 else -1
    spin = lambda L, n: {r_: cyc(L, 12, lambda p, s=s: (0, 0, s * 360 * n * p)) for r_, s in rot.items()}
    atk = {'body': K((0, (0, 0, 0), (0, 0, 0)), (0.2, (-8, 0, 0), (0, 0.04, 0)), (0.3, (4, 0, 0), (0, -0.03, 0)), (0.5, (0, 0, 0), (0, 0, 0)))}
    atk.update(spin(0.5, 3))
    dormant = {'body': K((0, (0, 0, 0), (0, 0, -0.6)), (2.0, (0, 0, 0), (0, 0, -0.6)))}
    startle = {'body': K((0, (0, 0, 0), (0, 0, -0.6)), (0.4, (8, 0, 0), (0, 0, -0.3)), (1.0, (-5, 0, 0), (0, 0, 0.06)), (1.3, (0, 0, 0), (0, 0, 0)))}
    startle.update(spin(1.3, 6))
    return b.finish(idle=1.0, walk=0.5, bob=0.04, attack=atk, attack_len=0.5, die='drop', drop=1.5, die_len=0.9,
                    idle_extra=spin(1.0, 5), walk_extra=spin(0.5, 4), lean=-10,
                    more={'dormant-loop': (2.0, dormant), 'startle': (1.3, startle)})


ACTORS_ROBOTORIUM = {'rt_rat': rat, 'rt_worm': worm, 'rt_cicadas': cicadas, 'rt_watch_drone': watch_drone}
