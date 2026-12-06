"""Doors, machines, terminals, containers, treasure, pickups, trap hardware and weapons.
Each builder returns {'objects': [...], 'meta': {...}}; meta goes into kit.json.
Moving parts are separate objects; their motion is described in meta (Blender axes,
converted to Godot's when kit.json is written)."""
import math, random
from mz import Mesh, T, R, S
from tiles import plates, cable, dangle, face, C, H

DW, DH, DT = 2.6, 3.2, 0.7      # door opening width, height; frame depth


def door_frame(m, rnd, round_hole=False):
    side = (C - DW) / 2
    for s in (-1, 1):
        x = s * (DW / 2 + side / 2)
        m.box((side, DT, H), at=(x, 0, H / 2), mat='hull_dark')
        for f in (-1, 1):
            m.push(T(0, f * DT / 2, 0) @ R(90, 0, 0 if f < 0 else 180))
            plates(m, rnd, (x if f < 0 else -x) - side / 2, 0.05, (x if f < 0 else -x) + side / 2, H - 0.05, min_size=0.35, thick=(0.03, 0.07))
            m.pop()
        m.box((0.14, DT + 0.16, DH + 0.1), at=(s * (DW / 2 + 0.07), 0, DH / 2), mat='trim', bevel=0.03)
        m.box((0.05, DT + 0.18, DH - 0.6), at=(s * (DW / 2 + 0.08), 0, DH / 2), mat='lock')
    top = H - DH
    m.box((DW, DT, top), at=(0, 0, DH + top / 2), mat='hull_dark')
    m.box((DW + 0.28, DT + 0.16, 0.16), at=(0, 0, DH + 0.08), mat='trim', bevel=0.03)
    for f in (-1, 1):
        m.box((1.2, 0.05, 0.34), at=(0, f * (DT / 2 + 0.03), DH + 0.45), mat='hull', bevel=0.02)
        m.box((0.9, 0.02, 0.1), at=(0, f * (DT / 2 + 0.06), DH + 0.45), mat='lock')
        for s in (-1, 1):
            m.box((0.5, 0.06, 0.5), at=(s * 0.95, f * (DT / 2 + 0.02), DH + 0.42), mat='hull_dark', bevel=0.02)
    m.box((DW, DT + 0.2, 0.05), at=(0, 0, 0.0), mat='hazard', bevel=0.01)
    for i in range(7):
        m.box((0.2, DT + 0.21, 0.052), at=(-1.2 + i * 0.4, 0, 0.0), mat='hull_dark')


def leaf_detail(m, rnd, x0, z0, x1, z1, th):
    for f in (-1, 1):
        m.push(T(0, f * th / 2, 0) @ R(90, 0, 0 if f < 0 else 180))
        a, b = (x0, x1) if f < 0 else (-x1, -x0)
        plates(m, rnd, a, z0, b, z1, min_size=0.45, thick=(0.02, 0.05), mats=('hull', 'hull', 'trim', 'accent'), deco=0.7)
        m.pop()


def door_split(seed=1):
    rnd = random.Random(seed)
    fr = Mesh('frame')
    door_frame(fr, rnd)
    objs = [fr.to_object()]
    th = 0.2
    for s, name in ((-1, 'leaf_l'), (1, 'leaf_r')):
        m = Mesh(name)
        # interlocking teeth along the seam
        pts = [(s * 1.32, 0)]
        n = 6
        for i in range(n):
            z0, z1 = i * DH / n, (i + 1) * DH / n
            off = 0.14 if i % 2 == 0 else -0.14
            pts += [(off, z0), (off, z1)]
        pts += [(s * 1.32, DH)]
        if s > 0:
            pts = list(reversed(pts))
        m.prism(pts, th, at=(0, th / 2, 0), rot=(90, 0, 0), mat='hull_dark')
        leaf_detail(m, rnd, min(s * 0.2, s * 1.25), 0.1, max(s * 0.2, s * 1.25), DH - 0.1, th)
        m.box((0.1, th + 0.06, DH), at=(s * 0.02 + (0.0), 0, DH / 2), mat='trim') if False else None
        m.box((0.5, th + 0.08, 0.5), at=(s * 0.55, 0, 1.6), mat='trim', bevel=0.04)
        m.cyl(0.14, th + 0.14, at=(s * 0.55, 0, 1.6), rot=(90, 0, 0), mat='lock', seg=12)
        objs.append(m.to_object(origin=(0, 0, 0)))
    return dict(objects=objs, meta=dict(type='door', time=0.45, sound='door_slide', parts={'leaf_l': dict(move=(-1.34, 0, 0)), 'leaf_r': dict(move=(1.34, 0, 0))}))


def door_rise(seed=2):
    rnd = random.Random(seed)
    fr = Mesh('frame')
    door_frame(fr, rnd)
    objs = [fr.to_object()]
    parts = {}
    n = 4
    for i in range(n):          # a telescoping shutter: each slat lifts further than the one below
        m = Mesh('slat%d' % i)
        z0 = i * DH / n
        th = 0.26 - i * 0.03
        m.box((DW, th, DH / n + 0.04), at=(0, 0, z0 + DH / n / 2), mat='hull_dark', bevel=0.03)
        leaf_detail(m, rnd, -DW / 2 + 0.05, z0 + 0.06, DW / 2 - 0.05, z0 + DH / n - 0.04, th)
        m.box((DW - 0.3, th + 0.05, 0.06), at=(0, 0, z0 + 0.05), mat='hazard')
        if i == 1:
            m.box((0.7, th + 0.06, 0.3), at=(0, 0, z0 + 0.4), mat='trim', bevel=0.03)
            m.box((0.5, th + 0.1, 0.1), at=(0, 0, z0 + 0.4), mat='lock')
        objs.append(m.to_object(origin=(0, 0, 0)))
        parts['slat%d' % i] = dict(move=(0, 0, DH - z0 - 0.12 * (n - i)), delay=0.05 * (n - 1 - i))
    return dict(objects=objs, meta=dict(type='door', time=0.6, sound='door_heavy', parts=parts))


def door_jaw(seed=3):
    rnd = random.Random(seed)
    fr = Mesh('frame')
    door_frame(fr, rnd)
    objs = [fr.to_object()]
    th = 0.24
    mid = 1.5
    for name, up in (('jaw_top', True), ('jaw_bottom', False)):
        m = Mesh(name)
        n = 5
        w = DW / n
        pts = []
        if up:
            pts = [(-DW / 2, DH), (-DW / 2, mid + 0.25)]
            for i in range(n):
                pts += [(-DW / 2 + i * w + w / 2, mid - 0.25), (-DW / 2 + (i + 1) * w, mid + 0.25)]
            pts += [(DW / 2, DH)]
            pts = list(reversed(pts))
        else:
            pts = [(-DW / 2, 0), (DW / 2, 0), (DW / 2, mid + 0.25)]
            for i in range(n):
                pts += [(DW / 2 - i * w - w / 2, mid - 0.25), (DW / 2 - (i + 1) * w, mid + 0.25)]
        m.prism(pts, th, at=(0, th / 2, 0), rot=(90, 0, 0), mat='hull_dark')
        if up:
            leaf_detail(m, rnd, -DW / 2 + 0.05, mid + 0.35, DW / 2 - 0.05, DH - 0.05, th)
            for i in range(n):
                m.box((0.12, th + 0.04, 0.3), at=(-DW / 2 + i * w + w / 2, 0, mid + 0.05), mat='hazard', bevel=0.02)
        else:
            leaf_detail(m, rnd, -DW / 2 + 0.05, 0.05, DW / 2 - 0.05, mid - 0.35, th)
            m.box((1.0, th + 0.08, 0.18), at=(0, 0, 0.7), mat='lock')
        objs.append(m.to_object(origin=(0, 0, 0)))
    return dict(objects=objs, meta=dict(type='door', time=0.5, sound='door_heavy', parts={'jaw_top': dict(move=(0, 0, 1.75)), 'jaw_bottom': dict(move=(0, 0, -1.8))}))


def door_shear(seed=4):
    rnd = random.Random(seed)
    fr = Mesh('frame')
    door_frame(fr, rnd)
    objs = [fr.to_object()]
    th = 0.2
    a = Mesh('shear_a')     # upper-left triangle
    a.prism([(-DW / 2, 0.0), (DW / 2, DH), (-DW / 2, DH)], th, at=(0, th / 2, 0), rot=(90, 0, 0), mat='hull')
    b = Mesh('shear_b')
    b.prism([(-DW / 2, 0.0), (DW / 2, 0.0), (DW / 2, DH)], th, at=(0, th / 2, 0), rot=(90, 0, 0), mat='hull')
    ang = math.degrees(math.atan2(DH, DW))
    for m, s in ((a, 1), (b, -1)):
        for f in (-1, 1):
            m.push(T(0, f * (th / 2 + 0.01), 0))
            m.box((3.6, 0.03, 0.16), at=(-s * 0.16 * math.sin(math.radians(ang)) * 1.2, 0, DH / 2 + s * 0.16 * 1.0), rot=(0, -ang, 0), mat='hazard')
            m.box((1.0, 0.05, 0.7), at=(-s * 0.62, 0, DH / 2 + s * 0.75), rot=(0, -ang, 0), mat='trim', bevel=0.03)
            m.box((0.6, 0.07, 0.14), at=(-s * 0.62, 0, DH / 2 + s * 0.75), rot=(0, -ang, 0), mat='lock')
            m.box((0.5, 0.04, 0.4), at=(-s * 0.95, 0, DH / 2 + s * 1.2), mat='hull_dark', bevel=0.02)
            m.pop()
        objs.append(m.to_object(origin=(0, 0, 0)))
    return dict(objects=objs, meta=dict(type='door', time=0.4, sound='door_slide', parts={'shear_a': dict(move=(-1.5, 0, 1.75)), 'shear_b': dict(move=(1.5, 0, -1.85))}))


