"""slorn_clips.py - the Slorn's clips (adopt_slorn.py grows its skeleton and calls write). Its bones are chains, one
per tentacle, spine and feeler (tentacles.Strand, sorted by kind: 'arm', 'snout', 'feeler', 'crown'), so its clips are
written as motions of whole chains rather than bone by bone:

- a wave: each bone of a chain turns a little, the next a moment later, so a ripple runs from the bulb to the tip;
  two at once, one curling the arm in under the bulb and out, one swinging it round the bulb, a quarter out of step;
- a curl: every bone of the chain turned the same way (in under the bulb, or splayed out);
- a trail: the chain's first bones swung back, as when it moves forward through the air.

Idle: a slow writhing, each arm at its own pace; the bulb breathes; the spines sway; the feelers at its mouth flicker.
Walk (it floats): the arms stream back and ripple fast, and pulse in and out twice a stride like a swimming octopus;
the bulb tips forward. Attack: it rears, its front arms rise and spread, then it lunges and lashes them down and in.
Hurt: it flinches, every arm clenching. Die: a spasm, then the arms splay out flat, their tips curling, the bulb
sagging (the engine lays it on the floor). Rotations are degrees about the model's axes (face -Y, +X its left, Z up)."""
import math, random
from mathutils import Vector, Quaternion, Euler

Z = Vector((0, 0, 1))
Z3 = (0, 0, 0)
X = Vector((1, 0, 0))


def axes(a, st):
    """The chain's own two axes: `rad` is level, the way the arm reaches (or, for one hanging straight down, out from
    the bulb); about it the arm swings from side to side. About `tan` (level, across it) the arm curls: positive lowers
    it (a hanging arm swings in under the bulb), negative raises and splays it out."""
    flat = Vector((st.tip.x - st.root.x, st.tip.y - st.root.y, 0))         # the way the arm reaches ...
    if flat.length < 0.05:
        flat = Vector((st.root.x - a.center.x, st.root.y - a.center.y, 0))  # ... or, hanging straight, out from the bulb
    if flat.length < 1e-4:
        flat = Vector((0, -1, 0))
    rad = flat.normalized()
    return rad, Z.cross(rad).normalized()


def turn(*pairs):
    """(axis, degrees) turns, the first innermost, as the (rx, ry, rz) degrees Adopted.clip takes."""
    q = Quaternion()
    for ax, deg in pairs:
        q = Quaternion(ax, math.radians(deg)) @ q
    return tuple(math.degrees(x) for x in q.to_euler('XYZ'))


def front(a, st):
    """1 for an arm that starts at the front of the bulb, 0 at its sides and back."""
    return max(0.0, min(1.0, (a.center.y - st.root.y) / 0.18))


def flatten(a, st, start, level=-6.0, tip=15.0):
    """The turns (as quaternions about the model's axes, each after its parent's) that lay the chain out along the
    floor: each bone in turn brought to `level` degrees from level in its own upright plane, the last to `tip`
    (the tip curled up off the floor). start: the parent bone's turn, so a fork follows the arm it grew from."""
    out, D = [], start
    rad, _ = axes(a, st)
    for j, b in enumerate(st.bones):
        head = st.root if j == 0 else st.joints[j - 1]
        cur = D @ (st.joints[j] - head).normalized()
        h = Vector((cur.x, cur.y, 0))
        h = h.normalized() if h.length > 0.2 else rad
        rise = math.degrees(math.asin(max(-1.0, min(1.0, cur.z))))
        want = tip if j == len(st.bones) - 1 and j > 0 else level
        Dj = Quaternion(Z.cross(h).normalized(), math.radians(rise - want)) @ D
        out.append(D.inverted() @ Dj)
        D = Dj
    return out


def sn(x):
    return math.sin(2 * math.pi * x)


# ------------------------------------------------------------------ the chains' motions, as keys
def wave(a, st, L, n, cycles, curl, swing, lag, phase, extra=None):
    """Keys for every bone of the chain over a loop of L seconds: the ripple, plus extra(bone index, p) -> [(axis, deg)]."""
    rad, tan = axes(a, st)
    out = {}
    nb = len(st.bones)
    for j, b in enumerate(st.bones):
        grow = 0.6 + 0.6 * j / max(1, nb - 1)
        ks = []
        for i in range(n + 1):
            p = i / n
            ph = cycles * p - lag * j + phase
            pairs = [(tan, curl * grow * sn(ph)), (rad, swing * grow * sn(ph + 0.25))]
            if extra:
                pairs = extra(j, p, rad, tan) + pairs
            ks.append((L * p, turn(*pairs)))
        out[b] = ks
    return out


