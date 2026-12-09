"""kit_preview.py - a contact sheet of one kit (and its monsters), each piece rendered with its triangles and materials
counted, like Marco's asset-pack sheets: for checking the models without the game, and for showing them.

    python3 tools/blender/kit_preview.py <kit> /tmp/sheet.png [names...]     (Cycles on the processor; a minute or two)

The kits it knows are in KITS below. Every piece is built again here (nothing is exported), the kit's picture is put
on the materials that name one so the labels show, and the piece is drawn from where it is meant to be seen: walls
from the room, floors from above, ceilings from below, furniture and monsters from the front left. Glow is real light
in the render, a little brighter than in game. Monsters are shown in their rest pose."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import importlib
import mz, cafe_art

KITS = {'cafe': ('kits_cafe', None), 'clinic': ('kits_clinic', 'actors_clinic'), 'warbunker': ('kits_warbunker', 'actors_warbunker'),
        'robotorium': ('kits_robotorium', None)}
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))

TILE = 300


def _picture(kit, mats):
    """Put the kit's picture on the materials that name one, as the game's KitMaterials does."""
    for name, p in mats.items():
        mat = bpy.data.materials.get(name)
        if not mat or 'texture' not in p:
            continue
        img = bpy.data.images.load(os.path.join(ROOT, 'kits', kit, p['texture']), check_existing=True)
        nt = mat.node_tree
        b = nt.nodes.get('Principled BSDF')
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
        if p.get('lit'):
            nt.links.new(tex.outputs['Color'], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = 1.3


def _linear():
    """The kits' colours are sRGB, as the game reads them; Blender's are linear. Convert, so the sheet shows the game's."""
    lin = lambda c: ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
    for mat in bpy.data.materials:
        b = mat.node_tree.nodes.get('Principled BSDF') if mat.node_tree else None
        for k in ('Base Color', 'Emission Color') if b else ():
            c = b.inputs[k].default_value
            b.inputs[k].default_value = (lin(c[0]), lin(c[1]), lin(c[2]), 1)


def _count():
    tris, mats = 0, set()
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
            mats |= {m.name for m in o.data.materials if m}
    return tris, len(mats)


def _bounds():
    lo, hi = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                lo = Vector(map(min, lo, w))
                hi = Vector(map(max, hi, w))
    return lo, hi


def _shoot(path, kind):
    lo, hi = _bounds()
    mid, size = (lo + hi) / 2, (hi - lo).length
    look = {'wall': Vector((0.25, -1.0, 0.1)), 'floor': Vector((0.3, -0.6, 1.0)), 'ceil': Vector((0.3, -0.7, -0.9))}.get(kind, Vector((-0.6, -1.0, 0.45)))
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 24
    sc.cycles.use_denoising = False
    sc.render.resolution_x = sc.render.resolution_y = TILE
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.lens = 50
    sc.collection.objects.link(cam)
    cam.location = mid + look.normalized() * size * 1.55
    cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.13, 0.13, 0.14, 1)
    sc.world = w
    for rot, e in (((50, 0, -30), 2.6), ((-40, 0, 150), 0.8)):
        sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
        sun.data.energy = e
        sun.rotation_euler = [math.radians(a) for a in rot]
        sc.collection.objects.link(sun)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main(kid, out, names):
    from PIL import Image, ImageDraw
    mod, acts = KITS[kid]
    kit = importlib.import_module(mod).KITS[kid]
    pieces = list(kit['tiles'].items()) + list(kit['props'].items())
    if acts:
        pieces += list(getattr(importlib.import_module(acts), 'ACTORS_' + acts.split('_', 1)[1].upper()).items())
    todo = [(n, f, n.split('_')[0]) for n, f in pieces if not names or n in names]
    cards = []
    for name, fn, kind in todo:
        mz.reset()
        mz.define_materials(kit['mats'])
        mz.ATLAS = kit.get('atlas', {})
        r = fn()
        if isinstance(r, mz.Mesh):
            r.to_object()
        _linear()
        _picture(kid, kit['mats'])
        tris, mats = _count()
        shot = '/tmp/cf_shot_%s.png' % name
        _shoot(shot, kind)
        cards.append((name, tris, mats, shot))
        print(name, tris, mats)
    cols = 6
    sheet = Image.new('RGB', (cols * TILE, ((len(cards) + cols - 1) // cols) * (TILE + 52)), (22, 22, 24))
    d = ImageDraw.Draw(sheet)
    f, g = cafe_art.font(cafe_art.BIG, 22), cafe_art.font(cafe_art.BIG, 18)
    for i, (name, tris, mats, shot) in enumerate(cards):          # the name, then its weight, under each picture
        x, y = (i % cols) * TILE, (i // cols) * (TILE + 52)
        sheet.paste(Image.open(shot).convert('RGB'), (x, y))
        d.text((x + 8, y + TILE + 2), name, font=f, fill=(230, 214, 184))
        d.text((x + 8, y + TILE + 27), '%s triangles · %d materials' % (format(tris, ','), mats), font=g, fill=(150, 200, 190))
    sheet.save(out)
    print('wrote', out)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    main(args[0], args[1] if len(args) > 1 else '/tmp/%s_sheet.png' % args[0], args[2:])