def door_iris(seed=5):
    rnd = random.Random(seed)
    fr = Mesh('frame')
    cz, rad = 1.75, 1.5
    side = (C - DW) / 2
    for s in (-1, 1):
        x = s * (DW / 2 + side / 2)
        fr.box((side, DT, H), at=(x, 0, H / 2), mat='hull_dark')
        for f in (-1, 1):
            fr.push(T(0, f * DT / 2, 0) @ R(90, 0, 0 if f < 0 else 180))
            plates(fr, rnd, (x if f < 0 else -x) - side / 2, 0.05, (x if f < 0 else -x) + side / 2, H - 0.05, min_size=0.35)
            fr.pop()
    fr.box((DW, DT, H - 3.3), at=(0, 0, 3.3 + (H - 3.3) / 2), mat='hull_dark')
    # corner fills round the circle
    seg = 24
    for q in range(4):
        pts = []
        a0 = q * 90
        cx = (1 if q in (0, 3) else -1) * 1.3
        czq = (1 if q in (0, 1) else -1)
        corner = (cx, cz + czq * 1.6 if czq > 0 else 0.0)
        pts.append((corner[0], corner[1] - cz))
        for i in range(7):
            a = math.radians(a0 + i * 15)
            pts.append((rad * math.cos(a) * 0.87, rad * math.sin(a)))
        fr.prism(pts if q % 2 == 0 else pts, DT - 0.1, at=(0, (DT - 0.1) / 2, cz), rot=(90, 0, 0), mat='hull')
    fr.ring(rad - 0.05, 0.12, at=(0, 0, cz), rot=(90, 0, 0), mat='trim', seg=32, tseg=8)
    fr.ring(rad + 0.12, 0.03, at=(0, -DT / 2 + 0.02, cz), rot=(90, 0, 0), mat='lock', seg=32, tseg=6)
    fr.ring(rad + 0.12, 0.03, at=(0, DT / 2 - 0.02, cz), rot=(90, 0, 0), mat='lock', seg=32, tseg=6)
    fr.box((DW, DT + 0.2, 0.3), at=(0, 0, 0.12), mat='trim', bevel=0.04)
    objs = [fr.to_object()]
    parts = {}
    n = 6
    for i in range(n):
        a = math.radians(i * 360 / n)
        px, pz = rad * math.cos(a), cz + rad * math.sin(a)
        m = Mesh('blade%d' % i)
        # a curved blade from its pivot on the rim to the centre
        a2 = a + math.radians(360 / n)
        tip = (0.0, 0.0)
        p1 = (rad * math.cos(a), rad * math.sin(a))
        p2 = (rad * math.cos(a2), rad * math.sin(a2))
        mid = (rad * math.cos((a + a2) / 2) * 1.03, rad * math.sin((a + a2) / 2) * 1.03)
        m.prism([tip, p1, mid, p2], 0.1, at=(0, 0.05 + (0.03 if i % 2 else -0.03), cz), rot=(90, 0, 0), mat='hull' if i % 2 else 'trim', bevel=0.02)
        mc = ((p1[0] + p2[0]) / 3, (p1[1] + p2[1]) / 3)
        m.cyl(0.1, 0.2, at=(mc[0], 0, cz + mc[1]), rot=(90, 0, 0), mat='accent', seg=6)
        m.cyl(0.09, 0.26, at=(px, 0, pz), rot=(90, 0, 0), mat='hull_dark', seg=10)
        objs.append(m.to_object(origin=(px, 0, pz)))
        # each blade is a slice of pie: it draws straight back along its own middle line into the frame, turning a
        # little and shrinking as it goes, so nothing is left in the opening and nothing pokes out of the wall
        am = (a + a2) / 2
        parts['blade%d' % i] = dict(move=(1.55 * math.cos(am), 0, 1.55 * math.sin(am)), rot_axis=(0, 1, 0), rot_deg=-24, scale=0.62, delay=0.04 * i)
    return dict(objects=objs, meta=dict(type='door', time=0.55, sound='door_iris', parts=parts))


def door_vault(seed=6):
    rnd = random.Random(seed)
    fr = Mesh('frame')
    door_frame(fr, rnd)
    objs = [fr.to_object()]
    m = Mesh('plug')
    cz = 1.62
    m.cyl(1.75, 0.34, at=(0, 0, cz), rot=(90, 0, 0), mat='hull_dark', seg=32)
    m.cyl(1.55, 0.44, at=(0, 0, cz), rot=(90, 0, 0), mat='hull', seg=32)
    m.cyl(0.6, 0.56, at=(0, 0, cz), rot=(90, 0, 0), mat='trim', seg=16)
    m.cyl(0.25, 0.62, at=(0, 0, cz), rot=(90, 0, 0), mat='lock', seg=12)
    for i in range(8):
        a = i * 45
        m.push(T(0, 0, cz) @ R(0, a, 0))
        m.box((0.16, 0.5, 0.75), at=(0, 0, 1.05), mat='trim', bevel=0.03)
        m.cyl(0.07, 0.56, at=(0, 0, 1.4), rot=(90, 0, 0), mat='copper', seg=8)
        m.box((0.1, 0.48, 0.3), at=(0.42, 0, 0.95), rot=(0, 22, 0), mat='hazard')
        m.pop()
    objs.append(m.to_object(origin=(0, 0, cz)))
    return dict(objects=objs, meta=dict(type='door', time=1.4, sound='door_vault', parts={'plug': dict(move=(3.3, 0, 0), rot_axis=(0, 1, 0), rot_deg=215)}))


# ---------------------------------------------------------------- machines and terminals
def terminal_wall(seed=1):
    rnd = random.Random(seed)
    m = Mesh('terminal_wall')
    m.box((1.3, 0.25, 1.9), at=(0, -0.12, 1.45), mat='hull_dark', bevel=0.04)
    m.box((1.1, 0.06, 0.8), at=(0, -0.3, 1.8), rot=(-12, 0, 0), mat='trim', bevel=0.02)
    m.box((0.98, 0.02, 0.66), at=(0, -0.335, 1.8), rot=(-12, 0, 0), mat='screen')
    m.box((1.2, 0.5, 0.08), at=(0, -0.42, 1.15), rot=(22, 0, 0), mat='hull', bevel=0.02)
    for r in range(3):
        for c in range(8):
            m.box((0.09, 0.07, 0.03), at=(-0.42 + c * 0.12, -0.36 - r * 0.1, 1.24 - r * 0.04), rot=(22, 0, 0), mat=rnd.choice(['hull_dark', 'hull_dark', 'trim', 'glow_amber', 'glow_cyan']), bevel=0.008)
    m.box((0.5, 0.2, 0.9), at=(0, -0.12, 0.5), mat='trim', bevel=0.03)
    m.box((1.4, 0.3, 0.12), at=(0, -0.13, 2.45), mat='accent', bevel=0.03)
    m.cyl(0.04, 0.5, at=(0.55, -0.2, 2.6), mat='chrome', seg=6)
    m.ball(0.05, at=(0.55, -0.2, 2.86), mat='glow_red', seg=8)
    cable(m, rnd, (-0.5, -0.1, 0.5), (-0.62, -0.1, 0.02), sag=-0.1, r=0.03, n=4)
    return dict(objects=[m.to_object()], meta=dict(type='prop', mount='wall', solid=(1.3, 2.4, 0.6), screen=dict(at=(0, -0.35, 1.8), size=(0.9, 0.6), tilt=-12)))


