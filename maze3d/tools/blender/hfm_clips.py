"""hfm_clips.py - the High Fashion Monoids' clips (adopt_hfm.py rigs them and calls write). One set for all four looks:
they share a skeleton (Mixamo's bone names, no fingers). Keys are about the model's axes (it faces -Y, +X its left, Z
up) and each is relative to its parent's pose: about X, + swings a hanging limb back and bends an upright bone forward
(a bone pointing forward, its tip down); about Y, + rolls the left side down (a left limb in toward the middle, a right
one out); about Z, + turns it to its own left. Locations are in the model's units (it is 1.0 tall).

Too cool to do anything (Eric, 7 Dec), and they show it:
idle: contrapposto, a hand on its hip, the other hanging off a limp wrist, chin up, the disc cocked; every so often it
  lifts the free hand to look at its claws.  walk: the catwalk strut, each foot set down in front of the other, the
  hips swinging and the shoulders against them, the arms loose, the head level.  run: leaning into it, the free arm
  pumping, the other hand up on the brim of the disc to hold it on.  attack: the glare: it turns a shoulder, tips the
  disc's front lamp down at you and flicks its fingers as the lamp fires (0.5 s, the def's windup).  startle: an
  affronted gasp, both hands to its chest.  hurt: a flinch.  die: the swoon: a hand to its brow, the knees go, and it
  falls back full length.
Poses held (a mannequin's, a lounge's): pose_hip (the idle's), pose_brim (a hand on the brim, its ankles crossed),
pose_strut (mid-stride on the catwalk)."""
import math

Z3 = (0, 0, 0)


def sn(p):
    return math.sin(p * 2 * math.pi)


def cs(p):
    return math.cos(p * 2 * math.pi)


def bump(p, at, w):
    """A smooth hump at `at` (0..1, wrapping), `w` wide each side."""
    d = (p - at + 0.5) % 1.0 - 0.5
    return max(0.0, 1.0 - (d / w) ** 2) ** 2 if abs(d) < w else 0.0


def cyc(L, n, fn):
    out = []
    for i in range(n + 1):
        v = fn(i / n)
        out.append((L * i / n,) + (v if isinstance(v[0], tuple) else (v,)))
    return out


def mirror(r):
    """A left side's rotation for the right side."""
    return (r[0], -r[1], -r[2])


def held(L, pose):
    """A pose held still for a clip of L seconds: {bone: rotation or (rotation, location)}."""
    out = {}
    for b, v in pose.items():
        k = v if isinstance(v[0], tuple) else (v,)
        out[b] = [(0,) + k, (L,) + k]
    return out


# ---------------------------------------------------------------- poses
HIP = {                                                      # contrapposto, weight on the right leg, left hand on hip
    'Hips': ((0, 4, -6), (-0.012, 0, 0)), 'Spine': (0, -3, 0), 'Spine1': (0, -3, 0), 'Spine2': (-4, 0, 2),
    'Neck': (-6, 0, 0), 'Head': (0, 8, 0),
    'LeftUpLeg': (-10, 6, 0), 'LeftLeg': (16, 0, 0), 'LeftFoot': (8, 0, 0), 'RightUpLeg': (0, -4, 0),
    'LeftArm': (12, -38, 0), 'LeftForeArm': (0, 90, 0), 'LeftHand': (0, 20, 0),
    'RightArm': (-6, 4, 0), 'RightForeArm': (-25, 0, 0), 'RightHand': (35, 0, 0),
}
BRIM = {                                                     # a hand up on the brim, ankles crossed, the other hand on its hip
    'Hips': ((0, -3, 8), (0.008, 0, 0)), 'Spine2': (-5, 0, -4), 'Neck': (-4, 0, 0), 'Head': (4, -10, 0),
    'LeftUpLeg': (-4, 9, 0), 'LeftLeg': (6, 0, 0), 'LeftFoot': (10, 0, 0), 'RightUpLeg': (2, 3, 0),
    'LeftArm': (-10, -70, 0), 'LeftForeArm': (0, -100, 0), 'LeftHand': (0, 40, 0),
    'RightArm': (12, 38, 0), 'RightForeArm': (0, -90, 0), 'RightHand': (0, -20, 0),
}


