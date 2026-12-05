"""adopt_cricket.py - the Turbo Cricket from Tripo (actors/source/cricket_tripo.glb, Eric, 4 Dec): simplified, given
the leg it was missing, rigged from scratch and given its clips.
    python3 adopt_cricket.py            writes actors/cricket_tripo.glb (its maps beside it at 1K)
    python3 adopt_cricket.py paint      and a picture of which bone moves what, /tmp/cricket/paint.png
    python3 adopt_cricket.py preview    and pictures of the poses in /tmp/cricket
The file: about 1 unit long, the head toward -Y (Blender's front), +X its left, Z up; the actor def scales it to a
foot or so. What Tripo gave it: 8,575 triangles in 454 pieces split along their texture seams, five legs (the left
middle one is not there) and a rig that put the right hind leg on the body. So: the seams are joined, it is thinned to
about a third, the right middle leg is copied across to make the left one, and a new skeleton is laid by hand: a
body, the head with two knife-jaws and two antennae, a two-bone abdomen, six three-bone legs. Each vertex follows the
bone nearest it (a leg's bones only outside the body's width), so the chitin moves as plates."""
import sys, os, math
import bpy, bmesh
from mathutils import Vector
import adopt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'cricket_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'cricket_tripo.glb')
THIN = 0.33                       # of the triangles kept: about 3,000 with the new leg (crickets come in fours)
MAPS = 1024                       # its maps: a foot-long thing seldom fills more of the screen than this

# (bone, parent, head, tail, reach): reach is how thick the part is, so a fat body wins its own surface from a thin leg
LEG = [  # (side, place, hip, knee, ankle, foot) measured on the model; the left middle one mirrors the right
    ('l', 'f', (0.09, -0.25, 0.37), (0.276, -0.282, 0.335), (0.242, -0.36, 0.063), (0.30, -0.37, 0.0)),
    ('r', 'f', (-0.10, -0.255, 0.37), (-0.276, -0.323, 0.32), (-0.235, -0.371, 0.085), (-0.27, -0.40, 0.0)),
    ('r', 'm', (-0.10, 0.0, 0.30), (-0.231, -0.013, 0.279), (-0.254, -0.021, 0.145), (-0.311, -0.055, 0.0)),
    ('l', 'm', (0.10, 0.0, 0.30), (0.231, -0.013, 0.279), (0.254, -0.021, 0.145), (0.311, -0.055, 0.0)),
    ('l', 'h', (0.12, -0.02, 0.34), (0.272, 0.11, 0.667), (0.347, 0.136, 0.067), (0.37, 0.135, 0.0)),
    ('r', 'h', (-0.12, -0.02, 0.34), (-0.168, 0.262, 0.655), (-0.147, 0.378, 0.073), (-0.108, 0.411, 0.0)),
]
BONES = [
    ('body', None, (0, 0.08, 0.40), (0, -0.34, 0.49), 0.13),
    ('head', 'body', (0, -0.36, 0.50), (0, -0.47, 0.42), 0.10),
    ('jaw_l', 'head', (0.02, -0.44, 0.43), (0.05, -0.52, 0.36), 0.04),
    ('jaw_r', 'head', (-0.02, -0.44, 0.43), (-0.05, -0.52, 0.36), 0.04),
    ('ant_l_a', 'head', (0.04, -0.42, 0.53), (0.20, -0.36, 0.69), 0.012),
    ('ant_l_b', 'ant_l_a', (0.20, -0.36, 0.69), (0.38, -0.27, 0.61), 0.012),
    ('ant_r_a', 'head', (-0.04, -0.42, 0.53), (-0.20, -0.36, 0.70), 0.012),
    ('ant_r_b', 'ant_r_a', (-0.20, -0.36, 0.70), (-0.40, -0.27, 0.61), 0.012),
    ('abdomen_a', 'body', (0, 0.10, 0.39), (0, 0.29, 0.31), 0.15),
    ('abdomen_b', 'abdomen_a', (0, 0.29, 0.31), (0, 0.48, 0.23), 0.13),
]
for (s, p, hip, knee, ankle, foot) in LEG:
    n = 'leg_%s%s' % (s, p)
    thick = 0.045 if p == 'h' else 0.03
    BONES += [(n + '_a', 'body', hip, knee, thick), (n + '_b', n + '_a', knee, ankle, 0.025), (n + '_c', n + '_b', ankle, foot, 0.02)]


def _seg(p, a, b):
    a, b = Vector(a), Vector(b)
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def assign(p, followed):
    """The bone nearest the vertex, less its part's thickness; inside the body's width only the body's own bones."""
    best, bd = 'body', 1e9
    for (name, parent, h, t, reach) in BONES:
        if name.startswith('leg') and abs(p.x) < 0.09:
            continue
        d = _seg(p, h, t) - reach
        if d < bd:
            best, bd = name, d
    return best


def join_seams(a):
    """Tripo's surface comes in pieces split at its texture seams; joined, it thins without cracks."""
    for m in a.meshes:
        bm = bmesh.new()
        bm.from_mesh(m.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(m.data)
        bm.free()


def sixth_leg(a):
    """The left middle leg is missing: the right middle one, everything its new bones will move from where it leaves
    the body, copied across (its root then sits inside the body on the left, so no gap shows)."""
    m = a.meshes[0]
    W, Wi = m.matrix_world, m.matrix_world.inverted()
    bm = bmesh.new()
    bm.from_mesh(m.data)
    keep = {v for v in bm.verts if assign(W @ v.co, None).startswith('leg_rm')}
    faces = [f for f in bm.faces if all(v in keep for v in f.verts)]
    new = bmesh.ops.duplicate(bm, geom=faces)
    nv = [g for g in new['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in nv:
        w = W @ v.co
        v.co = Wi @ Vector((-w.x, w.y, w.z))
    bmesh.ops.reverse_faces(bm, faces=[g for g in new['geom'] if isinstance(g, bmesh.types.BMFace)])
    bm.to_mesh(m.data)
    bm.free()
    return len(faces)


def small_maps(size):
    for im in bpy.data.images:
        if im.size[0] > size:
            im.scale(size, size)


a = adopt.Adopted(SRC)
join_seams(a)
a.decimate(THIN)
copied = sixth_leg(a)
a.rerig([(n, p, h, t) for (n, p, h, t, r) in BONES], assign)
small_maps(MAPS)
import cricket_clips                                      # the clips, kept apart: this file is the build
if 'paint' in sys.argv[1:]:
    cricket_clips.paint(a, '/tmp/cricket/paint.png')
cricket_clips.write(a)
if 'preview' in sys.argv[1:]:
    os.makedirs('/tmp/cricket', exist_ok=True)
    for nm, t in (('idle-loop', 0.5), ('walk-loop', 0.06), ('walk-loop', 0.18), ('attack', 0.1), ('attack', 0.2),
                  ('pounce', 0.25), ('pounce', 0.6), ('hurt', 0.08), ('die', 1.0)):
        a.preview('/tmp/cricket/p_%s_%02d.png' % (nm.replace('-loop', ''), int(t * 100)), nm, t,
                  look_from=(1.3, -1.5, 0.9), look_at=(0, 0, 0.3))
tris = sum(len(p.vertices) - 2 for m in a.meshes for p in m.data.polygons)
a.export(OUT)
adopt.plain_jpegs(OUT)                                    # Godot will not read the maps as Blender writes them
print('adopted cricket: %d triangles, %d faces copied for the left middle leg, bones %s, clips %s'
      % (tris, copied, [b[0] for b in BONES], a.names))
