"""actors_carbon.py - the Carbon House's living monsters (the spec, project doc claude/carbon-house-spec.md, 4 Dec):
the Turbo Cricket, the Stripped Hunting Snorg, the Slorn (and the Red-Bellied one: the same body, its belly red), and
the Slorn Larva. Code-built and rigged like the rest (actors2.Build); generated ones may replace them later. All face
Blender's front view (-Y); sizes are real metres; materials are the high-tech palette's. The machines and soldiers of
the base are in actors_carbon2.py."""
import math
from actors import cyc, sn, lifted
from actors2 import Build, K


# ---------------------------------------------------------------- the Turbo Cricket
def cricket():
    """A foot-long cricket with no face: where its head should be, a cluster of chitin knives and hooks that open and
    close. Two long hind legs for the jump, four short ones to run on walls and ceilings. Up to ten at once: cheap."""
    b = Build('ch_cricket')
    b.bone('body', (0, 0.16, 0.13), (0, -0.08, 0.14))
    b.bone('head', (0, -0.1, 0.14), (0, -0.24, 0.13), 'body')
    m = b.on('body')
    m.ball(0.075, at=(0, -0.03, 0.14), mat='chitin', seg=6, scale=(1.0, 1.1, 0.85))                 # the thorax
    for i in range(3):                                                                             # the abdomen, ringed
        m.ball(0.07 - i * 0.012, at=(0, 0.08 + i * 0.075, 0.13 - i * 0.012), mat='chitin_red' if i % 2 else 'chitin', seg=6,
               scale=(1.0, 1.15, 0.8))
    m.prism([(-0.06, 0), (0.06, 0), (0.0, 0.22)], 0.01, at=(0, -0.02, 0.19), mat='chitin_red')     # wing case, flat on its back
    m = b.on('head')
    for k in range(6):                                                                             # the knives
        a = math.radians(-60 + k * 24)
        tip = (0.07 * math.sin(a), -0.28, 0.13 + 0.05 * math.cos(a * 2))
        m.tube([(0.03 * math.sin(a), -0.1, 0.14), (0.06 * math.sin(a), -0.19, 0.15), tip], lambda t: 0.014 * (1 - t * 0.85),
               mat='bone' if k % 2 else 'chitin_red', seg=3)
    for s in (-1, 1):
        m.tube([(s * 0.03, -0.1, 0.11), (s * 0.08, -0.17, 0.07), (s * 0.05, -0.23, 0.05)], lambda t: 0.012 * (1 - t), mat='bone', seg=4)
        b.leg('leg_%s1' % ('l' if s > 0 else 'r'), (s * 0.05, -0.06, 0.1), (s * 0.14, -0.12, 0.13), (s * 0.18, -0.14, 0.0),
              r=(0.012, 0.008), mats=('chitin', 'chitin'), joint='chitin_red', phase=0.0 if s > 0 else 0.5, seg=3)
        b.leg('leg_%s2' % ('l' if s > 0 else 'r'), (s * 0.05, 0.0, 0.1), (s * 0.15, 0.02, 0.13), (s * 0.19, 0.05, 0.0),
              r=(0.012, 0.008), mats=('chitin', 'chitin'), joint='chitin_red', phase=0.5 if s > 0 else 0.0, seg=3)
        b.leg('hind_%s' % ('l' if s > 0 else 'r'), (s * 0.06, 0.06, 0.12), (s * 0.12, 0.12, 0.3), (s * 0.1, 0.32, 0.0),
              r=(0.022, 0.01), mats=('chitin_red', 'chitin'), joint='bone', kind='under', phase=0.0 if s > 0 else 0.5, seg=4)
    rip = {'head': K((0, (0, 0, 0)), (0.1, (14, 0, 12)), (0.2, (-10, 0, -14)), (0.3, (12, 0, 10)), (0.42, (0, 0, 0))),
           'body': K((0, (0, 0, 0), (0, 0, 0)), (0.1, (0, 6, 0), (0, -0.03, 0)), (0.3, (0, -6, 0), (0, -0.03, 0)), (0.42, (0, 0, 0), (0, 0, 0)))}
    pounce = {'body': K((0, (0, 0, 0), (0, 0, 0)), (0.22, (-18, 0, 0), (0, 0.05, -0.04)), (0.3, (12, 0, 0), (0, -0.06, 0.05)), (0.9, (8, 0, 0), (0, -0.06, 0.05))),
              'hind_l_a': K((0, (0, 0, 0)), (0.22, (-30, 0, 0)), (0.3, (60, 0, 0)), (0.9, (55, 0, 0))),
              'hind_r_a': K((0, (0, 0, 0)), (0.22, (-30, 0, 0)), (0.3, (60, 0, 0)), (0.9, (55, 0, 0))),
              'head': K((0, (0, 0, 0)), (0.22, (16, 0, 0)), (0.3, (-20, 0, 0)), (0.9, (-20, 0, 0)))}
    twitch = {'head': cyc(1.2, 6, lambda p: (6 * sn(p * 2), 0, 8 * sn(p * 3)))}
    return b.finish(idle=1.2, walk=0.28, bob=0.01, swing=26, lift=24, attack=rip, attack_len=0.42, die='roll', drop=0.08,
                    die_len=0.6, idle_extra=twitch, more={'pounce': (0.9, pounce)})


