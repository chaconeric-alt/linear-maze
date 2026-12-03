"""clinic_parts.py - the Age of War Clinic's materials and the parts its machines share.

THE AGE OF WAR CLINIC (kit `clinic`, tag md), from Marco's two medical sets (Dec 2026): clinical institutional in the
Age of War style, chamfered and brutalist, in ivory enamel, sage, muted coral and graphite, lit by cyan screens and
strips and amber lamps. His machines share a vocabulary, and so do these: an amber beacon on a stalk, an overhead
task lamp on a jointed arm, a rack of three vials (cyan, clear, coral) with a brass grab handle, coral corner caps on
ivory, sage bands, graphite plinths with amber foot lights. Each machine keeps one busy place (the MRI's ring, the
tank's window, the dispenser's tray) and quiet ivory panels round it. Screens, plates, the studded rubber and the
acoustic tiles are one picture, art/md_graphics.png (clinic_art.py). Glass only where it must be seen through (the
surgery tank's front); the treatment and regeneration tanks show their fluid as a lit picture."""
import math
from mathutils import Vector
from mz import T, R
import cafe_parts, clinic_art
from cafe_parts import block, octagon, side

MATS = {
    'md_ivory':   dict(color=(0.80, 0.76, 0.66), metal=0.0, rough=0.5, shader='worn', grime=0.45),
    'md_ivory2':  dict(color=(0.68, 0.64, 0.55), metal=0.0, rough=0.65, shader='worn', grime=0.5),
    'md_sage':    dict(color=(0.47, 0.58, 0.46), metal=0.0, rough=0.5, shader='worn', grime=0.4),
    'md_sage2':   dict(color=(0.27, 0.38, 0.31), metal=0.0, rough=0.55, shader='worn', grime=0.45),
    'md_coral':   dict(color=(0.78, 0.42, 0.34), metal=0.0, rough=0.5, shader='worn', grime=0.4),
    'md_graphite': dict(color=(0.19, 0.19, 0.21), metal=0.4, rough=0.5, shader='worn', grime=0.4),
    'md_brass':   dict(color=(0.76, 0.60, 0.27), metal=0.8, rough=0.35, shader='worn', grime=0.5),
    'md_steel':   dict(color=(0.58, 0.59, 0.60), metal=0.85, rough=0.3),
    'md_rubber':  dict(color=(0.05, 0.05, 0.05), metal=0.0, rough=0.9),
    'md_mattress': dict(color=(0.40, 0.53, 0.44), metal=0.0, rough=0.7, shader='worn', grime=0.3),
    'md_glass':   dict(color=(0.55, 0.9, 0.88), metal=0.0, rough=0.06, alpha=0.14, shader='glass'),
    'md_glow_c':  dict(color=(0.4, 0.95, 0.9), emit=(0.32, 0.93, 0.88), energy=2.2, shader='glow', pulse=0.03),
    'md_glow_a':  dict(color=(1.0, 0.72, 0.3), emit=(1.0, 0.66, 0.22), energy=2.0, shader='glow', pulse=0.03),
    'md_glow_r':  dict(color=(1.0, 0.3, 0.25), emit=(1.0, 0.22, 0.16), energy=2.2, shader='glow', pulse=0.25),
    'md_vial_c':  dict(color=(0.35, 0.85, 0.82), metal=0.0, rough=0.1, emit=(0.15, 0.6, 0.58), energy=0.7),
    'md_vial_w':  dict(color=(0.82, 0.9, 0.9), metal=0.0, rough=0.1, emit=(0.35, 0.42, 0.42), energy=0.5),
    'md_vial_r':  dict(color=(0.9, 0.42, 0.36), metal=0.0, rough=0.1, emit=(0.6, 0.2, 0.15), energy=0.6),
    'md_print':   dict(color=(0.45, 0.55, 0.5), texture='art/md_graphics.png', rough=0.6),
    'md_lit':     dict(color=(0.2, 0.6, 0.58), texture='art/md_graphics.png', lit=True, energy=1.5),
}


def _swatch(region):
    u0, v0, u1, v1 = clinic_art.uv(region)
    return ((u0 + u1) / 2, (v0 + v1) / 2)


# The small lights and vials are the lit picture's swatches, the rubber, steel and mattress the printed one's (mz.ATLAS):
# a machine is then ivory, sage, coral, graphite, brass, glass and the picture, about seven materials as Marco's
# budgets ask, not the fifteen it was.
ATLAS = {m: (to, _swatch('sw_' + r)) for m, to, r in (
    ('md_glow_c', 'md_lit', 'cyan'), ('md_glow_a', 'md_lit', 'amber'), ('md_glow_r', 'md_lit', 'red'),
    ('md_vial_c', 'md_lit', 'vial_c'), ('md_vial_w', 'md_lit', 'vial_w'), ('md_vial_r', 'md_lit', 'vial_r'),
    ('md_rubber', 'md_print', 'black'), ('md_steel', 'md_print', 'steel'), ('md_mattress', 'md_print', 'mattress'))}


def art(m, region, w, h, at=(0, 0, 0), rot=(0, 0, 0), mat='md_print', disc=0):
    """A flat panel showing one region of the Clinic's picture (cafe_parts.art, on this kit's sheet)."""
    return cafe_parts.art(m, region, w, h, at=at, rot=rot, mat=mat, disc=disc, uv=clinic_art.uv)


