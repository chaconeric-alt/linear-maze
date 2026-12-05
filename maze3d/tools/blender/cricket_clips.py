"""cricket_clips.py - the Turbo Cricket's clips (adopt_cricket.py builds the model and calls write). Rotations are
degrees about the model's axes (the head toward -Y, +X its left, Z up), as adopt.Adopted.clip takes them.

The clips: idle (antennae feeling the air, the knife-jaws working, a foot tapping), walk (a fast tripod scuttle), attack
(the rip: it clings and wriggles, jaws scissoring), pounce (pressed flat, then thrown off its hind legs; the engine holds
the last pose in the air), hurt, die (over onto its back, legs folding)."""
import math, colorsys

Z3 = (0, 0, 0)
LEGS = [  # (leg, side +1 left / -1 right, phase in the tripod)
    ('leg_lf', 1, 0.0), ('leg_rm', -1, 0.0), ('leg_lh', 1, 0.0),
    ('leg_rf', -1, 0.5), ('leg_lm', 1, 0.5), ('leg_rh', -1, 0.5),
]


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


def lift(s, deg):
    """Raise a leg's foot by deg (its first bone rolls about the body's long axis)."""
    return (0, -s * deg, 0)


def swing(s, deg):
    """Swing a leg's foot toward the head (+) or the tail (-)."""
    return (0, 0, -s * deg)


def add(*rs):
    return tuple(sum(r[i] for r in rs) for i in range(3))


def _idle():
    L = 1.6
    d = {
        'body': cyc(L, 8, lambda p: ((1.5 * sn(p), 0, 0), (0, 0, 0.004 * sn(p * 2)))),
        'abdomen_a': cyc(L, 8, lambda p: (2 * sn(p * 2), 0, 0)),
        'ant_l_a': cyc(L, 12, lambda p: (8 * sn(p, 0.1), 0, 12 * sn(p))),
        'ant_l_b': cyc(L, 12, lambda p: (6 * sn(p * 2), 0, 14 * sn(p, -0.1))),
        'ant_r_a': cyc(L, 12, lambda p: (8 * sn(p, 0.4), 0, -12 * sn(p, 0.3))),
        'ant_r_b': cyc(L, 12, lambda p: (6 * sn(p * 2, 0.3), 0, -14 * sn(p, 0.2))),
        'jaw_l': cyc(L, 12, lambda p: (0, 0, 10 * up(p * 3))),
        'jaw_r': cyc(L, 12, lambda p: (0, 0, -10 * up(p * 3, 0.1))),
        'leg_lf_a': cyc(L, 12, lambda p: lift(1, 12 * up(p * 2) * (1 if p < 0.5 else 0))),     # it taps a foot
    }
    return L, d


def _walk():
    L, stride, high = 0.24, 24, 26
    d = {}
    for (leg, s, ph) in LEGS:
        k = 0.5 if leg.endswith('h') else 1.0             # the hind legs are carried more than walked on
        d[leg + '_a'] = cyc(L, 8, lambda p, s=s, ph=ph, k=k: add(swing(s, k * stride * math.cos((p + ph) * 2 * math.pi)),
                                                                 lift(s, k * high * up(p, ph + 0.25))))
        d[leg + '_b'] = cyc(L, 8, lambda p, s=s, ph=ph, k=k: lift(s, -k * high * 0.5 * up(p, ph + 0.25)))
    d['body'] = cyc(L, 8, lambda p: ((2 * sn(p * 2), 0, 4 * sn(p)), (0, 0, 0.006 * abs(sn(p)))))
    d['abdomen_a'] = cyc(L, 8, lambda p: (0, 0, -5 * sn(p)))
    d['ant_l_a'] = cyc(L, 8, lambda p: (-10, 0, 6 * sn(p)))
    d['ant_r_a'] = cyc(L, 8, lambda p: (-10, 0, -6 * sn(p)))
    return L, d


def _attack():
    """The rip: it clings and wriggles, the jaws scissoring twice; the hit lands at about 0.2 s."""
    L = 0.42
    d = {
        'body': [(0, Z3, Z3), (0.1, (3, 0, 6), (0, -0.02, 0)), (0.2, (4, 0, -6), (0, -0.025, 0)),
                 (0.3, (3, 0, 5), (0, -0.02, 0)), (L, Z3, Z3)],               # small: it clings, its feet stay down
        'head': [(0, Z3), (0.1, (18, 0, -14)), (0.2, (22, 0, 16)), (0.3, (16, 0, -10)), (L, Z3)],
        'jaw_l': [(0, Z3), (0.08, (0, 0, 32)), (0.15, (0, 0, -6)), (0.23, (0, 0, 30)), (0.3, (0, 0, -6)), (L, Z3)],
        'jaw_r': [(0, Z3), (0.08, (0, 0, -32)), (0.15, (0, 0, 6)), (0.23, (0, 0, -30)), (0.3, (0, 0, 6)), (L, Z3)],
        'abdomen_a': [(0, Z3), (0.1, (0, 0, -10)), (0.2, (0, 0, 10)), (0.3, (0, 0, -8)), (L, Z3)],
    }
    for (leg, s, ph) in LEGS:
        if leg.endswith('f'):                              # the front legs hook in
            d[leg + '_a'] = [(0, Z3), (0.1, add(lift(s, 20), swing(s, 25))), (0.2, add(lift(s, 6), swing(s, 10))), (L, Z3)]
    return L, d


