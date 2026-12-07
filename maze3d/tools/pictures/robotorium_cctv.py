"""robotorium_cctv.py - what Landing Zone 1's Security Office monitors show (the Robotorium design, "2. Landing Zone 1":
"Its monitors cycle: Concourse C's halls with a Gamma passing, the sealed doors of Area X, the lit bar of the Platinum
Lounge, and one camera that shows only wriggling darkness"). Each view is built and rendered in Blender (bpy, Cycles)
from plain shapes and the kits' own models, then made a security camera's picture with Pillow: grey-green, grainy,
scan-lined, with the camera's name and the time burnt in. Into games/havenot/pictures/:

  rt_cam_c1.png, rt_cam_c2.png, rt_cam_c3.png   Concourse C, a Chatterpillar Gamma crossing it (three frames)
  rt_cam_x.png                                  Area X's sealed doors
  rt_cam_lounge.png                             the Platinum Lounge's bar, lit, empty
  rt_cam_dark1.png .. rt_cam_dark3.png          the camera that shows only something wriggling in the dark

Every shape comes from fixed numbers and seeds, so a rebuild draws the same pictures.

    python3 tools/pictures/robotorium_cctv.py              (600 x 400 each, a minute or two)
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vista_kit as K                                                       # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'havenot', 'pictures')
MONO = os.path.join(ROOT, 'tools', 'blender', 'fonts', 'Silkscreen-Regular.ttf')
W, H = 600, 400


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.0, 0.0, 0.0, 1)
    sc.world = w
    return sc


def model(path, at, turn=0.0, scale=1.0):
    """One of the kits' models, put at `at` turned `turn` degrees."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, path))
    for o in set(bpy.data.objects) - before:
        if o.parent is None:
            o.location = Vector(at)
            o.rotation_euler[2] += math.radians(turn)
            o.scale = (scale, scale, scale)


def camera(sc, at, look, lens=18):
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    c.data.lens = lens
    sc.collection.objects.link(c)
    c.location = at
    c.rotation_euler = (Vector(look) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c


def lamp(sc, at, energy, color, kind='POINT', size=0.3):
    l = bpy.data.lights.new('l', kind)
    l.energy = energy
    l.color = color
    l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l)
    o.location = at
    sc.collection.objects.link(o)
    return o


def hall(m, length, width, height, mats):
    """A corridor along +Y from y = 0: floor, walls, ceiling."""
    K.box('floor', (width, length, 0.1), (0, length / 2, -0.05), mats['floor'])
    K.box('ceil', (width, length, 0.1), (0, length / 2, height + 0.05), mats['ceil'])
    for s in (-1, 1):
        K.box('wall', (0.1, length, height), (s * width / 2, length / 2, height / 2), mats['wall'])


# ---------------------------------------------------------------- Concourse C, and the Gamma crossing it
def gamma(at, turn, mats, seed):
    """A Chatterpillar Gamma: human-sized, a chain of plated segments, a pair of legs to each, its front reared."""
    rnd = random.Random(seed)
    yaw = math.radians(turn)
    for k in range(9):
        t = k / 8
        rise = 1.15 * max(0.0, 1 - k / 3.0)
        p = Vector((at[0] + math.cos(yaw) * k * 0.42, at[1] + math.sin(yaw) * k * 0.42, 0.45 + rise))
        p.z += 0.05 * math.sin(k * 1.7 + seed)
        r = 0.34 - 0.12 * t
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=16, ring_count=8)
        o = bpy.context.object
        o.scale = (1.0, 1.0, 0.8)
        o.data.materials.append(mats['shell'])
        for s in (-1, 1):
            side = Vector((-math.sin(yaw), math.cos(yaw), 0)) * s
            knee = p + side * (r + 0.25) + Vector((0, 0, 0.12))
            foot = Vector((knee.x + side.x * 0.15 + rnd.uniform(-0.1, 0.1), knee.y + side.y * 0.15, 0.0))
            for a, b in ((p, knee), (knee, foot)):
                d = b - a
                bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=d.length, location=(a + b) / 2)
                c = bpy.context.object
                c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
                c.data.materials.append(mats['shell'])
    head = Vector((at[0] - math.cos(yaw) * 0.35, at[1] - math.sin(yaw) * 0.35, 1.75))
    for s in (-1, 1):                                       # its mandibles
        bpy.ops.mesh.primitive_cone_add(radius1=0.06, depth=0.45, location=head + Vector((0, 0, 0)) +
                                        Vector((-math.sin(yaw), math.cos(yaw), 0)) * s * 0.12)
        o = bpy.context.object
        o.rotation_euler = (math.radians(100), 0, yaw + math.radians(90 + s * 20))
        o.data.materials.append(mats['shell'])