def posed(a, st, times, each):
    """Keys for every bone of the chain at these times: each(bone index, time index, rad, tan) -> [(axis, deg)]."""
    rad, tan = axes(a, st)
    return {b: [(t, turn(*each(j, k, rad, tan))) for k, t in enumerate(times)] for j, b in enumerate(st.bones)}


def euler(q):
    return tuple(math.degrees(x) for x in q.to_euler('XYZ'))


BODY_DEAD = Euler((math.radians(12), 0, math.radians(14)), 'XYZ').to_quaternion()     # how the bulb lies, dead


def kinds(a, *names):
    return [st for st in a.strands if st.kind in names]


# ------------------------------------------------------------------ the clips
def idle(a):
    L = 3.2
    dice = random.Random(7)
    keys = {'body': [(L * i / 8, (2 * sn(i / 8), 1.5 * sn(i / 8 + 0.3), 3 * sn(i / 8 + 0.1)), (0, 0, 0.008 * sn(i / 8)),
                      (1 + 0.025 * sn(i / 8), 1 + 0.025 * sn(i / 8), 1 - 0.015 * sn(i / 8))) for i in range(9)]}
    for st in kinds(a, 'arm'):
        keys.update(wave(a, st, L, 16, dice.choice((1, 1, 2)), 7, 6, 0.12, dice.random()))
    for st in kinds(a, 'crown', 'snout'):
        keys.update(wave(a, st, L, 8, 1, 4, 4, 0.1, dice.random()))
    for st in kinds(a, 'feeler'):
        keys.update(wave(a, st, L, 24, 4, 14, 10, 0.2, dice.random()))
    return L, keys


def walk(a):
    """Floating forward: the arms stream back, ripple, and pulse in twice a stride; the bulb leans into it."""
    L = 1.6
    dice = random.Random(11)
    keys = {'body': [(L * i / 16, (6 + 2 * sn(2 * i / 16), 0, 3 * sn(i / 16)), (0, 0, 0.012 * sn(2 * i / 16 + 0.25)))
                     for i in range(17)]}
    for st in kinds(a, 'arm'):
        def extra(j, p, rad, tan):
            trail = (24, 10, 4)[j] if j < 3 else 0
            pulse = 9 * (0.5 + 0.5 * sn(2 * p))
            return [(tan, pulse), (X, trail)]
        keys.update(wave(a, st, L, 16, 2, 11, 9, 0.18, dice.random(), extra))
    for st in kinds(a, 'crown'):
        keys.update(wave(a, st, L, 8, 2, 3, 3, 0.1, dice.random(), lambda j, p, r, t: [(X, 12)]))
    for st in kinds(a, 'snout'):
        keys.update(wave(a, st, L, 8, 1, 3, 3, 0.1, 0.0))
    for st in kinds(a, 'feeler'):
        keys.update(wave(a, st, L, 16, 4, 16, 10, 0.2, dice.random(), lambda j, p, r, t: [(X, 20)]))
    return L, keys


def attack(a):
    """It rears and its front arms rise and spread (0 to 0.28 s), then it lunges, lashing them down and in (0.36 s: the
    hit lands, the def's windup 0.35), and settles (0.9 s)."""
    T = (0, 0.28, 0.36, 0.6, 0.9)
    keys = {'body': [(0, (0, 0, 0), (0, 0, 0)), (0.28, (-14, 0, 0), (0, 0.04, 0.03)), (0.36, (18, 0, 0), (0, -0.12, -0.02)),
                     (0.6, (6, 0, 0), (0, -0.05, 0)), (0.9, (0, 0, 0), (0, 0, 0))]}
    for st in kinds(a, 'arm'):
        f = front(a, st)
        lift = (0, -40 * f, 30 * f, 10 * f, 0)
        grip = (0, -15, 22 * f, 6, 0)
        keys.update(posed(a, st, T, lambda j, k, rad, tan, lift=lift, grip=grip:
                          [(X, lift[k] * (1.0 if j == 0 else 0.3))] + [(tan, grip[k] * (0.5 if j == 0 else 1.0))]))
    for st in kinds(a, 'feeler'):
        keys.update(posed(a, st, T, lambda j, k, rad, tan: [(tan, (0, -35, 25, 10, 0)[k])]))
    for st in kinds(a, 'crown'):
        keys.update(posed(a, st, T, lambda j, k, rad, tan: [(tan, (0, -25, -25, -10, 0)[k])]))
    for st in kinds(a, 'snout'):
        keys.update(posed(a, st, T, lambda j, k, rad, tan: [(X, (0, -12, 14, 4, 0)[k])]))
    return 0.9, keys