def terminal_desk(seed=2):
    rnd = random.Random(seed)
    m = Mesh('terminal_desk')
    m.lathe([(0.5, 0), (0.5, 0.08), (0.2, 0.2), (0.16, 0.9), (0.3, 1.0)], mat='hull_dark', seg=10, smooth=False)
    m.box((1.5, 0.7, 0.1), at=(0, 0, 1.05), rot=(18, 0, 0), mat='hull', bevel=0.03)
    for i in range(3):
        m.box((0.4, 0.02, 0.5), at=(-0.48 + i * 0.48, 0.3, 1.5), rot=(-15, 0, (1 - i) * 22), mat='trim', bevel=0.01)
        m.box((0.36, 0.022, 0.44), at=(-0.48 + i * 0.48, 0.29, 1.5), rot=(-15, 0, (1 - i) * 22), mat='screen' if i != 2 else 'screen_dead')
    for c in range(10):
        m.box((0.1, 0.1, 0.035), at=(-0.6 + c * 0.133, -0.12, 1.1), rot=(18, 0, 0), mat=rnd.choice(['hull_dark', 'glow_amber', 'glow_cyan', 'trim', 'accent']), bevel=0.01)
    m.ball(0.09, at=(0.5, 0.08, 1.2), mat='glow_pink', seg=10)
    m.ring(0.12, 0.02, at=(0.5, 0.08, 1.17), rot=(18, 0, 0), mat='chrome', seg=12, tseg=5)
    return dict(objects=[m.to_object()], meta=dict(type='prop', solid=(1.5, 1.6, 0.9), screen=dict(at=(0, 0.27, 1.5), size=(0.34, 0.42), tilt=-15)))


def reactor(seed=3):
    rnd = random.Random(seed)
    m = Mesh('reactor')
    m.lathe([(1.5, 0), (1.5, 0.2), (1.2, 0.45), (0.9, 0.5), (0.9, 0.7), (0.55, 0.8)], mat='hull_dark', seg=16, smooth=False)
    m.lathe([(0.55, 3.2), (0.9, 3.3), (0.9, 3.5), (1.2, 3.55), (1.4, 3.8), (1.4, 4.0)], mat='hull_dark', seg=16, smooth=False)
    m.cyl(0.42, 2.4, at=(0, 0, 2.0), mat='glow_violet', seg=16)
    m.cyl(0.5, 2.4, at=(0, 0, 2.0), mat='glass', seg=16, caps=False)
    for i in range(6):
        a = math.radians(i * 60)
        x, y = 1.05 * math.cos(a), 1.05 * math.sin(a)
        m.cyl(0.07, 2.9, at=(x, y, 2.0), mat='copper' if i % 2 else 'trim', seg=8)
        m.box((0.3, 0.2, 0.4), at=(x * 1.1, y * 1.1, 0.75), rot=(0, 0, i * 60), mat='hull', bevel=0.03)
        m.box((0.1, 0.03, 0.2), at=(x * 1.22, y * 1.22, 0.8), rot=(0, 0, i * 60 + 90), mat='glow_amber')
    objs = [m.to_object()]
    for k, z in enumerate((1.3, 2.0, 2.7)):
        r = Mesh('spin%d' % k)
        r.ring(0.78, 0.06, at=(0, 0, z), mat='chrome', seg=24, tseg=6)
        for i in range(4):
            a = math.radians(i * 90 + k * 30)
            r.box((0.22, 0.14, 0.2), at=(0.78 * math.cos(a), 0.78 * math.sin(a), z), rot=(0, 0, i * 90 + k * 30), mat='accent', bevel=0.02)
        objs.append(r.to_object(origin=(0, 0, z)))
    return dict(objects=objs, meta=dict(type='prop', solid=(2.6, 4.0, 2.6), spin={'spin0': 50, 'spin1': -80, 'spin2': 35}, light=dict(color=(0.62, 0.32, 1.0), energy=3.0, range=9, at=(0, 0, 2.0), pulse=0.35), hum=True))


def fabricator(seed=4):
    rnd = random.Random(seed)
    m = Mesh('fabricator')
    m.box((2.4, 1.4, 0.9), at=(0, 0, 0.45), mat='hull', bevel=0.05)
    m.box((2.4, 0.3, 1.5), at=(0, 0.55, 1.65), mat='hull_dark', bevel=0.05)
    m.box((0.5, 1.4, 1.5), at=(-0.95, 0, 1.65), mat='hull', bevel=0.05)
    m.box((1.5, 1.0, 0.04), at=(0.3, -0.1, 0.93), mat='glow_cyan')
    m.box((1.9, 1.1, 0.06), at=(0.25, -0.05, 2.38), mat='trim', bevel=0.02)
    for s in (-0.45, 1.0):
        m.cyl(0.04, 1.45, at=(s, -0.55, 1.65), mat='chrome', seg=6)
    m.box((1.6, 0.08, 0.08), at=(0.3, -0.2, 2.2), mat='chrome')
    m.box((0.2, 0.2, 0.5), at=(0.5, -0.2, 1.95), mat='accent', bevel=0.03)
    m.cyl(0.03, 0.4, at=(0.5, -0.2, 1.55), r2=0.005, mat='copper', seg=6)
    m.ball(0.22, at=(0.3, -0.1, 1.12), mat='gold', seg=12, scale=(1, 1, 0.7))   # something half-printed
    m.push(T(-0.95, -0.7, 0) @ R(90, 0, 0))
    plates(m, rnd, -0.22, 0.95, 0.22, 2.35, min_size=0.2, thick=(0.02, 0.04), glows=('glow_amber', 'glow_cyan'), deco=0.95)
    m.pop()
    m.push(T(0, -0.7, 0) @ R(90, 0, 0))
    plates(m, rnd, -1.15, 0.08, 1.15, 0.85, min_size=0.3, thick=(0.02, 0.05), deco=0.7)
    m.pop()
    return dict(objects=[m.to_object()], meta=dict(type='prop', solid=(2.4, 2.4, 1.4), light=dict(color=(0.2, 0.9, 1.0), energy=1.2, range=5, at=(0.3, -0.1, 1.3))))


def health_station(seed=5):
    m = Mesh('health_station')
    m.box((0.9, 0.3, 1.4), at=(0, -0.15, 1.5), mat='hull', bevel=0.05)
    m.box((0.7, 0.04, 0.7), at=(0, -0.31, 1.75), mat='hull_dark', bevel=0.02)
    m.box((0.14, 0.03, 0.46), at=(0, -0.335, 1.75), mat='glow_green')
    m.box((0.46, 0.03, 0.14), at=(0, -0.335, 1.75), mat='glow_green')
    m.box((0.6, 0.3, 0.12), at=(0, -0.35, 1.1), mat='trim', bevel=0.03)
    for i in range(3):
        m.cyl(0.07, 0.3, at=(-0.2 + i * 0.2, -0.38, 0.98), mat='glass', seg=8)
        m.cyl(0.05, 0.2, at=(-0.2 + i * 0.2, -0.38, 0.95), mat='glow_green', seg=8)
    m.tube([(0.35, -0.3, 1.2), (0.5, -0.45, 1.0), (0.45, -0.5, 0.7), (0.3, -0.42, 0.6)], 0.02, mat='cable', seg=6)
    return dict(objects=[m.to_object()], meta=dict(type='prop', mount='wall', solid=(0.9, 2.2, 0.5), light=dict(color=(0.25, 1.0, 0.35), energy=0.8, range=4, at=(0, -0.6, 1.7))))


def cache(seed=6):
    rnd = random.Random(seed)
    m = Mesh('cache')
    m.box((1.3, 0.8, 0.55), at=(0, 0, 0.3), mat='hull_dark', bevel=0.05)
    for s in (-1, 1):
        m.box((0.12, 0.86, 0.6), at=(s * 0.5, 0, 0.3), mat='accent', bevel=0.02)
    m.box((0.3, 0.06, 0.2), at=(0, -0.41, 0.4), mat='trim', bevel=0.02)
    m.box((0.14, 0.03, 0.06), at=(0, -0.445, 0.4), mat='lock')
    m.box((1.1, 0.6, 0.03), at=(0, 0, 0.56), mat='glow_amber')
    lid = Mesh('lid')
    lid.box((1.32, 0.82, 0.22), at=(0, 0, 0.68), mat='hull', bevel=0.06)
    lid.box((0.9, 0.5, 0.05), at=(0, 0, 0.8), mat='trim', bevel=0.02)
    for s in (-1, 1):
        lid.box((0.12, 0.88, 0.25), at=(s * 0.5, 0, 0.68), mat='accent', bevel=0.02)
    return dict(objects=[m.to_object(), lid.to_object(origin=(0, 0.41, 0.58))], meta=dict(type='prop', solid=(1.3, 0.9, 0.8), parts={'lid': dict(rot_axis=(1, 0, 0), rot_deg=-105)}, time=0.5))


def crate(seed=7):
    rnd = random.Random(seed)
    m = Mesh('crate')
    m.box((1.0, 1.0, 1.0), at=(0, 0, 0.5), mat='hull', bevel=0.04)
    for s in (-1, 1):
        for t in (-1, 1):
            m.box((0.1, 0.1, 1.04), at=(s * 0.47, t * 0.47, 0.5), mat='trim', bevel=0.02)
    m.box((1.04, 1.04, 0.1), at=(0, 0, 0.5), mat='accent2')
    m.box((0.4, 0.02, 0.25), at=(0, -0.51, 0.72), mat='hazard')
    return dict(objects=[m.to_object()], meta=dict(type='prop', solid=(1.0, 1.0, 1.0)))


