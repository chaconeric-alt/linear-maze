"""adopt_slorn_red.py - the Red-Bellied Slorn from Tripo (Eric, 5 Dec: "Red_Slorn"), mended, rigged and given its clips.
    python3 adopt_slorn_red.py            writes actors/slorn_red_tripo.glb
    python3 adopt_slorn_red.py paint      and a picture of which bone moves what, /tmp/rslorn/paint.png
    python3 adopt_slorn_red.py preview    and pictures of the poses in /tmp/rslorn
The source (actors/source/slorn_red_tripo.glb): 4,680 triangles, no skeleton. A bulb crowned with red egg-sacs and
blue-tipped spines, a beaked head thrust out in front on a short neck (the beak hooked, open, a row of needle teeth in
each half), the red belly-sac hanging under it, two red claw-arms at the front, dark tentacles all round; 1 unit long,
0.82 tall, facing -Y.

Mended: one tentacle's curled tip lay loose 5 cm off the end of its tentacle; it is turned to carry on the way the
tentacle runs and put back on its end.

Its skeleton is grown from its surface like the Green Slorn's (tentacles.py), with a body of three bones: the bulb,
the head on it (the neck blended between), and the lower beak under the head, so the beak can snap; and a bone for
the belly-sac, which swings. The spines on the head grow from the head; the egg-sacs ride the bulb. Clips:
slorn_clips.py, with the head's, beak's and sac's own motions (slorn_clips.RED) and the spit for its ranged attack."""
import sys, os
import bpy, bmesh
from mathutils import Vector
import adopt
import tentacles
import slorn_clips
from adopt_slorn import join_seams, small_maps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'slorn_red_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'slorn_red_tripo.glb')

BULB, BULB_R = Vector((0, -0.08, 0.58)), Vector((0.17, 0.2, 0.14))
HEAD, HEAD_R = Vector((0, -0.38, 0.58)), Vector((0.09, 0.15, 0.1))
BONES = [('head', 'body', (0, -0.25, 0.58), (0, -0.47, 0.60)),       # neck to the beak's tip
         ('jaw', 'head', (0, -0.33, 0.55), (0, -0.46, 0.47)),        # the lower beak, from its hinge
         ('sac', 'body', (0, -0.15, 0.46), (0, -0.15, 0.24))]        # the belly-sac, from where it hangs
LOOSE_TIP = Vector((-0.142, 0.097, 0.119))                            # the end of the tentacle the loose tip belongs on
STEP, LEAST, MAPS = 0.13, 10, 2048


def clamp(x):
    return max(0.0, min(1.0, x))


def within(p, c, r):
    q = p - c
    return (q.x / r.x) ** 2 + (q.y / r.y) ** 2 + (q.z / r.z) ** 2 < 1.0


def inside(p):
    return within(p, BULB, BULB_R) or within(p, HEAD, HEAD_R)


def mouth(y):
    """The height of the line between the upper and the lower teeth (it rises toward the back of the beak)."""
    return max(0.54, min(0.585, 0.556 + 0.45 * (y + 0.45)))


def jaw_share(p):
    """How much of the lower beak a vertex is: in front of the hinge, under the line of the mouth, above the throat,
    between the beak's sides; never the hooked tip of the upper beak, which hangs down in front of the lower."""
    if p.y < -0.468 and p.z > 0.505:
        return 0.0
    return (clamp((-0.325 - p.y) / 0.025) * clamp((mouth(p.y) - p.z) / 0.012 + 0.5) * clamp((p.z - 0.445) / 0.02)
            * clamp((0.085 - abs(p.x)) / 0.02))


def body_weights(p):
    """The bulb's vertices the bulb's; the head's the head's, blended over the neck; the lower beak's the jaw's."""
    h = clamp((-0.24 - p.y) / 0.06) if p.z > 0.42 else 0.0
    j = jaw_share(p)
    w = {'body': 1.0 - h, 'head': h * (1.0 - j), 'jaw': h * j}
    return {b: x for b, x in w.items() if x > 0.0}


def grows_from(p):
    return 'head' if p.y < -0.24 and p.z > 0.5 else 'body'


def loose_weights(mid):
    """Teeth go with their half of the beak; the belly-sac hangs from its own bone; the egg-sacs ride the bulb."""
    if mid.y < -0.37 and mid.z > 0.5 and abs(mid.x) < 0.04:
        return {'jaw': 1.0} if mid.z < mouth(mid.y) else {'head': 1.0}
    if -0.25 < mid.y < 0.05 and abs(mid.x) < 0.08 and mid.z < 0.5:
        return {'sac': 1.0}
    if -0.25 < mid.y < 0.05 and mid.z > 0.54:
        return {'body': 1.0}
    return None