# ---------------------------------------------------------------- the Stripped Hunting Snorg
def snorg(name='ch_snorg', hide='flesh_pale', bands='flesh'):
    """A terror weapon bred to hunt people for an audience: lean, long-legged, its hide stripped back in raw red bands
    over bone-white skin, a long jaw of needles that opens. The Pack Leader is this body, darker (and bigger by its def)."""
    b = Build(name)
    b.bone('body', (0, 0.55, 0.95), (0, -0.45, 1.0))
    b.bone('neck', (0, -0.5, 1.02), (0, -0.85, 1.2), 'body')
    b.bone('head', (0, -0.88, 1.2), (0, -1.25, 1.12), 'neck')
    b.bone('jaw', (0, -0.9, 1.08), (0, -1.28, 1.0), 'head')
    m = b.on('body')
    m.ball(0.3, at=(0, -0.3, 1.0), mat=hide, seg=10, scale=(0.95, 1.2, 1.05))               # the chest, deep
    m.ball(0.24, at=(0, 0.3, 0.98), mat=hide, seg=10, scale=(0.85, 1.4, 0.85))              # the lean belly
    for i in range(6):                                                                             # the stripped bands
        y = -0.5 + i * 0.17
        r = 0.3 - abs(y + 0.05) * 0.12
        m.ring(r, 0.035, at=(0, y, 1.0), rot=(90, 0, 0), mat=bands, seg=10, tseg=3)
    for i in range(5):                                                                             # the knuckled spine
        m.ball(0.05, at=(0, -0.4 + i * 0.2, 1.3 - abs(i - 1.5) * 0.03), mat='bone', seg=6)
    m = b.on('neck')
    m.tube([(0, -0.5, 1.05), (0, -0.7, 1.15), (0, -0.88, 1.2)], lambda t: 0.16 - t * 0.05, mat=bands, seg=8)
    m = b.on('head')
    m.ball(0.15, at=(0, -0.95, 1.22), mat=hide, seg=10, scale=(0.9, 1.1, 0.85))
    m.box((0.18, 0.36, 0.1), at=(0, -1.15, 1.17), mat=hide, bevel=0.04)                     # the long upper jaw
    for s in (-1, 1):
        m.ball(0.035, at=(s * 0.09, -1.02, 1.28), mat='eye_red', seg=6)
        m.tube([(s * 0.06, -0.92, 1.3), (s * 0.1, -0.86, 1.42)], lambda t: 0.03 * (1 - t), mat=bands, seg=4)   # ears, cropped
        for k in range(5):
            m.cyl(0.008, 0.06, at=(s * 0.07, -1.0 - k * 0.07, 1.1), r2=0.001, mat='bone', seg=4)
    m = b.on('jaw')
    m.box((0.16, 0.34, 0.06), at=(0, -1.13, 1.06), mat=bands, bevel=0.02)
    for s in (-1, 1):
        for k in range(4):
            m.cyl(0.007, 0.05, at=(s * 0.06, -1.02 - k * 0.07, 1.11), r2=0.001, mat='bone', seg=4)
    for i, (sx, sy) in enumerate(((1, -0.35), (-1, -0.35), (1, 0.45), (-1, 0.45))):
        front = sy < 0
        b.leg('leg%d' % (i + 1), (sx * 0.2, sy, 0.95), (sx * 0.24, sy + (0.12 if front else -0.18), 0.5), (sx * 0.22, sy - 0.04, 0.0),
              r=(0.075, 0.04), mats=(bands, hide), joint=bands, kind='under', phase=(0, 0.5, 0.5, 0)[i])
        m = b.on('leg%d_b' % (i + 1))
        for k in (-1, 0, 1):                                                                       # hooked claws
            m.tube([(sx * 0.22 + k * 0.03, sy - 0.06, 0.03), (sx * 0.22 + k * 0.035, sy - 0.14, 0.0)], lambda t: 0.012 * (1 - t), mat='chitin', seg=4)
    b.chain('tail', [(0, 0.85, 1.0), (0, 1.15, 0.92), (0, 1.4, 0.78), (0, 1.6, 0.6)], lambda t: 0.06 * (1 - t * 0.8), bands, sway=14)
    bite = {'neck': K((0, (0, 0, 0)), (0.2, (-15, 0, 0)), (0.32, (20, 0, 0)), (0.55, (0, 0, 0))),
            'jaw': K((0, (0, 0, 0)), (0.2, (35, 0, 0)), (0.32, (0, 0, 0)), (0.55, (0, 0, 0))),
            'body': K((0, (0, 0, 0), (0, 0, 0)), (0.2, (4, 0, 0), (0, 0.1, -0.05)), (0.32, (-4, 0, 0), (0, -0.35, 0)), (0.55, (0, 0, 0), (0, 0, 0)))}
    howl = {'neck': K((0, (0, 0, 0)), (0.3, (-40, 0, 0)), (1.2, (-42, 0, 0)), (1.5, (0, 0, 0))),
            'jaw': K((0, (0, 0, 0)), (0.3, (30, 0, 0)), (1.2, (32, 0, 0)), (1.5, (0, 0, 0)))}
    sniff = {'neck': cyc(2.4, 8, lambda p: (8 * sn(p), 0, 10 * sn(p, 0.25))), 'jaw': cyc(2.4, 8, lambda p: (4 * lifted(p * 2), 0, 0))}
    return b.finish(idle=2.4, walk=0.55, bob=0.05, swing=30, lift=26, attack=bite, attack_len=0.55, die='roll', drop=0.6,
                    die_len=1.0, idle_extra=sniff, more={'startle': (1.5, howl)})


