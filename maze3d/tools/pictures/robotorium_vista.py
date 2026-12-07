"""robotorium_vista.py - the Robotorium seen from the wastes (Eric's testers, 7 Dec: "a travel screen between the bunker
and the Robotorium: a beautiful picture of the Robotorium standing on its point above a desolate desert wasteland with
a sunset in the distance. The upper area where the concourses and landing zones are should be tall, cathedral-like
structures with elaborate landing zones and so-on: an oasis of wonders. The base should be a brutalist cement
structure with some HUD overlay indicating that the tip is the entry way.").

Built and rendered in Blender (bpy, Cycles), then the HUD drawn over it with Pillow, into
games/havenot/pictures/rt_vista.png: the bunker's lift shows it on the way to the Robotorium (the "rt_approach" show).
Every shape comes from fixed numbers and a fixed seed, so a rebuild makes the same picture.

    python3 tools/pictures/robotorium_vista.py              (1600 x 900, a few minutes)
    python3 tools/pictures/robotorium_vista.py --preview    (small and quick, to /tmp/rt_vista_preview.png)
    python3 tools/pictures/robotorium_vista.py --hud        (the HUD drawn again over the last render)
"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vista_kit as K                                                       # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'havenot', 'pictures', 'rt_vista.png')
BOLD = os.path.join(ROOT, 'tools', 'blender', 'fonts', 'BigShoulders-Bold.ttf')
PREVIEW = '--preview' in sys.argv
HUD_ONLY = '--hud' in sys.argv
W, H = (640, 360) if PREVIEW else (1600, 900)
RAW = '/tmp/rt_vista_raw%s.png' % ('_preview' if PREVIEW else '')
if PREVIEW:
    OUT = '/tmp/rt_vista_preview.png'
RND = random.Random(7)

APEX = 52.0                           # the point, sunk in the bunker's top tier
HALF = 105.0                          # half the pyramid's width at the top
TOP = APEX + HALF * math.tan(math.radians(60))      # its faces at a true 60 degrees
TURN = math.radians(28)               # an edge, not a face, towards the camera
SUN = Vector((-math.sin(math.radians(17)), math.cos(math.radians(17)), 0.03)).normalized()   # low, ahead, a little left


# ---------------------------------------------------------------- materials
def mats():
    return {
        'hull': K.mat('hull', (0.3, 0.26, 0.22), 0.65, 0.42),
        'bronze': K.mat('bronze', (0.55, 0.38, 0.2), 0.9, 0.3),
        'gold': K.mat('gold', (0.85, 0.62, 0.3), 1.0, 0.22),
        'ivory': K.mat('ivory', (0.78, 0.72, 0.62), 0.1, 0.45),
        'concrete': K.mat('concrete', (0.36, 0.35, 0.33), 0.0, 0.92),
        'concrete_d': K.mat('concrete_d', (0.28, 0.28, 0.27), 0.0, 0.95),
        'sand': K.mat('sand', (0.5, 0.33, 0.2), 0.0, 0.95),
        'dark': K.mat('dark', (0.02, 0.02, 0.02), 0.0, 0.8),
        'warm': K.mat('warm', (1, 0.7, 0.4), emit=(1.0, 0.5, 0.18), strength=3.5),
        'cyan': K.mat('cyan', (0.4, 0.9, 1), emit=(0.35, 0.9, 1.0), strength=9.0),
        'pink': K.mat('pink', (1, 0.4, 0.8), emit=(1.0, 0.32, 0.75), strength=9.0),
        'gold_glow': K.mat('gold_glow', (1, 0.8, 0.4), emit=(1.0, 0.78, 0.4), strength=12.0),
        'red_glow': K.mat('red_glow', (1, 0.2, 0.1), emit=(1.0, 0.15, 0.08), strength=25.0),
        'glass': K.mat('glass', (0.35, 0.55, 0.7), 0.3, 0.08, emit=(0.25, 0.5, 0.65), strength=1.5),
    }


# ---------------------------------------------------------------- shapes
def turn(x, y):
    c, s = math.cos(TURN), math.sin(TURN)
    return (x * c - y * s, x * s + y * c)


# ---------------------------------------------------------------- the pyramid on its point
def pyramid(M):
    corners = [turn(sx * HALF, sy * HALF) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm = bmesh.new()
    apex = bm.verts.new((0, 0, APEX))
    top = [bm.verts.new((x, y, TOP)) for x, y in corners]
    for k in range(4):
        bm.faces.new((apex, top[(k + 1) % 4], top[k]))
    bm.faces.new(top)
    K.obj('pyramid', bm, M['hull'])
    for k in range(4):                                                     # its four edges, bronze, with lamps
        a, b = Vector((0, 0, APEX)), Vector((*corners[k], TOP))
        d = b - a
        e = K.cone('edge%d' % k, 1.6, d.length, (0, 0, 0), M['bronze'], r2=1.6, seg=8)
        e.location = a + d / 2
        e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        for t in (0.25, 0.5, 0.75, 0.97):
            K.box('edge_lamp%d_%s' % (k, t), (1.6, 1.6, 1.6), a + d * t, M['red_glow'])
    for k in range(4):                                                     # the concourses: lit bands round each face
        c1, c2 = Vector((*corners[k], TOP)), Vector((*corners[(k + 1) % 4], TOP))
        mid = (c1 + c2) / 2
        n = Vector((mid.x, mid.y, 0)).normalized() * math.sin(math.radians(60)) + Vector((0, 0, -math.cos(math.radians(60))))
        z = APEX + 18
        row = 0
        while z < TOP - 6:
            t = (z - APEX) / (TOP - APEX)
            t2 = (z + 1.8 - APEX) / (TOP - APEX)
            p1 = Vector((0, 0, APEX)) + (c1 - Vector((0, 0, APEX))) * t
            p2 = Vector((0, 0, APEX)) + (c2 - Vector((0, 0, APEX))) * t
            q1 = Vector((0, 0, APEX)) + (c1 - Vector((0, 0, APEX))) * t2
            q2 = Vector((0, 0, APEX)) + (c2 - Vector((0, 0, APEX))) * t2
            segs = max(2, int((p2 - p1).length / 5))
            for s in range(segs):
                if RND.random() < 0.38:
                    continue
                a0, a1 = 0.06 + 0.88 * s / segs, 0.06 + 0.88 * (s + RND.uniform(0.35, 0.85)) / segs
                m = M['warm'] if row % 5 else (M['cyan'] if k % 2 else M['pink'])
                K.quad('band%d_%d_%d' % (k, row, s), [p1.lerp(p2, a0) + n * 0.5, p1.lerp(p2, a1) + n * 0.5,
                                                    q1.lerp(q2, a1) + n * 0.5, q1.lerp(q2, a0) + n * 0.5], m)
            z += 9.5
            row += 1
    return corners


# ---------------------------------------------------------------- the cathedral of the concourses, on top
def cathedral(M, corners):
    drum = K.cone('drum', 22, 30, (0, 0, TOP), M['ivory'], r2=18, seg=24)
    K.cone('spire', 15, 150, (0, 0, TOP + 30), M['gold'], seg=24)
    for k in range(12):                                                    # its lit slits
        a = 2 * math.pi * k / 12
        K.box('slit%d' % k, (1.2, 1.2, 20), (19 * math.cos(a), 19 * math.sin(a), TOP + 16), M['gold_glow'], rot=(0, 0, math.degrees(a)))
    for i, (cx, cy) in enumerate(corners):                                 # four lesser spires and their buttresses
        x, y = cx * 0.55, cy * 0.55
        K.cone('drum%d' % i, 11, 22, (x, y, TOP), M['ivory'], r2=9, seg=16)
        K.cone('spire%d' % i, 8, 80 + 10 * (i % 2), (x, y, TOP + 22), M['bronze'], seg=16)
        d = Vector((0, 0, TOP + 40)) - Vector((x, y, TOP + 18))
        b = K.box('buttress%d' % i, (2.0, 2.0, d.length), Vector((x, y, TOP + 18)) + d / 2, M['ivory'])
        b.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    rim(M, corners)
    for i in range(4):                                                     # the arcades: naves of tall lit windows
        a = TURN + i * math.pi / 2
        cx, cy = 52 * math.cos(a + math.pi / 4), 52 * math.sin(a + math.pi / 4)
        K.box('nave%d' % i, (46, 16, 22), (cx, cy, TOP + 11), M['ivory'], rot=(0, 0, math.degrees(a + math.pi / 4) + 90))
        roof = K.box('roof%d' % i, (46, 11.3, 11.3), (cx, cy, TOP + 22), M['bronze'], rot=(45, 0, math.degrees(a + math.pi / 4) + 90))
        for w in range(7):
            off = -18 + w * 6
            dx, dy = off * math.cos(a + math.pi / 4 + math.pi / 2), off * math.sin(a + math.pi / 4 + math.pi / 2)
            ox, oy = 8.3 * math.cos(a + math.pi / 4), 8.3 * math.sin(a + math.pi / 4)
            K.box('win%d_%d' % (i, w), (2.2, 0.6, 12), (cx + dx + ox, cy + dy + oy, TOP + 10), M['gold_glow'],
                rot=(0, 0, math.degrees(a + math.pi / 4) + 90))
    for i, (cx, cy) in enumerate([(-30, 40), (35, -35)]):                  # glass domes
        x, y = turn(cx, cy)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=15, location=(x, y, TOP), segments=24, ring_count=12)
        d = bpy.context.active_object
        d.data.materials.append(M['glass'])


def rim(M, corners):
    """The clerestory round the rim: a wall of lit lancet windows under pinnacles, and a tower at each corner, which is
    what of the cathedral shows from the ground."""
    for k in range(4):
        c1, c2 = Vector((*corners[k], TOP)), Vector((*corners[(k + 1) % 4], TOP))
        along = (c2 - c1).normalized()
        out = Vector((-along.y, along.x, 0)) if Vector((-along.y, along.x, 0)).dot((c1 + c2) / 2) > 0 else Vector((along.y, -along.x, 0))
        yaw = math.degrees(math.atan2(along.y, along.x))
        length = (c2 - c1).length
        K.box('clerestory%d' % k, (length, 2.5, 16), (c1 + c2) / 2 + Vector((0, 0, 8)) - out * 2, M['ivory'], rot=(0, 0, yaw))
        n = int(length / 7)
        for i in range(1, n):
            p = c1.lerp(c2, i / n) - out * 0.6
            K.box('lancet%d_%d' % (k, i), (2.6, 0.8, 9), p + Vector((0, 0, 7)), M['gold_glow'], rot=(0, 0, yaw))
            K.box('arch%d_%d' % (k, i), (1.85, 0.8, 1.85), p + Vector((0, 0, 11.5)), M['gold_glow'], rot=(0, 45, yaw))
            if i % 2 == 0:
                K.cone('pinnacle%d_%d' % (k, i), 1.6, 9 + 5 * RND.random(), p + Vector((0, 0, 16)), M['ivory'], seg=6)
        K.box('tower%d' % k, (12, 12, 44), c1 + Vector((0, 0, 22)) - out * 5 - along * -5, M['ivory'], rot=(0, 0, yaw))
        for z in (12, 26):
            K.box('tower_win%d_%d' % (k, z), (2.4, 12.6, 8), c1 + Vector((0, 0, z)) - out * 5 + along * 5, M['gold_glow'], rot=(0, 0, yaw))
        K.cone('tower_spire%d' % k, 8.5, 60 + 12 * (k % 2), c1 + Vector((0, 0, 44)) - out * 5 + along * 5, M['bronze'], seg=4)


def beams(corners):
    """Searchlights from the corner towers, crossing in the dusk: the place still putting on a show for its customers.
    Each is a long cone that adds light and hides nothing (emission over transparent)."""
    for k, (cx, cy) in enumerate(corners):
        m = K.beam_material('beam%d' % k, (1.0, 0.75, 0.45) if k % 2 else (0.5, 0.85, 1.0))
        base = Vector((cx * 0.93, cy * 0.93, TOP + 40))
        aim = Vector((cx * 0.9, cy * 0.9, 0)).normalized() * (0.35 + 0.25 * (k % 2)) + Vector((0.25 * (k - 1.5), 0, 1))
        b = K.cone('beam%d' % k, 0.8, 900, (0, 0, 0), m, r2=34, seg=32)
        b.location = base + aim.normalized() * 450
        b.rotation_euler = aim.to_track_quat('Z', 'Y').to_euler()
        b.visible_shadow = False
        b.visible_diffuse = False


def landing_zones(M, corners):
    """Platforms cantilevered out from the rim, lit round their edges; one with a ship on it, others in the air."""
    spots = []
    for k, frac in ((0, 0.5), (1, 0.35), (3, 0.62)):
        c1, c2 = Vector((*corners[k], TOP)), Vector((*corners[(k + 1) % 4], TOP))
        p = c1.lerp(c2, frac)
        out = Vector((p.x, p.y, 0)).normalized()
        at = p + out * 26 + Vector((0, 0, -12 - 6 * k))
        K.cone('pad%d' % k, 22, 2.2, at - Vector((0, 0, 1.1)), M['hull'], r2=22, seg=40)
        K.cone('pad_under%d' % k, 4, 9, at - Vector((0, 0, 10)), M['bronze'], r2=21, seg=40)
        bpy.ops.mesh.primitive_torus_add(major_radius=21.5, minor_radius=0.5, location=at + Vector((0, 0, 1.2)))
        lit = M['cyan'] if k != 1 else M['pink']
        bpy.context.active_object.data.materials.append(lit)
        for j in range(24):                                                # lamps round its lip, and its approach
            a = 2 * math.pi * j / 24
            K.box('pad_lamp%d_%d' % (k, j), (0.9, 0.9, 0.9), at + Vector((22.5 * math.cos(a), 22.5 * math.sin(a), -1.4)),
                M['gold_glow'] if j % 3 else lit)
        for j in range(1, 7):
            K.box('approach%d_%d' % (k, j), (0.8, 0.8, 0.8), at + out * (22 + j * 7) + Vector((0, 0, j * 1.5)), lit)
        st = K.box('strut%d' % k, (3, 3, 30), at - out * 12 + Vector((0, 0, -9)), M['bronze'])
        st.rotation_euler = (out * 1).to_track_quat('Z', 'Y').to_euler()
        st.rotation_euler.x += math.radians(35)
        spots.append(at)
    ship(M, spots[0] + Vector((0, 0, 3)), 0, 7.0)
    for i, (x, y, z, h) in enumerate([(-170, -40, TOP + 30, 30), (150, 60, TOP + 55, 200), (60, -150, TOP - 20, 120),
                                      (-90, 120, TOP + 90, 250)]):
        ship(M, Vector((x, y, z)), h, 4.0 + i)


def ship(M, at, heading, size):
    bm = bmesh.new()
    s = size
    v = [bm.verts.new(p) for p in ((0, 2.2 * s, 0), (-s, -s, 0), (s, -s, 0), (0, -s, 0.6 * s))]
    for f in ((0, 1, 3), (0, 3, 2), (1, 2, 3), (0, 2, 1)):
        bm.faces.new([v[i] for i in f])
    o = K.obj('ship', bm, M['hull'])
    o.location = at
    o.rotation_euler.z = math.radians(heading)
    K.box('engine', (s * 0.9, 0.4, s * 0.35), at + Matrix.Rotation(math.radians(heading), 3, 'Z') @ Vector((0, -s - 0.2, s * 0.15)),
        M['cyan'], rot=(0, 0, heading))


# ---------------------------------------------------------------- the bunker round the point, and the wastes
def bunker(M):
    tiers = [(180, 22, 0), (124, 18, 22), (80, 14, 40)]
    for i, (w, h, z) in enumerate(tiers):
        K.box('tier%d' % i, (w, w, h), (0, 0, z + h / 2), M['concrete'], rot=(0, 0, math.degrees(TURN)))
        for k in range(12):                                                # brutalist fins
            a = TURN + k * math.pi / 6
            r = w / 2 * 1.02 / max(abs(math.cos(a - TURN)), abs(math.sin(a - TURN)))
            K.box('fin%d_%d' % (i, k), (2.5, 4, h + 1), (r * math.cos(a), r * math.sin(a), z + h / 2), M['concrete_d'],
                rot=(0, 0, math.degrees(a)))
    f, r = Vector(turn(0, -1)).to_3d(), Vector(turn(1, 0)).to_3d()         # the Loading Dock, facing the wastes
    dock = f * 89.6 + Vector((0, 0, 9))
    yaw = math.degrees(TURN)
    K.box('dock', (26, 2, 7), dock + f * 0.6, M['dark'], rot=(0, 0, yaw))
    K.box('dock_glow', (24, 0.6, 5.4), dock + f * 1.4, M['warm'], rot=(0, 0, yaw))
    K.box('dock_lintel', (32, 5, 2.6), dock + f * 2.5 + Vector((0, 0, 4.8)), M['concrete_d'], rot=(0, 0, yaw))
    for x in (-15, 15):
        K.box('dock_lamp%d' % x, (1.4, 1.4, 1.4), dock + r * x + f * 3.5 + Vector((0, 0, 4.8)), M['red_glow'])
    K.box('road', (18, 900, 0.4), f * 540 + Vector((0, 0, 0.25)), M['concrete_d'], rot=(0, 0, yaw))
    for i, (w, h, z) in enumerate(tiers):                                  # slit windows, a few lit, and beacons
        for k in range(4):
            fk = Vector(turn(*((0, -1), (1, 0), (0, 1), (-1, 0))[k])).to_3d()
            rk = Vector((-fk.y, fk.x, 0))
            for j in range(-int(w / 14), int(w / 14) + 1):
                if RND.random() < 0.55 or (i == 0 and k == 0 and abs(j) < 3):
                    continue
                K.box('slit%d_%d_%d' % (i, k, j), (3.5, 0.6, 1.0), fk * (w / 2 + 0.2) + rk * j * 6.5 + Vector((0, 0, z + h * 0.62)),
                    M['warm'], rot=(0, 0, yaw + 90 * k))
            K.box('beacon%d_%d' % (i, k), (1.2, 1.2, 1.2), Vector(turn(*((-1, -1), (1, -1), (1, 1), (-1, 1))[k])).to_3d() * w / 2
                + Vector((0, 0, z + h + 0.6)), M['red_glow'])
    for k in range(4):                                                     # floodlights on the point
        light = bpy.data.lights.new('flood%d' % k, 'POINT')
        light.energy = 9000
        light.color = (1.0, 0.72, 0.45)
        light.shadow_soft_size = 2.0
        o = bpy.data.objects.new('flood%d' % k, light)
        bpy.context.scene.collection.objects.link(o)
        o.location = Vector(turn(*((-1, -1), (1, -1), (1, 1), (-1, 1))[k])).to_3d() * 30 + Vector((0, 0, 58))
    return dock


def wastes(M):
    bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, 0))
    g = bpy.context.active_object
    g.data.materials.append(M['sand'])
    mod = g.modifiers.new('sub', 'SUBSURF')
    mod.subdivision_type = 'SIMPLE'
    mod.levels = mod.render_levels = 6
    tex = bpy.data.textures.new('dunes', 'CLOUDS')
    tex.noise_scale = 420
    d = g.modifiers.new('dunes', 'DISPLACE')
    d.texture = tex
    d.strength = 15
    d.mid_level = 0.62
    for k in range(70):                                                    # what is left of the world before
        x, y = RND.uniform(-700, 700), RND.uniform(-600, -110)
        if abs(x) < 30 or Vector((x + 60, y + 800)).length < 260:     # (none in the camera's face)
            continue
        h = RND.uniform(3, 22)
        K.box('ruin%d' % k, (RND.uniform(3, 12), RND.uniform(3, 10), h), (x, y, h / 2 - 2), M['concrete_d'],
            rot=(RND.uniform(-12, 12), RND.uniform(-12, 12), RND.uniform(0, 90)))
    for k in range(16):                                                    # pylons along the old road
        p = Vector(turn(0, -1)).to_3d() * (110 + k * 34) + Vector(turn(1, 0)).to_3d() * (14 if k % 2 else -14)
        K.box('pylon%d' % k, (0.8, 0.8, 14), p + Vector((0, 0, 7)), M['hull'], rot=(RND.uniform(-9, 9), 0, math.degrees(TURN)))


# ---------------------------------------------------------------- sky, camera, render
def world_and_camera():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    K.sunset_sky(w.node_tree, SUN)
    lamp = bpy.data.lights.new('sun', 'SUN')
    lamp.energy = 3.2
    lamp.color = (1.0, 0.55, 0.3)
    lamp.angle = math.radians(1.5)
    sun = bpy.data.objects.new('sun', lamp)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (-SUN).to_track_quat('-Z', 'Y').to_euler()
    cam_data = bpy.data.cameras.new('cam')
    cam_data.lens = 30
    cam_data.clip_end = 20000
    cam = bpy.data.objects.new('cam', cam_data)
    sc.collection.objects.link(cam)
    cam.location = (-60, -800, 13)                                        # (the base above the show's subtitles)
    cam.rotation_euler = (Vector((0, 0, 132)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()                                       # (so the HUD's marks see where it looks)
    sc.camera = cam
    return sc, cam


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = mats()
    corners = pyramid(M)
    cathedral(M, corners)
    landing_zones(M, corners)
    beams(corners)
    dock = bunker(M)
    wastes(M)
    sc, cam = world_and_camera()
    marks = {}
    for name, p in (('dock', dock), ('apex', Vector((0, 0, APEX))), ('tier_l', Vector(turn(-65, -65)) .to_3d()),
                    ('tier_r', Vector(turn(65, 65)).to_3d()), ('top', Vector((0, 0, TOP + 180)))):
        v = world_to_camera_view(sc, cam, Vector(p))
        marks[name] = [v.x * W, (1 - v.y) * H]
    marks['horizon'] = [0, (1 - world_to_camera_view(sc, cam, Vector((0, 6000, 0))).y) * H]
    if not HUD_ONLY:
        K.render(sc, W, H, 16 if PREVIEW else 64, RAW)
    return marks


# ---------------------------------------------------------------- the HUD over it
def hud(marks):
    im = Image.open(RAW).convert('RGB')
    s = W / 1600
    hy = marks['horizon'][1]                                              # haze over the far wastes, at the horizon
    haze = Image.new('RGBA', im.size)
    hd = ImageDraw.Draw(haze)
    for y in range(H):
        a = 0.3 * max(0.0, 1.0 - (y - hy) / (0.2 * H)) if y >= hy else 0.0
        hd.line([(0, y), (W, y)], fill=(170, 80, 60, int(255 * a)))
    im = Image.alpha_composite(im.convert('RGBA'), haze).convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA')
    big = ImageFont.truetype(BOLD, int(40 * s))
    mid = ImageFont.truetype(BOLD, int(24 * s))
    small = ImageFont.truetype(BOLD, int(18 * s))
    cyan = (120, 235, 255, 235)
    faint = (120, 235, 255, 90)
    dx, dy = marks['dock']
    ax, ay = marks['apex']
    x0, x1 = min(ax, dx) - 80 * s, max(ax, dx) + 80 * s                    # one frame round the point, tip to dock
    y0, y1 = ay - 70 * s, dy + 26 * s
    arm, wd = 26 * s, max(1, int(3 * s))
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            d.line([(x, y), (x + sx * arm, y)], fill=cyan, width=wd)
            d.line([(x, y), (x, y + sy * arm)], fill=cyan, width=wd)
    for i in range(3):                                                     # chevrons pointing down at the tip
        cy = y0 - (54 - 14 * i) * s
        d.line([(ax - 14 * s, cy), (ax, cy + 10 * s), (ax + 14 * s, cy)], fill=cyan if i == 2 else faint, width=wd)
    d.ellipse([dx - 5 * s, dy - 5 * s, dx + 5 * s, dy + 5 * s], outline=cyan, width=max(1, int(2 * s)))
    d.line([(ax - 30 * s, ay), (ax + 30 * s, ay)], fill=faint, width=1)
    lx, ly = x1 + 90 * s, y0 + 10 * s                                     # the leader and its label
    d.line([(x1, y0 + 40 * s), (lx, ly), (lx + 300 * s, ly)], fill=cyan, width=max(1, int(2 * s)))
    d.text((lx + 6 * s, ly - 34 * s), 'ENTRY POINT', font=mid, fill=cyan)
    d.text((lx + 6 * s, ly + 6 * s), 'THE TIP  ·  LOADING DOCK  ·  GROUND FLOOR', font=small, fill=cyan)
    d.text((lx + 6 * s, ly + 30 * s), 'THE ONLY WAY IN IS AT THE POINT', font=small, fill=faint)
    d.text((96 * s, 44 * s), 'APPROACH', font=big, fill=cyan)             # the readout, top left (the show names it)
    for i, line in enumerate(('RANGE 0.8 KM  ·  INVERTED PYRAMID  ·  FACES AT 60°', 'BALANCED ON ITS POINT SINCE THE WAR',
                              'UPPER CONCOURSES: CLOSED FOR REFIT', 'LANDING ZONES 1-3: STATUS UNKNOWN')):
        d.text((98 * s, (96 + 26 * i) * s), line, font=small, fill=cyan if i < 2 else faint)
    for y in range(0, H, max(2, int(3 * s))):                              # a faint scan of lines
        d.line([(0, y), (W, y)], fill=(0, 0, 0, 10))
    im.save(OUT)
    print('wrote', OUT, im.size)


if __name__ == '__main__':
    hud(build())
