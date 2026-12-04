"""actors_carbon2.py - the Carbon House's soldiers and machines (the spec, project doc claude/carbon-house-spec.md,
4 Dec): the Alpha Soldier in its three bodies (the Rifleman whole, the Brawler with one arm, the Crawler with no legs)
and the Arachno Sentry, Light and Heavy. Code-built and rigged like the rest (actors2.Build); all face Blender's front
view (-Y), sizes in metres, the high-tech palette's materials. Each has a "dormant" clip (slumped, or folded in its
cradle) and a "startle" (jolting up, unfolding), which the engine plays as it wakes."""
import math
from actors import cyc, sn
from actors2 import Build, K


# ---------------------------------------------------------------- the Alpha Soldier
def _alpha_torso(b, z=1.0, prone=False):
    """Preserved grey flesh over a stainless frame, burned fatigues, the chest torn open on its glowing fuel cell."""
    m = b.on('body')
    if prone:                                       # the Crawler: the torso lies along the floor, head forward
        m.ball(0.22, at=(0, 0.05, z), mat='canvas', seg=10, scale=(1.0, 1.6, 0.7))
        m.ball(0.12, at=(0, -0.22, z + 0.05), mat='glow_amber', seg=8)
        for k in range(4):
            m.tube([(-0.2, -0.25 + k * 0.12, z + 0.12), (0, -0.25 + k * 0.12, z + 0.18), (0.2, -0.25 + k * 0.12, z + 0.12)], 0.015, mat='chrome', seg=4)
        m.tube([(0, 0.35, z - 0.05), (0.1, 0.55, z - 0.15), (-0.05, 0.75, z - 0.2)], 0.03, mat='hull_dark', seg=4)       # what is left behind it
        m.tube([(0.08, 0.35, z - 0.05), (0.2, 0.6, z - 0.18)], 0.02, mat='copper', seg=4)
        return
    m.box((0.36, 0.22, 0.22), at=(0, 0, z + 0.05), mat='canvas', bevel=0.06)                        # the hips
    m.ball(0.2, at=(0, 0, z + 0.25), mat='flesh_pale', seg=8, scale=(1.0, 0.7, 0.9))                 # the belly, bare
    m.ball(0.27, at=(0, 0.02, z + 0.55), mat='canvas', seg=10, scale=(1.0, 0.62, 1.0))               # the chest, flat
    m.ball(0.12, at=(0, -0.12, z + 0.5), mat='glow_amber', seg=8)                                  # the fuel cell
    for k in range(4):                                                                              # the ribs over it
        zz = z + 0.35 + k * 0.08
        m.tube([(-0.2, -0.12, zz), (-0.1, -0.24, zz + 0.02), (0.1, -0.24, zz + 0.02), (0.2, -0.12, zz)], 0.016, mat='chrome', seg=4)
    m.box((0.5, 0.2, 0.1), at=(0, 0.02, z + 0.74), mat='hull_dark', bevel=0.03)                     # the shoulder yoke
    for s in (-1, 1):
        m.tube([(s * 0.08, -0.2, z + 0.4), (s * 0.14, -0.28, z + 0.2), (s * 0.1, -0.3, z + 0.05)], 0.012, mat='copper' if s > 0 else 'hull_dark', seg=4)
        m.box((0.06, 0.004, 0.09), at=(s * 0.12, -0.25, z + 0.28), rot=(0, 0, s * 20), mat='copper')  # a circuit card, hanging


def _alpha_head(b, z=1.85, y=0.0):
    m = b.on('head')
    m.ball(0.13, at=(0, y - 0.02, z), mat='flesh_pale', seg=10, scale=(0.9, 1.0, 1.15))
    m.ball(0.11, at=(0.03, y - 0.06, z + 0.01), mat='chrome', seg=8, scale=(0.9, 1.0, 1.1))         # the steel skull, half bare
    m.ball(0.025, at=(0.05, y - 0.15, z + 0.03), mat='eye_red', seg=6)
    m.ball(0.02, at=(-0.05, y - 0.14, z + 0.03), mat='eye_red', seg=6)
    m.box((0.12, 0.06, 0.05), at=(0, y - 0.11, z - 0.08), mat='chrome', bevel=0.01)                 # the jaw
    m.cyl(0.05, 0.12, at=(0, y, z - 0.16), mat='chrome', seg=6)