def concourse_c(path, where):
    sc = fresh()
    mats = {'floor': K.mat('f', (0.12, 0.1, 0.1), 0.2, 0.4), 'ceil': K.mat('c', (0.08, 0.08, 0.08)),
            'wall': K.mat('w', (0.25, 0.22, 0.2), 0.1, 0.6), 'shell': K.mat('s', (0.08, 0.07, 0.06), 0.5, 0.25),
            'red': K.mat('r', (0.3, 0.02, 0.02), emit=(1.0, 0.08, 0.05), strength=6.0),
            'shop': K.mat('sh', (0.05, 0.05, 0.06), 0.3, 0.2)}
    hall(None, 40, 12, 7, mats)
    for k in range(5):                                       # shop fronts, shuttered, their signs lit red
        for s in (-1, 1):
            y = 4 + k * 7
            K.box('front', (0.2, 5.5, 4.5), (s * 5.85, y, 2.25), mats['shop'])
            if not (s > 0 and k == 0):                       # (none on the wall under the camera)
                K.box('sign', (0.12, 4.0, 0.6), (s * 5.7, y, 5.2), mats['red'] if (k + s) % 3 else mats['wall'])
    for k in range(6):                                       # ceiling strips, half of them out
        if k % 2 == 0:
            K.box('strip', (0.3, 3.0, 0.05), (0, 3 + k * 6.5, 6.9), mats['red'])
    model('kits/robotorium/models/rt_mall_kiosk.glb', (-2.5, 14, 0), turn=30)
    model('kits/robotorium/models/rt_mall_kiosk.glb', (3.2, 22, 0), turn=-60)
    if where is not None:
        gamma((where, 7.5, 0), 0.0, mats, 7)
    lamp(sc, (0, 9, 6), 900, (1.0, 0.25, 0.2), size=2.0)
    lamp(sc, (-2, 12, 1.5), 250, (1.0, 0.6, 0.5), size=0.5)            # behind it, to show its shape
    lamp(sc, (0, 24, 6), 400, (1.0, 0.25, 0.2), size=2.0)
    camera(sc, (4.8, 0.6, 6.3), (-0.5, 14, 0.8), lens=16)
    K.render(sc, W, H, 24, path)


# ---------------------------------------------------------------- Area X's doors, the Platinum Lounge, the dark
def area_x(path):
    sc = fresh()
    mats = {'floor': K.mat('f', (0.05, 0.05, 0.05), 0.4, 0.15), 'ceil': K.mat('c', (0.05, 0.05, 0.05)),
            'wall': K.mat('w', (0.08, 0.08, 0.09), 0.5, 0.35),
            'gold': K.mat('g', (0.8, 0.6, 0.2), 1.0, 0.3), 'lit': K.mat('l', (1, 1, 1), emit=(1.0, 0.85, 0.5), strength=4.0)}
    hall(None, 14, 10, 8, mats)
    K.box('end', (10, 0.3, 8), (0, 12, 4), mats['wall'])
    model('kits/hightech/models/door_vault.glb', (0, 11.8, 0), turn=0, scale=1.6)
    K.box('lintel', (7.0, 0.3, 0.5), (0, 11.7, 6.4), mats['gold'])
    K.box('bar', (6.0, 0.1, 0.25), (0, 11.5, 6.4), mats['lit'])
    for s in (-1, 1):
        K.box('pillar', (0.6, 0.6, 8), (s * 4.0, 11.4, 4), mats['gold'])
    lamp(sc, (0, 8, 7), 500, (1.0, 0.85, 0.6), size=1.0)
    camera(sc, (3.8, 1.0, 6.5), (0, 11.5, 2.5), lens=18)
    K.render(sc, W, H, 24, path)


def lounge(path):
    sc = fresh()
    mats = {'floor': K.mat('f', (0.3, 0.05, 0.08), 0.0, 0.7), 'ceil': K.mat('c', (0.1, 0.08, 0.06)),
            'wall': K.mat('w', (0.2, 0.15, 0.12), 0.2, 0.5),
            'glow': K.mat('g', (1, 1, 1), emit=(1.0, 0.7, 0.35), strength=5.0),
            'bottle': K.mat('b', (0.4, 0.8, 0.6), emit=(0.3, 0.9, 0.7), strength=1.5)}
    hall(None, 12, 12, 5, mats)
    K.box('back', (12, 0.2, 5), (0, 11, 2.5), mats['wall'])
    for row in range(3):                                     # the shelves of bottles, lit from behind
        K.box('shelf', (6.0, 0.4, 0.05), (0, 10.7, 1.6 + row * 0.8), mats['glow'])
        for k in range(14):
            K.cone('bottle', 0.08, 0.45, (-2.8 + k * 0.43, 10.7, 1.65 + row * 0.8), mats['bottle'], r2=0.03, seg=8)
    model('kits/executive/models/ex_bar.glb', (0, 8.6, 0), turn=180)
    for k in range(4):
        model('kits/executive/models/ex_chair.glb', (-2.4 + k * 1.6, 6.6, 0), turn=180)
    lamp(sc, (0, 7, 4.5), 300, (1.0, 0.7, 0.4), size=1.5)
    lamp(sc, (-4, 3, 4), 120, (1.0, 0.5, 0.6), size=1.0)
    camera(sc, (-5.0, 1.0, 4.4), (0.5, 9, 1.0), lens=17)
    K.render(sc, W, H, 24, path)