def strut(p, k=1.0):
    """The catwalk at phase p (0: the left foot set down in front): {bone: rotation or (rotation, location)}."""
    q = (p + 0.5) % 1.0
    out = {
        'Hips': ((0, -7 * sn(p) * k, 9 * sn(p) * k), (0.012 * sn(p) * k, 0, -0.006 * cs(2 * p) * k)),
        'Spine': (0, 4 * sn(p) * k, 0), 'Spine1': (-2, 0, 0), 'Spine2': (-5, 0, -12 * sn(p) * k),
        'Neck': (-6, 3 * sn(p) * k, 0), 'Head': (0, 0, 3 * sn(p) * k),
    }
    for side, ph, s in (('Left', p, 1), ('Right', q, -1)):
        thigh = -4 - 18 * cs(ph) * k
        knee = 6 + 42 * max(0.0, sn(ph - 0.5)) * k
        foot = 24 * bump(ph, 0.45, 0.12) * k + 10 * bump(ph, 0.75, 0.15) * k - 4 * bump(ph, 0.02, 0.08) * k
        out[side + 'UpLeg'] = (thigh, 7 * s, 0)
        out[side + 'Leg'] = (knee, 0, 0)
        out[side + 'Foot'] = (foot, 0, 0)
        out[side + 'Arm'] = (14 * cs(ph) * k, -8 * s, 0)
        out[side + 'ForeArm'] = (-10 - 8 * max(0.0, -cs(ph)) * k, 0, 0)
        out[side + 'Hand'] = (10 + 8 * sn(ph - 0.15) * k, 0, 0)
    return out


def from_pose(L, n, fn):
    """Keys of a clip from fn(p) -> a pose ({bone: rotation or (rotation, location)})."""
    names = fn(0.0).keys()
    out = {}
    for b in names:
        out[b] = cyc(L, n, lambda p, b=b: fn(p)[b] if isinstance(fn(p)[b][0], tuple) else (fn(p)[b],))
    return out


# ---------------------------------------------------------------- clips
def idle():
    L = 6.0
    d = held(L, HIP)
    d['Hips'] = cyc(L, 12, lambda p: ((0, 4 + 1.2 * sn(p), -6), (-0.012 - 0.003 * sn(p), 0, 0)))
    d['Head'] = [(0, (0, 8, 0)), (1.2, (0, 8, 14)), (2.2, (0, 8, 14)), (2.6, (8, 4, -4)), (4.0, (8, 4, -4)),
                 (4.6, (0, 8, -16)), (5.4, (0, 8, -16)), (L, (0, 8, 0))]
    d['Neck'] = [(0, (-6, 0, 0)), (2.4, (-6, 0, 0)), (2.7, (8, 0, 0)), (3.9, (8, 0, 0)), (4.3, (-6, 0, 0)), (L, (-6, 0, 0))]
    look = [(0, HIP['RightArm']), (2.3, HIP['RightArm']), (2.7, (-28, 10, 0)), (3.9, (-28, 10, 0)), (4.4, HIP['RightArm']), (L, HIP['RightArm'])]
    d['RightArm'] = look
    d['RightForeArm'] = [(0, HIP['RightForeArm']), (2.3, HIP['RightForeArm']), (2.7, (-95, -20, 30)), (3.3, (-95, -20, -10)),
                         (3.9, (-95, -20, 25)), (4.4, HIP['RightForeArm']), (L, HIP['RightForeArm'])]
    d['RightHand'] = [(0, HIP['RightHand']), (2.3, HIP['RightHand']), (2.7, (-30, 0, 0)), (3.9, (-30, 0, 0)), (4.4, HIP['RightHand']), (L, HIP['RightHand'])]
    return L, d


