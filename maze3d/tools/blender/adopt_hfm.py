"""adopt_hfm.py - the High Fashion Monoids from Tripo (Eric, 7 Dec: "ultra thin" Monoids who dress in impeccable robot
fashion; regular Monoids are too lazy to work, these are far too cool to do any kind of labour, and very lazy too; some
stand as mannequins in the mall upstairs, some are seen running around; "the red lit areas should glow").
    python3 adopt_hfm.py [blue pink yellow stylish] [paint] [preview]    writes actors/rt_hfm_<look>.glb
Four looks, each its own model (actors/source/rt_hfm_<look>.glb, about 4,900 triangles and one 4K colour map each):
the same lanky, clawed, skeletal body under a wide tilted disc of a head with a red lamp in its crown and another under
its front rim; blue in a cropped puffer jacket, pink in a long coat with a fur collar, yellow in a strapped rain
trench, and the stylish one bare (the new chassis itself). Each is 1.0 tall, faces -Y (+X its left, Z up). Only the
stylish one came rigged (a Mixamo skeleton); all four are rigged here alike (Adopted.rerig) on one skeleton with
Mixamo's names and no fingers, fitted to each (FIT: where its shoulders, elbows, wrists, knees and ankles are, read
off pictures of it with a grid), so one set of clips (hfm_clips.py) serves all four. Each vertex follows the bones
nearest it, blended among the three nearest it can belong to (an arm or a leg only on its own side, an arm only as
far out as its sleeve), weighed by each bone's girth; the disc follows the head alone; a long coat below the waist
rides the hips as much as the legs, so it swings rather than splits. The red lit areas are made to glow (glow): an
emission map from the colour map's lamp red. The colour map is made 2K."""
import sys, os
import bpy, bmesh
from mathutils import Vector
import adopt
import hfm_clips
import hfm_glow

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
LOOKS = ['blue', 'pink', 'yellow', 'stylish']
MAPS = 2048

# Each look's joints, its left side (+X), from its middle line cx: the arm (shoulder, elbow, wrist, claw tips), the
# leg (knee, ankle, ball, toe), the neck (base, top) and the head's end (the middle of the disc); "sleeve": how far
# from the arm's line its sleeve reaches; "hem": how low its coat comes (below it there is only leg).
LEG = dict(hip=(0.045, 0.033, 0.501), knee=(0.043, 0.049, 0.294), ankle=(0.045, 0.115, 0.068), ball=(0.058, 0.056, 0.0175),
           toe=(0.066, -0.022, 0.0175))
FIT = {
    'stylish': dict(cx=0.0058, sleeve=0.05, hem=1.0, arm=((0.066, 0.076, 0.70), (0.113, 0.072, 0.532), (0.143, 0.079, 0.357), (0.152, 0.09, 0.26)),
                    neck=((0, 0.076, 0.739), (0.004, 0.06, 0.815)), head=(0.006, 0.03, 0.92)),
    'blue': dict(cx=0.0, sleeve=0.095, hem=0.46, arm=((0.085, 0.09, 0.69), (0.155, 0.12, 0.52), (0.192, 0.14, 0.37), (0.2, 0.15, 0.26)),
                 neck=((0, 0.08, 0.74), (0, 0.07, 0.82)), head=(0, 0.05, 0.92),
                 knee=(0.045, 0.07, 0.28), ankle=(0.05, 0.16, 0.07), ball=(0.065, 0.07, 0.018), toe=(0.075, -0.02, 0.018)),
    'pink': dict(cx=0.0, sleeve=0.065, hem=0.13, arm=((0.09, 0.08, 0.69), (0.14, 0.09, 0.52), (0.17, 0.12, 0.36), (0.17, 0.13, 0.26)),
                 neck=((0, 0.1, 0.74), (0, 0.07, 0.82)), head=(0, 0.0, 0.94),
                 knee=(0.042, 0.06, 0.29), ankle=(0.045, 0.13, 0.065)),
    'yellow': dict(cx=0.0, sleeve=0.065, hem=0.13, arm=((0.09, 0.07, 0.69), (0.13, 0.07, 0.52), (0.152, 0.07, 0.36), (0.155, 0.08, 0.26)),
                   neck=((0, 0.1, 0.74), (0, 0.07, 0.82)), head=(0, 0.01, 0.93),
                   knee=(0.042, 0.06, 0.29), ankle=(0.045, 0.12, 0.065)),
}
GIRTH = {'Hips': 0.09, 'Spine': 0.09, 'Spine1': 0.1, 'Spine2': 0.11, 'Neck': 0.04, 'Head': 0.06, 'Shoulder': 0.05,
         'Arm': 0.05, 'ForeArm': 0.05, 'Hand': 0.05, 'UpLeg': 0.05, 'Leg': 0.04, 'Foot': 0.035, 'ToeBase': 0.035}


