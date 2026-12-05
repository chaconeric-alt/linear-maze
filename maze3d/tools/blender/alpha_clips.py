"""alpha_clips.py - the Alpha Soldiers' clips (adopt_alpha.py builds the models and calls write). Rotations are degrees
about the model's axes (the face toward -Y, +X its left, Z up), as adopt.Adopted.clip takes them; locations in the
model's units (it is 1 unit tall; the actor def scales it to about 1.9 m).

The standing ones (the Rifleman, and the Brawler with one arm): idle (a sway, and now and then the head ticks round
like a faulty servo), walk (a stiff lurch, favouring one leg), attack (the Rifleman raises its arm and fires three from
the hand; the Brawler brings its fist down overhead), dormant (slumped where it stands, head down), startle (jerking
upright), hurt, die (knees go, then down on its face). The Crawler: idle, walk (dragging itself on alternate arms),
attack (a lunge and grab), dormant (collapsed on its chest, arms splayed), startle (pushing itself up), hurt, die."""
import math, colorsys

Z3 = (0, 0, 0)


def sn(p, off=0.0):
    return math.sin((p + off) * 2 * math.pi)


def up(p, off=0.0):
    return max(0.0, sn(p, off))


def cyc(L, n, fn):
    out = []
    for i in range(n + 1):
        v = fn(i / n)
        out.append((L * i / n,) + (v if isinstance(v[0], tuple) else (v,)))
    return out


def tick(p, at=0.7, width=0.04, deg=16):
    """A faulty servo: the head snaps round and back once a cycle."""
    return deg if at <= p < at + width else 0.0


# ------------------------------------------------------------------ the standing ones
def _stand_idle(arms):
    L = 3.0
    d = {
        'Spine': cyc(L, 12, lambda p: (2 * sn(p), 1.5 * sn(p, 0.25), 0)),
        'Head': cyc(L, 30, lambda p: (3 * sn(p, 0.1), 0, 10 * sn(p) + tick(p))),
    }
    for a in arms:
        s = 1 if a == 'Left' else -1
        d[a + 'Arm'] = cyc(L, 12, lambda p, s=s: (3 * sn(p, 0.3 * s), 0, 0))
    return L, d


def _stand_walk(arms):
    L = 1.1
    d = {
        'Hips': cyc(L, 12, lambda p: ((0, 4 * sn(p), 0), (0, 0, -0.008 * abs(math.cos(p * 2 * math.pi)) - 0.012 * up(p, 0.5)))),
        'Spine1': cyc(L, 12, lambda p: (3, 0, 6 * sn(p))),
        'Head': cyc(L, 12, lambda p: (-3, 0, -4 * sn(p))),
        'LeftUpLeg': cyc(L, 12, lambda p: (-22 * sn(p), 0, 0)),
        'RightUpLeg': cyc(L, 12, lambda p: (22 * sn(p), 0, 0)),
        'LeftLeg': cyc(L, 12, lambda p: (40 * up(p), 0, 0)),
        'RightLeg': cyc(L, 12, lambda p: (28 * up(p, 0.5), 0, 0)),        # the stiff one
    }
    if 'Left' in arms:
        d['LeftArm'] = cyc(L, 12, lambda p: (14 * sn(p), 0, 0))
    if 'Right' in arms:
        d['RightArm'] = cyc(L, 12, lambda p: (-14 * sn(p), 0, 0))
    return L, d


def _aim():
    """The Rifleman: its right arm comes up level and fires three from the hand (windup 0.5 s, then 0.12 s apart)."""
    L = 1.3
    hold = (-86, 0, 14)
    return L, {
        'RightArm': [(0, Z3), (0.4, hold), (0.92, hold), (L, Z3)],
        'RightForeArm': [(0, Z3), (0.5, Z3), (0.53, (-10, 0, 0)), (0.62, Z3), (0.65, (-10, 0, 0)), (0.74, Z3), (0.77, (-10, 0, 0)), (0.86, Z3), (L, Z3)],
        'Spine2': [(0, Z3), (0.4, (0, 0, 10)), (0.92, (0, 0, 10)), (L, Z3)],
        'Head': [(0, Z3), (0.4, (0, 0, -6)), (0.92, (0, 0, -6)), (L, Z3)],
    }