def barrel(seed=8):
    m = Mesh('barrel')
    m.lathe([(0.34, 0), (0.38, 0.05), (0.38, 0.3), (0.4, 0.33), (0.38, 0.36), (0.38, 0.75), (0.4, 0.78), (0.38, 0.81), (0.38, 1.05), (0.34, 1.1)], mat='accent', seg=14)
    m.cyl(0.3, 0.02, at=(0, 0, 1.1), mat='hull_dark', seg=14)
    m.cyl(0.06, 0.06, at=(0.15, 0, 1.13), mat='trim', seg=8)
    m.box((0.3, 0.02, 0.2), at=(0, -0.385, 0.55), mat='hazard')
    m.cyl(0.39, 0.06, at=(0, 0, 0.55), mat='glow_red', seg=14, caps=False)
    return dict(objects=[m.to_object()], meta=dict(type='prop', solid=(0.8, 1.1, 0.8)))


def server_rack(seed=9):
    rnd = random.Random(seed)
    m = Mesh('server_rack')
    m.box((1.0, 0.8, 2.4), at=(0, 0, 1.2), mat='hull_dark', bevel=0.03)
    for i in range(9):
        z = 0.3 + i * 0.22
        m.box((0.86, 0.04, 0.18), at=(0, -0.4, z), mat='trim', bevel=0.01)
        for k in range(5):
            if rnd.random() < 0.7:
                m.box((0.03, 0.02, 0.03), at=(-0.34 + k * 0.07, -0.425, z), mat=rnd.choice(['glow_green', 'glow_green', 'glow_amber', 'glow_red', 'glow_cyan']))
        m.box((0.3, 0.02, 0.1), at=(0.2, -0.425, z), mat='hull_dark')
    m.box((1.04, 0.84, 0.1), at=(0, 0, 2.38), mat='accent2', bevel=0.02)
    cable(m, rnd, (0.3, 0.2, 2.42), (0.3, 0.2, 3.6), sag=0, r=0.04, n=1)
    return dict(objects=[m.to_object()], meta=dict(type='prop', solid=(1.0, 2.4, 0.8)))


def cryo_pod(seed=10, broken=False):
    rnd = random.Random(seed)
    m = Mesh('cryo_pod')
    m.lathe([(0.75, 0), (0.75, 0.3), (0.6, 0.4)], mat='hull_dark', seg=14, smooth=False)
    m.lathe([(0.6, 2.6), (0.75, 2.7), (0.75, 3.0), (0.5, 3.1)], mat='hull_dark', seg=14, smooth=False)
    if not broken:
        m.cyl(0.58, 2.2, at=(0, 0, 1.5), mat='glass', seg=14, caps=False)
        m.ball(0.3, at=(0, 0, 1.7), mat='flesh_pale', seg=10, scale=(1, 0.9, 1.6))
        m.ball(0.16, at=(0.05, -0.12, 2.25), mat='flesh', seg=8)
        for i in range(4):
            m.tube([(0, 0, 1.4), (0.2 * math.cos(i * 1.6), 0.2 * math.sin(i * 1.6), 1.0), (0.3 * math.cos(i * 1.6 + 0.5), 0.3 * math.sin(i * 1.6 + 0.5), 0.6)], lambda t: 0.05 * (1 - t * 0.7), mat='flesh', seg=6)
        m.cyl(0.5, 0.05, at=(0, 0, 0.42), mat='glow_green', seg=14)
    else:
        for i in range(9):
            a = math.radians(i * 40)
            h = rnd.uniform(0.2, 1.1)
            m.box((0.38, 0.02, h), at=(0.58 * math.cos(a), 0.58 * math.sin(a), 0.4 + h / 2), rot=(0, 0, i * 40 + 90), mat='glass')
        m.cyl(0.5, 0.05, at=(0, 0, 0.42), mat='slime', seg=14)
        m.ball(0.5, at=(0.5, -0.7, 0.02), mat='slime', seg=10, scale=(1.3, 1, 0.06))
        dangle(m, rnd, (0.2, 0.1, 2.6), 1.2)
    for i in range(3):
        a = math.radians(i * 120 + 60)
        m.cyl(0.05, 2.3, at=(0.68 * math.cos(a), 0.68 * math.sin(a), 1.5), mat='chrome', seg=6)
    m.box((0.3, 0.12, 0.4), at=(0, -0.72, 0.9), mat='hull', bevel=0.02)
    m.box((0.2, 0.02, 0.12), at=(0, -0.785, 0.98), mat='screen' if not broken else 'screen_dead')
    return dict(objects=[m.to_object()], meta=dict(type='prop', solid=(1.5, 3.1, 1.5), light=None if broken else dict(color=(0.25, 1.0, 0.35), energy=1.0, range=4.5, at=(0, 0, 1.2))))


def holo_table(seed=11):
    m = Mesh('holo_table')
    m.lathe([(0.5, 0), (0.5, 0.1), (0.25, 0.2), (0.25, 0.75), (1.1, 0.85), (1.1, 1.0), (0.9, 1.02)], mat='hull_dark', seg=16, smooth=False)
    m.cyl(0.9, 0.02, at=(0, 0, 1.02), mat='glow_cyan', seg=16)
    m.ring(1.1, 0.04, at=(0, 0, 0.93), mat='accent', seg=24, tseg=6)
    objs = [m.to_object()]
    h = Mesh('spin0')
    h.lathe([(0.0, 1.25), (0.5, 1.45), (0.62, 1.8), (0.5, 2.15), (0.0, 2.35)], mat='glass', seg=8, smooth=False)
    h.ring(0.75, 0.012, at=(0, 0, 1.8), rot=(20, 0, 0), mat='glow_cyan', seg=24, tseg=4)
    h.ring(0.85, 0.012, at=(0, 0, 1.8), rot=(-35, 20, 0), mat='glow_pink', seg=24, tseg=4)
    objs.append(h.to_object(origin=(0, 0, 1.8)))
    return dict(objects=objs, meta=dict(type='prop', solid=(2.2, 1.0, 2.2), spin={'spin0': 25}, light=dict(color=(0.2, 0.9, 1.0), energy=1.5, range=6, at=(0, 0, 1.8))))


def debris(seed=12):
    rnd = random.Random(seed)
    m = Mesh('debris')
    for i in range(9):
        w, d, h = rnd.uniform(0.3, 1.0), rnd.uniform(0.3, 0.8), rnd.uniform(0.03, 0.12)
        m.box((w, d, h), at=(rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), 0.06 + i * 0.045), rot=(rnd.uniform(-14, 14), rnd.uniform(-14, 14), rnd.uniform(0, 180)), mat=rnd.choice(['hull', 'hull_dark', 'rust', 'trim']), bevel=0.012)
    for i in range(3):
        cable(m, rnd, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.03), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.3), sag=-0.2, r=0.025, mat=rnd.choice(['cable', 'copper']))
    m.cyl(0.12, 0.9, at=(0.3, 0.2, 0.4), rot=(70, 0, 30), mat='copper', seg=8)
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


def nest(seed=13):
    rnd = random.Random(seed)
    m = Mesh('nest')
    m.ball(1.0, at=(0, 0, 0.0), mat='flesh', seg=14, scale=(1.2, 1.1, 0.3))
    for i in range(9):
        a = rnd.uniform(0, 6.28)
        d = rnd.uniform(0.1, 0.8)
        s = rnd.uniform(0.18, 0.34)
        m.ball(s, at=(d * math.cos(a), d * math.sin(a), 0.2 + s * 0.7), mat=rnd.choice(['flesh_pale', 'flesh_pale', 'slime']), seg=10, scale=(1, 1, 1.35))
    for i in range(6):
        a = i * 1.05
        m.tube([(0.6 * math.cos(a), 0.6 * math.sin(a), 0.1), (1.2 * math.cos(a + 0.2), 1.2 * math.sin(a + 0.2), 0.25), (1.7 * math.cos(a + 0.5), 1.7 * math.sin(a + 0.5), 0.02)], lambda t: 0.09 * (1 - t * 0.8), mat='flesh', seg=6)
    return dict(objects=[m.to_object()], meta=dict(type='prop', light=dict(color=(0.3, 0.9, 0.15), energy=0.7, range=4, at=(0, 0, 0.8))))


