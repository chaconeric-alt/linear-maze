"""adopt_rat.py - the Mall Rat from Tripo (Eric, 7 Dec: "It can run on four limbs and then stand on two legs to grab
items to take! Its tail whips back and forth as it moves"), rigged and given its clips (rat_clips.py).
    python3 adopt_rat.py            writes actors/rt_rat_tripo.glb
    python3 adopt_rat.py paint      and a picture of which bone moves what, /tmp/rat/paint.png
    python3 adopt_rat.py preview    and pictures of the poses in /tmp/rat
The source (actors/source/rt_rat_tripo.glb): 4,858 triangles, one 4K colour map; a hairless, tattooed rat on all fours,
1.0 long with its tail, 0.52 tall at the ears, facing -Y (+X its left, Z up), its forepaws reaching, a long tail
curling up at the end. It came with no skeleton. One is built here (Adopted.rerig): hips > spine > neck > head > jaw;
six tail bones; upper arm, forearm and paw each side; thigh, shin and foot each side. Each vertex follows the bones
nearest it, blended between the two nearest, among those it can belong to (a leg only on its own side, the tail only
behind the hips, the jaw only below the line of the mouth). The colour map is made 2K."""
import sys, os
import bpy, bmesh
from mathutils import Vector
import adopt
import rat_clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'rt_rat_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'rt_rat_tripo.glb')
MAPS = 2048

# (name, parent, head, tail), world space in the source's units (it is 1.0 long)
SPINE = [('hips', None, (0, 0.16, 0.25), (0, -0.02, 0.32)),
         ('spine', 'hips', (0, -0.02, 0.32), (0, -0.17, 0.33)),
         ('neck', 'spine', (0, -0.17, 0.33), (0, -0.29, 0.36)),
         ('head', 'neck', (0, -0.29, 0.36), (0, -0.5, 0.36)),
         ('jaw', 'head', (0, -0.36, 0.325), (0, -0.48, 0.31))]
TAIL = [(0, 0.17, 0.21), (0, 0.24, 0.11), (0, 0.32, 0.045), (0, 0.41, 0.04), (0, 0.48, 0.1), (0, 0.47, 0.19), (0, 0.39, 0.2)]


def legs():
    """A foreleg and a hind leg each side: s = 1 its left (+X), -1 its right."""
    out = []
    for side, s in (('L', 1), ('R', -1)):
        sh, el, wr, tip = (s * 0.08, -0.15, 0.27), (s * 0.15, -0.21, 0.16), (s * 0.17, -0.26, 0.07), (s * 0.18, -0.31, 0.02)
        hp, kn, an, toe = (s * 0.07, 0.1, 0.24), (s * 0.14, 0.05, 0.14), (s * 0.15, 0.08, 0.035), (s * 0.16, -0.07, 0.01)
        out += [('arm_' + side, 'spine', sh, el), ('fore_' + side, 'arm_' + side, el, wr), ('paw_' + side, 'fore_' + side, wr, tip),
                ('thigh_' + side, 'hips', hp, kn), ('shin_' + side, 'thigh_' + side, kn, an), ('foot_' + side, 'shin_' + side, an, toe)]
    return out


BONES = SPINE + [('tail%d' % (k + 1), 'hips' if k == 0 else 'tail%d' % k, TAIL[k], TAIL[k + 1]) for k in range(len(TAIL) - 1)] + legs()


def seg_dist(p, a, b):
    a, b = Vector(a), Vector(b)
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def allowed(name, p):
    """Can a vertex at p belong to this bone at all?"""
    side = name[-2:]
    if side in ('_L', '_R'):
        if (p.x > 0) != (side == '_L') or abs(p.x) < 0.055:
            return False                                 # a leg: on its own side, off the middle of the body
        if name.startswith(('arm', 'fore', 'paw')):
            return p.y < -0.05 and p.z < 0.3
        return p.y > -0.12 and p.z < 0.27
    if name.startswith('tail'):
        return p.y > 0.15 and abs(p.x) < 0.07 and (p.z < 0.24 or p.y > 0.3)
    if name == 'jaw':
        return p.y < -0.37 and p.z < 0.335 - 0.12 * (-0.37 - p.y)       # below the line of the mouth
    if name == 'head':
        return p.y < -0.22
    return True


def assign(p, _followed):
    """{bone: weight}: the two nearest bones it can belong to, blended by nearness (the nearer far more)."""
    near = sorted((seg_dist(p, h, t), n) for n, _, h, t in BONES if allowed(n, p))
    if not near:
        return 'hips'
    (d0, b0), rest = near[0], near[1:]
    if not rest:
        return b0
    d1, b1 = rest[0]
    w0, w1 = 1.0 / (d0 + 0.004) ** 4, 1.0 / (d1 + 0.004) ** 4
    if w1 / (w0 + w1) < 0.04:
        return b0
    return {b0: w0 / (w0 + w1), b1: w1 / (w0 + w1)}


def join_seams(a):
    for m in a.meshes:
        bm = bmesh.new()
        bm.from_mesh(m.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(m.data)
        bm.free()


def small_maps(size):
    for im in bpy.data.images:
        if im.size[0] > size:
            im.scale(size, size)


def build(args):
    a = adopt.Adopted(SRC)
    join_seams(a)
    a.rerig(BONES, assign)
    small_maps(MAPS)
    if 'paint' in args:
        adopt.paint(a, '/tmp/rat/paint.png', views=((0, -1.3, 0.35), (1.3, 0, 0.3), (0, 1.3, 0.35), (0.9, -0.9, 0.7)),
                    look_at=(0, 0, 0.24), res=(380, 340))
    rat_clips.write(a)
    if 'preview' in args:
        os.makedirs('/tmp/rat', exist_ok=True)
        for nm, t, frm in rat_clips.SHOTS:
            a.preview('/tmp/rat/p_%s_%03d.png' % (nm.replace('-loop', ''), int(t * 100)), nm, t,
                      look_from=frm, look_at=(0, -0.05, 0.25), res=(400, 340))
    a.export(OUT)
    adopt.plain_jpegs(OUT)                                # Godot will not read the maps as Blender writes them


if __name__ == '__main__':
    build(sys.argv[1:])
