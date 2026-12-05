"""adopt_snorg.py - the Stripped Hunting Snorg from Tripo (Eric, 4 Dec: "Striped_Hunting_Snorg"), rigged and given its
clips; and the Pack Leader, the same model in a darker, redder hide (bigger by its def).
    python3 adopt_snorg.py            writes actors/snorg_tripo.glb and actors/snorg_leader_tripo.glb
    python3 adopt_snorg.py paint      and a picture of which bone moves what, /tmp/snorg/paint.png
    python3 adopt_snorg.py preview    and pictures of the poses in /tmp/snorg
The source (actors/source/snorg_tripo.glb): 4,674 triangles, a lean, furred hunter on all fours, long clawed forelegs
reaching to the ground, digitigrade hind legs, a long jaw of needles hanging open, a bushy tail sweeping to the
ground; 1 unit long, 0.58 tall, facing -Y. Tripo rigged it as a person (hips, spine, two necks, head; clavicles, arms,
hands and fingers; thighs, calves, feet), and that rig is kept: its weights are good where it has bones. Its armature
sits turned a quarter in the file, so clips are keyed in world axes (Adopted's world_axes).
What it lacked is added: a jaw (the lower jaw, its teeth and tongue, out of the head's vertices), and a tail of four
bones (the tail, which followed the pelvis whole, shared down its length, each vertex by where it lies along it).
The 4K colour map is made 2K."""
import sys, os, math
import bpy, bmesh
from mathutils import Vector
import adopt
import snorg_clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'snorg_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'snorg_tripo.glb')
OUT_LEADER = os.path.join(ROOT, 'actors', 'snorg_leader_tripo.glb')
MAPS = 2048

JAW = ((0, -0.30, 0.40), (0, -0.47, 0.33))            # hinge to chin (world space, the source's units)
TAIL = [(0, 0.12, 0.33), (0, 0.21, 0.255), (0, 0.29, 0.165), (0, 0.37, 0.105), (0, 0.50, 0.065)]
TAIL_FROM = 0.12                                         # vertices behind this that followed the pelvis are the tail's


def jaw_share(p):
    """How much a vertex of the head belongs to the lower jaw: below the line of the mouth (the upper teeth's tips,
    falling a little toward the corners), in front of the throat; blended over a centimetre or two at both edges."""
    cut = 0.395 - 0.05 * (p.y + 0.5)
    clamp = lambda x: max(0.0, min(1.0, x))
    front = clamp((-0.28 - p.y) / 0.03)
    below = clamp((cut - p.z) / 0.012 + 0.5)
    above = clamp((p.z - 0.27) / 0.02)                   # not the throat and the chest's ruff under it
    inner = clamp((0.1 - abs(p.x)) / 0.02)               # nor the fur of the neck either side
    return front * below * above * inner


def tail_share(p):
    """{bone: weight} for a vertex of the tail: the bone of the stretch it lies along, shared with the next at a joint,
    and at the root with the pelvis."""
    best = None
    for k in range(len(TAIL) - 1):
        a, b = Vector(TAIL[k]), Vector(TAIL[k + 1])
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        d = (p - (a + ab * t)).length
        if best is None or d < best[0]:
            best = (d, k, t)
    _, k, t = best
    me = 'Tail%d' % (k + 1)
    before = 'Pelvis' if k == 0 else 'Tail%d' % k
    after = 'Tail%d' % (k + 2) if k + 2 < len(TAIL) else None
    if t < 0.25:
        w = 0.5 + 2 * t
        return {me: w, before: 1 - w}
    if t > 0.75 and after:
        w = 0.5 + 2 * (1 - t)
        return {me: w, after: 1 - w}
    return {me: 1.0}


def add_bones(a, bones):
    """New bones, [(name, parent, head, tail)] in world space, on the kept armature."""
    inv = a.ob.matrix_world.inverted()
    bpy.context.view_layer.objects.active = a.ob
    bpy.ops.object.mode_set(mode='EDIT')
    for name, parent, head, tail in bones:
        eb = a.ob.data.edit_bones.new(name)
        eb.head, eb.tail = inv @ Vector(head), inv @ Vector(tail)
        eb.parent = a.ob.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for name, *_ in bones:
        a.ob.pose.bones[name].rotation_mode = 'QUATERNION'


