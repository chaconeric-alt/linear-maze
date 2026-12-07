"""worm_clips.py - the Receipt Worm's clips (adopt_worm.py rigs it and calls write). Keys are in world axes (it faces
-Y, +X its left, Z up): about X, + pitches a bone pointing forward nose-down (a bone pointing back, tip up); about Z,
+ turns a bone pointing forward to its left and one pointing back to its right. The body bends by each bone turning on
the one before it, so a wave down the body is a bend at every joint, later the further back.

idle: lying with its head a little raised, swaying and tasting the air, the mouth breathing, a slow ripple.
walk: it slithers (Eric, 7 Dec): its body laid along a sideways wave that runs from the head to the tip, wider toward
  the tail, quick; it keeps its heading, the body following the path.
attack: it rears its front half up off the floor, mouth gaping (0.35 s), and strikes forward and down with the snap
  (0.45 s, the def's windup), and settles (0.9 s).
startle: rearing up, gaping; down again.  hurt: a kink.  die: it thrashes, then lies in a slack curve, head down."""
import math

Z3 = (0, 0, 0)
FRONT = ['neck1', 'neck2', 'neck3', 'head']           # out from the middle to the head
BACK = ['tail1', 'tail2', 'tail3', 'tail4', 'tail5']  # out from the middle to the tip
ALONG = {'head': 0.06, 'neck3': 0.17, 'neck2': 0.3, 'neck1': 0.43, 'tail1': 0.55, 'tail2': 0.67, 'tail3': 0.78,
         'tail4': 0.88, 'tail5': 0.96}                 # where each bone lies, 0 at the mouth, 1 at the tip
LIE = {'tail1': -8, 'tail2': -6, 'tail3': -1, 'tail4': -2}   # the tail laid down on the floor in every clip (degrees
                                                       # about X): the model holds it level, its tip 13 cm up
OPEN = (1.3, 1.3, 1.0)                                 # the mouth's ring of teeth spread
SHUT = (0.85, 0.85, 1.0)
ONE = (1.0, 1.0, 1.0)


def sn(p):
    return math.sin(p * 2 * math.pi)


def cyc(L, n, fn):
    out = []
    for i in range(n + 1):
        v = fn(i / n)
        out.append((L * i / n,) + (v if isinstance(v[0], tuple) else (v,)))
    return out


PARENT = {'neck1': 'body', 'neck2': 'neck1', 'neck3': 'neck2', 'head': 'neck3',
          'tail1': 'body', 'tail2': 'tail1', 'tail3': 'tail2', 'tail4': 'tail3', 'tail5': 'tail4'}
MID = 0.49                                             # where the root bone is


def wave(L, n, head_amp, tail_amp, waves=1.2, cycles=1, lift=None):
    """The body laid along a sideways wave, x = A(s) sin(2 pi (p - waves s)), A from head_amp at the mouth to tail_amp at
    the tip (metres), travelling back down it: each bone turned to the wave's slope where it lies (less its parent's
    turn: the turns add up down the chain), the root moved onto the wave, so the worm keeps its heading and its body
    follows the path. lift: {bone: degrees about X}."""
    def amp(s):
        return head_amp + (tail_amp - head_amp) * s

    def slope(s, p):                                  # dx/ds
        ph = cycles * p - waves * s
        return (tail_amp - head_amp) * sn(ph) - 2 * math.pi * waves * amp(s) * math.cos(ph * 2 * math.pi)

    def turn(s, p):                                    # each bone's turn in the world, about Z
        return -math.degrees(math.atan(slope(s, p)))

    def key(b, p):
        own = turn(ALONG.get(b, MID), p)
        par = PARENT.get(b)
        return own - (turn(ALONG.get(par, MID), p) if par else 0.0)

    out = {'body': cyc(L, n, lambda p: ((0, 0, turn(MID, p)), (amp(MID) * sn(cycles * p - waves * MID), 0, 0)))}
    for b in ALONG:
        x = (lift or {}).get(b, 0.0)
        out[b] = cyc(L, n, lambda p, b=b, x=x: (x, 0, key(b, p)))
    return out


def idle():
    L = 2.4
    d = wave(L, 16, 0.006, 0.02, 0.8, lift={'neck2': -6, 'neck3': -8, 'head': 10})
    d['head'] = cyc(L, 24, lambda p: (10 + 4 * sn(p * 3), 0, 9 * sn(p + 0.1)))          # tasting the air
    d['mouth'] = cyc(L, 12, lambda p: (Z3, None, tuple([1.0 + 0.08 * max(0.0, sn(p * 2))] * 2 + [1.0])))
    return L, d


def walk():
    L = 0.6
    return L, wave(L, 18, 0.045, 0.11, 1.2)


