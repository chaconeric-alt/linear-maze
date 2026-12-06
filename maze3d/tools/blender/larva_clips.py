"""larva_clips.py - the Slorn Larva's clips (adopt_larva.py rigs it and calls write). Eric: "I see it moving sort of
like an accordion as its face tentacles wiggle."

The body is a chain of six bones front to back (head, seg1, body, seg3, seg4, tail; the root is 'body', in the middle).
Its accordion is scale: each bone is squeezed along its length and swells across it (its volume kept), and a bone's
squeeze carries the ones beyond it closer, so the rings bunch up and open out. A wave of that runs from the tail to the
head, as in a caterpillar. A child inherits its parent's scale in the game as in Blender, so each bone is keyed with
its own wanted squeeze divided by its parent's (the bones all lie along the body, so that is component by component).

The tentacles ring the mouth on its blunt front, like an anemone's (tentacles.Strand, all hung on the head bone). Each
wiggles with a ripple running out to its tip (two at once, a quarter out of step): one curling it in toward the middle
of the face and out again, one swinging it round the mouth. Rotations are degrees about the model's axes (it faces
-Y, Z up); offsets are in the model's units (before the def's scale)."""
import math, random
from mathutils import Vector, Quaternion

Y = Vector((0, 1, 0))
Z3 = (0, 0, 0)
ORDER = ['head', 'seg1', 'body', 'seg3', 'seg4', 'tail']          # front to back
PARENT = {'head': 'seg1', 'seg1': 'body', 'body': None, 'seg3': 'body', 'seg4': 'seg3', 'tail': 'seg4'}


def sn(x):
    return math.sin(2 * math.pi * x)


def turn(*pairs):
    """(axis, degrees) turns, the first innermost, as the (rx, ry, rz) degrees Adopted.clip takes."""
    q = Quaternion()
    for ax, deg in pairs:
        q = Quaternion(ax, math.radians(deg)) @ q
    return tuple(math.degrees(x) for x in q.to_euler('XYZ'))


# ------------------------------------------------------------------ the body
def body_keys(L, n, squeeze, lift=None, rot=None, move=None):
    """Keys for the body's bones over L seconds in n steps. squeeze(bone index from the front, p) -> how much that bone
    is shortened (0.1 = to 90%; negative stretches it), its girth swelling to keep its volume; lift(i, p) -> metres it
    rises; rot(i, p) -> (rx, ry, rz); move(p) -> the root's offset. Each bone's own key is what it wants over what its
    parent already gives it."""
    keys = {b: [] for b in ORDER}
    for s in range(n + 1):
        p = s / n
        want = {}
        for i, b in enumerate(ORDER):
            long = 1.0 - squeeze(i, p)
            want[b] = (1.0 / math.sqrt(long), long, lift(i, p) if lift else 0.0)
        for i, b in enumerate(ORDER):
            wide, long, up = want[b]
            par = PARENT[b]
            if par:
                wide, long, up = wide / want[par][0], long / want[par][1], up - want[par][2]
            off = (0.0, 0.0, up)
            if b == 'body' and move:
                m = move(p)
                off = (m[0], m[1], m[2] + up)
            keys[b].append((L * p, rot(i, p) if rot else Z3, off, (wide, wide, long)))
    return keys


# ------------------------------------------------------------------ the tentacles
def axes(a, st):
    """A tentacle's two axes: `swing`, the face's own axis (Y), about which it swings round the mouth; `curl`, across
    it where it leaves the mouth, about which it bends in toward the middle of the face (+) or out and back (-)."""
    out = Vector((st.root.x - a.center.x, 0.0, st.root.z - a.center.z))
    if out.length < 0.01:
        d = st.tip - st.root
        out = Vector((d.x, 0.0, d.z))
    if out.length < 1e-4:
        out = Vector((0.0, 0.0, 1.0))
    out.normalize()
    return Y, Y.cross(out).normalized()


def wiggle(a, st, L, n, cycles, curl, swing, lag, phase, extra=None):
    """Keys for every bone of the tentacle over a loop of L seconds: a ripple out to its tip; extra(j, p, curl axis) ->
    [(axis, degrees)] turns under it."""
    sw, cu = axes(a, st)
    out = {}
    nb = len(st.bones)
    for j, b in enumerate(st.bones):
        grow = 0.6 + 0.7 * j / max(1, nb - 1)              # the tip moves most
        ks = []
        for i in range(n + 1):
            p = i / n
            ph = cycles * p - lag * j + phase
            pairs = [(cu, curl * grow * sn(ph)), (sw, swing * grow * sn(ph + 0.25))]
            if extra:
                pairs = extra(j, p, cu) + pairs
            ks.append((L * p, turn(*pairs)))
        out[b] = ks
    return out


def posed(a, st, times, each):
    """Keys for every bone of the tentacle at these times: each(j, k) -> degrees about its curl axis."""
    _, cu = axes(a, st)
    return {b: [(t, turn((cu, each(j, k)))) for k, t in enumerate(times)] for j, b in enumerate(st.bones)}


def all_wiggle(a, L, n, cycles, curl, swing, lag, seed, extra=None):
    dice = random.Random(seed)
    keys = {}
    for st in a.strands:
        keys.update(wiggle(a, st, L, n, dice.choice(cycles), curl, swing, lag, dice.random(), extra))
    return keys


# ------------------------------------------------------------------ the clips
def idle(a):
    """It breathes, a slow ripple through its rings; its head turns to look about; the tentacles wiggle."""
    L = 3.2
    keys = body_keys(L, 16, lambda i, p: 0.03 * sn(p * 2 - 0.08 * (5 - i)),
                     rot=lambda i, p: ((3 * sn(p + 0.1), 0, 8 * sn(p)) if i == 0 else Z3))
    keys.update(all_wiggle(a, L, 32, (3, 4, 5), 14, 10, 0.22, 7))
    return L, keys