def pieces(m):
    """Each vertex's loose piece (teeth, claws, the tongue are pieces of their own), as {vertex: piece's middle}."""
    bm = bmesh.new()
    bm.from_mesh(m.data)
    bm.verts.ensure_lookup_table()
    W = m.matrix_world
    mid, seen = {}, set()
    for v in bm.verts:
        if v.index in seen:
            continue
        todo, got = [v], [v.index]
        seen.add(v.index)
        while todo:
            x = todo.pop()
            for e in x.link_edges:
                o = e.other_vert(x)
                if o.index not in seen:
                    seen.add(o.index)
                    got.append(o.index)
                    todo.append(o)
        c = sum((W @ bm.verts[i].co for i in got), Vector()) / len(got)
        for i in got:
            mid[i] = c if len(got) < 200 else None        # a small piece moves whole, by where its middle is
    bm.free()
    return mid


def reweigh(a):
    """The jaw's and the tail's vertices taken from the head's and the pelvis's."""
    m = a.meshes[0]
    W = m.matrix_world
    mid = pieces(m)
    groups = {g.name: g for g in m.vertex_groups}
    for n in ['Jaw', 'Tail1', 'Tail2', 'Tail3', 'Tail4']:
        groups[n] = m.vertex_groups.new(name=n)
    names = [g.name for g in m.vertex_groups]
    for v in m.data.vertices:
        if not v.groups:
            continue
        p = W @ v.co
        q = mid[v.index] or p
        top = names[max(v.groups, key=lambda g: g.weight).group]
        if top in ('Head', 'NeckTwist02') and jaw_share(q) > 0.0:
            s = jaw_share(q)
            for g in v.groups:
                g.weight *= (1.0 - s)
            groups['Jaw'].add([v.index], s, 'REPLACE')
        elif top == 'Pelvis' and q.y > TAIL_FROM:
            for g in list(v.groups):
                groups[names[g.group]].remove([v.index])
            for b, w in tail_share(q).items():
                groups[b].add([v.index], w, 'REPLACE')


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


def leader_hide(pic):
    """The Pack Leader's hide: darker, the pale fur dulled, the red of its stripped bands deeper."""
    from PIL import Image
    r, g, b = pic.split()
    return Image.merge('RGB', (r.point(lambda x: int(x * 0.6)), g.point(lambda x: int(x * 0.36)), b.point(lambda x: int(x * 0.34))))


def build(args):
    a = adopt.Adopted(SRC, world_axes=True)
    join_seams(a)
    tail = [('Tail%d' % (k + 1), 'Pelvis' if k == 0 else 'Tail%d' % k, TAIL[k], TAIL[k + 1]) for k in range(len(TAIL) - 1)]
    add_bones(a, [('Jaw', 'Head', JAW[0], JAW[1])] + tail)
    reweigh(a)
    small_maps(MAPS)
    if 'paint' in args:
        adopt.paint(a, '/tmp/snorg/paint.png', views=((0, -1.3, 0.4), (1.3, 0, 0.35), (0, 1.3, 0.4), (0.9, -0.9, 0.7)),
                    look_at=(0, 0, 0.27), res=(380, 340))
    snorg_clips.write(a)
    if 'preview' in args:
        os.makedirs('/tmp/snorg', exist_ok=True)
        for nm, t, frm in snorg_clips.SHOTS:
            a.preview('/tmp/snorg/p_%s_%03d.png' % (nm.replace('-loop', ''), int(t * 100)), nm, t,
                      look_from=frm, look_at=(0, -0.05, 0.25), res=(400, 340))
    a.export(OUT)
    adopt.plain_jpegs(OUT)                                # Godot will not read the maps as Blender writes them
    a.export(OUT_LEADER)
    adopt.plain_jpegs(OUT_LEADER, change=leader_hide)
    tris = sum(len(p.vertices) - 2 for m in a.meshes for p in m.data.polygons)
    print('adopted snorg: %d triangles, %d bones, clips %s' % (tris, len(a.ob.data.bones), a.names))


if __name__ == '__main__':
    build(sys.argv[1:])