def fit(look):
    f = dict(LEG)
    f.update(FIT[look])
    return f


def skeleton(f):
    """[(name, parent, head, tail)] in the source's units."""
    cx = f['cx']

    def at(p, s=1):
        return (cx + s * p[0], p[1], p[2])
    b = [('Hips', None, at((0, 0.033, 0.52)), at((0, 0.03, 0.552))),
         ('Spine', 'Hips', at((0, 0.03, 0.552)), at((0, 0.03, 0.61))),
         ('Spine1', 'Spine', at((0, 0.03, 0.61)), at((0, 0.049, 0.665))),
         ('Spine2', 'Spine1', at((0, 0.049, 0.665)), at((0, 0.07, 0.725))),
         ('Neck', 'Spine2', at(f['neck'][0]), at(f['neck'][1])),
         ('Head', 'Neck', at(f['neck'][1]), at(f['head']))]
    sh, el, wr, tip = f['arm']
    for side, s in (('Left', 1), ('Right', -1)):
        b += [(side + 'Shoulder', 'Spine2', at((0.018, 0.072, 0.723), s), at(sh, s)),
              (side + 'Arm', side + 'Shoulder', at(sh, s), at(el, s)),
              (side + 'ForeArm', side + 'Arm', at(el, s), at(wr, s)),
              (side + 'Hand', side + 'ForeArm', at(wr, s), at(tip, s)),
              (side + 'UpLeg', 'Hips', at(f['hip'], s), at(f['knee'], s)),
              (side + 'Leg', side + 'UpLeg', at(f['knee'], s), at(f['ankle'], s)),
              (side + 'Foot', side + 'Leg', at(f['ankle'], s), at(f['ball'], s)),
              (side + 'ToeBase', side + 'Foot', at(f['ball'], s), at(f['toe'], s))]
    return b


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def assign_for(f):
    segs = {n: (Vector(h), Vector(t)) for n, _, h, t in skeleton(f)}
    cx = f['cx']

    def girth(n):
        return GIRTH[n.replace('Left', '').replace('Right', '')]

    def allowed(n, p, dist, sleeve):
        if n.startswith(('Left', 'Right')) and (p.x - cx > 0) != n.startswith('Left'):
            return False                                  # a limb only on its own side
        if n.endswith(('Arm', 'ForeArm', 'Hand')):
            if dist > f['sleeve'] + (0.02 if n.endswith('Hand') else 0.0):
                return False                              # an arm only as far out as its sleeve
            if sleeve is not None and not sleeve.get(tuple(round(c, 5) for c in p), True):
                return False                              # near the arm, but not on its sleeve: the coat beside it
        return True

    def assign(p, _followed, _nrm):
        if p.z > 0.84 or (p.z > 0.76 and p.y < -0.06):
            return 'Head'                                 # the disc, rigid
        cands = []
        for n, (h, t) in segs.items():
            dd = seg_dist(p, h, t)
            if allowed(n, p, dd, f.get('on_sleeve')):
                cands.append((dd / girth(n), n, dd))
        cands.sort()
        ws = {n: 1.0 / max(s, 0.02) ** 4 for s, n, _ in cands[:3]}
        top = cands[0]
        if f['hem'] < p.z < 0.5 and top[1].endswith(('UpLeg', 'Leg')) and top[2] > 0.03:
            share = min(0.65, (top[2] - 0.03) / 0.06)      # a coat, not the leg in it: it rides the hips as well
            tot = sum(ws.values())
            ws = {n: w / tot * (1 - share) for n, w in ws.items()}
            ws['Hips'] = ws.get('Hips', 0.0) + share
        tot = sum(ws.values())
        return {n: w / tot for n, w in ws.items() if w / tot > 0.01}
    return assign