def hurt(a):
    T = (0, 0.1, 0.35)
    keys = {'body': [(0, (0, 0, 0), (0, 0, 0)), (0.1, (-10, 0, 4), (0, 0.04, 0.01)), (0.35, (0, 0, 0), (0, 0, 0))]}
    for st in kinds(a, 'arm', 'feeler', 'crown'):
        keys.update(posed(a, st, T, lambda j, k, rad, tan: [(tan, (0, 14, 0)[k])]))
    return 0.35, keys


def die(a):
    """A spasm, every arm clenched (0.3 s); then the arms splay out flat with their tips curled, the bulb sagging."""
    T = (0, 0.3, 1.1, 1.6)
    keys = {'body': [(0, (0, 0, 0), (0, 0, 0)), (0.3, (-15, 0, 8), (0, 0, 0.02)), (1.1, (10, 0, 12), (0, 0, -0.12)),
                     (1.6, euler(BODY_DEAD), (0, 0, -0.14))]}
    laid = {'body': BODY_DEAD}
    for st in kinds(a, 'arm'):                # roots before forks: a fork lies out from where its arm lies
        flat = flatten(a, st, laid.get(st.parent_bone, BODY_DEAD))
        rad, tan = axes(a, st)
        for j, b in enumerate(st.bones):
            D = laid.get(st.parent_bone if j == 0 else st.bones[j - 1], BODY_DEAD) @ flat[j]
            laid[b] = D
            clench = Quaternion(tan, math.radians(25 if j == 0 else 15))
            keys[b] = [(t, euler(q)) for t, q in ((0, Quaternion()), (0.3, clench), (1.1, Quaternion().slerp(flat[j], 0.9)), (1.6, flat[j]))]
    for st in kinds(a, 'crown', 'feeler'):
        keys.update(posed(a, st, T, lambda j, k, rad, tan: [(tan, (0, 20, 35, 40)[k])]))
    for st in kinds(a, 'snout'):
        keys.update(posed(a, st, T, lambda j, k, rad, tan: [(X, (0, -10, 15, 18)[k])]))
    return 1.6, keys


SHOTS = [('idle-loop', 0.0, (1.3, -1.6, 0.9)), ('idle-loop', 1.6, (1.3, -1.6, 0.9)), ('walk-loop', 0.0, (1.9, -0.4, 0.6)),
         ('walk-loop', 0.4, (1.9, -0.4, 0.6)), ('attack', 0.28, (1.9, -0.6, 0.6)), ('attack', 0.36, (1.9, -0.6, 0.6)),
         ('hurt', 0.1, (1.3, -1.6, 0.9)), ('die', 1.6, (1.3, -1.6, 1.4)), ('die', 1.55, (2.0, -0.2, 0.3))]


# ------------------------------------------------------------------ the Red-Bellied Slorn's head, beak and belly-sac
# A Slorn with a head, a lower beak and a belly-sac of its own ('head', 'jaw', 'sac': adopt_slorn_red.py) gets these
# keys too. About X, + opens the beak (the jaw's tip goes down), dips the head, swings the hanging sac back. The beak
# hangs open a little at rest; -16 shuts it.
SHUT = -16


def sway(L, n, pitch, roll, back=0.0, times=1):
    """The belly-sac swinging under it."""
    return [(L * i / n, (back + pitch * sn(times * i / n), roll * sn(times * i / n + 0.25), 0)) for i in range(n + 1)]


def beak_idle(L):
    """Now and then a clack; the head turns to look about."""
    clack = [(0, (-6, 0, 0)), (0.30 * L, (-6, 0, 0)), (0.33 * L, (12, 0, 0)), (0.36 * L, (SHUT, 0, 0)), (0.42 * L, (-6, 0, 0)),
             (0.70 * L, (-6, 0, 0)), (0.73 * L, (10, 0, 0)), (0.76 * L, (SHUT, 0, 0)), (0.82 * L, (-6, 0, 0)), (L, (-6, 0, 0))]
    return {'jaw': clack, 'head': [(L * i / 8, (4 * sn(i / 8 + 0.2), 0, 10 * sn(i / 8))) for i in range(9)],
            'sac': sway(L, 8, 4, 3)}