def _alpha_arm(b, s, z, name, mats=('flesh_pale', 'chrome'), phase=0.0):
    b.leg(name, (s * 0.26, 0.0, z + 0.7), (s * 0.32, 0.02, z + 0.35), (s * 0.3, -0.12, z + 0.05), r=(0.055, 0.045), mats=mats,
          joint='chrome', kind='under', phase=phase, parent='body')


def _alpha_legs(b):
    for s in (-1, 1):
        n = 'leg_%s' % ('l' if s > 0 else 'r')
        b.leg(n, (s * 0.12, 0.0, 0.95), (s * 0.14, -0.06, 0.5), (s * 0.14, 0.02, 0.0), r=(0.07, 0.055),
              mats=('canvas', 'flesh_pale' if s > 0 else 'chrome'), joint='chrome', kind='under', phase=0.0 if s > 0 else 0.5)


def _alpha_clips(attack, arms=('arm_l', 'arm_r')):
    slump = {'body': K((0, (28, 0, 6), (0, 0.05, -0.08)), (2, (28, 0, 6), (0, 0.05, -0.08))), 'head': K((0, (40, 0, 10)), (2, (42, 0, 10)))}
    for a in arms:                                  # the arms hang
        slump[a + '_a'] = K((0, (15, 0, 0)), (2, (15, 0, 0)))
    jolt = {'body': K((0, (28, 0, 6), (0, 0.05, -0.08)), (0.25, (-12, 0, -4), (0, 0, 0.04)), (0.6, (4, 0, 0), (0, 0, 0)), (1.1, (0, 0, 0), (0, 0, 0))),
            'head': K((0, (40, 0, 10)), (0.2, (-30, 0, 0)), (0.5, (10, 0, 12)), (1.1, (0, 0, 0)))}
    return dict(walk=1.1, swing=20, lift=22, attack=attack, die='collapse', drop=0.9, die_len=1.1, lean=6,
                idle_extra={'head': cyc(2.4, 8, lambda p: (4 * sn(p), 6 * sn(p * 0.5), 0))},
                more={'dormant-loop': (2.0, slump), 'startle': (1.1, jolt)})


def alpha():
    """The Rifleman: whole, half its face torn off to a steel skull, a sidearm in its right hand."""
    b = Build('ch_alpha')
    b.bone('body', (0, 0, 0.95), (0, 0, 1.75))
    b.bone('head', (0, 0, 1.75), (0, -0.05, 2.0), 'body')
    _alpha_torso(b)
    _alpha_head(b)
    _alpha_arm(b, 1, 1.0, 'arm_l', phase=0.5)
    _alpha_arm(b, -1, 1.0, 'arm_r', mats=('canvas', 'chrome'))
    m = b.on('arm_r_b')
    m.box((0.05, 0.22, 0.1), at=(-0.3, -0.24, 1.06), mat='hull_dark', bevel=0.01)                   # the sidearm
    _alpha_legs(b)
    aim = {'arm_r_a': K((0, (0, 0, 0)), (0.2, (-80, 0, 0)), (0.6, (-80, 0, 0)), (0.8, (0, 0, 0))),
           'body': K((0, (0, 0, 0), (0, 0, 0)), (0.3, (0, 0, 0), (0, 0.04, 0)), (0.8, (0, 0, 0), (0, 0, 0)))}
    return b.finish(attack_len=0.8, **_alpha_clips(aim))


def alpha_brawler():
    """The Brawler: one arm blown off at the shoulder, wires where it was; the other enough."""
    b = Build('ch_alpha_brawler')
    b.bone('body', (0, 0, 0.95), (0, 0, 1.75))
    b.bone('head', (0, 0, 1.75), (0, -0.05, 2.0), 'body')
    _alpha_torso(b)
    _alpha_head(b)
    _alpha_arm(b, 1, 1.0, 'arm_l', mats=('flesh_pale', 'chrome'))
    m = b.on('arm_l_b')
    m.ball(0.09, at=(0.3, -0.12, 1.03), mat='chrome', seg=8, scale=(1, 1, 0.8))                     # a steel fist
    m = b.on('body')
    for k in range(4):                                                                              # the stump
        m.tube([(-0.26, 0, 1.7), (-0.34 - k * 0.02, -0.03 + k * 0.02, 1.6 - k * 0.05)], 0.012, mat='copper' if k % 2 else 'hull_dark', seg=4)
    _alpha_legs(b)
    slam = {'arm_l_a': K((0, (0, 0, 0)), (0.3, (-150, 0, 0)), (0.45, (-30, 0, 0)), (0.8, (0, 0, 0))),
            'body': K((0, (0, 0, 0), (0, 0, 0)), (0.3, (-10, 0, 0), (0, 0.05, 0)), (0.45, (18, 0, 0), (0, -0.2, -0.05)), (0.8, (0, 0, 0), (0, 0, 0)))}
    return b.finish(attack_len=0.8, **_alpha_clips(slam, arms=('arm_l',)))