def walk():
    L = 1.1
    return L, from_pose(L, 22, lambda p: strut(p))


def run():
    L = 0.62

    def pose(p):
        q = (p + 0.5) % 1.0
        out = {'Hips': ((8, -4 * sn(p), 6 * sn(p)), (0.008 * sn(p), 0, -0.012 * cs(2 * p))),
               'Spine': (10, 0, 0), 'Spine1': (5, 0, 0), 'Spine2': (0, 0, -8 * sn(p)), 'Neck': (-18, 0, 0), 'Head': (-6, 0, 0),
               'LeftArm': BRIM['LeftArm'], 'LeftForeArm': BRIM['LeftForeArm'], 'LeftHand': BRIM['LeftHand'],
               'RightArm': (-35 * cs(q), 12, 0), 'RightForeArm': (-75, 0, 0), 'RightHand': (10, 0, 0)}
        for side, ph, s in (('Left', p, 1), ('Right', q, -1)):
            out[side + 'UpLeg'] = (-8 - 32 * cs(ph), 4 * s, 0)
            out[side + 'Leg'] = (14 + 70 * max(0.0, sn(ph - 0.5)), 0, 0)
            out[side + 'Foot'] = (30 * bump(ph, 0.42, 0.14) + 10 * bump(ph, 0.75, 0.15), 0, 0)
        return out
    return L, from_pose(L, 16, pose)


def attack():
    L = 1.0
    d = {
        'Hips': [(0, Z3), (0.3, (0, 0, -12)), (0.75, (0, 0, -12)), (L, Z3)],
        'Spine2': [(0, Z3), (0.3, (-6, 0, 0)), (0.5, (-6, 0, 0)), (0.56, (-10, 0, 0)), (L, Z3)],
        'Neck': [(0, Z3), (0.35, (18, 0, 0)), (0.5, (18, 0, 0)), (0.56, (8, 0, 0)), (0.8, (10, 0, 0)), (L, Z3)],
        'Head': [(0, Z3), (0.35, (10, 0, 8)), (0.5, (12, 0, 8)), (0.56, (2, 0, 8)), (L, Z3)],
        'RightArm': [(0, Z3), (0.35, (-30, 30, 0)), (0.6, (-30, 30, 0)), (L, Z3)],
        'RightForeArm': [(0, Z3), (0.35, (-80, 0, 0)), (0.47, (-85, 0, 0)), (0.52, (-70, 0, -35)), (0.7, (-70, 0, -35)), (L, Z3)],
        'RightHand': [(0, Z3), (0.35, (-20, 0, 0)), (0.47, (-30, 0, 0)), (0.52, (25, 0, -30)), (0.7, (25, 0, -30)), (L, Z3)],
        'LeftArm': [(0, Z3), (0.3, HIP['LeftArm']), (0.8, HIP['LeftArm']), (L, Z3)],
        'LeftForeArm': [(0, Z3), (0.3, HIP['LeftForeArm']), (0.8, HIP['LeftForeArm']), (L, Z3)],
    }
    return L, d


def startle():
    L = 0.7
    up = {'Spine': (-10, 0, 0), 'Spine2': (-6, 0, 0), 'Neck': (-12, 0, 0), 'Head': (0, 6, 0),
          'LeftArm': (-35, -10, 0), 'LeftForeArm': (-105, 20, 0), 'RightArm': (-35, 10, 0), 'RightForeArm': (-105, -20, 0),
          'LeftHand': (-20, 0, 0), 'RightHand': (-20, 0, 0)}
    return L, {b: [(0, Z3), (0.15, r), (0.45, r), (L, Z3)] for b, r in up.items()}


