"""snorg_clips.py - the Snorg's clips (adopt_snorg.py rigs it and calls write). Keys are in world axes (the model faces
-Y, +X its left, Z up): about X, + pitches a thing nose-down and swings a hanging limb back; about Z, + turns it to its
left; about Y, + rolls its left side down. Locations in the source's units (it is 0.58 tall; the def scales it).

idle: panting, the jaw working, the head sniffing round, the tail never still.
walk: a bounding gallop (it runs at 9 m/s): the hind legs drive together, the forelegs reach and land together, the
  back gathers and stretches, the head held level, the tail streaming.
attack: the bite, its own windup 0.25 s: head back, jaws wide, then the lunge and the snap.
swipe: the claw (the def's second melee attack, windup 0.15): the right foreleg up and raked down across.
pounce: crouched, hind legs cocked (the windup, 0.3 s), then thrown off them, forelegs and jaws reaching, held in the air.
startle: rearing back to howl.  hurt: a flinch.  die: it rolls onto its side, legs folding."""
import math

Z3 = (0, 0, 0)
LEGS = (('L', 1), ('R', -1))


def sn(p):
    return math.sin(p * 2 * math.pi)


def cs(p):
    return math.cos(p * 2 * math.pi)


def up(p):
    """0 on the ground, rising to 1 mid-swing: the half of the stride the foot is in the air."""
    return max(0.0, sn(p))


def cyc(L, n, fn):
    out = []
    for i in range(n + 1):
        v = fn(i / n)
        out.append((L * i / n,) + (v if isinstance(v[0], tuple) else (v,)))
    return out


def tail(L, n, lift, sway, lag=0.08, base=0.0):
    """The tail: each bone a little later than the one before, up and down (lift) and side to side (sway)."""
    return {'Tail%d' % (k + 1): cyc(L, n, lambda p, k=k: (base * (k == 0) + lift * sn(p - lag * k), 0, sway * (0.6 + 0.3 * k) * sn(p - lag * k + 0.25)))
            for k in range(4)}


def idle():
    L = 2.4
    d = tail(L, 12, 3, 9, 0.1)
    d.update({
        'Spine01': cyc(L, 24, lambda p: (1.5 * sn(p * 4), 0, 0)),                    # panting
        'Spine02': cyc(L, 24, lambda p: (2.0 * sn(p * 4 + 0.1), 0, 0)),
        'NeckTwist01': cyc(L, 12, lambda p: (4 * sn(p + 0.2), 0, 9 * sn(p))),         # sniffing round
        'Head': cyc(L, 24, lambda p: (5 * sn(p * 2) + 2 * sn(p * 8), 3 * sn(p), 7 * sn(p + 0.1))),
        'Jaw': cyc(L, 24, lambda p: (-14 + 7 * sn(p * 4), 0, 0)),
        'Hip': cyc(L, 12, lambda p: ((0, 0, 0), (0, 0, 0.003 * sn(p * 2)))),
    })
    return L, d


def walk():
    """The bound: hind pair at 0 and 0.06, fore pair at 0.5 and 0.56 of the stride."""
    L = 0.55
    n = 16
    d = tail(L, n, 9, 4, 0.1, base=-6)
    for side, s in LEGS:
        h = 0.0 if side == 'L' else 0.06
        f = h + 0.5
        d[side + '_Thigh'] = cyc(L, n, lambda p, h=h: (32 * sn(p + h + 0.25) - 10 * up(p + h), 0, 0))
        d[side + '_Calf'] = cyc(L, n, lambda p, h=h: (34 * up(p + h), 0, 0))
        d[side + '_Foot'] = cyc(L, n, lambda p, h=h: (-30 * up(p + h), 0, 0))
        d[side + '_Upperarm'] = cyc(L, n, lambda p, f=f: (34 * sn(p + f + 0.25), 0, 0))
        d[side + '_Forearm'] = cyc(L, n, lambda p, f=f: (-40 * up(p + f), 0, 0))
        d[side + '_Hand'] = cyc(L, n, lambda p, f=f: (30 * up(p + f), 0, 0))
    d['Hip'] = cyc(L, n, lambda p: ((6 * sn(p + 0.1), 0, 0), (0, 0, 0.022 * up(p * 2 + 0.75) - 0.008)))
    d['Spine01'] = cyc(L, n, lambda p: (-9 * sn(p + 0.15), 0, 0))                      # gather and stretch
    d['Spine02'] = cyc(L, n, lambda p: (-7 * sn(p + 0.2), 0, 0))
    d['NeckTwist01'] = cyc(L, n, lambda p: (12 * sn(p + 0.15), 0, 0))                 # the head kept level
    d['Head'] = cyc(L, n, lambda p: (6 * sn(p + 0.2), 0, 0))
    d['Jaw'] = cyc(L, n, lambda p: (-10 + 6 * sn(p * 2), 0, 0))
    return L, d