# ---------------------------------------------------------------- treasure and pickups (origin at the item's centre)
def t_statuette():
    m = Mesh('statuette')
    m.cyl(0.11, 0.05, at=(0, 0, -0.2), mat='hull_dark', seg=12)
    m.cyl(0.035, 0.2, at=(-0.03, 0, -0.08), mat='gold', seg=8)
    m.cyl(0.035, 0.2, at=(0.03, 0, -0.08), mat='gold', seg=8)
    m.box((0.12, 0.07, 0.16), at=(0, 0, 0.09), mat='gold', bevel=0.02)
    m.ball(0.045, at=(0, 0, 0.215), mat='gold', seg=10)
    m.cyl(0.02, 0.2, at=(0.08, 0, 0.2), rot=(0, 20, 0), mat='gold', seg=6)
    m.box((0.1, 0.03, 0.07), at=(0.12, 0, 0.32), mat='gold', bevel=0.008)
    m.cyl(0.02, 0.15, at=(-0.08, 0, 0.06), rot=(0, -15, 0), mat='gold', seg=6)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def t_fuel_cell(big=False):
    m = Mesh('fuel_cell')
    k = 1.5 if big else 1.0
    m.cyl(0.09 * k, 0.26 * k, mat='glow_amber' if not big else 'glow_violet', seg=12)
    m.cyl(0.1 * k, 0.26 * k, mat='glass', seg=12, caps=False)
    for z in (-0.15, 0.15):
        m.cyl(0.11 * k, 0.06 * k, at=(0, 0, z * k), mat='trim', seg=12)
        m.cyl(0.05 * k, 0.03 * k, at=(0, 0, z * k * 1.25), mat='copper', seg=8)
    for i in range(3):
        a = math.radians(i * 120)
        m.box((0.02 * k, 0.02 * k, 0.26 * k), at=(0.105 * k * math.cos(a), 0.105 * k * math.sin(a), 0), mat='hull_dark')
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def t_circuit():
    rnd = random.Random(5)
    m = Mesh('circuit')
    m.box((0.34, 0.24, 0.015), mat='accent2', bevel=0.004)
    for i in range(7):
        m.box((rnd.uniform(0.03, 0.08), rnd.uniform(0.03, 0.06), 0.02), at=(rnd.uniform(-0.13, 0.13), rnd.uniform(-0.08, 0.08), 0.016), mat=rnd.choice(['hull_dark', 'gold', 'gold', 'trim']))
    for i in range(5):
        m.box((0.3, 0.006, 0.004), at=(0, -0.09 + i * 0.045, 0.009), mat='gold')
    m.cyl(0.02, 0.03, at=(0.12, 0.08, 0.02), mat='glow_green', seg=8)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def t_crystal():
    m = Mesh('crystal')
    m.lathe([(0.0, -0.22), (0.09, -0.1), (0.1, 0.1), (0.0, 0.24)], mat='glow_violet', seg=6, smooth=False)
    m.ring(0.13, 0.012, mat='gold', seg=16, tseg=5)
    m.ring(0.13, 0.012, rot=(90, 0, 0), mat='gold', seg=16, tseg=5)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def t_chips():
    m = Mesh('chips')
    for i in range(5):
        m.cyl(0.07, 0.014, at=(0.01 * math.sin(i * 2), 0.01 * math.cos(i), -0.03 + i * 0.016), mat='gold' if i % 2 else 'glow_pink', seg=12)
    m.cyl(0.07, 0.014, at=(0.12, 0.03, -0.03), rot=(70, 0, 20), mat='gold', seg=12)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def t_cookies():
    m = Mesh('cookies')
    m.box((0.3, 0.2, 0.1), mat='glow_pink', bevel=0.01)
    m.box((0.31, 0.21, 0.03), at=(0, 0, 0.02), mat='hull')
    m.cyl(0.05, 0.012, at=(0, 0, 0.055), mat='gold', seg=5)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def p_health():
    m = Mesh('health')
    m.box((0.32, 0.12, 0.26), mat='hull', bevel=0.03)
    for s in (-1, 1):
        m.box((0.05, 0.01, 0.16), at=(0, s * 0.062, 0), mat='glow_green')
        m.box((0.16, 0.01, 0.05), at=(0, s * 0.062, 0), mat='glow_green')
    m.box((0.14, 0.06, 0.04), at=(0, 0, 0.15), mat='trim', bevel=0.01)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def p_armor():
    m = Mesh('armor')
    m.box((0.4, 0.16, 0.42), mat='hull_dark', bevel=0.06)
    m.box((0.3, 0.18, 0.2), at=(0, 0, 0.02), mat='accent2', bevel=0.03)
    for s in (-1, 1):
        m.box((0.1, 0.14, 0.16), at=(s * 0.16, 0, 0.26), mat='hull_dark', bevel=0.03)
    m.box((0.1, 0.19, 0.05), at=(0, 0, 0.02), mat='glow_cyan')
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def p_backpack():
    """Gear: a scavenger's backpack (the pack holds 6 more). Olive canvas, a flap with two straps, a pocket, a bedroll."""
    m = Mesh('backpack')
    m.box((0.34, 0.2, 0.42), at=(0, 0, 0.23), mat='canvas', bevel=0.06)
    m.box((0.36, 0.22, 0.12), at=(0, -0.005, 0.42), mat='canvas', bevel=0.04)          # the flap over its top
    m.box((0.26, 0.08, 0.17), at=(0, -0.13, 0.16), mat='canvas', bevel=0.03)           # the front pocket
    for s in (-1, 1):
        m.box((0.04, 0.015, 0.2), at=(s * 0.09, -0.115, 0.37), mat='webbing')         # straps down over the flap
        m.box((0.055, 0.02, 0.035), at=(s * 0.09, -0.122, 0.29), mat='brass', bevel=0.005)
        m.box((0.05, 0.035, 0.42), at=(s * 0.1, 0.115, 0.24), mat='webbing', bevel=0.01)    # shoulder straps behind
        m.ring(0.072, 0.008, at=(s * 0.12, 0.01, 0.55), rot=(0, 90, 0), mat='webbing', seg=16, tseg=6)
    m.cyl(0.065, 0.38, at=(0, 0.01, 0.55), rot=(0, 90, 0), mat='rubber', seg=12)       # the bedroll on top
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def p_hauler():
    """Gear: a hauler frame (the pack holds 10 more). A steel frame with a big bag on it and a canister lashed under."""
    m = Mesh('hauler')
    for s in (-1, 1):
        m.cyl(0.018, 0.8, at=(s * 0.18, 0.13, 0.4), mat='trim', seg=8)                 # the frame's uprights
    for z in (0.06, 0.4, 0.76):
        m.cyl(0.015, 0.38, at=(0, 0.13, z), rot=(0, 90, 0), mat='trim', seg=8)        # its rungs
    m.box((0.38, 0.24, 0.44), at=(0, 0, 0.48), mat='canvas', bevel=0.06)             # the big bag
    m.box((0.4, 0.26, 0.1), at=(0, -0.005, 0.69), mat='canvas', bevel=0.04)          # its flap
    m.box((0.3, 0.08, 0.2), at=(0, -0.15, 0.42), mat='canvas', bevel=0.03)           # a pocket
    m.cyl(0.085, 0.34, at=(0, -0.02, 0.12), rot=(0, 90, 0), mat='hazard', seg=14)     # a canister lashed under it
    for s in (-1, 1):
        m.ring(0.092, 0.008, at=(s * 0.1, -0.02, 0.12), rot=(0, 90, 0), mat='webbing', seg=16, tseg=6)
        m.box((0.04, 0.015, 0.36), at=(s * 0.1, -0.128, 0.52), mat='webbing')       # compression straps
        m.box((0.055, 0.02, 0.035), at=(s * 0.1, -0.136, 0.4), mat='brass', bevel=0.005)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def p_sling():
    """Gear: a gun sling (a third gun in reach). A loop of webbing with a shoulder pad, two swivels and a buckle."""
    m = Mesh('sling')
    loop = [(0.26 * math.cos(2 * math.pi * i / 24), 0, 0.15 + 0.1 * math.sin(2 * math.pi * i / 24)) for i in range(25)]
    m.tube(loop, 0.012, mat='webbing', seg=6, cap=False)
    m.box((0.15, 0.045, 0.05), at=(0, 0, 0.25), mat='canvas', bevel=0.015)           # the shoulder pad
    for s in (-1, 1):
        m.ring(0.028, 0.007, at=(s * 0.26, 0, 0.15), rot=(90, 0, 0), mat='brass', seg=12, tseg=6)   # swivels
    m.box((0.045, 0.028, 0.034), at=(0.15, 0, 0.068), mat='brass', bevel=0.005)        # the buckle
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def p_gasmask():
    """Gear: a gas mask (poison does nothing to its wearer; the Carbon House's Gas Hall). A black rubber face with two
    round eyepieces in brass rims, a snout with an olive filter canister screwed on and a grille at its end, a speaking
    valve under it, and the webbing head harness behind. Its front faces -Y."""
    m = Mesh('gasmask')
    m.ball(0.13, at=(0, 0, 0.21), mat='rubber', seg=16, scale=(1.0, 0.72, 1.22))        # the face piece
    m.ball(0.12, at=(0, 0.035, 0.2), mat='rubber', seg=12, scale=(1.04, 0.6, 1.1))       # its skirt, round the back
    for s in (-1, 1):
        m.ring(0.036, 0.009, at=(s * 0.056, -0.083, 0.255), rot=(90, 0, s * 14), mat='brass', seg=18, tseg=6)
        m.cyl(0.031, 0.012, at=(s * 0.056, -0.084, 0.255), rot=(90, 0, s * 14), mat='glass', seg=16)
    m.cyl(0.042, 0.06, at=(0, -0.105, 0.155), rot=(80, 0, 0), mat='rubber', seg=14)       # the snout
    m.cyl(0.056, 0.1, at=(0, -0.178, 0.135), rot=(80, 0, 0), mat='canvas', seg=16)        # the filter canister
    for d in (0.13, 0.205):
        m.ring(0.057, 0.006, at=(0, -d - 0.005, 0.14 - (d - 0.13) * 0.17), rot=(80, 0, 0), mat='trim', seg=18, tseg=4)
    m.cyl(0.046, 0.006, at=(0, -0.229, 0.126), rot=(80, 0, 0), mat='hull_dark', seg=14)   # its grille
    m.cyl(0.022, 0.03, at=(0, -0.11, 0.085), rot=(30, 0, 0), mat='trim', seg=10)          # the speaking valve
    for path in ([(0, -0.02, 0.36), (0, 0.06, 0.38), (0, 0.13, 0.32)],                     # the head harness
                 [(-0.12, 0.0, 0.27), (-0.1, 0.1, 0.27), (-0.03, 0.15, 0.27)],
                 [(0.12, 0.0, 0.27), (0.1, 0.1, 0.27), (0.03, 0.15, 0.27)],
                 [(-0.11, 0.0, 0.12), (-0.09, 0.1, 0.13), (0.0, 0.14, 0.15), (0.09, 0.1, 0.13), (0.11, 0.0, 0.12)]):
        m.tube(path, 0.011, mat='webbing', seg=6)
    m.box((0.05, 0.02, 0.035), at=(0, 0.14, 0.27), mat='brass', bevel=0.004)             # where the straps meet
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def p_ammo(kind):
    m = Mesh('ammo_' + kind)
    if kind == 'bullets':
        m.box((0.26, 0.16, 0.14), mat='accent2', bevel=0.015)
        for i in range(4):
            for j in range(2):
                m.cyl(0.02, 0.06, at=(-0.09 + i * 0.06, -0.035 + j * 0.07, 0.08), mat='gold', seg=6)
    elif kind == 'shells':
        m.box((0.26, 0.16, 0.12), mat='accent', bevel=0.015)
        for i in range(3):
            m.cyl(0.035, 0.1, at=(-0.07 + i * 0.07, 0, 0.09), mat='glow_red', seg=8)
            m.cyl(0.037, 0.03, at=(-0.07 + i * 0.07, 0, 0.13), mat='gold', seg=8)
    elif kind == 'rockets':                              # an open crate with two rockets lying in it
        m.box((0.46, 0.26, 0.1), at=(0, 0, 0.05), mat='canvas', bevel=0.012)
        m.box((0.46, 0.27, 0.02), at=(0, 0, 0.1), mat='hazard')
        for j in (-0.065, 0.065):
            m.cyl(0.045, 0.34, at=(-0.03, j, 0.15), rot=(0, 90, 0), mat='hull', seg=12)
            m.cyl(0.045, 0.1, at=(0.19, j, 0.15), rot=(0, 90, 0), mat='trim', seg=12, r2=0.0)
            m.cyl(0.046, 0.02, at=(0.12, j, 0.15), rot=(0, 90, 0), mat='glow_red', seg=12)
            m.cyl(0.03, 0.05, at=(-0.22, j, 0.15), rot=(0, 90, 0), mat='trim', seg=10)
    else:
        m.box((0.2, 0.14, 0.26), mat='hull_dark', bevel=0.02)
        m.box((0.12, 0.15, 0.16), mat='glow_cyan')
        m.box((0.1, 0.08, 0.04), at=(0, 0, 0.15), mat='copper')
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def p_keycard():
    m = Mesh('keycard')
    m.box((0.3, 0.02, 0.19), mat='lock', bevel=0.006)
    m.box((0.3, 0.024, 0.04), at=(0, 0, -0.04), mat='hull_dark')
    m.box((0.07, 0.026, 0.06), at=(-0.08, 0, 0.04), mat='gold')
    return dict(objects=[m.to_object()], meta=dict(type='item'))