def hurt():
    L = 0.45
    k = {'Spine': (14, 0, 0), 'Spine2': (6, 0, 6), 'Neck': (10, 0, 0), 'Head': (0, -12, 0),
         'LeftArm': (-15, -12, 0), 'RightArm': (10, 12, 0), 'LeftForeArm': (-30, 0, 0)}
    return L, {b: [(0, Z3), (0.08, r), (L, Z3)] for b, r in k.items()}


def die():
    """The swoon: a hand to its brow (0.4 s), the knees go (to 1.0 s), and it falls back full length (1.5 s)."""
    L = 1.8
    brow = {'LeftArm': (-120, -20, 0), 'LeftForeArm': (-60, 0, 0), 'Spine': (-12, 0, 0), 'Neck': (-14, 0, 0)}
    d = {
        'Hips': [(0, Z3, (0, 0, 0)), (0.4, Z3, (0, 0, 0)), (1.0, (-30, 0, 6), (0, 0.06, -0.24)), (1.5, (-88, 0, 10), (0, 0.22, -0.49)),
                 (L, (-88, 0, 10), (0, 0.22, -0.49))],
        'Spine': [(0, Z3), (0.4, brow['Spine']), (1.0, (-10, 0, 0)), (1.5, (-2, 0, 0)), (L, (-2, 0, 0))],
        'Neck': [(0, Z3), (0.4, brow['Neck']), (1.5, (-6, 0, 0)), (L, (-6, 0, 0))],
        'Head': [(0, Z3), (1.0, (0, 0, 10)), (1.5, (0, 0, 28)), (L, (0, 0, 28))],
        'LeftArm': [(0, Z3), (0.4, brow['LeftArm']), (1.0, brow['LeftArm']), (1.5, (-150, -30, 0)), (L, (-150, -30, 0))],
        'LeftForeArm': [(0, Z3), (0.4, brow['LeftForeArm']), (1.5, (-20, 0, 0)), (L, (-20, 0, 0))],
        'RightArm': [(0, Z3), (0.4, (-10, 10, 0)), (1.0, (-30, 40, 0)), (1.5, (-10, 70, 0)), (L, (-10, 70, 0))],
        'RightForeArm': [(0, Z3), (1.5, (-15, 0, 0)), (L, (-15, 0, 0))],
    }
    for side, s in (('Left', 1), ('Right', -1)):
        d[side + 'UpLeg'] = [(0, Z3), (0.4, Z3), (1.0, (-50, 3 * s, 0)), (1.5, (-10, -4 * s, 0)), (L, (-10, -4 * s, 0))]
        d[side + 'Leg'] = [(0, Z3), (0.4, Z3), (1.0, (100, 0, 0)), (1.5, (12, 0, 0)), (L, (12, 0, 0))]
        d[side + 'Foot'] = [(0, Z3), (1.0, (30, 0, 0)), (1.5, (20, 0, 0)), (L, (20, 0, 0))]
    return L, d


CLIPS = (('idle-loop', idle), ('walk-loop', walk), ('run-loop', run), ('attack', attack), ('startle', startle),
         ('hurt', hurt), ('die', die),
         ('pose_hip', lambda: (1.0, held(1.0, HIP))), ('pose_brim', lambda: (1.0, held(1.0, BRIM))),
         ('pose_strut', lambda: (1.0, held(1.0, strut(0.06)))))


def write(a):
    for name, make in CLIPS:
        L, keys = make()
        a.clip(name, L, keys)


FRONT3 = (1.6, -2.2, 1.1)
SIDE = (2.6, 0.0, 0.7)
SHOTS = [('idle-loop', 0.0, FRONT3), ('idle-loop', 3.3, FRONT3), ('walk-loop', 0.0, FRONT3), ('walk-loop', 0.275, FRONT3),
         ('walk-loop', 0.55, SIDE), ('run-loop', 0.15, FRONT3), ('run-loop', 0.46, SIDE), ('attack', 0.5, FRONT3),
         ('startle', 0.3, FRONT3), ('die', 1.0, SIDE), ('die', 1.8, FRONT3), ('pose_brim', 0.5, FRONT3)]
