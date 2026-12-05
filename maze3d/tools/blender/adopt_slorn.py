"""adopt_slorn.py - the Slorn from Tripo (Eric, 4 Dec: "Green_Slorn"), rigged and given its clips.
    python3 adopt_slorn.py            writes actors/slorn_tripo.glb
    python3 adopt_slorn.py paint      and a picture of which bone moves what, /tmp/slorn/paint.png
    python3 adopt_slorn.py preview    and pictures of the poses in /tmp/slorn
The source (actors/source/slorn_tripo.glb): 4,621 triangles, a bulb with a snout and two tusks in front, a crown of
spines, eyes, and some twenty tentacles hanging and curling from under it, two long ones streaming behind; 1 unit
long, 0.79 tall, facing -Y (Blender's front). Tripo gave it a Mixamo skeleton (a person's, laid through the
tentacles), which is thrown away.

Its skeleton is grown from its surface (tentacles.py): the bulb is the body bone; every tentacle, spine and feeler gets
a chain of bones from where it leaves the bulb to its tip, two arms fused near the bulb sharing their first bones. The
chains are sorted by where they start: the snout (the one straight out in front of the bulb) and the feelers round its
mouth, the crown's spines (on top), and the arms (the rest). The clips (slorn_clips.py) move each kind its own way;
every arm's chain carries a travelling wave, so the tentacles writhe as it hangs and stream and ripple as it moves.
The 4K colour map is made 2K."""
import sys, os
import bpy, bmesh
from mathutils import Vector
import adopt
import tentacles
import slorn_clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'slorn_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'slorn_tripo.glb')

CORE = Vector((0, -0.06, 0.53))           # the bulb: everything inside this ellipsoid is the body
CORE_R = Vector((0.18, 0.24, 0.18))
STEP = 0.13                               # a bone about every 13 cm of the source (about 30 cm in the game)
LEAST = 10                                # end patches smaller than this are folded into the bone before
MAPS = 2048


def inside(p):
    q = p - CORE
    return (q.x / CORE_R.x) ** 2 + (q.y / CORE_R.y) ** 2 + (q.z / CORE_R.z) ** 2 < 1.0


def join_seams(a):
    """Tripo's surface comes split at its texture seams; joined, the bands find whole rings round each arm."""
    for m in a.meshes:
        bm = bmesh.new()
        bm.from_mesh(m.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(m.data)
        bm.free()


def sort_strands(t):
    """Snout, its feelers, the crown's spines and the arms, by where each starts on the bulb."""
    snout = None
    for st in t.strands:
        r = st.root
        if st.parent_bone == t.body and r.y < CORE.y - 0.18 and abs(r.x) < 0.08 and r.z > 0.45:
            st.kind, snout = 'snout', st
        elif r.z > CORE.z + 0.08 and st.parent_bone == t.body:
            st.kind = 'crown'
    for st in t.strands:
        if snout and st.parent_bone in snout.bones:
            st.kind = 'feeler'
        elif st.kind == 'arm' and len(st.bones) == 1 and (st.tip - st.root).length < 0.05:
            st.kind = 'crown'                 # a stub on the bulb's flank moves like a spine
    return t.strands


def rig(a):
    m = a.meshes[0]
    t = tentacles.Tentacles(m, inside, step=STEP, least=LEAST, body=('body', CORE, CORE + Vector((0, 0, 0.12))))
    w = t.weights()
    at = {tuple(round(x, 5) for x in t.P[i]): wi for i, wi in w.items()}

    def assign(p, followed):
        return at.get(tuple(round(x, 5) for x in p)) or t.body
    a.rerig(t.all_bones(), assign)
    a.strands = sort_strands(t)
    a.center = CORE
    return t


def small_maps(size):
    for im in bpy.data.images:
        if im.size[0] > size:
            im.scale(size, size)


def build(args):
    a = adopt.Adopted(SRC)
    join_seams(a)
    t = rig(a)
    small_maps(MAPS)
    if 'paint' in args:
        adopt.paint(a, '/tmp/slorn/paint.png', views=((0, -1.5, 0.6), (1.5, 0, 0.5), (0, 1.5, 0.5), (0.01, -0.15, 1.8),
                                                      (1.1, -0.8, -0.3)), look_at=(0, 0, 0.4), res=(380, 380))
    slorn_clips.write(a)
    if 'preview' in args:
        os.makedirs('/tmp/slorn', exist_ok=True)
        for nm, t_, frm in slorn_clips.SHOTS:
            a.preview('/tmp/slorn/p_%s_%03d.png' % (nm.replace('-loop', ''), int(t_ * 100)), nm, t_,
                      look_from=frm, look_at=(0, 0, 0.4), res=(420, 400))
    tris = sum(len(p.vertices) - 2 for m in a.meshes for p in m.data.polygons)
    a.export(OUT)
    adopt.plain_jpegs(OUT)                                # Godot will not read the maps as Blender writes them
    kinds = {}
    for st in a.strands:
        kinds[st.kind] = kinds.get(st.kind, 0) + 1
    print('adopted slorn: %d triangles, %d bones, strands %s, clips %s' % (tris, len(a.ob.data.bones), kinds, a.names))


if __name__ == '__main__':
    build(sys.argv[1:])
