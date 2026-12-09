"""kits_robotorium_atelier.py - SVELTE, the Robotorium's body booth, and the High Fashion Monoids' mannequins (Eric,
7 Dec: "There should be a place in the mall where regular Monoids can upgrade to a High Fashion body"; "Some of them
would be used for mannequins in the mall areas upstairs"). Part of the Robotorium kit (kits_robotorium.py's PROPS).

The booth (rt_svelte_booth): a tall black lacquer cabinet like a changing booth, gold-trimmed, a pink neon ring round
its crown; its front a doorway whose two smoked-glass doors slide apart (parts door_l, door_r: PropRemake opens them
for each Monoid that goes in and each that comes out); inside, a lit floor disc and a ring of light overhead. Over the
door the SVELTE sign takes a picture (its meta's "pictures": "top"). 1.9 wide, 1.7 deep, 3.4 tall, facing -Y.

The mannequins (rt_mannequin_<look>): each of the four High Fashion Monoids (actors/rt_hfm_<look>.glb, made first by
adopt_hfm.py) posed (one of its pose clips), the pose baked into a still mesh at its standing height (2.3 m), on a
round plinth; its lamps unlit, its colour map 1K (made small with Pillow, so Blender writes it as it reads it).

The centrepiece (rt_svelte_gala; Eric, 9 Dec: "a centerpiece of elegant monoid mannequins in evening wear that could be
put on a lit circular plate in the center of the floor ... just a display piece that would be visible from the outside
and be center in the store"): his Tripo model (kits/robotorium/source/svelte_gala.glb: five High Fashion Monoids, four
in gowns and one in its bare chassis, 4,644 triangles, a 4K map) kept whole and still, GALA tall, its map 2K, the lamps
in their hats' discs lit (hfm_glow's lamp map, but only on the discs: one gown is red-sequinned), on a round plinth of
black lacquer and gold with a lit plate on top ringed in SVELTE's pink neon, a warm light over it.
"""
import os
import bpy
import numpy as np
from mathutils import Matrix
from mz import Mesh
import kits_grand as G

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
P, LAMP = G.P, G.LAMP
HEIGHT = 2.3                       # a High Fashion Monoid's height: its def's scale (the model is 1.0 tall)
W, D, H = 1.9, 1.7, 3.4            # the booth
DW, DH = 1.1, 2.75                 # its doorway


def svelte_booth():
    m = Mesh('rt_svelte_booth')
    t = 0.12
    m.box((W, D, 0.16), at=(0, 0, 0.08), mat='gold', bevel=0.03)                    # the step
    for s in (-1, 1):                                                               # the sides
        m.box((t, D - 0.1, H - 0.16), at=(s * (W / 2 - t / 2), 0.05, 0.16 + (H - 0.16) / 2), mat='hull_dark', bevel=0.04)
        m.box((0.03, D - 0.1, 0.05), at=(s * (W / 2 + 0.005), 0.05, 2.4), mat='gold')
    m.box((W, t, H - 0.16), at=(0, D / 2 - t / 2, 0.16 + (H - 0.16) / 2), mat='hull_dark', bevel=0.04)      # the back
    side = (W - DW) / 2                                                             # the front, either side of the door
    for s in (-1, 1):
        m.box((side, t, H - 0.16), at=(s * (DW / 2 + side / 2), -D / 2 + t / 2, 0.16 + (H - 0.16) / 2), mat='hull_dark', bevel=0.03)
        m.box((0.04, 0.03, DH), at=(s * (DW / 2 + 0.02), -D / 2 - 0.005, 0.16 + DH / 2), mat='gold')
    m.box((DW, t, H - 0.16 - DH), at=(0, -D / 2 + t / 2, 0.16 + DH + (H - 0.16 - DH) / 2), mat='hull_dark')  # over the door
    m.box((W + 0.1, D + 0.1, 0.14), at=(0, 0, H + 0.07), mat='hull_dark', bevel=0.04)   # the crown
    m.box((W + 0.12, D + 0.12, 0.04), at=(0, 0, H - 0.02), mat='gold')
    m.box((W + 0.14, D + 0.14, 0.06), at=(0, 0, H + 0.17), mat='rt_glow_pk')          # its neon ring
    m.cyl(0.55, 0.03, at=(0, 0.05, 0.175), mat='rt_glow_pk', seg=28)                  # inside: the lit floor disc,
    m.ring(0.5, 0.03, at=(0, 0.05, H - 0.3), mat='rt_glow_pk', seg=28, tseg=6)       # ... and the ring overhead
    m.box((0.7, 0.03, 1.6), at=(0, D / 2 - t - 0.02, 1.3), mat='chrome')             # a mirror on the back wall
    m.box((DW + 0.04, 0.02, 0.04), at=(0, -D / 2 - 0.01, 0.16 + DH + 0.02), mat='gold')
    objs = [m.to_object()]
    parts = {}
    for name, s in (('door_l', -1), ('door_r', 1)):
        dm = Mesh(name)
        dm.box((DW / 2 - 0.01, 0.04, DH - 0.02), at=(s * DW / 4, -D / 2 + 0.03, 0.16 + DH / 2), mat='glass')
        dm.box((0.05, 0.06, DH - 0.02), at=(s * (DW / 2 - 0.03), -D / 2 + 0.03, 0.16 + DH / 2), mat='gold')
        dm.box((0.03, 0.065, DH - 0.02), at=(s * 0.016, -D / 2 + 0.03, 0.16 + DH / 2), mat='rt_glow_pk')
        objs.append(dm.to_object(origin=(0, 0, 0)))
        parts[name] = dict(move=(s * (DW / 2 - 0.06), 0, 0))
    pictures = {'top': dict(at=(0, -D / 2 - 0.02, 0.16 + DH + (H - 0.16 - DH) / 2), size=(W - 0.2, (W - 0.2) / 6), tilt=0, glow=1.0)}
    return dict(objects=objs, meta=dict(type='prop', name='SVELTE Body Booth', solid=(W, H, D), time=0.7, sound='door_slide',
                                        parts=parts, pictures=pictures, light=LAMP((0, -D / 2 - 0.6, 2.6), 0.6, 4.5, (1.0, 0.4, 0.8))))


