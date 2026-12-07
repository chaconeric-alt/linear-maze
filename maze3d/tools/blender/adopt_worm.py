"""adopt_worm.py - the Receipt Worm from Tripo (Eric, 7 Dec: "It slithers rapidly across the floor like an undulating
snake and can rear up to attack!"), rigged and given its clips (worm_clips.py).
    python3 adopt_worm.py            writes actors/rt_worm_tripo.glb
    python3 adopt_worm.py paint      and a picture of which bone moves what, /tmp/worm/paint.png
    python3 adopt_worm.py preview    and pictures of the poses in /tmp/worm
The source (actors/source/rt_worm_tripo.glb): 4,844 triangles, one 4K colour map; a worm of printed till receipts,
1.0 long, 0.27 thick at its head, tapering to a point, hooked spines down both flanks and along its back, a round
lamprey's mouth of teeth at its blunt end, which faces -Y (+X its left, Z up). It came with no skeleton. One is built
here (Adopted.rerig): a short root bone at its middle; four bones forward from it to the head, and a mouth inside the
ring of teeth; five back from it to the tip. Each vertex follows the bone of the stretch of body it lies along,
shared with the next across each joint; the teeth and the lips round them follow the mouth. The colour map is made 2K."""
import sys, os
import bpy, bmesh
import adopt
import worm_clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'rt_worm_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'rt_worm_tripo.glb')
MAPS = 2048
Z = 0.13                                                 # its middle line, the whole length (measured)

FRONT = [('neck1', 0.0, -0.13), ('neck2', -0.13, -0.26), ('neck3', -0.26, -0.39), ('head', -0.39, -0.5)]
BACK = [('tail1', 0.0, 0.12), ('tail2', 0.12, 0.24), ('tail3', 0.24, 0.35), ('tail4', 0.35, 0.45), ('tail5', 0.45, 0.52)]


def bones():
    out = [('body', None, (0, 0.0, Z), (0, 0.0, Z + 0.08))]
    for chain in (FRONT, BACK):
        for k, (n, y0, y1) in enumerate(chain):
            out.append((n, 'body' if k == 0 else chain[k - 1][0], (0, y0, Z), (0, y1, Z)))
    out.append(('mouth', 'head', (0, -0.46, Z), (0, -0.53, Z)))
    return out


BONES = bones()
SPANS = [(n, min(y0, y1), max(y0, y1)) for n, y0, y1 in FRONT + BACK]
BLEND = 0.035                                            # how far either side of a joint two bones share a vertex


def assign(p, _followed):
    """{bone: weight} by where along the worm it lies; the ring of teeth and the lips round it go with the mouth."""
    r = ((p.x) ** 2 + (p.z - Z) ** 2) ** 0.5
    if p.y < -0.455 and r < 0.085:
        return 'mouth'
    y = min(max(p.y, -0.5), 0.52)
    for i, (n, lo, hi) in enumerate(SPANS):
        if lo <= y <= hi:
            break
    w = {n: 1.0}
    chain = FRONT if n in [c[0] for c in FRONT] else BACK
    names = [c[0] for c in chain]
    k = names.index(n)
    inner, outer = (hi, lo) if chain is FRONT else (lo, hi)   # the joint toward the middle, the one toward the end
    t_in = abs(y - inner)
    if t_in < BLEND:
        nb = names[k - 1] if k > 0 else ('tail1' if chain is FRONT else 'neck1')
        s = 0.5 * (1 - t_in / BLEND)
        w = {n: 1 - s, nb: s}
    t_out = abs(y - outer)
    if t_out < BLEND and k + 1 < len(names):
        s = 0.5 * (1 - t_out / BLEND)
        w = {n: 1 - s, names[k + 1]: s}
    return w


def join_seams(a):
    for m in a.meshes:
        bm = bmesh.new()
        bm.from_mesh(m.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(m.data)
        bm.free()


def build(args):
    a = adopt.Adopted(SRC)
    join_seams(a)
    a.rerig(BONES, assign)
    for im in bpy.data.images:
        im.name = 'Receipt_Worm_basecolor'            # (Tripo named it by a number)
        if im.size[0] > MAPS:
            im.scale(MAPS, MAPS)
    if 'paint' in args:
        adopt.paint(a, '/tmp/worm/paint.png', views=((0.9, -0.9, 0.5), (1.3, 0, 0.3), (0, 0, 1.4), (-0.9, 0.9, 0.5)),
                    look_at=(0, 0, 0.12), res=(380, 340))
    worm_clips.write(a)
    if 'preview' in args:
        os.makedirs('/tmp/worm', exist_ok=True)
        for nm, t, frm in worm_clips.SHOTS:
            a.preview('/tmp/worm/p_%s_%03d.png' % (nm.replace('-loop', ''), int(round(t * 100))), nm, t,
                      look_from=frm, look_at=(0, -0.05, 0.15), res=(400, 340))
    a.export(OUT)
    adopt.plain_jpegs(OUT)                                # Godot will not read the maps as Blender writes them


if __name__ == '__main__':
    build(sys.argv[1:])
