"""adopt_alpha.py - the Alpha Soldiers from Tripo (Eric, 4 Dec: androids, not cyborgs): rigged and given their clips.
    python3 adopt_alpha.py            writes actors/alpha_tripo.glb, alpha_brawler_tripo.glb, alpha_crawler_tripo.glb
    python3 adopt_alpha.py paint      and pictures of which bone moves what, /tmp/alpha/paint_*.png
    python3 adopt_alpha.py preview    and pictures of the poses in /tmp/alpha
The sources (actors/source/): alpha_tripo.glb, a whole android standing in a T-pose (19,521 triangles, no skeleton),
and alpha_crawler_tripo.glb, Tripo's "smart mesh" of a damaged one with no legs, propped on its arms with its wiring
hanging out of its waist (5,040 triangles, no skeleton). Both 1 unit tall, facing -Y (Blender's front), +X its left.

The Rifleman is the whole one, thinned to about a third. The Brawler is the same android with its right arm taken
off at the shoulder (until there is a model of its own). The Crawler is the damaged one as it is (it is already light).
Each gets a skeleton laid by hand with Mixamo's bone names (no "mixamorig:", which Godot cannot take), so library
animations could drive the whole one later; each vertex follows the bone nearest it less that part's thickness, shared
with the next bone along where two meet, so joints bend rather than tear. The standing one's arms are brought down to
its sides and that made its rest pose, so a clip that leaves an arm alone does not snap it back to the T."""
import sys, os, math
import bpy, bmesh
from mathutils import Vector, Euler
import adopt
import alpha_clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BLEND = 0.025                     # how far either side of a joint two bones share a vertex (model units: ~5 cm)

# (bone, parent, head, tail, thickness) in the source's own units
STANDING = [
    ('Hips', None, (0, 0.01, 0.48), (0, 0.01, 0.58), 0.11),
    ('Spine', 'Hips', (0, 0.01, 0.58), (0, 0.01, 0.66), 0.08),
    ('Spine1', 'Spine', (0, 0.01, 0.66), (0, 0.01, 0.74), 0.10),
    ('Spine2', 'Spine1', (0, 0.01, 0.74), (0, 0.01, 0.84), 0.11),
    ('Neck', 'Spine2', (0, 0.0, 0.84), (0, 0.0, 0.89), 0.03),
    ('Head', 'Neck', (0, 0.0, 0.89), (0, 0.0, 1.0), 0.05),
]
for s, n in ((1, 'Left'), (-1, 'Right')):
    STANDING += [
        (n + 'Shoulder', 'Spine2', (s * 0.03, 0.01, 0.80), (s * 0.14, 0.01, 0.80), 0.04),
        (n + 'Arm', n + 'Shoulder', (s * 0.14, 0.01, 0.80), (s * 0.275, 0.01, 0.795), 0.03),
        (n + 'ForeArm', n + 'Arm', (s * 0.275, 0.01, 0.795), (s * 0.355, 0.0, 0.79), 0.025),
        (n + 'Hand', n + 'ForeArm', (s * 0.355, 0.0, 0.79), (s * 0.43, -0.02, 0.778), 0.02),
        (n + 'UpLeg', 'Hips', (s * 0.08, 0.0, 0.50), (s * 0.09, -0.005, 0.28), 0.045),
        (n + 'Leg', n + 'UpLeg', (s * 0.09, -0.005, 0.28), (s * 0.10, 0.02, 0.075), 0.035),
        (n + 'Foot', n + 'Leg', (s * 0.10, 0.02, 0.075), (s * 0.10, -0.06, 0.02), 0.03),
        (n + 'ToeBase', n + 'Foot', (s * 0.10, -0.06, 0.02), (s * 0.10, -0.10, 0.01), 0.02),
    ]

CRAWLING = [
    ('Hips', None, (0, 0.25, 0.42), (0, 0.12, 0.60), 0.13),
    ('Spine', 'Hips', (0, 0.12, 0.60), (0, 0.0, 0.72), 0.14),
    ('Spine1', 'Spine', (0, 0.0, 0.72), (0, -0.12, 0.80), 0.15),
    ('Neck', 'Spine1', (0, -0.15, 0.82), (0, -0.24, 0.86), 0.04),
    ('Head', 'Neck', (0, -0.24, 0.86), (0, -0.36, 0.98), 0.08),
    ('Wires', 'Hips', (0, 0.27, 0.32), (0, 0.30, 0.16), 0.08),
    ('Wires1', 'Wires', (0, 0.30, 0.16), (0, 0.32, 0.0), 0.08),
]
for s, n, elbow, wrist, tip in ((1, 'Left', (0.40, -0.02, 0.53), (0.405, -0.09, 0.21), (0.40, -0.25, 0.12)),
                                (-1, 'Right', (-0.385, -0.05, 0.55), (-0.39, -0.17, 0.22), (-0.40, -0.32, 0.12))):
    sh = (s * 0.27, -0.12, 0.80)
    CRAWLING += [
        (n + 'Shoulder', 'Spine1', (s * 0.08, -0.10, 0.78), sh, 0.06),
        (n + 'Arm', n + 'Shoulder', sh, elbow, 0.05),
        (n + 'ForeArm', n + 'Arm', elbow, wrist, 0.04),
        (n + 'Hand', n + 'ForeArm', wrist, tip, 0.035),
    ]


def standing_may(bone, p):
    """Which bones a vertex of the standing one may follow: legs below the crotch on their own side, arms at shoulder
    height on theirs, the spine in the middle."""
    side = 1 if bone.startswith('Left') else -1 if bone.startswith('Right') else 0
    if any(k in bone for k in ('UpLeg', 'Leg', 'Foot', 'Toe')):
        return p.z < 0.53 and side * p.x > 0.0
    if any(k in bone for k in ('Shoulder', 'Arm', 'Hand')):
        return p.z > 0.70 and side * p.x > 0.03
    return abs(p.x) < 0.17 and p.z > 0.42