def _small_map(img, size, path):
    """The image made `size` square with Pillow and loaded back: Blender writes what it read unchanged (a map it made
    smaller itself it writes with a colour profile Godot will not read)."""
    from PIL import Image
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    Image.fromarray((np.flipud(px[..., :3]) * 255).clip(0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(path, quality=90)
    out = bpy.data.images.load(path)
    out.pack()
    return out


def mannequin(look, pose, t=0.5):
    """`look` posed as `pose`, still, on a plinth."""
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'actors', 'rt_hfm_%s.glb' % look))
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    body = [o for o in bpy.data.objects if o.type == 'MESH' and o.vertex_groups][0]
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.vertex_groups]:
        bpy.data.objects.remove(o)                       # the importer's bone-shape sphere
    ad = arm.animation_data
    for tr in ad.nla_tracks:
        tr.mute = True
    ad.action = bpy.data.actions[pose]
    try:
        ad.action_slot = ad.action.slots[0]
    except Exception:
        pass
    bpy.context.scene.frame_set(int(round(t * 30)))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.transform(body.matrix_world)
    still = bpy.data.objects.new('rt_mannequin_%s' % look, me)
    bpy.context.scene.collection.objects.link(still)
    for o in [o for o in bpy.data.objects if o is not still]:
        bpy.data.objects.remove(o)
    plinth = 0.12
    me.transform(Matrix.Diagonal((HEIGHT, HEIGHT, HEIGHT, 1.0)))
    me.transform(Matrix.Translation((0, 0, plinth)))
    for mat in me.materials:                              # its own material, by a name of its own; lamps unlit
        mat.name = 'hfm_%s_mannequin' % look
        nt = mat.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        for link in list(bsdf.inputs['Emission Color'].links):
            nt.links.remove(link)
        bsdf.inputs['Emission Strength'].default_value = 0.0
        tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image is not None and 'glow' not in n.image.name)
        tex.image = _small_map(tex.image, 1024, '/tmp/rt_mannequin_%s.jpg' % look)
        for n in [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.name != tex.name]:     # (wrappers are new each time: by name)
            nt.nodes.remove(n)
    b = Mesh('plinth')
    b.cyl(0.5, plinth, at=(0, 0, plinth / 2), mat='hull_dark', seg=28)
    b.cyl(0.505, 0.025, at=(0, 0, plinth - 0.012), mat='gold', seg=28)
    return dict(objects=[still, b.to_object()],
                meta=dict(type='prop', name='Mannequin', solid=(0.9, HEIGHT + plinth, 0.9)))


GALA = 2.2                         # the centrepiece's mannequins, hat to hem; on a plinth PH tall
PH = 0.24


