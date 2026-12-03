"""actors_warbunker.py - the War Bunker's monster, from Marco's sheet: the Security Scanning Node, a ceiling turret that
sweeps the room with a cone of cyan light and, finding someone, fires from the pods on its flanks.

Rigged as the ceiling turret is (actors.turret: base, yaw, gun; it hangs from z = 0 downward, its front -Y), so the
engine's turret behaviour drives it unchanged. Its materials are the War Bunker kit's (its def says "kit": "warbunker")."""
import math
import mz
import warbunker_parts as wp
from mz import Mesh, Rig
from actors import cyc, sn
from cafe_parts import block
from warbunker_parts import art, slab, tube_lamp, cage_lamp, status


def _bunker():
    mz.define_materials(wp.MATS)
    mz.ATLAS = wp.ATLAS


def _pod(m, s):
    """A pod on its flank: three tubes with red noses, a cyan strip, a warning."""
    x = s * 0.56
    m.box((0.24, 0.5, 0.26), at=(x, -0.05, -0.56), mat='aw_steel2', bevel=0.04)
    for k in range(3):
        z = -0.48 - k * 0.08
        m.cyl(0.035, 0.12, at=(x, -0.33, z), rot=(90, 0, 0), mat='aw_rust', seg=8)
        m.cyl(0.035, 0.07, at=(x, -0.42, z), rot=(90, 0, 0), mat='aw_cable_r', seg=8, r2=0.004)
    m.box((0.012, 0.3, 0.03), at=(x + s * 0.125, -0.05, -0.5), mat='aw_glow_c')
    art(m, 'warn', 0.14, 0.14, at=(x + s * 0.123, 0.1, -0.6), rot=(0, 0, s * 90))


def _cone(m, n=12, L=2.2, w=0.9, h=0.6):
    """The cone it looks with: from the lens out along -Y, `L` long, wider than tall at its end, open at the lens."""
    ring0 = [m.bm.verts.new(m.M @ mz.Vector((0.07 * math.cos(2 * math.pi * i / n), -0.2, 0.07 * math.sin(2 * math.pi * i / n))))
             for i in range(n)]
    ring1 = [m.bm.verts.new(m.M @ mz.Vector((w / 2 * math.cos(2 * math.pi * i / n), -0.2 - L, h / 2 * math.sin(2 * math.pi * i / n))))
             for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        m.bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
    m.bm.faces.new(list(reversed(ring1)))
    m._done(ring0 + ring1, 'aw_scan')


def node():
    """The Security Scanning Node: a plate on the ceiling with pipes into a riveted eight-sided body; along its front the
    stencilled band, its screen (somebody walking, a warning), an amber lamp and its lights; a cyan tube on top; a pod
    each side; underneath, the lens and its four little eyes, and the cone of light it looks with."""
    _bunker()
    m = Mesh('aw_node')
    m.bone = 'base'
    m.box((0.8, 0.8, 0.1), at=(0, 0, -0.05), mat='aw_steel2', bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.cyl(0.03, 0.03, at=(sx * 0.33, sy * 0.33, -0.11), mat='aw_rust', seg=6, smooth=False)
            m.tube([(sx * 0.25, sy * 0.25, -0.1), (sx * 0.3, sy * 0.24, -0.16), (sx * 0.3, sy * 0.2, -0.24)], 0.025,
                   mat=('aw_cable', 'aw_cable_r')[(sx + sy) % 2 == 0], seg=6)
    m.cyl(0.18, 0.12, at=(0, 0, -0.16), mat='aw_steel2', seg=12)
    m.bone = 'yaw'
    block(m, 0.92, 0.72, 0.42, 0.18, at=(0, 0, -0.7), mat='aw_steel')
    block(m, 0.98, 0.78, 0.06, 0.2, at=(0, 0, -0.32), mat='aw_steel2')
    block(m, 0.98, 0.78, 0.05, 0.2, at=(0, 0, -0.72), mat='aw_steel2')
    art(m, 'header1', 0.56, 0.105, at=(0, -0.362, -0.38))
    tube_lamp(m, (0, -0.15, -0.24), 0.36, 0.05)
    slab(m, 0.32, 0.18, 0.03, (0, -0.36, -0.53), c=0.03, mat='aw_dark')
    art(m, 'nodeview', 0.28, 0.14, at=(0, -0.392, -0.53), mat='aw_lit')
    cage_lamp(m, (-0.3, -0.42, -0.53), length=0.14, r=0.04)
    status(m, (0.3, -0.36, -0.53), legend=False)
    for s in (-1, 1):
        _pod(m, s)
    m.bone = 'gun'
    m.ball(0.17, at=(0, -0.12, -0.74), mat='aw_dark', seg=12)
    m.ring(0.17, 0.02, at=(0, -0.12, -0.74), rot=(90, 0, 0), mat='aw_rust', seg=14, tseg=4)
    m.push(mz.T(0, -0.12, -0.74) @ mz.R(40, 0, 0))
    m.cyl(0.08, 0.06, at=(0, -0.16, 0), rot=(90, 0, 0), mat='aw_glow_c', seg=12)
    for k in range(4):
        a = math.radians(45 + k * 90)
        m.ball(0.025, at=(0.12 * math.cos(a), -0.15, 0.12 * math.sin(a)), mat='aw_glow_c', seg=6)
    _cone(m)
    m.pop()
    ob = m.to_object()
    r = Rig('aw_node_rig')
    r.bone('base', (0, 0, 0), (0, 0, -0.3))
    r.bone('yaw', (0, 0, -0.3), (0, 0, -0.8), 'base')
    r.bone('gun', (0, -0.1, -0.74), (0, -0.8, -0.74), 'yaw')
    r.build(ob)
    r.clip('idle-loop', 6.0, {'yaw': cyc(6.0, 12, lambda p: (0, 0, 45 * sn(p))), 'gun': cyc(6.0, 6, lambda p: (8 * sn(p, 0.25), 0, 0))})
    r.clip('walk-loop', 1.0, {'gun': cyc(1.0, 4, lambda p: (4 * sn(p), 0, 0))})
    r.clip('attack', 0.4, {'yaw': [(0, (0, 0, 0), (0, 0, 0)), (0.06, (-3, 0, 0), (0, 0.06, 0)), (0.4, (0, 0, 0), (0, 0, 0))],
                           'gun': [(0, (0, 0, 0)), (0.06, (6, 0, 0)), (0.4, (0, 0, 0))]})
    r.clip('hurt', 0.25, {'yaw': [(0, (0, 0, 0)), (0.08, (8, 0, -14)), (0.25, (0, 0, 0))]})
    r.clip('die', 0.9, {'yaw': [(0, (0, 0, 0)), (0.35, (14, 0, 50)), (0.9, (22, 0, 70))],
                        'gun': [(0, (0, 0, 0)), (0.5, (-40, 0, 0)), (0.9, (-55, 0, 0))]})
    return ob, r


ACTORS_WARBUNKER = {'aw_node': node}