def screen(m, region, w, h, at, rot=(0, 0, 0), rim=0.05):
    """A lit screen in a graphite bezel, facing -Y unless turned: the machines' cyan displays."""
    m.push(T(*at) @ R(*rot))
    block(m, w + 2 * rim, h + 2 * rim, 0.05, min(w, h) * 0.12 + rim, at=(0, 0.04, 0), mat='md_graphite', rot=(90, 0, 0))
    art(m, region, w, h, at=(0, -0.014, 0), mat='md_lit')
    m.pop()


def beacon(m, at, h=0.35):
    """An amber beacon on a graphite stalk: every machine in Marco's sheets has one."""
    x, y, z = at
    m.cyl(0.02, h, at=(x, y, z + h / 2), mat='md_graphite', seg=6)
    m.cyl(0.045, 0.12, at=(x, y, z + h + 0.06), mat='md_glow_a', seg=10)
    m.cyl(0.05, 0.025, at=(x, y, z + h + 0.13), mat='md_graphite', seg=10)


def lamp(m, base, top, head, yaw=0):
    """An overhead task lamp: a graphite arm from `base` up to `top` and out to `head`, an ivory hood with a sage stripe
    and a cyan glow under it."""
    m.tube([base, top, head], 0.035, mat='md_graphite', seg=6)
    m.ball(0.055, at=top, mat='md_brass', seg=8)
    m.push(T(*head) @ R(0, 0, yaw) @ R(-15, 0, 0))
    block(m, 0.46, 0.3, 0.1, 0.07, at=(0, 0, 0), mat='md_ivory')
    m.box((0.08, 0.31, 0.012), at=(-0.1, 0, 0.1), mat='md_sage')
    m.box((0.36, 0.2, 0.012), at=(0, 0, -0.004), mat='md_glow_c')
    m.pop()


def vials(m, at, n=3, r=0.07, h=0.34, handle=True):
    """A rack of vials (cyan, clear, coral) in a graphite cradle, a brass grab handle round its side."""
    x, y, z = at
    w = n * (2 * r + 0.02) + 0.04
    m.box((w, 2 * r + 0.06, 0.04), at=(x, y, z + 0.02), mat='md_graphite')
    m.box((w, 2 * r + 0.06, 0.04), at=(x, y, z + h + 0.06), mat='md_graphite')
    for k in range(n):
        vx = x - w / 2 + 0.04 + r + k * (2 * r + 0.02)
        m.cyl(r, h, at=(vx, y, z + 0.04 + h / 2), mat=('md_vial_c', 'md_vial_w', 'md_vial_r')[k % 3], seg=10)
    if handle:
        m.tube([(x - w / 2 - 0.02, y - 0.02, z + 0.06), (x - w / 2 - 0.12, y - 0.02, z + 0.1), (x - w / 2 - 0.12, y - 0.02, z + h),
                (x - w / 2 - 0.02, y - 0.02, z + h + 0.04)], 0.018, mat='md_brass', seg=6)


def plinth(m, w, d, h=0.16, at=(0, 0, 0), lights=2):
    """A graphite stepped foot with amber lights let into its front: what the machines stand on."""
    x, y, z = at
    block(m, w, d, h, 0.06, at=(x, y, z), mat='md_graphite')
    for k in range(lights):
        lx = x + (k - (lights - 1) / 2) * (w / lights)
        m.box((0.16, 0.01, 0.035), at=(lx, y - d / 2 - 0.003, z + h / 2), mat='md_glow_a')


def corners(m, w, d, z0, z1, y=0.0, c=0.16):
    """Coral caps on a body's two front corners: Marco's colour blocking."""
    for s in (-1, 1):
        m.box((c, c, z1 - z0), at=(s * (w / 2 - c / 2 + 0.01), y - d / 2 + c / 2 - 0.01, (z0 + z1) / 2), mat='md_coral', bevel=0.02)


def hoop(m, loop, at=(0, 0, 0), rot=(0, 0, 0), mat='md_ivory', seg=28):
    """A closed profile [(radius, z), ...] spun round Z: a ring with a square or chamfered section (the MRI's)."""
    M = m.M @ T(*at) @ R(*rot)
    rings = [[m.bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)))
              for i in range(seg)] for r, z in loop]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(seg):
            j = (i + 1) % seg
            m.bm.faces.new([a[i], a[j], b[j], b[i]])
    return m._done([v for r in rings for v in r], mat, False)


def wrap(m, region, r, h, at, seg=14, mat='md_lit'):
    """A cylinder whose side shows a region of the picture, once round the front half and again round the back: the
    regeneration tank's glass and what floats in it."""
    M = m.M @ T(*at)
    u0, v0, u1, v1 = clinic_art.uv(region)
    lay = m.bm.loops.layers.uv.verify()
    lo = [m.bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), 0))) for i in range(seg)]
    hi = [m.bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h))) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        f = m.bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
        a, b = (2.0 * i / seg) % 1.0, (2.0 * (i + 1) / seg) % 1.0 or 1.0
        for loop, (s, t) in zip(f.loops, ((a, 0), (b, 0), (b, 1), (a, 1))):
            loop[lay].uv = (u0 + s * (u1 - u0), v0 + t * (v1 - v0))
    m.bm.faces.new(list(reversed(lo)))
    m.bm.faces.new(hi)
    return m._done(lo + hi, mat, True)