# ---------------------------------------------------------------- trap hardware
def trap_laser():
    m = Mesh('trap_laser')
    m.box((0.3, 0.14, 0.3), at=(0, -0.07, 0), mat='hull_dark', bevel=0.03)
    m.cyl(0.07, 0.12, at=(0, -0.16, 0), rot=(90, 0, 0), mat='trim', seg=10)
    m.cyl(0.035, 0.02, at=(0, -0.225, 0), rot=(90, 0, 0), mat='glow_red', seg=8)
    m.box((0.32, 0.02, 0.06), at=(0, -0.145, 0.1), mat='hazard')
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


def trap_laser_post():
    """A post that holds a laser's emitters where there is no wall to hold them (out on a room's floor). Its face, where
    the emitters go, is at y = 0, the same plane as a wall's face; the post stands behind it (+y)."""
    m = Mesh('trap_laser_post')
    m.box((0.5, 0.5, 0.06), at=(0, 0.13, 0.03), mat='hull_dark', bevel=0.02)            # foot
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.cyl(0.025, 0.03, at=(sx * 0.19, 0.13 + sy * 0.19, 0.07), mat='trim', seg=6)    # bolts
    m.box((0.22, 0.24, 2.15), at=(0, 0.13, 1.135), mat='hull', bevel=0.03)              # the post
    m.box((0.06, 0.02, 1.9), at=(0, 0.005, 1.1), mat='trim')                            # the strip the heads sit on
    for z in (0.32, 2.0):
        m.box((0.24, 0.26, 0.1), at=(0, 0.13, z), mat='hazard', bevel=0.01)              # warning bands
    m.box((0.3, 0.3, 0.08), at=(0, 0.13, 2.25), mat='hull_dark', bevel=0.02)            # cap
    m.cyl(0.05, 0.05, at=(0, 0.13, 2.31), mat='glow_red', seg=10)                       # it is live
    m.tube([(0, 0.27, 0.9), (0, 0.33, 0.5), (0, 0.4, 0.07), (0, 0.55, 0.03)], 0.025, mat='cable', seg=6)
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


def trap_shock():
    m = Mesh('trap_shock')
    m.box((3.2, 3.2, 0.05), at=(0, 0, 0.02), mat='hull_dark', bevel=0.02)
    for i in range(4):
        for j in range(4):
            m.box((0.62, 0.62, 0.03), at=(-1.14 + i * 0.76, -1.14 + j * 0.76, 0.05), mat='copper', bevel=0.012)
            m.cyl(0.05, 0.03, at=(-1.14 + i * 0.76, -1.14 + j * 0.76, 0.075), mat='glow_cyan', seg=6)
    for s in (-1, 1):
        m.box((3.3, 0.12, 0.06), at=(0, s * 1.6, 0.03), mat='hazard', bevel=0.01)
        m.box((0.12, 3.3, 0.06), at=(s * 1.6, 0, 0.03), mat='hazard', bevel=0.01)
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


def trap_vent():
    m = Mesh('trap_vent')
    m.cyl(0.55, 0.06, at=(0, 0, 0.03), mat='hull_dark', seg=16)
    m.ring(0.5, 0.05, at=(0, 0, 0.06), mat='hazard', seg=20, tseg=6)
    for i in range(6):
        m.box((0.85, 0.05, 0.03), at=(0, 0, 0.07), rot=(0, 0, i * 30), mat='trim')
    m.cyl(0.14, 0.12, at=(0, 0, 0.1), r2=0.08, mat='copper', seg=10)
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


# ---------------------------------------------------------------- weapons (held; the barrel points at -Y, origin at the grip)
def w_handgun():
    m = Mesh('handgun')
    m.box((0.045, 0.1, 0.16), at=(0, 0.02, -0.07), rot=(-12, 0, 0), mat='rubber', bevel=0.012)
    m.box((0.055, 0.3, 0.075), at=(0, -0.09, 0.03), mat='hull_dark', bevel=0.012)
    m.box((0.06, 0.2, 0.03), at=(0, -0.1, 0.075), mat='trim', bevel=0.008)
    m.cyl(0.017, 0.12, at=(0, -0.29, 0.035), rot=(90, 0, 0), mat='chrome', seg=8)
    m.cyl(0.03, 0.08, at=(0, -0.02, 0.03), rot=(0, 90, 0), mat='copper', seg=8)
    m.box((0.02, 0.05, 0.02), at=(0, -0.2, 0.1), mat='glow_amber')
    m.tube([(0, -0.05, -0.01), (0, -0.09, -0.035), (0, -0.12, -0.01)], 0.006, mat='trim', seg=5)
    return dict(objects=[m.to_object()], meta=dict(type='weapon', muzzle=(0, -0.36, 0.035)))