def bite():
    """Head drawn back and jaws gaping (to 0.18 s), the lunge and the snap (0.25 s), back (0.55 s)."""
    return 0.55, {
        'Hip': [(0, Z3, Z3), (0.18, (-4, 0, 0), (0, 0.02, 0.01)), (0.27, (5, 0, 0), (0, -0.06, -0.01)), (0.55, Z3, Z3)],
        'Spine02': [(0, Z3), (0.18, (-8, 0, 0)), (0.27, (6, 0, 0)), (0.55, Z3)],
        'NeckTwist01': [(0, Z3), (0.18, (-16, 0, 0)), (0.27, (14, 0, 0)), (0.4, (8, 0, 0)), (0.55, Z3)],
        'Head': [(0, Z3), (0.18, (-14, 0, 0)), (0.27, (10, 0, 4)), (0.4, (6, 0, -8)), (0.55, Z3)],
        'Jaw': [(0, (-12, 0, 0)), (0.18, (8, 0, 0)), (0.25, (-26, 0, 0)), (0.4, (-26, 0, 0)), (0.55, (-12, 0, 0))],
    }


def swipe():
    """The right foreleg up and out (0.12 s), raked down and across (0.15 to 0.24 s), back (0.45 s)."""
    return 0.45, {
        'R_Clavicle': [(0, Z3), (0.12, (-10, 0, 0)), (0.24, (8, 0, 0)), (0.45, Z3)],
        'R_Upperarm': [(0, Z3), (0.12, (-42, 18, 0)), (0.24, (20, -5, 0)), (0.32, (15, 0, 0)), (0.45, Z3)],
        'R_Forearm': [(0, Z3), (0.12, (-45, 0, 0)), (0.24, (10, 0, 0)), (0.45, Z3)],
        'R_Hand': [(0, Z3), (0.12, (-20, 0, 0)), (0.24, (35, 0, 0)), (0.45, Z3)],
        'Spine02': [(0, Z3), (0.12, (-6, 0, 12)), (0.24, (4, 0, -14)), (0.45, Z3)],
        'Head': [(0, Z3), (0.12, (0, 0, -10)), (0.24, (0, 0, 8)), (0.45, Z3)],
        'Jaw': [(0, (-12, 0, 0)), (0.12, (2, 0, 0)), (0.3, (2, 0, 0)), (0.45, (-12, 0, 0))],
    }


def pounce():
    """Crouched with the hind legs cocked under it (the windup, 0.3 s), then thrown off them, held in the air."""
    L = 0.9
    d = {
        'Hip': [(0, Z3, Z3), (0.3, (6, 0, 0), (0, 0.02, -0.05)), (0.38, (-14, 0, 0), (0, -0.03, 0.03)), (L, (-10, 0, 0), (0, -0.03, 0.03))],
        'Spine01': [(0, Z3), (0.3, (8, 0, 0)), (0.38, (-8, 0, 0)), (L, (-6, 0, 0))],
        'NeckTwist01': [(0, Z3), (0.3, (8, 0, 0)), (0.38, (-6, 0, 0)), (L, (-4, 0, 0))],
        'Jaw': [(0, (-12, 0, 0)), (0.3, (-4, 0, 0)), (0.38, (10, 0, 0)), (L, (10, 0, 0))],
    }
    for side, s in LEGS:
        d[side + '_Thigh'] = [(0, Z3), (0.3, (-28, 0, 0)), (0.38, (46, 0, 0)), (L, (40, 0, 0))]
        d[side + '_Calf'] = [(0, Z3), (0.3, (30, 0, 0)), (0.38, (-14, 0, 0)), (L, (-10, 0, 0))]
        d[side + '_Foot'] = [(0, Z3), (0.3, (-16, 0, 0)), (0.38, (34, 0, 0)), (L, (30, 0, 0))]
        d[side + '_Upperarm'] = [(0, Z3), (0.3, (14, 0, 0)), (0.38, (-58, 0, 0)), (L, (-54, 0, 0))]
        d[side + '_Forearm'] = [(0, Z3), (0.3, (16, 0, 0)), (0.38, (-30, 0, 0)), (L, (-26, 0, 0))]
        d[side + '_Hand'] = [(0, Z3), (0.38, (-10, 0, 0)), (L, (-10, 0, 0))]
    return L, d