def snorg_leader():
    return snorg('ch_snorg_leader', 'flesh', 'chitin_red')


# ---------------------------------------------------------------- the Slorn
def slorn(name='ch_slorn', belly='glow_green'):
    """Part plant, part octopus, part crab: a floating bulb on eight drooping tentacles, a crab's two claws under it, a
    belly that glows before it burns. It floats at 1.5 to 2.5 m. The Red-Bellied one is the same, its belly red."""
    b = Build(name)
    Z = 1.9
    b.bone('body', (0, 0, Z - 0.3), (0, 0, Z + 0.4))
    m = b.on('body')
    m.ball(0.5, at=(0, 0, Z + 0.15), mat='leaf', seg=14, scale=(1.0, 1.0, 1.15))                    # the bulb
    for k in range(6):                                                                             # its ribs, like a bulb's
        a = 2 * math.pi * k / 6
        m.tube([(0.5 * math.cos(a), 0.5 * math.sin(a), Z), (0.42 * math.cos(a), 0.42 * math.sin(a), Z + 0.4), (0.12 * math.cos(a), 0.12 * math.sin(a), Z + 0.72)],
               0.035, mat='chitin', seg=5)
    m.ball(0.4, at=(0, 0, Z - 0.3), mat=belly, seg=12, scale=(1.0, 1.0, 0.55))                      # the belly, under the bulb
    m.cyl(0.04, 0.2, at=(0, 0, Z + 0.8), mat='leaf', seg=6, r2=0.01)                                 # a stalk on top
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        r0, r1 = 0.38, 0.55
        pts = [(r0 * math.cos(a), r0 * math.sin(a), Z - 0.2), (r1 * math.cos(a), r1 * math.sin(a), Z - 0.7),
               (r1 * 0.9 * math.cos(a), r1 * 0.9 * math.sin(a), Z - 1.2), (r1 * 0.7 * math.cos(a), r1 * 0.7 * math.sin(a), Z - 1.6)]
        b.chain('tent%d_' % k, pts, lambda t: 0.07 * (1 - t * 0.85), 'leaf', sway=16)
    for s in (-1, 1):                                                                              # the claws
        n = b.bone('claw_%s' % ('l' if s > 0 else 'r'), (s * 0.22, -0.2, Z - 0.4), (s * 0.3, -0.55, Z - 0.75), 'body')
        m = b.on(n)
        m.tube([(s * 0.22, -0.2, Z - 0.4), (s * 0.3, -0.45, Z - 0.65)], 0.06, mat='chitin_red', seg=6)
        m.ball(0.11, at=(s * 0.3, -0.5, Z - 0.72), mat='chitin_red', seg=8, scale=(0.8, 1.4, 0.9))
        m.prism([(0, 0), (0.05, 0.22), (-0.03, 0.2)], 0.05, at=(s * 0.3, -0.58, Z - 0.68), rot=(90, 0, 180), mat='chitin')
        m.prism([(0, 0), (0.05, 0.18), (-0.03, 0.16)], 0.04, at=(s * 0.3, -0.58, Z - 0.8), rot=(-90, 0, 180), mat='chitin')
    snap = {'claw_l': K((0, (0, 0, 0)), (0.2, (-40, 0, 20)), (0.35, (30, 0, -10)), (0.6, (0, 0, 0))),
            'claw_r': K((0, (0, 0, 0)), (0.25, (-40, 0, -20)), (0.4, (30, 0, 10)), (0.6, (0, 0, 0))),
            'body': K((0, (0, 0, 0), (0, 0, 0)), (0.2, (8, 0, 0), (0, 0.1, 0.05)), (0.35, (-8, 0, 0), (0, -0.25, -0.05)), (0.6, (0, 0, 0), (0, 0, 0)))}
    breathe = {'body': cyc(3.2, 8, lambda p: ((0, 0, 4 * sn(p)), (0, 0, 0.06 * sn(p)), (1 + 0.03 * sn(p), 1 + 0.03 * sn(p), 1 - 0.02 * sn(p))))}
    return b.finish(idle=3.2, walk=2.4, bob=0.06, swing=0, lift=0, attack=snap, attack_len=0.6, die='drop', drop=1.4,
                    die_len=1.4, idle_extra=breathe)