def w_scattergun():
    m = Mesh('scattergun')
    m.box((0.05, 0.1, 0.15), at=(0, 0.05, -0.07), rot=(-18, 0, 0), mat='rubber', bevel=0.012)
    m.box((0.07, 0.36, 0.1), at=(0, -0.08, 0.03), mat='hull_dark', bevel=0.015)
    for s in (-1, 1):
        m.cyl(0.027, 0.5, at=(s * 0.03, -0.48, 0.05), rot=(90, 0, 0), mat='trim', seg=10)
    m.box((0.085, 0.18, 0.07), at=(0, -0.42, -0.005), mat='accent', bevel=0.015)
    m.box((0.075, 0.26, 0.1), at=(0, 0.2, 0.0), rot=(-8, 0, 0), mat='rubber', bevel=0.02)
    m.box((0.09, 0.04, 0.12), at=(0, -0.7, 0.05), mat='hull_dark', bevel=0.01)
    m.box((0.02, 0.14, 0.02), at=(0, -0.1, 0.09), mat='glow_red')
    return dict(objects=[m.to_object()], meta=dict(type='weapon', muzzle=(0, -0.75, 0.05)))


def w_plasma():
    m = Mesh('plasma')
    m.box((0.05, 0.1, 0.15), at=(0, 0.05, -0.07), rot=(-18, 0, 0), mat='rubber', bevel=0.012)
    m.box((0.08, 0.4, 0.11), at=(0, -0.1, 0.035), mat='hull', bevel=0.02)
    m.cyl(0.045, 0.3, at=(0, -0.3, 0.04), rot=(90, 0, 0), mat='glow_cyan', seg=12)
    m.cyl(0.055, 0.3, at=(0, -0.3, 0.04), rot=(90, 0, 0), mat='glass', seg=12, caps=False)
    for i in range(4):
        m.ring(0.062, 0.012, at=(0, -0.2 - i * 0.08, 0.04), rot=(90, 0, 0), mat='copper', seg=12, tseg=5)
    for i in range(3):
        a = math.radians(90 + i * 120)
        m.box((0.014, 0.42, 0.03), at=(0.07 * math.cos(a), -0.5, 0.04 + 0.07 * math.sin(a)), rot=(0, math.degrees(a) + 90, 0), mat='trim')
    m.box((0.08, 0.26, 0.11), at=(0, 0.22, 0.0), rot=(-8, 0, 0), mat='hull_dark', bevel=0.02)
    m.box((0.06, 0.1, 0.05), at=(0, -0.02, 0.11), mat='screen')
    return dict(objects=[m.to_object()], meta=dict(type='weapon', muzzle=(0, -0.72, 0.04)))



def w_launcher():
    """The rocket launcher: a long olive tube carried on the shoulder, a grip and trigger under it, a sight on top, a
    flared back blast cone and hazard bands. Forward is -Y, as for every weapon; the rocket leaves the front of the tube."""
    m = Mesh('launcher')
    m.cyl(0.075, 0.98, at=(0, -0.2, 0.06), rot=(90, 0, 0), mat='canvas', seg=16, caps=False)
    m.cyl(0.062, 0.02, at=(0, -0.6, 0.06), rot=(90, 0, 0), mat='rubber', seg=16)        # the dark bore, a little way in
    m.ring(0.075, 0.012, at=(0, -0.69, 0.06), rot=(90, 0, 0), mat='trim', seg=16, tseg=6)
    m.cyl(0.075, 0.14, at=(0, 0.33, 0.06), rot=(90, 0, 0), mat='trim', seg=16, r2=0.11)          # the back blast cone, bare metal
    for y in (-0.5, 0.12):
        m.cyl(0.079, 0.04, at=(0, y, 0.06), rot=(90, 0, 0), mat='hazard', seg=16)
    m.box((0.05, 0.1, 0.15), at=(0, 0.02, -0.06), rot=(-12, 0, 0), mat='rubber', bevel=0.012)
    m.box((0.045, 0.08, 0.12), at=(0, -0.3, -0.04), rot=(-8, 0, 0), mat='rubber', bevel=0.012)
    m.box((0.06, 0.16, 0.05), at=(-0.03, -0.12, 0.16), mat='hull_dark', bevel=0.008)
    m.box((0.05, 0.03, 0.03), at=(-0.03, -0.2, 0.19), mat='glow_red')
    return dict(objects=[m.to_object()], meta=dict(type='weapon', muzzle=(0, -0.72, 0.06)))


def window_obs(seed=7):
    """An observation window: fills a wall cell like a door frame does, with a wide pane at eye height. It does not open."""
    rnd = random.Random(seed)
    m = Mesh('window_obs')
    WW, Z0, Z1 = 3.0, 0.95, 2.85
    side = (C - WW) / 2
    for s in (-1, 1):
        x = s * (WW / 2 + side / 2)
        m.box((side, DT, H), at=(x, 0, H / 2), mat='hull_dark')
        m.box((0.12, DT + 0.14, Z1 - Z0 + 0.2), at=(s * (WW / 2 + 0.06), 0, (Z0 + Z1) / 2), mat='trim', bevel=0.03)
    m.box((WW, DT, Z0), at=(0, 0, Z0 / 2), mat='hull_dark')
    m.box((WW, DT, H - Z1), at=(0, 0, Z1 + (H - Z1) / 2), mat='hull_dark')
    for f in (-1, 1):
        m.push(T(0, f * DT / 2, 0) @ R(90, 0, 0 if f < 0 else 180))
        plates(m, rnd, -C / 2, 0.05, C / 2, Z0 - 0.08, min_size=0.4, thick=(0.03, 0.07))
        plates(m, rnd, -C / 2, Z1 + 0.1, C / 2, H - 0.05, min_size=0.4, thick=(0.03, 0.07))
        m.pop()
        m.box((WW + 0.3, 0.1, 0.12), at=(0, f * (DT / 2 + 0.03), Z0 - 0.02), mat='trim', bevel=0.03)        # the sill
        m.box((WW + 0.3, 0.1, 0.12), at=(0, f * (DT / 2 + 0.03), Z1 + 0.02), mat='trim', bevel=0.03)
        m.box((0.9, 0.02, 0.06), at=(0, f * (DT / 2 + 0.085), Z1 + 0.02), mat='glow_cyan')
    for x in (-0.5, 0.5):                                # mullions
        m.box((0.07, 0.16, Z1 - Z0), at=(x, 0, (Z0 + Z1) / 2), mat='trim')
    m.box((WW, 0.04, Z1 - Z0), at=(0, 0, (Z0 + Z1) / 2), mat='pane')
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


PROPS = {'window_obs': window_obs, 
    'door_split': door_split, 'door_rise': door_rise, 'door_jaw': door_jaw, 'door_shear': door_shear, 'door_iris': door_iris, 'door_vault': door_vault,
    'terminal_wall': terminal_wall, 'terminal_desk': terminal_desk, 'reactor': reactor, 'fabricator': fabricator, 'health_station': health_station,
    'cache': cache, 'crate': crate, 'barrel': barrel, 'server_rack': server_rack, 'cryo_pod': cryo_pod, 'cryo_pod_broken': lambda: cryo_pod(21, True),
    'holo_table': holo_table, 'debris': debris, 'nest': nest,
    'item_statuette': t_statuette, 'item_fuel_cell': t_fuel_cell, 'item_fuel_cell_big': lambda: t_fuel_cell(True), 'item_circuit': t_circuit, 'item_crystal': t_crystal,
    'item_chips': t_chips, 'item_cookies': t_cookies, 'item_health': p_health, 'item_armor': p_armor,
    'item_ammo_bullets': lambda: p_ammo('bullets'), 'item_ammo_shells': lambda: p_ammo('shells'), 'item_ammo_cells': lambda: p_ammo('cells'), 'item_keycard': p_keycard,
    'item_ammo_rockets': lambda: p_ammo('rockets'),
    'item_backpack': p_backpack, 'item_hauler': p_hauler, 'item_sling': p_sling, 'item_gasmask': p_gasmask,
    'trap_laser': trap_laser, 'trap_laser_post': trap_laser_post, 'trap_shock': trap_shock, 'trap_vent': trap_vent,
    'weapon_handgun': w_handgun, 'weapon_scattergun': w_scattergun, 'weapon_plasma': w_plasma, 'weapon_launcher': w_launcher,
}


