"""adopt_larva.py - the Slorn Larva from Tripo (Eric, 5 Dec: "Green_Slorn_Larva"), rigged and given its clips.
    python3 adopt_larva.py            writes actors/larva_tripo.glb
    python3 adopt_larva.py paint      and a picture of which bone moves what, /tmp/larva/paint.png
    python3 adopt_larva.py preview    and pictures of the poses in /tmp/larva
The source (actors/source/slorn_larva_tripo.glb): 5,018 triangles, no skeleton, one 1K colour map (both kept). A fat grub of eight
swollen rings, tapering to a point behind; on its blunt front a fleshy mouth ringed with some twenty short tentacles,
like an anemone's. 1 unit long, 0.72 tall, lying along X with its mouth at -X: turned here to face -Y (Blender's front).

Eric: "I see it moving sort of like an accordion as its face tentacles wiggle." So its skeleton is two things:
- the body, a chain of six bones along it (head, seg1, body, seg3, seg4, tail), every vertex shared between the two
  nearest by where it lies along the body, so the rings close up and open out like bellows (larva_clips.py);
- the tentacles, grown from the surface (tentacles.py) as chains from the mouth, all hung on the head bone. Which
  vertices are tentacle and which are body is told by thickness: from each vertex a ray goes straight in, and where it
  comes out the other side within 7 cm (a tentacle is 1 to 5 cm thick, the body 30 cm and more), it is tentacle."""
import sys, os, math
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import adopt
import tentacles
import larva_clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'slorn_larva_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'larva_tripo.glb')

THIN = 0.07                               # thinner than this, straight through, is tentacle
STEP = 0.045                              # a tentacle bone about every 4.5 cm of the source (3.6 cm in the game)
LEAST = 6                                 # end patches smaller than this fold into the bone before


def axis_z(y):
    """The height of the body's middle line, from the fat front (0.34) to the point behind (0.28)."""
    return 0.34 - 0.12 * max(0.0, y)


def at(y):
    return Vector((0.0, y, axis_z(y)))


# The body's bones, front to back, each from its joint with the one before (its pivot) to the next. The root is
# 'body' in the middle; 'seg1' and 'head' hang forward from it, 'seg3', 'seg4' and 'tail' back.
BODY = [('body', None, 0.05, -0.10), ('seg1', 'body', -0.10, -0.24), ('head', 'seg1', -0.24, -0.40),
        ('seg3', 'body', 0.05, 0.19), ('seg4', 'seg3', 0.19, 0.33), ('tail', 'seg4', 0.33, 0.50)]   # parents first
# Where along the body each bone holds the most: a vertex between two of these is shared by them in proportion.
MIDDLE = [('head', -0.32), ('seg1', -0.17), ('body', -0.025), ('seg3', 0.12), ('seg4', 0.26), ('tail', 0.41)]
MOUTH = Vector((0.0, -0.37, 0.49))


def body_weights(p):
    """{bone: weight} for a vertex of the body: shared by the two bones whose middles it lies between."""
    y = p.y
    if y <= MIDDLE[0][1]:
        return {'head': 1.0}
    if y >= MIDDLE[-1][1]:
        return {'tail': 1.0}
    for (a, ya), (b, yb) in zip(MIDDLE, MIDDLE[1:]):
        if ya <= y <= yb:
            t = (y - ya) / (yb - ya)
            t = t * t * (3 - 2 * t)                         # smooth, so a ring bends rather than creases
            return {a: 1.0 - t, b: t}
    return {'body': 1.0}


def turn_and_join(a):
    """Turned to face -Y, and its surface joined where Tripo split it at the texture's seams."""
    for m in a.meshes:
        m.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z'))
        bm = bmesh.new()
        bm.from_mesh(m.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(m.data)
        bm.free()
        m.data.update()


def thin_points(m):
    """The vertices (as rounded positions) that are tentacle: thin straight through."""
    bm = bmesh.new()
    bm.from_mesh(m.data)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    out = set()
    for v in bm.verts:
        n = v.normal
        if n.length < 0.5:
            continue
        hit = tree.ray_cast(v.co - n * 1e-4, -n, THIN)
        if hit[0] is not None:
            out.add(key(v.co))
    bm.free()
    return out


def key(p):
    return tuple(round(x, 5) for x in p)


def rig(a):
    m = a.meshes[0]
    thin = thin_points(m)

    def inside(p):
        return key(p) not in thin
    extra = [(n, par, tuple(at(h)), tuple(at(t))) for n, par, h, t in BODY if n != 'body']
    root = [b for b in BODY if b[0] == 'body'][0]
    t = tentacles.Tentacles(m, inside, step=STEP, least=LEAST, body=('body', at(root[2]), at(root[3])), extra=extra,
                            attach=lambda p: 'head', core_weights=body_weights)
    w = t.weights(rounds=3)
    by = {key(t.P[i]): wi for i, wi in w.items()}

    def assign(p, followed):
        return by.get(key(p)) or body_weights(p)
    a.rerig(t.all_bones(), assign)
    for st in t.strands:
        st.kind = 'feeler'
    a.strands = t.strands
    a.center = MOUTH
    return t


def build(args):
    a = adopt.Adopted(SRC)
    turn_and_join(a)
    t = rig(a)
    if 'paint' in args:
        adopt.paint(a, '/tmp/larva/paint.png', views=((0, -1.3, 0.5), (1.3, -0.3, 0.5), (0.01, -0.2, 1.6), (-0.9, -0.9, 0.2)),
                    look_at=(0, -0.1, 0.35), res=(400, 380))
    larva_clips.write(a)
    if 'preview' in args:
        os.makedirs('/tmp/larva', exist_ok=True)
        for nm, t_, frm in larva_clips.SHOTS:
            a.preview('/tmp/larva/p_%s_%03d.png' % (nm.replace('-loop', ''), int(t_ * 100)), nm, t_,
                      look_from=frm, look_at=(0, -0.05, 0.3), res=(420, 360))
    tris = sum(len(p.vertices) - 2 for m in a.meshes for p in m.data.polygons)
    a.export(OUT)
    adopt.plain_jpegs(OUT)                                # Godot will not read the maps as Blender writes them
    lens = sorted(len(st.bones) for st in a.strands)
    print('adopted larva: %d triangles, %d bones, %d tentacles (bones each %s), clips %s' % (
        tris, len(a.ob.data.bones), len(a.strands), lens, a.names))


if __name__ == '__main__':
    build(sys.argv[1:])