def slorn_red():
    return slorn('ch_slorn_red', 'glow_red')


# ---------------------------------------------------------------- the Slorn Larva
def larva():
    """A chubby green-glowing grub with a head of wriggling tentacles: five swollen rings and a mouth among them. The
    engine's jelly shader (its def's "jelly") gives it its wobble and glow."""
    b = Build('ch_larva')
    b.bone('body', (0, 0.3, 0.12), (0, -0.12, 0.14))
    b.bone('head', (0, -0.14, 0.15), (0, -0.32, 0.16), 'body')
    m = b.on('body')
    for i in range(5):
        m.ball(0.13 - abs(i - 2) * 0.012, at=(0, 0.28 - i * 0.1, 0.13), mat='slime', seg=6, scale=(1.0, 0.75, 0.85))
    m = b.on('head')
    m.ball(0.09, at=(0, -0.2, 0.15), mat='slime', seg=6)
    for k in range(5):
        a = math.radians(-70 + k * 35)
        b.chain('feeler%d_' % k, [(0.05 * math.sin(a), -0.24, 0.17), (0.12 * math.sin(a), -0.34, 0.2 + 0.04 * math.cos(a)),
                                   (0.16 * math.sin(a), -0.42, 0.18)], lambda t: 0.018 * (1 - t * 0.7), 'leaf', parent='head', seg=4, sway=24)
    crawl = {'body': cyc(1.4, 8, lambda p: ((0, 0, 0), (0, 0, 0), (1.0 - 0.06 * sn(p), 1.0 + 0.12 * sn(p), 1.0 - 0.06 * sn(p))))}
    feed = {'head': K((0, (0, 0, 0)), (0.25, (-30, 0, 0)), (0.4, (20, 0, 0)), (0.7, (0, 0, 0)))}
    return b.finish(idle=2.0, walk=1.4, bob=0.0, swing=0, lift=0, attack=feed, attack_len=0.7, die='collapse', drop=0.05,
                    die_len=0.8, walk_extra=crawl)


ACTORS_CARBON = {'ch_cricket': cricket, 'ch_snorg': snorg, 'ch_snorg_leader': snorg_leader, 'ch_slorn': slorn, 'ch_slorn_red': slorn_red, 'ch_larva': larva}