def alpha_crawler():
    """The Crawler: no legs, the torso on the floor, pulling itself along on its elbows toward an ankle."""
    b = Build('ch_alpha_crawler')
    b.bone('body', (0, 0.5, 0.3), (0, -0.3, 0.32))
    b.bone('head', (0, -0.35, 0.35), (0, -0.6, 0.45), 'body')
    _alpha_torso(b, z=0.3, prone=True)
    _alpha_head(b, z=0.45, y=-0.48)
    for s in (-1, 1):
        n = 'arm_%s' % ('l' if s > 0 else 'r')
        b.leg(n, (s * 0.2, -0.3, 0.38), (s * 0.4, -0.55, 0.3), (s * 0.3, -0.85, 0.0), r=(0.05, 0.04),
              mats=('flesh_pale', 'chrome'), joint='chrome', kind='under', phase=0.0 if s > 0 else 0.5)
    grab = {'arm_l_a': K((0, (0, 0, 0)), (0.25, (-50, 0, 0)), (0.4, (20, 0, 0)), (0.7, (0, 0, 0))),
            'arm_r_a': K((0, (0, 0, 0)), (0.3, (-50, 0, 0)), (0.45, (20, 0, 0)), (0.7, (0, 0, 0))),
            'head': K((0, (0, 0, 0)), (0.3, (-20, 0, 0)), (0.7, (0, 0, 0)))}
    lie = {'body': K((0, (0, 0, 0), (0, 0, -0.08)), (2, (0, 0, 0), (0, 0, -0.08))), 'head': K((0, (35, 0, 15)), (2, (36, 0, 15)))}
    lift = {'body': K((0, (0, 0, 0), (0, 0, -0.08)), (0.4, (-10, 0, 0), (0, 0, 0.05)), (1.0, (0, 0, 0), (0, 0, 0))),
            'head': K((0, (35, 0, 15)), (0.3, (-25, 0, 0)), (1.0, (0, 0, 0)))}
    return b.finish(walk=1.6, swing=30, lift=10, bob=0.02, attack=grab, attack_len=0.7, die='collapse', drop=0.15, die_len=0.9,
                    more={'dormant-loop': (2.0, lie), 'startle': (1.0, lift)})


