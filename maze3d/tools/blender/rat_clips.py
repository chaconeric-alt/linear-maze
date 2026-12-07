"""rat_clips.py - the Mall Rat's clips (adopt_rat.py rigs it and calls write). Keys are in world axes (it faces -Y, +X
its left, Z up): about X, + pitches a forward-pointing bone nose-down, swings a hanging limb back and lifts a tail that
trails behind; about Z, + turns it to its left; about Y, + rolls its left side down. Locations in the source's units
(it is 1.0 long; the def scales it).

idle: sniffing, whiskers first: the head bobbing in quick little checks, the neck looking round, the tail never still.
walk: a scurrying gallop on all four (it runs at 10 m/s): hind legs driving together, forepaws reaching together, the
  back gathering and stretching; the tail whipping side to side, the whip running down it to the tip (Eric, 7 Dec).
grab: up on its hind legs (0.3 s), stooping over the thing with its forepaws open (0.48 s) and snatching it (0.56 s,
  when ActorSteal takes it), up again with it held to the mouth (0.82 s), and down on all four (1.15 s).
attack: the bite: head back and jaw open (to 0.12 s, the def's windup 0.15), the lunge and the snap.
startle: up on its haunches, a hiss.  hurt: a flinch.  die: it rolls onto its right side, paws curled, tail limp."""
import math

Z3 = (0, 0, 0)
SIDES = (('L', 1), ('R', -1))
TAIL = ['tail%d' % (k + 1) for k in range(6)]


def sn(p):
    return math.sin(p * 2 * math.pi)


def up(p):
    """0 on the ground, rising to 1 mid-swing: the half of the stride the foot is in the air."""
    return max(0.0, sn(p))


def cyc(L, n, fn):
    out = []
    for i in range(n + 1):
        v = fn(i / n)
        out.append((L * i / n,) + (v if isinstance(v[0], tuple) else (v,)))
    return out


def tail(L, n, sway, lift=0.0, lag=0.09, cycles=1, base=0.0):
    """Each bone a little later than the one before and swinging further: a wave that runs down to the tip."""
    return {b: cyc(L, n, lambda p, k=k: (base * (k == 0) + lift * sn(cycles * p - lag * k + 0.25),
                                         0, sway * (0.45 + 0.22 * k) * sn(cycles * p - lag * k)))
            for k, b in enumerate(TAIL)}


def idle():
    L = 2.0
    d = tail(L, 16, 7, 3, 0.12)
    d.update({
        'spine': cyc(L, 16, lambda p: (1.5 * sn(p * 4), 0, 0)),                               # breathing
        'neck': cyc(L, 16, lambda p: (3 * sn(p + 0.3), 0, 12 * sn(p))),                         # looking round
        'head': cyc(L, 32, lambda p: (4 * sn(p * 10) * (sn(p * 2) > 0) + 3 * sn(p), 0, 4 * sn(p + 0.2))),   # sniffing
        'jaw': cyc(L, 32, lambda p: (-2 - 2 * max(0.0, sn(p * 12)), 0, 0)),
        'paw_L': cyc(L, 8, lambda p: (-6 * up(p * 2 + 0.1), 0, 0)),                            # a forepaw kneading
    })
    return L, d


def walk():
    """Two strides of the gallop to one whip of the tail: hind pair at 0 and 0.05, fore pair at 0.5 and 0.55."""
    L = 0.8
    n = 24
    d = tail(L, n, 26, 6, 0.11, cycles=1, base=-4)
    for side, s in SIDES:
        h = 0.0 if side == 'L' else 0.05
        f = h + 0.5
        d['thigh_' + side] = cyc(L, n, lambda p, h=h: (34 * sn(2 * p + h + 0.25) - 8 * up(2 * p + h), 0, 0))
        d['shin_' + side] = cyc(L, n, lambda p, h=h: (36 * up(2 * p + h), 0, 0))
        d['foot_' + side] = cyc(L, n, lambda p, h=h: (-34 * up(2 * p + h) - 24 * max(0.0, sn(2 * p + h + 0.25)), 0, 0))   # (toes off the floor as the leg drives back)
        d['arm_' + side] = cyc(L, n, lambda p, f=f: (36 * sn(2 * p + f + 0.25), 0, 0))
        d['fore_' + side] = cyc(L, n, lambda p, f=f: (-38 * up(2 * p + f), 0, 0))
        d['paw_' + side] = cyc(L, n, lambda p, f=f: (30 * up(2 * p + f), 0, 0))
    d['hips'] = cyc(L, n, lambda p: ((5 * sn(2 * p + 0.1), 0, 0), (0, 0, 0.018 * up(4 * p + 0.75) - 0.006)))
    d['spine'] = cyc(L, n, lambda p: (-10 * sn(2 * p + 0.15), 0, 0))                          # gather and stretch
    d['neck'] = cyc(L, n, lambda p: (10 * sn(2 * p + 0.15), 0, 3 * sn(p)))                    # the head kept level
    d['head'] = cyc(L, n, lambda p: (4 * sn(2 * p + 0.2), 0, 0))
    return L, d