def rear_keys(t_up, t_hit, L, strike):
    """The front half up off the floor by t_up (the head turned down again to face ahead), then struck forward and down
    by t_hit if strike, and settled by L."""
    up = {'neck1': (-18, 0, 0), 'neck2': (-30, 0, 0), 'neck3': (-24, 0, 0), 'head': (44, 0, 0)}
    hit = {'neck1': (-6, 0, 0), 'neck2': (-4, 0, 0), 'neck3': (14, 0, 0), 'head': (20, 0, 0)}
    d = {}
    for b in FRONT:
        ks = [(0, Z3), (t_up, up[b])]
        if strike:
            ks.append((t_hit, hit[b]))
        else:
            ks.append((t_hit, up[b]))
        ks.append((L, Z3))
        d[b] = ks
    coil = {'tail1': 22, 'tail2': -26, 'tail3': 20}         # the back half drawn into an S behind it
    for b, z in coil.items():
        d[b] = [(0, Z3), (t_up, (0, 0, z)), (t_hit, (0, 0, z * (0.4 if strike else 1.0))), (L, Z3)]
    return d


def attack():
    L = 0.9
    d = rear_keys(0.35, 0.47, L, True)
    d['body'] = [(0, Z3, Z3), (0.35, Z3, (0, 0.04, 0)), (0.47, Z3, (0, -0.14, 0)), (L, Z3, Z3)]
    d['mouth'] = [(0, Z3, None, ONE), (0.3, Z3, None, OPEN), (0.42, Z3, None, OPEN), (0.47, Z3, None, SHUT), (0.6, Z3, None, ONE), (L, Z3, None, ONE)]
    return L, d


def startle():
    L = 0.8
    d = rear_keys(0.2, 0.55, L, False)
    d['mouth'] = [(0, Z3, None, ONE), (0.2, Z3, None, OPEN), (0.55, Z3, None, OPEN), (L, Z3, None, ONE)]
    return L, d


def hurt():
    return 0.3, {
        'neck2': [(0, Z3), (0.08, (-10, 0, 18)), (0.3, Z3)],
        'neck3': [(0, Z3), (0.08, (-8, 0, -14)), (0.3, Z3)],
        'tail2': [(0, Z3), (0.1, (0, 0, 24)), (0.3, Z3)],
        'mouth': [(0, Z3, None, ONE), (0.08, Z3, None, OPEN), (0.3, Z3, None, ONE)],
    }


def die():
    """Thrashing to 0.6 s (the wave fast and wide), then a slack curve, head down on the floor, mouth half open."""
    L = 1.3
    th = wave(0.6, 12, 0.06, 0.12, 1.0, cycles=2)
    d = {}
    for b in list(ALONG) + ['body']:
        ks = th[b]
        end = (0, 0, (-1 if b in FRONT else 1) * 14) if b != 'body' else Z3
        d[b] = ks[:-1] + [(1.0, end) + ((Z3,) if b == 'body' else ()), (L, end) + ((Z3,) if b == 'body' else ())]
    d['head'] = [(0, Z3), (0.6, (-20, 0, 10)), (1.0, (18, 0, -12)), (L, (20, 0, -12))]
    d['mouth'] = [(0, Z3, None, ONE), (0.3, Z3, None, OPEN), (1.0, Z3, None, (1.12, 1.12, 1.0)), (L, Z3, None, (1.12, 1.12, 1.0))]
    return L, d


SIDE = (1.4, -0.2, 0.45)
ABOVE = (0.25, 0.1, 1.6)
SHOTS = [('idle-loop', 0.6, (0.9, -0.9, 0.5)), ('walk-loop', 0.0, ABOVE), ('walk-loop', 0.15, ABOVE), ('walk-loop', 0.3, ABOVE),
         ('walk-loop', 0.45, ABOVE), ('attack', 0.35, SIDE), ('attack', 0.35, (0.6, -1.2, 0.4)), ('attack', 0.47, SIDE),
         ('startle', 0.4, (0.9, -0.9, 0.5)), ('hurt', 0.08, (0.9, -0.9, 0.5)), ('die', 0.3, ABOVE), ('die', 1.3, (0.9, -0.9, 0.7))]


def lie(L, keys):
    """The tail laid on the floor (LIE) under whatever the clip does with it."""
    for b, x in LIE.items():
        ks = keys.get(b) or [(0, Z3), (L, Z3)]
        keys[b] = [(k[0], (k[1][0] + x, k[1][1], k[1][2])) + tuple(k[2:]) for k in ks]
    return keys


def write(a):
    for name, make in (('idle-loop', idle), ('walk-loop', walk), ('attack', attack), ('startle', startle), ('hurt', hurt),
                       ('die', die)):
        L, keys = make()
        a.clip(name, L, lie(L, keys))