def _slam():
    """The Brawler: its one fist up over its head, then down (windup 0.55 s)."""
    L = 1.2
    return L, {
        'LeftArm': [(0, Z3), (0.45, (-165, 0, 0)), (0.6, (-40, 0, 0)), (0.8, (-30, 0, 0)), (L, Z3)],
        'LeftForeArm': [(0, Z3), (0.45, (-30, 0, 0)), (0.6, Z3), (L, Z3)],
        'Spine1': [(0, Z3), (0.45, (-12, 0, -8)), (0.6, (22, 0, 4)), (0.8, (18, 0, 0)), (L, Z3)],
        'Hips': [(0, Z3, Z3), (0.45, Z3, (0, 0.02, 0)), (0.6, Z3, (0, -0.05, -0.02)), (L, Z3, Z3)],
    }


def _slumped(arms):
    d = {'Spine': (22, 0, 4), 'Head': (38, 0, 10), 'LeftUpLeg': (-12, 0, 0), 'RightUpLeg': (-12, 0, 0),
         'LeftLeg': (24, 0, 0), 'RightLeg': (24, 0, 0)}
    for a in arms:
        d[a + 'Arm'] = (-12, 0, 0)
    return d


def _stand_dormant(arms):
    pose = _slumped(arms)
    keys = {b: [(0, r), (2.0, r)] for b, r in pose.items()}
    keys['Hips'] = [(0, Z3, (0, 0, -0.025)), (2.0, Z3, (0, 0, -0.025))]
    return 2.0, keys


def _stand_startle(arms):
    L = 1.1
    pose = _slumped(arms)
    keys = {}
    for b, r in pose.items():
        keys[b] = [(0, r), (0.22, tuple(-0.35 * x for x in r)), (0.5, tuple(0.1 * x for x in r)), (L, Z3)]
    keys['Head'] = [(0, pose['Head']), (0.18, (-20, 0, -14)), (0.4, (6, 0, 10)), (0.7, (0, 0, -4)), (L, Z3)]
    keys['Hips'] = [(0, Z3, (0, 0, -0.025)), (0.22, Z3, (0, 0, 0.008)), (L, Z3, Z3)]
    return L, keys


def _stand_hurt(arms):
    L = 0.3
    return L, {'Spine1': [(0, Z3), (0.09, (-14, 0, 8)), (L, Z3)], 'Head': [(0, Z3), (0.09, (-12, 0, -10)), (L, Z3)]}


def _stand_die(arms):
    """Its knees go, it kneels, then it falls forward on its face."""
    L = 1.3
    d = {
        'Hips': [(0, Z3, Z3), (0.4, (10, 0, 0), (0, 0, -0.18)), (0.75, (40, 0, 4), (0, -0.05, -0.30)),
                 (1.0, (82, 0, 6), (0, -0.12, -0.40)), (L, (86, 0, 6), (0, -0.12, -0.42))],
        'LeftUpLeg': [(0, Z3), (0.4, (-70, 0, 0)), (0.75, (-50, 0, 0)), (1.0, (-10, 0, 0)), (L, (-6, 0, 0))],
        'RightUpLeg': [(0, Z3), (0.4, (-66, 0, 0)), (0.75, (-48, 0, 0)), (1.0, (-12, 0, 0)), (L, (-8, 0, 0))],
        'LeftLeg': [(0, Z3), (0.4, (100, 0, 0)), (0.75, (80, 0, 0)), (1.0, (20, 0, 0)), (L, (14, 0, 0))],
        'RightLeg': [(0, Z3), (0.4, (96, 0, 0)), (0.75, (78, 0, 0)), (1.0, (24, 0, 0)), (L, (18, 0, 0))],
        'Head': [(0, Z3), (0.4, (20, 0, 0)), (1.0, (-20, 0, 12)), (L, (-24, 0, 14))],
    }
    for a in arms:
        s = 1 if a == 'Left' else -1
        d[a + 'Arm'] = [(0, Z3), (0.75, (-60, 0, 0)), (1.0, (-120, 0, s * 20)), (L, (-126, 0, s * 22))]
    return L, d