def mend(m):
    """The loose curled tip put back on the end of its tentacle, turned to carry on the way the tentacle runs."""
    bm = bmesh.new()
    bm.from_mesh(m.data)
    bm.verts.ensure_lookup_table()
    W, Wi = m.matrix_world, m.matrix_world.inverted()
    P = [W @ v.co for v in bm.verts]
    adj = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    parts = sorted(tentacles.pieces(adj, set(range(len(P)))), key=len, reverse=True)
    main = parts[0]
    piece = min((p for p in parts[1:] if len(p) > 40), key=lambda p: min((P[i] - LOOSE_TIP).length for i in p))
    tip = min(main, key=lambda i: (P[i] - LOOSE_TIP).length)
    near = min(piece, key=lambda i: (P[i] - P[tip]).length)
    end = [i for i in main if (P[i] - P[tip]).length < 0.025]
    back = [i for i in main if 0.05 < (P[i] - P[tip]).length < 0.08 and abs(P[i].x - P[tip].x) < 0.06]
    run = (sum((P[i] for i in end), Vector()) / len(end) - sum((P[i] for i in back), Vector()) / len(back)).normalized()
    start = [i for i in piece if (P[i] - P[near]).length < 0.04]
    goes = (sum((P[i] for i in start), Vector()) / len(start) - P[near]).normalized()
    turn = goes.rotation_difference(run)
    for i in piece:
        bm.verts[i].co = Wi @ (P[tip] + turn @ (P[i] - P[near]) - run * 0.008)
    bm.to_mesh(m.data)
    bm.free()
    return len(piece)


def sort_strands(t):
    for st in t.strands:
        on_head = st.parent_bone == 'head'
        if st.parent_bone in ('body', 'head') and (st.root.z > BULB.z + 0.08 or (on_head and st.root.z > 0.6)):
            st.kind = 'crown'
        elif st.kind == 'arm' and len(st.bones) == 1 and (st.tip - st.root).length < 0.05:
            st.kind = 'crown'
    return t.strands


def rig(a):
    m = a.meshes[0]
    t = tentacles.Tentacles(m, inside, step=STEP, least=LEAST, body=('body', BULB, BULB + Vector((0, 0, 0.1))),
                            extra=BONES, attach=grows_from, core_weights=body_weights)
    w = t.weights(loose=loose_weights)
    at = {tuple(round(x, 5) for x in t.P[i]): wi for i, wi in w.items()}
    a.rerig(t.all_bones(), lambda p, followed: at.get(tuple(round(x, 5) for x in p)) or 'body')
    a.strands = sort_strands(t)
    a.center = BULB
    a.red = True
    return t


def build(args):
    a = adopt.Adopted(SRC)
    join_seams(a)
    mended = mend(a.meshes[0])
    rig(a)
    small_maps(MAPS)
    if 'paint' in args:
        adopt.paint(a, '/tmp/rslorn/paint.png', views=((0, -1.5, 0.6), (1.5, 0, 0.5), (0, 1.5, 0.5), (0.01, -0.15, 1.8),
                                                       (-1.1, -0.8, -0.2)), look_at=(0, 0, 0.4), res=(380, 380))
    slorn_clips.write(a)
    if 'preview' in args:
        os.makedirs('/tmp/rslorn', exist_ok=True)
        for nm, t_, frm in slorn_clips.SHOTS + slorn_clips.RED_SHOTS:
            a.preview('/tmp/rslorn/p_%s_%03d.png' % (nm.replace('-loop', ''), int(t_ * 100)), nm, t_,
                      look_from=frm, look_at=(0, -0.1, 0.45), res=(420, 400))
    tris = sum(len(p.vertices) - 2 for m in a.meshes for p in m.data.polygons)
    a.export(OUT)
    adopt.plain_jpegs(OUT)
    kinds = {}
    for st in a.strands:
        kinds[st.kind] = kinds.get(st.kind, 0) + 1
    print('adopted red slorn: %d triangles, %d bones, mended a tip of %d vertices, strands %s, clips %s'
          % (tris, len(a.ob.data.bones), mended, kinds, a.names))


if __name__ == '__main__':
    build(sys.argv[1:])