# ---------------------------------------------------------------- the Arachno Sentry
def arachno(name='ch_arachno', heavy=False):
    """A man-sized four-legged gun robot, spider-like: an armoured hull in olive steel with hazard bands, a gun turret
    under its chin, two red eyes, four two-part legs. The Heavy is bigger in its def and carries bullet screens on its
    shoulders. Folded in its cradle it squats with its legs drawn in."""
    b = Build(name)
    Z = 1.0
    b.bone('body', (0, 0.4, Z), (0, -0.4, Z + 0.05))
    b.bone('turret', (0, -0.45, Z - 0.15), (0, -0.75, Z - 0.2), 'body')
    m = b.on('body')
    m.box((0.8, 0.95, 0.42), at=(0, 0, Z + 0.1), mat='canvas', bevel=0.1)                            # the hull
    m.box((0.82, 0.18, 0.43), at=(0, 0.2, Z + 0.1), mat='hazard', bevel=0.08)
    m.box((0.55, 0.5, 0.15), at=(0, 0.05, Z + 0.37), mat='hull_dark', bevel=0.05)                   # its back plate
    for s in (-1, 1):
        m.ball(0.05, at=(s * 0.15, -0.49, Z + 0.22), mat='eye_red', seg=6)
        for k in range(3):
            m.cyl(0.018, 0.02, at=(s * 0.3, -0.3 + k * 0.3, Z + 0.32), mat='rust', seg=6, smooth=False)    # rivets
        if heavy:                                                                                  # the bullet screens
            m.box((0.08, 0.6, 0.45), at=(s * 0.5, -0.12, Z + 0.45), rot=(0, s * -12, 0), mat='hull_dark', bevel=0.03)
            m.box((0.085, 0.6, 0.06), at=(s * 0.5, -0.12, Z + 0.6), rot=(0, s * -12, 0), mat='hazard')
    m = b.on('turret')
    m.ball(0.16, at=(0, -0.55, Z - 0.12), mat='hull_dark', seg=10, scale=(1.1, 1.0, 0.8))
    m.cyl(0.05, 0.42, at=(0, -0.82, Z - 0.15), rot=(90, 0, 0), mat='trim', seg=8)
    m.cyl(0.035, 0.05, at=(0, -1.04, Z - 0.15), rot=(90, 0, 0), mat='glow_amber', seg=8)
    if heavy:
        for s in (-1, 1):
            m.cyl(0.04, 0.36, at=(s * 0.1, -0.78, Z - 0.22), rot=(90, 0, 0), mat='trim', seg=8)
    for i, (sx, sy) in enumerate(((1, -0.35), (-1, -0.35), (1, 0.35), (-1, 0.35))):
        hip = (sx * 0.38, sy, Z)
        b.leg('leg%d' % (i + 1), hip, (sx * 0.85, sy * 1.5, Z + 0.35), (sx * 1.05, sy * 1.8, 0.0), r=(0.1, 0.05),
              mats=('canvas', 'hull_dark'), joint='trim', phase=(0, 0.5, 0.5, 0)[i], pad=0.08)
        m = b.on('leg%d_a' % (i + 1))
        m.cyl(0.105, 0.08, at=(sx * 0.62, sy * 1.25, Z + 0.18), rot=(0, sx * 56, 0), mat='hazard', seg=8)
    fold = {'body': K((0, (0, 0, 0), (0, 0, -0.55)), (2, (0, 0, 0), (0, 0, -0.55))), 'turret': K((0, (25, 0, 0)), (2, (25, 0, 0)))}
    unfold = {'body': K((0, (0, 0, 0), (0, 0, -0.55)), (0.5, (-6, 0, 0), (0, 0, -0.2)), (1.2, (0, 0, 0), (0, 0, 0))),
              'turret': K((0, (25, 0, 0)), (0.6, (-15, 0, 0)), (1.2, (0, 0, 0)))}
    for i in range(4):
        n = 'leg%d' % (i + 1)
        s = 1 if i % 2 == 0 else -1
        fold[n + '_a'] = K((0, (0, s * -25, 0)), (2, (0, s * -25, 0)))
        fold[n + '_b'] = K((0, (0, s * 40, 0)), (2, (0, s * 40, 0)))
        unfold[n + '_a'] = K((0, (0, s * -25, 0)), (1.2, (0, 0, 0)))
        unfold[n + '_b'] = K((0, (0, s * 40, 0)), (1.2, (0, 0, 0)))
    burst = {'turret': K((0, (0, 0, 0)), (0.05, (-6, 0, 0)), (0.12, (0, 0, 0)), (0.17, (-6, 0, 0)), (0.24, (0, 0, 0)), (0.5, (0, 0, 0))),
             'body': K((0, (0, 0, 0), (0, 0, 0)), (0.08, (-2, 0, 0), (0, 0.03, 0)), (0.5, (0, 0, 0), (0, 0, 0)))}
    return b.finish(idle=2.6, walk=0.9, bob=0.02, swing=22, lift=26, attack=burst, attack_len=0.5, die='collapse', drop=0.7,
                    die_len=1.2, more={'dormant-loop': (2.0, fold), 'startle': (1.2, unfold)})


def arachno_heavy():
    return arachno('ch_arachno_heavy', heavy=True)


ACTORS_CARBON2 = {'ch_alpha': alpha, 'ch_alpha_brawler': alpha_brawler, 'ch_alpha_crawler': alpha_crawler,
                  'ch_arachno': arachno, 'ch_arachno_heavy': arachno_heavy}