def sleeves(a, f):
    """Which vertices are on an arm's sleeve: {position: bool}. A long coat hangs right beside the arm, as near its
    line as the sleeve is, so nearness cannot tell them apart; the surface can. Seeds: vertices near an arm's line that
    face out from it (the sleeve's outside all round; the coat's side faces the arm). A vertex is on the sleeve if it
    is within REACH of a seed walking over the surface: across the sleeve, but not round through the armpit to the
    coat beside it (nor at all, where the coat is a piece of its own)."""
    import heapq
    REACH = 0.04
    m = a.meshes[0]
    wm = m.matrix_world
    nm = wm.to_3x3().inverted().transposed()
    P = [wm @ v.co for v in m.data.vertices]
    N = [(nm @ v.normal).normalized() for v in m.data.vertices]
    adj = [[] for _ in P]
    for e in m.data.edges:
        i, j = e.vertices
        dl = (P[i] - P[j]).length
        adj[i].append((j, dl))
        adj[j].append((i, dl))
    segs = {n: (Vector(h), Vector(t)) for n, _, h, t in skeleton(f)}
    ok = {}
    for side, s in (('Left', 1), ('Right', -1)):
        chain = [segs[side + b] for b in ('Arm', 'ForeArm', 'Hand')]
        dist = [float('inf')] * len(P)
        heap = []
        for i, p in enumerate(P):
            if (p.x - f['cx']) * s <= 0 or p.z > f['arm'][0][2] - 0.03:
                continue
            best = None
            for h, t in chain:
                k = max(0.0, min(1.0, (p - h).dot(t - h) / (t - h).length_squared))
                out = p - (h + (t - h) * k)
                if best is None or out.length < best.length:
                    best = out
            if best.length < f['sleeve'] and (best.length < 0.012 or N[i].dot(best.normalized()) > 0.2):
                dist[i] = 0.0
                heap.append((0.0, i))
        heapq.heapify(heap)
        while heap:
            d0, i = heapq.heappop(heap)
            if d0 > dist[i] or d0 > REACH:
                continue
            for j, dl in adj[i]:
                if d0 + dl < dist[j]:
                    dist[j] = d0 + dl
                    heapq.heappush(heap, (d0 + dl, j))
        for i, p in enumerate(P):
            if (p.x - f['cx']) * s > 0:
                ok[tuple(round(c, 5) for c in p)] = dist[i] <= REACH
    return ok


def soften(a, k=0.5, times=2):
    """Blur the weights a little over the surface (each vertex k of the way to its neighbours' average, `times` over),
    so no seam between bones tears when they part; then at most four bones a vertex, adding up to one."""
    import numpy as np
    m = a.meshes[0]
    groups = list(m.vertex_groups)
    W = np.zeros((len(m.data.vertices), len(groups)), dtype=np.float32)
    for v in m.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    ed = np.array([e.vertices[:] for e in m.data.edges], dtype=np.int64)
    deg = np.bincount(ed.ravel(), minlength=len(W)).astype(np.float32)
    for _ in range(times):
        acc = np.zeros_like(W)
        np.add.at(acc, ed[:, 0], W[ed[:, 1]])
        np.add.at(acc, ed[:, 1], W[ed[:, 0]])
        has = deg > 0
        W[has] = (1 - k) * W[has] + k * acc[has] / deg[has, None]
    for i in range(len(W)):
        row = W[i]
        keep = np.argsort(row)[-4:]
        mask = np.zeros_like(row)
        mask[keep] = row[keep]
        tot = mask.sum()
        W[i] = mask / tot if tot > 0 else row
    for gi, g in enumerate(groups):
        idx = np.nonzero(W[:, gi] > 0.004)[0]
        g.remove(list(range(len(W))))
        for i in idx:
            g.add([int(i)], float(W[i, gi]), 'REPLACE')


def join_seams(a):
    for m in a.meshes:
        bm = bmesh.new()
        bm.from_mesh(m.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(m.data)
        bm.free()


def build(look, args):
    f = fit(look)
    a = adopt.Adopted(os.path.join(ROOT, 'actors', 'source', 'rt_hfm_%s.glb' % look))
    join_seams(a)
    f['on_sleeve'] = sleeves(a, f)
    a.rerig(skeleton(f), assign_for(f), normals=True)
    soften(a)
    for im in bpy.data.images:
        im.name = 'HFM_%s_basecolor' % look
        if im.size[0] > MAPS:
            im.scale(MAPS, MAPS)
    hfm_glow.glow(a, look)
    if 'paint' in args:
        adopt.paint(a, '/tmp/hfm/paint_%s.png' % look, views=((0, -2.6, 0.5), (2.6, 0, 0.5), (0, 2.6, 0.5), (1.8, -1.8, 1.0)),
                    look_at=(0, 0, 0.5), res=(360, 440))
    hfm_clips.write(a)
    if 'preview' in args:
        os.makedirs('/tmp/hfm', exist_ok=True)
        for nm, t, frm in hfm_clips.SHOTS:
            a.preview('/tmp/hfm/p_%s_%s_%03d.png' % (look, nm.replace('-loop', ''), int(round(t * 100))), nm, t,
                      look_from=frm, look_at=(0, 0, 0.45), res=(360, 440))
    out = os.path.join(ROOT, 'actors', 'rt_hfm_%s.glb' % look)
    a.export(out)
    adopt.plain_jpegs(out)                                # Godot will not read the maps as Blender writes them


if __name__ == '__main__':
    args = sys.argv[1:]
    for look in [x for x in args if x in LOOKS] or LOOKS:
        build(look, args)