def darkness(path, seed):
    """Something wriggling in the dark: glistening coils, barely lit."""
    sc = fresh()
    rnd = random.Random(seed)
    m = K.mat('wet', (0.03, 0.03, 0.025), 0.3, 0.12)
    for k in range(22):
        pts = []
        x, y, z = rnd.uniform(-3, 3), rnd.uniform(2, 7), rnd.uniform(-1.5, 1.5)
        for i in range(8):
            pts.append((x, y, z))
            x += rnd.uniform(-0.6, 0.6)
            y += rnd.uniform(-0.3, 0.3)
            z += rnd.uniform(-0.5, 0.5)
        cu = bpy.data.curves.new('c', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = rnd.uniform(0.12, 0.3)
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
        o = bpy.data.objects.new('coil', cu)
        o.data.materials.append(m)
        sc.collection.objects.link(o)
    lamp(sc, (3.5, 1.0, 3), 900, (0.6, 0.8, 1.0), size=0.2)          # a hard light from the side, catching the wet
    lamp(sc, (-2, 9, 1), 300, (0.5, 0.6, 0.8), size=0.5)             # and one behind, rimming them
    camera(sc, (0, -2, 0.5), (0, 5, 0), lens=22)
    K.render(sc, W, H, 16, path)


# ---------------------------------------------------------------- the camera's look
def cctv(raw, out, name, stamp, seed):
    """Grey-green, soft, grainy, scan-lined; the camera's name and the time burnt in, top left and bottom right."""
    rnd = random.Random(seed)
    im = Image.open(raw).convert('L').filter(ImageFilter.GaussianBlur(0.7))
    px = im.load()
    for y in range(H):
        for x in range(W):
            v = px[x, y] + rnd.randint(-18, 18) - (14 if y % 3 == 0 else 0)
            px[x, y] = max(0, min(255, v))
    tint = Image.merge('RGB', (im.point(lambda v: int(v * 0.78)), im.point(lambda v: min(255, int(v * 1.0 + 8))),
                               im.point(lambda v: int(v * 0.82))))
    d = ImageDraw.Draw(tint)
    f = ImageFont.truetype(MONO, 18)
    d.text((14, 10), name, font=f, fill=(225, 240, 225))
    d.text((W - 14, H - 10), stamp, font=f, fill=(225, 240, 225), anchor='rb')
    d.ellipse([W - 34, 14, W - 20, 28], fill=(230, 40, 30))
    d.text((W - 40, 10), 'REC', font=f, fill=(230, 60, 50), anchor='ra')
    tint.save(out)


def main():
    views = [('rt_cam_c1', lambda p: concourse_c(p, 1.6), 'CAM 31  CONCOURSE C', '41206-12-07  03:14:07'),
             ('rt_cam_c2', lambda p: concourse_c(p, -3.6), 'CAM 31  CONCOURSE C', '41206-12-07  03:14:09'),
             ('rt_cam_c3', lambda p: concourse_c(p, None), 'CAM 31  CONCOURSE C', '41206-12-07  03:14:12'),
             ('rt_cam_x', area_x, 'CAM 07  AREA X ACCESS', '41206-12-07  03:14:07'),
             ('rt_cam_lounge', lounge, 'CAM 44  PLATINUM LOUNGE', '41206-12-07  03:14:07'),
             ('rt_cam_dark1', lambda p: darkness(p, 1), 'CAM 00  STOCKROOM ?', '41206-12-07  03:14:07'),
             ('rt_cam_dark2', lambda p: darkness(p, 2), 'CAM 00  STOCKROOM ?', '41206-12-07  03:14:07'),
             ('rt_cam_dark3', lambda p: darkness(p, 3), 'CAM 00  STOCKROOM ?', '41206-12-07  03:14:08')]
    only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for i, (name, make, label, stamp) in enumerate(views):
        if only and name not in only:
            continue
        raw = '/tmp/%s_raw.png' % name
        make(raw)
        cctv(raw, os.path.join(OUT, name + '.png'), label, stamp, 100 + i)
        print('wrote', name)


if __name__ == '__main__':
    main()