def startle():
    """It rears back on its haunches, head up, and howls."""
    L = 1.5
    hold = lambda r: [(0, Z3), (0.3, r), (1.15, r), (L, Z3)]
    d = {
        'Hip': [(0, Z3, Z3), (0.3, (-16, 0, 0), (0, 0.03, 0.02)), (1.15, (-16, 0, 0), (0, 0.03, 0.02)), (L, Z3, Z3)],
        'Spine01': hold((-10, 0, 0)), 'Spine02': hold((-8, 0, 0)),
        'NeckTwist01': hold((-24, 0, 0)), 'NeckTwist02': hold((-14, 0, 0)), 'Head': hold((-18, 0, 0)),
        'Jaw': [(0, (-12, 0, 0)), (0.3, (6, 0, 0)), (1.15, (6, 0, 0)), (L, (-12, 0, 0))],
        'L_Upperarm': hold((-20, 0, 0)), 'R_Upperarm': hold((-20, 0, 0)),
    }
    d.update(tail(L, 8, 6, 4, 0.1))
    return L, d


def hurt():
    return 0.3, {
        'Hip': [(0, Z3, Z3), (0.08, (-6, 0, 4), (0, 0.02, 0)), (0.3, Z3, Z3)],
        'NeckTwist01': [(0, Z3), (0.08, (-12, 0, -8)), (0.3, Z3)],
        'Head': [(0, Z3), (0.08, (-10, 6, 0)), (0.3, Z3)],
        'Jaw': [(0, (-12, 0, 0)), (0.08, (8, 0, 0)), (0.3, (-12, 0, 0))],
    }


def die():
    """Its legs go and it rolls onto its left side, legs folding, head lolling, jaw slack."""
    L = 1.0
    d = {
        'Hip': [(0, Z3, Z3), (0.3, (4, 12, 0), (0, 0, -0.04)), (0.75, (6, 82, 0), (0, 0, -0.12)), (L, (6, 88, 0), (0, 0, -0.14))],
        'NeckTwist01': [(0, Z3), (0.75, (10, 0, 20)), (L, (12, 0, 22))],
        'Head': [(0, Z3), (0.75, (14, 0, 10)), (L, (16, 0, 12))],
        'Jaw': [(0, (-12, 0, 0)), (0.6, (6, 0, 0)), (L, (6, 0, 0))],
        'Tail1': [(0, Z3), (0.75, (0, 0, -15)), (L, (0, 0, -18))],
        'Tail2': [(0, Z3), (0.75, (0, 0, -10)), (L, (0, 0, -12))],
    }
    for side, s in LEGS:
        d[side + '_Thigh'] = [(0, Z3), (0.75, (-30, 0, 0)), (L, (-34, 0, 0))]
        d[side + '_Calf'] = [(0, Z3), (0.75, (30, 0, 0)), (L, (34, 0, 0))]
        d[side + '_Upperarm'] = [(0, Z3), (0.75, (-30, 0, 0)), (L, (-34, 0, 0))]
        d[side + '_Forearm'] = [(0, Z3), (0.75, (40, 0, 0)), (L, (44, 0, 0))]
    return L, d


SHOTS = [('idle-loop', 0.6, (1.1, -1.0, 0.6)), ('walk-loop', 0.0, (1.4, -0.2, 0.35)), ('walk-loop', 0.14, (1.4, -0.2, 0.35)),
         ('walk-loop', 0.27, (1.4, -0.2, 0.35)), ('walk-loop', 0.41, (1.4, -0.2, 0.35)), ('attack', 0.18, (1.3, -0.5, 0.4)),
         ('attack', 0.27, (1.3, -0.5, 0.4)), ('swipe', 0.12, (0.6, -1.3, 0.45)), ('swipe', 0.24, (0.6, -1.3, 0.45)),
         ('pounce', 0.3, (1.4, -0.2, 0.35)), ('pounce', 0.6, (1.7, -0.3, 0.45)), ('startle', 0.8, (1.6, -0.7, 0.55)),
         ('hurt', 0.08, (1.1, -1.0, 0.6)), ('die', 1.0, (1.1, -1.0, 0.9)), ('die', 0.99, (0.2, -1.5, 0.3))]


def write(a):
    for name, make in (('idle-loop', idle), ('walk-loop', walk), ('attack', bite), ('swipe', swipe), ('pounce', pounce),
                       ('startle', startle), ('hurt', hurt), ('die', die)):
        L, keys = make()
        a.clip(name, L, keys)