def _pounce():
    """0.25 s pressed flat with the hind knees cocked, then thrown off them, front legs and jaws reaching."""
    L = 0.9
    d = {
        'body': [(0, Z3, Z3), (0.25, (6, 0, 0), (0, 0.03, -0.07)), (0.34, (-22, 0, 0), (0, -0.05, 0.05)), (L, (-14, 0, 0), (0, -0.05, 0.05))],
        'abdomen_a': [(0, Z3), (0.25, (-8, 0, 0)), (0.34, (10, 0, 0)), (L, (8, 0, 0))],
        'jaw_l': [(0, Z3), (0.3, (0, 0, 28)), (L, (0, 0, 28))],
        'jaw_r': [(0, Z3), (0.3, (0, 0, -28)), (L, (0, 0, -28))],
        'ant_l_a': [(0, Z3), (0.34, (-25, 0, 10)), (L, (-25, 0, 10))],
        'ant_r_a': [(0, Z3), (0.34, (-25, 0, -10)), (L, (-25, 0, -10))],
    }
    for (leg, s, ph) in LEGS:
        if leg.endswith('h'):                              # cocked, then kicked out behind
            d[leg + '_a'] = [(0, Z3), (0.25, (-14, 0, 0)), (0.34, (40, 0, 0)), (L, (34, 0, 0))]
            d[leg + '_b'] = [(0, Z3), (0.25, (-18, 0, 0)), (0.34, (50, 0, 0)), (L, (44, 0, 0))]
        elif leg.endswith('f'):                            # thrown forward to grab
            d[leg + '_a'] = [(0, Z3), (0.25, lift(s, -6)), (0.34, add(lift(s, 26), swing(s, 30))), (L, add(lift(s, 24), swing(s, 28)))]
        else:                                              # tucked
            d[leg + '_a'] = [(0, Z3), (0.34, add(lift(s, 30), swing(s, -20))), (L, add(lift(s, 30), swing(s, -20)))]
            d[leg + '_b'] = [(0, Z3), (0.34, lift(s, -40)), (L, lift(s, -40))]
    return L, d


def _hurt():
    L = 0.25
    return L, {
        'body': [(0, Z3, Z3), (0.08, (-10, 6, 0), (0, 0.04, 0.02)), (L, Z3, Z3)],
        'jaw_l': [(0, Z3), (0.08, (0, 0, 30)), (L, Z3)], 'jaw_r': [(0, Z3), (0.08, (0, 0, -30)), (L, Z3)],
        'ant_l_a': [(0, Z3), (0.08, (-20, 0, 15)), (L, Z3)], 'ant_r_a': [(0, Z3), (0.08, (-20, 0, -15)), (L, Z3)],
    }


def _die():
    """Over onto its back, the legs working at nothing, then folding in."""
    L = 1.0
    d = {
        'body': [(0, Z3, Z3), (0.15, (0, 50, 0), (0, 0, 0.08)), (0.4, (0, 150, 0), (0, 0, 0.06)), (0.5, (0, 178, 0), (0, 0, -0.02)),
                 (0.6, (0, 172, 0), (0, 0, -0.01)), (L, (0, 178, 0), (0, 0, -0.02))],
        'abdomen_a': [(0, Z3), (0.5, (-10, 0, 0)), (L, (6, 0, 0))],
        'jaw_l': [(0, Z3), (0.4, (0, 0, 30)), (L, (0, 0, 8))], 'jaw_r': [(0, Z3), (0.4, (0, 0, -30)), (L, (0, 0, -8))],
    }
    for i, (leg, s, ph) in enumerate(LEGS):
        d[leg + '_a'] = [(0, Z3), (0.3, lift(s, 30)), (0.5, lift(s, -10)), (0.65, lift(s, 25)), (0.8, lift(s, 0)), (L, lift(s, 40))]
        d[leg + '_b'] = [(0, Z3), (0.5, lift(s, -30)), (L, lift(s, -60))]
    return L, d


def write(a):
    for name, make in (('idle-loop', _idle), ('walk-loop', _walk), ('attack', _attack), ('pounce', _pounce),
                       ('hurt', _hurt), ('die', _die)):
        L, keys = make()
        a.clip(name, L, keys)


def paint(a, path):
    """A picture of the model from four sides, each bone's vertices in a colour of their own."""
    import bpy, mz, os
    from PIL import Image
    os.makedirs(os.path.dirname(path), exist_ok=True)
    m = a.meshes[0]
    names = [g.name for g in m.vertex_groups]
    col = {n: colorsys.hsv_to_rgb((i * 0.618) % 1, 0.85, 1.0) for i, n in enumerate(sorted(names))}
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
    for i, (frm, at) in enumerate([((0, -2.2, 0.5), (0, 0, 0.3)), ((2.2, 0, 0.4), (0, 0, 0.3)), ((-2.2, 0, 0.4), (0, 0, 0.3)),
                                    ((0, 0.01, 2.6), (0, 0, 0.2))]):
        shots.append('/tmp/cricket/_paint%d.png' % i)
        mz.preview(shots[-1], frm, at, (560, 420), 16)
    ims = [Image.open(s).convert('RGB') for s in shots]
    W, H = ims[0].size
    sheet = Image.new('RGB', (W * 2, H * 2))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * W, (i // 2) * H))
    sheet.save(path)
    m.data.materials.clear()                              # back to its own look before it is written
    for k in keep:
        m.data.materials.append(k)
    m.data.color_attributes.remove(ca)