# ------------------------------------------------------------------ the Crawler
CRAWL_DOWN = {'LeftArm': (0, -40, 0), 'RightArm': (0, 40, 0), 'Head': (30, 0, 15), 'Spine1': (12, 0, 0)}


def _crawl_idle():
    L = 2.6
    return L, {
        'Spine1': cyc(L, 12, lambda p: (3 * sn(p), 0, 0)),
        'Head': cyc(L, 30, lambda p: (8 * sn(p, 0.25), 0, 15 * sn(p) + tick(p, 0.6, 0.04, 18))),
        'Wires': cyc(L, 12, lambda p: (6 * sn(p), 0, 3 * sn(p, 0.3))),
        'Wires1': cyc(L, 12, lambda p: (10 * sn(p, -0.15), 0, 4 * sn(p, 0.1))),
    }


def _crawl_walk():
    L = 1.6
    return L, {
        'LeftArm': cyc(L, 12, lambda p: (-20 * sn(p), 0, 0)),
        'LeftForeArm': cyc(L, 12, lambda p: (-18 * up(p), 0, 0)),
        'RightArm': cyc(L, 12, lambda p: (-20 * sn(p, 0.5), 0, 0)),
        'RightForeArm': cyc(L, 12, lambda p: (-18 * up(p, 0.5), 0, 0)),
        'Hips': cyc(L, 12, lambda p: ((0, 0, 0), (0, -0.012 * abs(sn(p)), -0.008 * abs(sn(p))))),
        'Spine1': cyc(L, 12, lambda p: (0, 0, 6 * sn(p))),
        'Head': cyc(L, 12, lambda p: (0, 0, -4 * sn(p))),
        'Wires': cyc(L, 12, lambda p: (10 * sn(p * 2), 0, 0)),
        'Wires1': cyc(L, 12, lambda p: (14 * sn(p * 2, -0.1), 0, 0)),
    }


def _crawl_grab():
    """A lunge and a grab at the ankle (windup 0.4 s)."""
    L = 1.0
    return L, {
        'RightArm': [(0, Z3), (0.3, (-60, 0, 10)), (0.45, (-20, 0, 4)), (L, Z3)],
        'RightForeArm': [(0, Z3), (0.3, (-30, 0, 0)), (0.45, Z3), (L, Z3)],
        'RightHand': [(0, Z3), (0.42, Z3), (0.5, (40, 0, 0)), (0.8, (40, 0, 0)), (L, Z3)],
        'Spine1': [(0, Z3), (0.3, (-8, 0, -6)), (0.45, (10, 0, 4)), (L, Z3)],
        'Head': [(0, Z3), (0.45, (14, 0, 0)), (L, Z3)],
    }


def _crawl_dormant():
    keys = {b: [(0, r), (2.0, r)] for b, r in CRAWL_DOWN.items()}
    keys['Hips'] = [(0, (18, 0, 0), (0, 0, -0.10)), (2.0, (18, 0, 0), (0, 0, -0.10))]
    return 2.0, keys


def _crawl_startle():
    L = 1.0
    keys = {b: [(0, r), (0.3, tuple(-0.3 * x for x in r)), (0.6, tuple(0.08 * x for x in r)), (L, Z3)] for b, r in CRAWL_DOWN.items()}
    keys['Hips'] = [(0, (18, 0, 0), (0, 0, -0.10)), (0.3, (-6, 0, 0), (0, 0, 0.02)), (0.6, (2, 0, 0), Z3), (L, Z3, Z3)]
    keys['Head'] = [(0, CRAWL_DOWN['Head']), (0.2, (-24, 0, -10)), (0.45, (6, 0, 8)), (L, Z3)]
    return L, keys


def _crawl_hurt():
    L = 0.3
    return L, {'Spine1': [(0, Z3), (0.09, (-10, 0, 8)), (L, Z3)], 'Head': [(0, Z3), (0.09, (-15, 0, 0)), (L, Z3)]}