def rear(t0, t1, hold_to, back, extra=None):
    """Up on the hind legs from t0 to t1, held to hold_to, down again by back: the body pitched up about the haunch,
    the hind legs and the tail turned back down to the floor."""
    P = 58
    k = lambda r, r2=Z3: [(0, Z3), (t0, Z3), (t1, r), (hold_to, r2 if r2 != Z3 else r), (back, Z3)]
    d = {
        'hips': [(0, Z3, Z3), (t0, Z3, Z3), (t1, (-P, 0, 0), (0, 0.02, -0.06)), (hold_to, (-P, 0, 0), (0, 0.02, -0.06)), (back, Z3, Z3)],
        'tail1': k((P + 2, 0, 0)), 'tail2': k((-6, 0, 10)), 'tail3': k((-4, 0, -12)),
    }
    for side, s in SIDES:
        d['thigh_' + side] = k((P + 12, 0, 0))
        d['shin_' + side] = k((-26, 0, 0))
        d['foot_' + side] = k((14, 0, 0))
    d.update(extra or {})
    return d


def grab():
    L = 1.15
    d = rear(0.05, 0.3, 0.85, L, {
        'spine': [(0, Z3), (0.3, (6, 0, 0)), (0.48, (62, 0, 0)), (0.6, (58, 0, 0)), (0.82, (4, 0, 0)), (L, Z3)],
        'neck': [(0, Z3), (0.3, (16, 0, 0)), (0.48, (2, 0, 0)), (0.6, (0, 0, 0)), (0.82, (24, 0, 0)), (L, Z3)],
        'head': [(0, Z3), (0.3, (20, 0, 0)), (0.48, (12, 0, 0)), (0.6, (10, 0, 0)), (0.82, (30, 0, 0)), (L, Z3)],
        'jaw': [(0, Z3), (0.5, (-6, 0, 0)), (0.66, (-20, 0, 0)), (0.82, (-3, 0, 0)), (L, Z3)],
    })
    for side, s in SIDES:                            # up, then down over the thing, paws open, snatch, up to the mouth
        d['arm_' + side] = [(0, Z3), (0.3, (-34, 0, 0)), (0.48, (10, 0, -s * 6)), (0.6, (12, 0, -s * 10)), (0.82, (-14, 0, -s * 14)), (L, Z3)]
        d['fore_' + side] = [(0, Z3), (0.3, (10, 0, 0)), (0.48, (14, 0, 0)), (0.6, (4, 0, 0)), (0.82, (-62, 0, 0)), (L, Z3)]
        d['paw_' + side] = [(0, Z3), (0.3, (-10, 0, 0)), (0.48, (-30, s * 12, 0)), (0.56, (30, -s * 20, 0)), (0.82, (40, -s * 20, 0)), (L, Z3)]
    d.update({b: k for b, k in tail(L, 11, 12, 0, 0.1).items() if b in TAIL[3:]})      # (the root stays on the floor)
    return L, d


def bite():
    """Head drawn back and the jaw wide (to 0.12 s), the lunge and the snap (0.17 s), back (0.5 s)."""
    return 0.5, {
        'hips': [(0, Z3, Z3), (0.12, (-3, 0, 0), (0, 0.03, 0.0)), (0.18, (4, 0, 0), (0, -0.07, -0.01)), (0.5, Z3, Z3)],
        'spine': [(0, Z3), (0.12, (-8, 0, 0)), (0.18, (8, 0, 0)), (0.5, Z3)],
        'neck': [(0, Z3), (0.12, (-18, 0, 0)), (0.18, (14, 0, 0)), (0.3, (8, 0, 0)), (0.5, Z3)],
        'head': [(0, Z3), (0.12, (-16, 0, 0)), (0.18, (10, 0, 5)), (0.3, (6, 0, -6)), (0.5, Z3)],
        'jaw': [(0, Z3), (0.12, (-34, 0, 0)), (0.17, (2, 0, 0)), (0.3, (-6, 0, 0)), (0.5, Z3)],
        'arm_L': [(0, Z3), (0.12, (-14, 0, 0)), (0.18, (-30, 0, 0)), (0.5, Z3)],
        'arm_R': [(0, Z3), (0.12, (-14, 0, 0)), (0.18, (-30, 0, 0)), (0.5, Z3)],
        'tail1': [(0, Z3), (0.12, (8, 0, 14)), (0.18, (4, 0, -16)), (0.5, Z3)],
        'tail2': [(0, Z3), (0.18, (0, 0, 18)), (0.35, (0, 0, -12)), (0.5, Z3)],
    }