def beak_walk(L):
    return {'jaw': [(L * i / 8, (-8 + 3 * sn(2 * i / 8), 0, 0)) for i in range(9)],
            'head': [(L * i / 8, (-6 - 2 * sn(2 * i / 8), 0, -3 * sn(i / 8))) for i in range(9)],      # looking ahead
            'sac': sway(L, 16, 6, 3, back=14, times=2)}


def beak_attack(L):
    """Head drawn back, beak gaping (0.28 s), then thrust down and snapped shut as the hit lands (0.36 s)."""
    return {'head': [(0, Z3), (0.28, (-18, 0, 0)), (0.36, (22, 0, 0)), (0.6, (8, 0, 0)), (L, Z3)],
            'jaw': [(0, Z3), (0.24, (28, 0, 0)), (0.33, (28, 0, 0)), (0.37, (SHUT, 0, 0)), (0.55, (SHUT, 0, 0)), (L, Z3)],
            'sac': [(0, Z3), (0.28, (-10, 0, 0)), (0.4, (22, 0, 0)), (0.6, (-8, 0, 0)), (L, Z3)]}


def beak_hurt(L):
    return {'head': [(0, Z3), (0.1, (-10, 0, 8)), (L, Z3)], 'jaw': [(0, Z3), (0.08, (16, 0, 0)), (L, Z3)],
            'sac': [(0, Z3), (0.08, (-12, 8, 0)), (0.2, (6, -4, 0)), (L, Z3)]}


def beak_die(L):
    return {'head': [(0, Z3), (0.3, (-25, 0, 0)), (1.1, (25, 0, 10)), (L, (28, 0, 12))],
            'jaw': [(0, Z3), (0.3, (30, 0, 0)), (1.1, (18, 0, 0)), (L, (20, 0, 0))],
            'sac': [(0, Z3), (0.3, (12, 0, 0)), (1.1, (-70, 0, 0)), (L, (-75, 0, 0))]}         # laid forward under the beak


def spit(a):
    """The ranged attack (its windup 0.8 s): it rears back, beak shut, swelling (to 0.6 s); thrusts forward, beak wide,
    and spits (0.8 s); shuts its beak (1.1 s)."""
    L = 1.3
    dice = random.Random(13)
    keys = {'body': [(0, Z3, Z3), (0.6, (-10, 0, 0), (0, 0.03, 0.02)), (0.8, (8, 0, 0), (0, -0.04, 0)), (1.05, (4, 0, 0), (0, -0.02, 0)), (L, Z3, Z3)],
            'head': [(0, Z3), (0.6, (-22, 0, 0)), (0.8, (12, 0, 0)), (1.05, (6, 0, 0)), (L, Z3)],
            'jaw': [(0, Z3), (0.55, (SHUT, 0, 0)), (0.72, (34, 0, 0)), (0.95, (34, 0, 0)), (1.1, (SHUT, 0, 0)), (L, Z3)],
            'sac': [(0, Z3), (0.6, (-14, 0, 0)), (0.8, (16, 0, 0)), (1.05, (-6, 0, 0)), (L, Z3)]}
    for st in kinds(a, 'arm'):
        keys.update(wave(a, st, L, 12, 1, 6, 5, 0.12, dice.random()))
    for st in kinds(a, 'crown'):
        keys.update(posed(a, st, (0, 0.6, 0.8, L), lambda j, k, rad, tan: [(tan, (0, -20, -12, 0)[k])]))
    return L, keys


RED = {'idle-loop': beak_idle, 'walk-loop': beak_walk, 'attack': beak_attack, 'hurt': beak_hurt, 'die': beak_die}
RED_SHOTS = [('attack', 0.28, (1.2, -1.1, 0.7)), ('attack', 0.4, (1.2, -1.1, 0.7)), ('spit', 0.6, (1.6, -0.9, 0.7)),
              ('spit', 0.85, (1.6, -0.9, 0.7)), ('idle-loop', 1.06, (1.2, -1.1, 0.7))]


def write(a):
    red = getattr(a, 'red', False)
    clips = [('idle-loop', idle), ('walk-loop', walk), ('attack', attack), ('hurt', hurt), ('die', die)]
    for name, make in clips + ([('spit', spit)] if red else []):
        L, keys = make(a)
        if red and name in RED:
            keys.update(RED[name](L))
        a.clip(name, L, keys)