def walk(a):
    """The accordion: a wave of squeezing runs from the tail to the head twice a stride, each ring bunching up and
    rising a little as it goes; the head pushes forward and dips; the tentacles wiggle fast and lean forward."""
    L = 1.4
    wave = lambda i, p: 0.2 * sn(2 * p + 0.15 * i)                      # the tail leads: it runs forward
    keys = body_keys(L, 28, wave, lift=lambda i, p: 0.025 * max(0.0, sn(2 * p + 0.15 * i)),
                     rot=lambda i, p: ((-4 + 4 * sn(2 * p), 0, 3 * sn(p)) if i == 0 else Z3),
                     move=lambda p: (0.0, -0.015 * sn(2 * p), 0.0))
    keys.update(all_wiggle(a, L, 24, (3, 4), 16, 10, 0.25, 11, extra=lambda j, p, cu: [(cu, 10 if j == 0 else 0)]))
    return L, keys


def attack(a):
    """It gathers itself and rears its head, the tentacles flaring open (0 to 0.28 s); then lunges, stretching out,
    and the tentacles snap shut round the bite (0.32 s: the hit lands, the def's windup 0.3); and settles (0.7 s)."""
    T = (0, 0.28, 0.32, 0.5, 0.7)
    sq = (0, 0.12, -0.16, -0.05, 0)
    rear = (0, -28, 18, 6, 0)
    keys = body_keys(0.7, 4, lambda i, p: sq[int(round(p * 4))] * (1.0 if i < 3 else 0.4),
                     rot=lambda i, p: ((rear[int(round(p * 4))], 0, 0) if i == 0 else
                                       ((rear[int(round(p * 4))] * 0.4, 0, 0) if i == 1 else Z3)))
    for b in keys:
        keys[b] = [(T[k], *v[1:]) for k, v in enumerate(keys[b])]
    for st in a.strands:
        keys.update(posed(a, st, T, lambda j, k: (0, -30, 38, 14, 0)[k] * (1.0 if j == 0 else 0.6)))
    return 0.7, keys


def startle(a):
    """Noticing you: it flinches into itself, rears its head, the tentacles flare wide and quiver; then looks."""
    T = (0, 0.12, 0.3, 0.45, 0.7)
    sq = (0, 0.15, 0.06, 0.08, 0)
    rear = (0, -22, -16, -18, 0)
    keys = body_keys(0.7, 4, lambda i, p: sq[int(round(p * 4))],
                     rot=lambda i, p: ((rear[int(round(p * 4))], 0, 0) if i == 0 else Z3))
    for b in keys:
        keys[b] = [(T[k], *v[1:]) for k, v in enumerate(keys[b])]
    for st in a.strands:
        keys.update(posed(a, st, T, lambda j, k: (0, -40, -28, -36, 0)[k] * (1.0 if j == 0 else 0.5)))
    return 0.7, keys


def hurt(a):
    T = (0, 0.1, 0.35)
    sq = (0, 0.14, 0)
    keys = body_keys(0.35, 2, lambda i, p: sq[int(round(p * 2))],
                     rot=lambda i, p: ((-14, 0, 6) if i == 0 and round(p * 2) == 1 else Z3))
    for b in keys:
        keys[b] = [(T[k], *v[1:]) for k, v in enumerate(keys[b])]
    for st in a.strands:
        keys.update(posed(a, st, T, lambda j, k: (0, 30, 0)[k]))
    return 0.35, keys


def die(a):
    """A spasm, arching back (0.3 s); then it rolls onto its side and curls into a C toward its belly, its tentacles
    splayed and limp (1.4 s). The engine lays it on the floor."""
    T = (0, 0.3, 0.8, 1.4)
    curl = {'head': 24, 'seg1': 12, 'body': 0, 'seg3': -10, 'seg4': -16, 'tail': -22}
    keys = {}
    for b in ORDER:
        par = PARENT[b]
        c = curl[b] - (curl[par] if par else 0)
        if b == 'body':
            ks = [(0, Z3, Z3), (0.3, (-8, 6, 0), (0, 0, 0.01)), (0.8, (0, 50, 0), (0.02, 0, -0.02)),
                  (1.4, (0, 78, 0), (0.06, 0, -0.06))]
        else:                                                # + about X bends a ring toward the belly: a C
            ks = [(0, Z3), (0.3, (-0.7 * c, 0, 0)), (0.8, (0.8 * c, 0, 0)), (1.4, (c, 0, 0))]
        keys[b] = ks
    for st in a.strands:
        keys.update(posed(a, st, T, lambda j, k: (0, 35, -30, -45)[k] * (1.0 if j == 0 else 0.5)))
    return 1.4, keys


SHOTS = [('idle-loop', 0.0, (1.1, -1.3, 0.7)), ('idle-loop', 1.1, (1.1, -1.3, 0.7)),
         ('walk-loop', 0.0, (1.6, -0.1, 0.45)), ('walk-loop', 0.15, (1.6, -0.1, 0.45)), ('walk-loop', 0.3, (1.6, -0.1, 0.45)),
         ('attack', 0.28, (1.5, -0.8, 0.5)), ('attack', 0.32, (1.5, -0.8, 0.5)), ('startle', 0.12, (1.1, -1.3, 0.7)),
         ('hurt', 0.1, (1.1, -1.3, 0.7)), ('die', 1.4, (1.3, -1.3, 1.1))]


def write(a):
    for name, make in (('idle-loop', idle), ('walk-loop', walk), ('attack', attack), ('startle', startle),
                       ('hurt', hurt), ('die', die)):
        L, keys = make(a)
        a.clip(name, L, keys)