def startle():
    """Up on its haunches, jaw wide, hissing at whatever it heard; down again."""
    L = 0.9
    d = rear(0.0, 0.2, 0.65, L, {
        'neck': [(0, Z3), (0.2, (10, 0, 0)), (0.65, (6, 0, 0)), (L, Z3)],
        'head': [(0, Z3), (0.2, (8, 0, 0)), (0.65, (12, 0, 0)), (L, Z3)],
        'jaw': [(0, Z3), (0.2, (-30, 0, 0)), (0.65, (-26, 0, 0)), (L, Z3)],
        'arm_L': [(0, Z3), (0.2, (-40, 0, 10)), (0.65, (-40, 0, 10)), (L, Z3)],
        'arm_R': [(0, Z3), (0.2, (-40, 0, -10)), (0.65, (-40, 0, -10)), (L, Z3)],
    })
    return L, d


def hurt():
    return 0.3, {
        'hips': [(0, Z3, Z3), (0.08, (-5, 0, 6), (0, 0.02, 0)), (0.3, Z3, Z3)],
        'neck': [(0, Z3), (0.08, (-14, 0, -10)), (0.3, Z3)],
        'head': [(0, Z3), (0.08, (-10, 8, 0)), (0.3, Z3)],
        'jaw': [(0, Z3), (0.08, (-22, 0, 0)), (0.3, Z3)],
        'tail2': [(0, Z3), (0.08, (10, 0, 30)), (0.3, Z3)],
        'tail4': [(0, Z3), (0.1, (0, 0, -30)), (0.3, Z3)],
    }


def die():
    """Its legs go and it rolls onto its right side, paws curling, head lolling, tail limp."""
    L = 1.0
    d = {
        'hips': [(0, Z3, Z3), (0.3, (3, -14, 0), (0, 0, -0.03)), (0.75, (5, -84, 0), (0, 0, -0.04)), (L, (5, -88, 0), (0, 0, -0.04))],
        'neck': [(0, Z3), (0.75, (12, 0, -18)), (L, (14, 0, -20))],
        'head': [(0, Z3), (0.75, (14, 0, -8)), (L, (16, 0, -10))],
        'jaw': [(0, Z3), (0.6, (-16, 0, 0)), (L, (-14, 0, 0))],
        'tail1': [(0, Z3), (0.75, (-10, 0, 12)), (L, (-12, 0, 14))],
        'tail2': [(0, Z3), (0.75, (-6, 0, 10)), (L, (-8, 0, 12))],
        'tail3': [(0, Z3), (0.75, (-4, 0, 8)), (L, (-6, 0, 8))],
    }
    for side, s in SIDES:
        d['thigh_' + side] = [(0, Z3), (0.75, (-30, 0, 0)), (L, (-34, 0, 0))]
        d['shin_' + side] = [(0, Z3), (0.75, (34, 0, 0)), (L, (38, 0, 0))]
        d['arm_' + side] = [(0, Z3), (0.75, (-24, 0, 0)), (L, (-28, 0, 0))]
        d['fore_' + side] = [(0, Z3), (0.75, (-40, 0, 0)), (L, (-44, 0, 0))]
        d['paw_' + side] = [(0, Z3), (0.75, (40, 0, 0)), (L, (46, 0, 0))]
    return L, d


SIDE = (1.5, -0.25, 0.35)
SHOTS = [('idle-loop', 0.5, (1.1, -1.0, 0.6)), ('walk-loop', 0.0, SIDE), ('walk-loop', 0.1, SIDE), ('walk-loop', 0.2, SIDE),
         ('walk-loop', 0.3, SIDE), ('walk-loop', 0.2, (0.2, 1.6, 1.2)), ('walk-loop', 0.6, (0.2, 1.6, 1.2)),
         ('grab', 0.3, SIDE), ('grab', 0.5, (1.1, -1.1, 0.5)), ('grab', 0.56, SIDE), ('grab', 0.82, SIDE), ('attack', 0.12, SIDE),
         ('attack', 0.18, SIDE), ('startle', 0.4, (1.1, -1.1, 0.5)), ('hurt', 0.08, (1.1, -1.0, 0.6)),
         ('die', 1.0, (1.1, -1.0, 0.9))]


def write(a):
    for name, make in (('idle-loop', idle), ('walk-loop', walk), ('grab', grab), ('attack', bite), ('startle', startle),
                       ('hurt', hurt), ('die', die)):
        L, keys = make()
        a.clip(name, L, keys)