def _crawl_die():
    L = 1.2
    return L, {
        'Hips': [(0, Z3, Z3), (0.3, (-8, 0, 0), (0, 0, 0.02)), (0.8, (26, 0, 6), (0, 0, -0.14)), (L, (28, 0, 6), (0, 0, -0.15))],
        'LeftArm': [(0, Z3), (0.8, (0, -50, 0)), (L, (0, -54, 0))], 'RightArm': [(0, Z3), (0.8, (0, 50, 0)), (L, (0, 54, 0))],
        'Head': [(0, Z3), (0.3, (-20, 0, 0)), (0.8, (40, 0, 20)), (L, (42, 0, 20))],
        'Wires': [(0, Z3), (0.8, (20, 0, 0)), (L, (16, 0, 0))],
    }


SHOTS = {
    'rifleman': [('idle-loop', 0.5), ('walk-loop', 0.2), ('walk-loop', 0.75), ('attack', 0.6), ('dormant-loop', 0.5), ('die', 1.3)],
    'brawler': [('walk-loop', 0.2), ('attack', 0.45), ('attack', 0.6)],
    'crawler': [('idle-loop', 0.5), ('walk-loop', 0.4), ('walk-loop', 1.2), ('attack', 0.3), ('dormant-loop', 0.5), ('die', 1.2)],
}


def write(a, kind):
    if kind == 'crawler':
        clips = [('idle-loop', _crawl_idle), ('walk-loop', _crawl_walk), ('attack', _crawl_grab), ('dormant-loop', _crawl_dormant),
                 ('startle', _crawl_startle), ('hurt', _crawl_hurt), ('die', _crawl_die)]
        for name, make in clips:
            L, keys = make()
            a.clip(name, L, keys)
        return
    arms = ['Left'] if kind == 'brawler' else ['Left', 'Right']
    for name, make in (('idle-loop', _stand_idle), ('walk-loop', _stand_walk), ('dormant-loop', _stand_dormant),
                       ('startle', _stand_startle), ('hurt', _stand_hurt), ('die', _stand_die)):
        L, keys = make(arms)
        a.clip(name, L, keys)
    L, keys = _slam() if kind == 'brawler' else _aim()
    a.clip('attack', L, keys)


def paint(a, path):
    """Pictures of the model from four sides, each bone's vertices in a colour of their own."""
    import bpy, mz, os
    from PIL import Image
    os.makedirs(os.path.dirname(path), exist_ok=True)
    m = a.meshes[0]
    names = [g.name for g in m.vertex_groups]
    col = {n: colorsys.hsv_to_rgb((i * 0.618) % 1, 0.8, 1.0) for i, n in enumerate(sorted(names))}
    ca = m.data.color_attributes.new('bone', 'FLOAT_COLOR', 'POINT')
    for v in m.data.vertices:
        g = max(v.groups, key=lambda g: g.weight) if v.groups else None
        c = col[names[g.group]] if g else (0, 0, 0)
        ca.data[v.index].color = (c[0], c[1], c[2], 1)
    keep = list(m.data.materials)
    mat = bpy.data.materials.new('bones')
    mat.use_nodes = True
    attr = mat.node_tree.nodes.new('ShaderNodeAttribute')
    attr.attribute_name = 'bone'
    mat.node_tree.links.new(attr.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    m.data.materials.clear()
    m.data.materials.append(mat)
    shots = []
    for i, frm in enumerate([(0, -3.0, 0.6), (3.0, 0, 0.6), (-2.2, -2.2, 1.4), (0, 3.0, 0.6)]):
        shots.append(path.replace('.png', '_%d.png' % i))
        mz.preview(shots[-1], frm, (0, 0, 0.5), (420, 480), 16)
    ims = [Image.open(s).convert('RGB') for s in shots]
    sheet = Image.new('RGB', (420 * 4, 480))
    for i, im in enumerate(ims):
        sheet.paste(im, (i * 420, 0))
    sheet.save(path)
    m.data.materials.clear()
    for k in keep:
        m.data.materials.append(k)
    m.data.color_attributes.remove(ca)