def _gala_glow(ob, img, top):
    """An emission map for the colour map: the red lamps lit (hfm_glow.lamp_map), where the faces above `top` (the
    hats' discs) lie on the map and nowhere else; made 1K with Pillow."""
    from PIL import Image, ImageDraw
    import hfm_glow
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    lit = hfm_glow.lamp_map(px)[..., :3]
    mask = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(mask)
    me = ob.data
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        if min(me.vertices[i].co.z for i in poly.vertices) > top:
            d.polygon([(uv[li].uv[0] * w, uv[li].uv[1] * h) for li in poly.loop_indices], fill=255)   # (rows from the bottom, as pixels)
    k = np.asarray(mask, dtype=np.float32)[..., None] / 255.0
    out = np.flipud(lit * k)
    path = '/tmp/rt_svelte_gala_glow.jpg'
    Image.fromarray((out * 255).clip(0, 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(path, quality=90)
    em = bpy.data.images.load(path)
    em.pack()
    return em


def _gala_plinth(r):
    b = Mesh('gala_plinth')
    b.cyl(r, PH - 0.06, at=(0, 0, (PH - 0.06) / 2), mat='rt_lacquer', seg=48)             # black lacquer
    b.cyl(r + 0.012, 0.035, at=(0, 0, 0.02), mat='gold', seg=48)                         # gold at its foot ...
    b.cyl(r + 0.012, 0.03, at=(0, 0, PH - 0.075), mat='gold', seg=48)                    # ... and its shoulder
    b.cyl(r - 0.1, 0.06, at=(0, 0, PH - 0.03), mat='rt_plate_lit', seg=48)               # the lit plate
    b.ring(r - 0.06, 0.025, at=(0, 0, PH - 0.02), mat='rt_glow_pk', seg=48, tseg=6)       # ringed in pink neon
    return b.to_object()


def svelte_gala():
    """Eric's evening-wear centrepiece, still, on its lit plate."""
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'kits', 'robotorium', 'source', 'svelte_gala.glb'))
    ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    ob.data.transform(ob.matrix_world)
    ob.parent = None
    ob.matrix_world = Matrix.Identity(4)
    for o in [o for o in bpy.data.objects if o is not ob]:
        bpy.data.objects.remove(o)
    co = np.array([v.co[:] for v in ob.data.vertices])
    lo, hi = co.min(0), co.max(0)
    k = GALA / (hi[2] - lo[2])
    foot = co[co[:, 2] < lo[2] + 0.2 * (hi[2] - lo[2])]                                   # hems and feet
    mid = (foot[:, :2].min(0) + foot[:, :2].max(0)) / 2
    reach = float(np.sqrt(((foot[:, :2] - mid) ** 2).sum(1)).max()) * k                  # how far out they stand
    ob.data.transform(Matrix.Translation((0, 0, PH)) @ Matrix.Diagonal((k, k, k, 1.0)) @ Matrix.Translation((-mid[0], -mid[1], -lo[2])))
    ob.name = ob.data.name = 'rt_svelte_gala'
    mat = ob.data.materials[0]
    mat.name = 'rt_svelte_gala'
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image is not None)
    em = nt.nodes.new('ShaderNodeTexImage')
    em.image = _gala_glow(ob, tex.image, PH + 0.8 * GALA)
    tex.image = _small_map(tex.image, 2048, '/tmp/rt_svelte_gala.jpg')
    if tex.inputs['Vector'].links:
        nt.links.new(tex.inputs['Vector'].links[0].from_socket, em.inputs['Vector'])
    nt.links.new(em.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 3.0
    r = round(reach + 0.15, 2)
    print('rt_svelte_gala: %d triangles, plinth %.2f m across' % (sum(len(p.vertices) - 2 for p in ob.data.polygons), 2 * r))
    h = PH + GALA
    return dict(objects=[ob, _gala_plinth(r)], meta=dict(
        type='prop', name='SVELTE Evening Wear', solid=(1.5 * r, h, 1.5 * r),             # the figures; the plinth's
        solids=[[0, PH / 2, 0, 1.96 * r, PH, 1.0 * r], [0, PH / 2, 0, 1.0 * r, PH, 1.96 * r]],   # round edge, roughly
        light=LAMP((0, -1.6, 3.5), 1.6, 7.0, (1.0, 0.9, 0.78))))


PROPS = {
    'rt_svelte_gala': svelte_gala,
    'rt_svelte_booth': svelte_booth,
    'rt_mannequin_blue': lambda: mannequin('blue', 'pose_strut'),
    'rt_mannequin_pink': lambda: mannequin('pink', 'pose_hip'),
    'rt_mannequin_yellow': lambda: mannequin('yellow', 'pose_brim'),
    'rt_mannequin_stylish': lambda: mannequin('stylish', 'pose_hip'),
}