# ---------------------------------------------------------------- scanner arches (free-standing; walk through them)
def arch(symbol, seed=31):
    """A free-standing scanner arch. The symbol over the opening says what it does; everything
    that glows on it uses the `lock` material, which the engine colours by kind and state."""
    rnd = random.Random(seed)
    m = Mesh('arch_' + symbol)
    W2, HT = 1.25, 2.9                      # half the opening's width; its height
    for s in (-1, 1):
        m.box((0.42, 0.62, 0.16), at=(s * (W2 + 0.2), 0, 0.08), mat='hull_dark', bevel=0.03)          # foot
        m.prism([(-0.17, -0.26), (0.17, -0.26), (0.2, 0), (0.17, 0.26), (-0.17, 0.26), (-0.2, 0)], HT, at=(s * (W2 + 0.2), 0, 0.14), mat='hull', bevel=0.02)
        m.box((0.05, 0.64, HT - 0.5), at=(s * (W2 + 0.02), 0, HT / 2 + 0.14), mat='trim')
        for k in range(7):                    # emitter studs down the inside of each post
            m.cyl(0.035, 0.03, at=(s * (W2 - 0.005), 0, 0.5 + k * 0.36), rot=(0, 90, 0), mat='lock', seg=8)
        m.box((0.06, 0.5, 0.5), at=(s * (W2 + 0.42), 0, 1.3), mat='hull_dark', bevel=0.02)
        m.box((0.02, 0.3, 0.12), at=(s * (W2 + 0.455), 0, 1.4), mat='lock')
        cable(m, rnd, (s * (W2 + 0.4), 0.2, 0.2), (s * (W2 + 0.75), 0.25, 0.02), sag=-0.05, r=0.03, n=4)
    # the header: a shallow arc with a sign board in the middle
    pts = []
    n = 12
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append(((W2 + 0.4) * math.cos(a), 0, HT + 0.14 + 0.42 * math.sin(a)))
    m.tube(pts, 0.14, mat='hull', seg=8)
    m.tube([(p[0] * 0.93, p[1], p[2] - 0.17) for p in pts], 0.035, mat='lock', seg=6)
    m.box((1.15, 0.5, 0.74), at=(0, 0, HT + 0.62), mat='hull_dark', bevel=0.05)
    m.box((1.25, 0.42, 0.06), at=(0, 0, HT + 1.0), mat='accent', bevel=0.02)
    for f in (-1, 1):                         # the symbol, on both faces
        m.push(T(0, f * 0.26, HT + 0.62) @ R(90, 0, 0 if f < 0 else 180))
        if symbol == 'medical':               # a cross
            m.box((0.16, 0.5, 0.03), at=(0, 0, 0), mat='lock')
            m.box((0.5, 0.16, 0.03), at=(0, 0, 0), mat='lock')
        elif symbol == 'security':            # an eye
            m.prism([(-0.45, 0), (-0.2, -0.2), (0.2, -0.2), (0.45, 0), (0.2, 0.2), (-0.2, 0.2)], 0.02, at=(0, 0, 0), mat='trim')
            m.cyl(0.15, 0.03, at=(0, 0, 0.015), mat='lock', seg=14)
            m.cyl(0.06, 0.04, at=(0, 0, 0.02), mat='rubber', seg=10)
        elif symbol == 'supply':              # a bolt
            m.prism([(0.1, 0.3), (-0.2, -0.04), (-0.02, -0.04), (-0.12, -0.3), (0.2, 0.06), (0.02, 0.06)], 0.03, at=(0, 0, 0), mat='lock')
        else:                                 # toll: a coin with a slot
            m.cyl(0.26, 0.03, at=(0, 0, 0), mat='lock', seg=18)
            m.box((0.07, 0.3, 0.04), at=(0, 0, 0.005), mat='rubber')
            m.ring(0.26, 0.025, at=(0, 0, 0.01), mat='gold', seg=18, tseg=5)
        m.pop()
    bar = Mesh('scanbar')                     # the sweep: the engine slides this down when someone walks through
    bar.box((W2 * 2 - 0.04, 0.05, 0.035), at=(0, 0, HT), mat='lock')
    solids = [[-(W2 + 0.2), 1.6, 0, 0.44, 3.2, 0.62], [(W2 + 0.2), 1.6, 0, 0.44, 3.2, 0.62]]
    walk = {
        'medical': dict(kind='medical', color=(0.25, 1.0, 0.4), need='hurt', charges=3, cooldown=3.0, sound='heal', effects=[dict(type='heal', amount=30), dict(type='message', text='MediScan: treated. You may experience being alive.', kind='good')], idle_text='MediScan: no billable injuries found.', empty_text='MediScan: out of gel.'),
        'security': dict(kind='security', color=(1.0, 0.12, 0.08), need='armed', once=True, sound='alarm', effects=[dict(type='message', text='WEAPON DETECTED. Sidearms only past this point.', kind='warn'), dict(type='alarm', radius=60), dict(type='spawn', actor='turret', count=1, here=True, delay=0.8)], idle_text='Security scan: sidearm noted. Proceed.'),
        'supply': dict(kind='supply', color=(0.2, 0.85, 1.0), charges=2, cooldown=3.0, sound='pickup', effects=[dict(type='ammo', amount=0.5), dict(type='message', text='Quartermaster arch: issue restocked.', kind='good')], empty_text='Quartermaster arch: stores exhausted.'),
        'toll': dict(kind='toll', color=(1.0, 0.7, 0.15), cost=15, cooldown=2.0, sound='confirm', effects=[dict(type='message', text='Toll paid: 15 cr. Thank you for choosing this doorway.', kind='info')], fail=[dict(type='message', text='INSUFFICIENT FUNDS. A fine has been applied to your person.', kind='warn'), dict(type='hurt', amount=12, kind='shock'), dict(type='sound', id='zap')]),
    }[symbol]
    walk['color'] = list(walk['color'])
    return dict(objects=[m.to_object(), bar.to_object(origin=(0, 0, HT))], meta=dict(type='prop', arch=True, solids=solids, opening=[W2, HT], walk=walk,
                light=dict(color=walk['color'], energy=0.7, range=4.5, at=(0, 0, 3.4))))


# ---------------------------------------------------------------- lockers set into a wall
def locker(seed=41, bad=False):
    rnd = random.Random(seed)
    m = Mesh('locker')
    Wd, Ht, Dp = 1.1, 2.2, 0.5
    for s in (-1, 1):
        m.box((0.06, Dp, Ht), at=(s * (Wd / 2 - 0.03), -Dp / 2, Ht / 2 + 0.1), mat='hull_dark')
    m.box((Wd, Dp, 0.06), at=(0, -Dp / 2, Ht + 0.07), mat='hull_dark')
    m.box((Wd, Dp, 0.12), at=(0, -Dp / 2, 0.08), mat='trim', bevel=0.02)
    m.box((Wd - 0.1, 0.03, Ht), at=(0, -0.02, Ht / 2 + 0.1), mat='rubber')            # the dark inside
    m.box((Wd - 0.12, Dp - 0.08, 0.03), at=(0, -Dp / 2, 1.5), mat='trim')
    m.box((Wd - 0.12, Dp - 0.08, 0.03), at=(0, -Dp / 2, 0.75), mat='trim')
    m.box((Wd + 0.1, Dp + 0.04, 0.1), at=(0, -Dp / 2, Ht + 0.15), mat='accent2' if not bad else 'rust', bevel=0.02)
    m.box((0.4, 0.02, 0.07), at=(0, -Dp - 0.03, Ht + 0.15), mat='lock')
    if bad:
        m.ball(0.3, at=(0.2, -Dp - 0.25, 0.02), mat='slime', seg=10, scale=(1.4, 1.0, 0.05))
    d = Mesh('door')
    hx = -Wd / 2 + 0.04
    d.box((Wd - 0.08, 0.05, Ht - 0.06), at=(0, -Dp - 0.01, Ht / 2 + 0.12), rot=(0, 0, 0), mat='hull' if not bad else 'rust', bevel=0.015)
    for i in range(5):                        # louvres
        d.box((Wd - 0.4, 0.02, 0.035), at=(0, -Dp - 0.04, Ht - 0.3 - i * 0.08), rot=(30, 0, 0), mat='hull_dark')
    d.box((0.06, 0.06, 0.24), at=(Wd / 2 - 0.16, -Dp - 0.06, 1.2), mat='chrome', bevel=0.015)
    d.box((0.36, 0.015, 0.1), at=(0, -Dp - 0.04, 1.62), mat='hull_dark')
    d.box((0.5, 0.012, 0.5), at=(0, -Dp - 0.038, 0.7), mat='hazard' if bad else 'accent2')
    if bad:
        for i in range(4):                    # dents pushed out from inside, and something leaking
            d.ball(0.14, at=(rnd.uniform(-0.3, 0.3), -Dp - 0.03, rnd.uniform(0.5, 1.9)), mat='rust', seg=8, scale=(1, 0.35, 1))
        d.tube([(0.1, -Dp - 0.05, 0.4), (0.12, -Dp - 0.06, 0.2), (0.1, -Dp - 0.05, 0.12)], lambda t: 0.03 * (1 - t * 0.5), mat='slime', seg=5)
        for i in range(3):
            d.box((0.012, 0.012, 0.5), at=(-0.25 + i * 0.07, -Dp - 0.04, 1.25), rot=(0, 12, 0), mat='rubber')
    return dict(objects=[m.to_object(), d.to_object(origin=(hx, -Dp, 0))], meta=dict(type='prop', mount='wall', solid=(1.1, 2.4, 0.55), time=0.35,
                parts={'door': dict(rot_axis=(0, 0, 1), rot_deg=-112)}))


PROPS.update({
    'arch_medical': lambda: arch('medical'), 'arch_security': lambda: arch('security'), 'arch_supply': lambda: arch('supply'), 'arch_toll': lambda: arch('toll'),
    'locker': locker, 'locker_bad': lambda: locker(43, True),
})