def crawling_may(bone, p):
    side = 1 if bone.startswith('Left') else -1 if bone.startswith('Right') else 0
    if any(k in bone for k in ('Arm', 'Hand')):
        return side * p.x > 0.21
    if 'Shoulder' in bone:
        return side * p.x > 0.10 and p.z > 0.6
    if bone.startswith('Wires'):
        return p.z < 0.33 and p.y > 0.12 and abs(p.x) < 0.22
    return abs(p.x) < 0.26


def _seg(p, a, b):
    a, b = Vector(a), Vector(b)
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def weigher(bones, may):
    """The bone nearest a vertex (less its part's thickness), shared with the next bone along within BLEND of a joint."""
    parent = {b[0]: b[1] for b in bones}

    def assign(p, followed):
        near = sorted((_seg(p, h, t) - r, n) for (n, par, h, t, r) in bones if may(n, p))
        if not near:
            return bones[0][0]
        d1, b1 = near[0]
        for d2, b2 in near[1:]:
            if parent.get(b2) == b1 or parent.get(b1) == b2:
                if d2 - d1 < BLEND:
                    w = 0.5 + 0.5 * (d2 - d1) / BLEND
                    return {b1: w, b2: 1.0 - w}
                break
        return b1
    return assign


def join_seams(a):
    """Tripo's surface comes split at its texture seams; joined, it thins and bends without cracks."""
    for m in a.meshes:
        bm = bmesh.new()
        bm.from_mesh(m.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(m.data)
        bm.free()


def take_off(a, bones):
    """Remove these bones and everything that follows them most (the Brawler's lost arm)."""
    for m in a.meshes:
        names = [g.name for g in m.vertex_groups]
        bm = bmesh.new()
        bm.from_mesh(m.data)
        dl = bm.verts.layers.deform.active
        gone = [v for v in bm.verts if v[dl] and names[max(v[dl].items(), key=lambda kv: kv[1])[0]] in bones]
        bmesh.ops.delete(bm, geom=gone, context='VERTS')
        bm.to_mesh(m.data)
        bm.free()
        for b in bones:                                   # what the shoulder shared with the arm goes back to it
            if b in m.vertex_groups:
                m.vertex_groups.remove(m.vertex_groups[b])
    bpy.context.view_layer.objects.active = a.ob
    bpy.ops.object.mode_set(mode='EDIT')
    for b in bones:
        a.ob.data.edit_bones.remove(a.ob.data.edit_bones[b])
    bpy.ops.object.mode_set(mode='OBJECT')


def pose_as_rest(a, rots):
    """Pose these bones (degrees about the model's axes) and make that the rest pose: the mesh is baked in it."""
    ob = a.ob
    for name, r in rots.items():
        pb = ob.pose.bones[name]
        rest = pb.bone.matrix_local.to_3x3()
        pb.rotation_quaternion = (rest.inverted() @ Euler([math.radians(x) for x in r], 'XYZ').to_matrix() @ rest).to_quaternion()
    bpy.context.view_layer.update()
    for m in a.meshes:
        bpy.context.view_layer.objects.active = m
        bpy.ops.object.modifier_apply(modifier='Armature')
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for m in a.meshes:
        m.modifiers.new('Armature', 'ARMATURE').object = ob


def build(kind, args):
    src = 'alpha_crawler_tripo.glb' if kind == 'crawler' else 'alpha_tripo.glb'
    out = {'rifleman': 'alpha_tripo.glb', 'brawler': 'alpha_brawler_tripo.glb', 'crawler': 'alpha_crawler_tripo.glb'}[kind]
    a = adopt.Adopted(os.path.join(ROOT, 'actors', 'source', src))
    join_seams(a)
    if kind == 'crawler':
        a.rerig([b[:4] for b in CRAWLING], weigher(CRAWLING, crawling_may))
    else:
        a.decimate(0.31)                                  # about 6,000 triangles
        a.rerig([b[:4] for b in STANDING], weigher(STANDING, standing_may))
        if kind == 'brawler':
            take_off(a, ['RightArm', 'RightForeArm', 'RightHand'])
        arms = {'LeftArm': (0, 70, 0)} if kind == 'brawler' else {'LeftArm': (0, 70, 0), 'RightArm': (0, -70, 0)}
        pose_as_rest(a, arms)
    if 'paint' in args:
        alpha_clips.paint(a, '/tmp/alpha/paint_%s.png' % kind)
    alpha_clips.write(a, kind)
    if 'preview' in args:
        os.makedirs('/tmp/alpha', exist_ok=True)
        for nm, t in alpha_clips.SHOTS[kind]:
            a.preview('/tmp/alpha/p_%s_%s_%02d.png' % (kind, nm.replace('-loop', ''), int(t * 100)), nm, t,
                      look_from=(1.6, -2.4, 1.2), look_at=(0, 0, 0.45))
    tris = sum(len(p.vertices) - 2 for m in a.meshes for p in m.data.polygons)
    path = os.path.join(ROOT, 'actors', out)
    a.export(path)
    adopt.plain_jpegs(path)                               # Godot will not read the maps as Blender writes them
    print('adopted %s: %d triangles, %d bones, clips %s' % (kind, tris, len(a.ob.data.bones), a.names))


if __name__ == '__main__':
    args = sys.argv[1:]
    for kind in [k for k in ('rifleman', 'brawler', 'crawler') if k in args] or ['rifleman', 'brawler', 'crawler']:
        build(kind, args)
