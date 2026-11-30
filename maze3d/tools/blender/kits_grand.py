"""The Grand kit: grand architecture, the pieces a room carries when it is big enough (the grandeur design's step 5,
Eric's list of 26 Nov: "two- and three-storey wall pieces such as stained glass ... wall-sized monitors"). Every other
kit borrows it through the Fittings kit. This half: the tall windows, lit from behind, in four looks (a cathedral's
stained glass, a ballroom's leaded diamonds, a corporate atrium's curtain wall, a works' wired glass), each two and
three storeys tall and two cells wide; and the screen walls, two, three and four cells wide. kits_grand2.py has the
machine blocks, the fountains, the columns and the glass ceiling.

A wall piece hangs on the wall by its back (+Y, at y = 0), faces the room (-Y), stands on the floor (z = 0) and is
centred on x. Its "dark" materials go dark when the level's power is off (the engine: Prop.set_enabled)."""
import math
from mz import Mesh

CELL = 4.0
STOREY = 4.0
W2 = 2 * CELL - 0.1            # two cells wide, as the shutters are

GR_MATS = {
    'gr_stone':      dict(color=(0.58, 0.55, 0.5), metal=0.0, rough=0.85, shader='worn', grime=0.55),
    'gr_stone_dark': dict(color=(0.36, 0.34, 0.31), metal=0.0, rough=0.9, shader='worn', grime=0.6),
    'gr_plaster':    dict(color=(0.88, 0.86, 0.8), metal=0.0, rough=0.7, shader='worn', grime=0.4),
    'gr_gilt':       dict(color=(0.82, 0.62, 0.26), metal=0.95, rough=0.28, shader='worn', grime=0.35),
    'gr_alu':        dict(color=(0.7, 0.72, 0.75), metal=0.9, rough=0.25, shader='worn', grime=0.3),
    'gr_steel_dark': dict(color=(0.17, 0.18, 0.19), metal=0.8, rough=0.5, shader='worn', grime=0.7),
    'gr_rust':       dict(color=(0.42, 0.2, 0.09), metal=0.4, rough=0.8, shader='worn', grime=0.7),
    'gr_bezel':      dict(color=(0.03, 0.03, 0.035), metal=0.2, rough=0.4),
    'gr_cable':      dict(color=(0.05, 0.05, 0.05), metal=0.0, rough=0.6),
    'gr_hazard':     dict(color=(0.9, 0.7, 0.05), metal=0.2, rough=0.6, shader='worn', grime=0.5),
    'gr_glow_cool':  dict(color=(0.75, 0.9, 1.0), emit=(0.7, 0.88, 1.0), energy=2.2, shader='glow', pulse=0.02),
    'gr_glow_amber': dict(color=(1.0, 0.7, 0.3), emit=(1.0, 0.65, 0.25), energy=2.4, shader='glow', pulse=0.05),
    # the glass, lit from behind (engine/shaders/stained.gdshader)
    'gr_glass_cath':   dict(color=(0.7, 0.2, 0.2), emit=(0.7, 0.2, 0.2), shader='stained', look=0, energy=1.7,
                            c1=(0.78, 0.07, 0.06), c2=(0.07, 0.18, 0.78), c3=(0.98, 0.72, 0.12), c4=(0.1, 0.5, 0.22)),
    'gr_glass_ball':   dict(color=(1.0, 0.9, 0.7), emit=(1.0, 0.9, 0.7), shader='stained', look=1, energy=1.5,
                            c3=(1.0, 0.78, 0.45), lead=(0.12, 0.1, 0.06)),
    'gr_glass_atrium': dict(color=(0.6, 0.8, 1.0), emit=(0.6, 0.8, 1.0), shader='stained', look=2, energy=1.4,
                            c2=(0.35, 0.6, 0.95), lead=(0.5, 0.52, 0.55)),
    'gr_glass_works':  dict(color=(0.8, 1.0, 0.85), emit=(0.8, 1.0, 0.85), shader='stained', look=3, energy=1.3,
                            c4=(0.55, 0.75, 0.55), lead=(0.1, 0.11, 0.1)),
    # the screens (engine/shaders/feed.gdshader)
    'gr_feed': dict(color=(0.01, 0.02, 0.03), emit=(0.15, 0.9, 0.8), advert=(1.0, 0.25, 0.6), shader='feed',
                    panel=(1.95, 1.5), offset=(0.0, 0.35), energy=1.5),
}


def P(m, name, solid, **meta):
    return dict(objects=[m.to_object()], meta=dict(type='prop', name=name, solid=solid, **meta))


def LAMP(at, energy=1.0, rng=10.0, color=(1.0, 0.9, 0.75)):
    return dict(color=color, energy=energy, range=rng, at=at)


# ---------------------------------------------------------------- arches and glass
def arch_pts(cx, z0, w, rise, n=12):
    """The curve of an arch over a span `w` springing at height z0, from the left foot to the right: round where the
    rise is half the span, pointed where it is more (two arcs meeting at the top)."""
    if rise <= w / 2 + 1e-6:
        return [(cx - w / 2 * math.cos(math.pi * k / (2 * n)), z0 + rise * math.sin(math.pi * k / (2 * n))) for k in range(n + 1)] + \
               [(cx + w / 2 * math.cos(math.pi * (n - k) / (2 * n)), z0 + rise * math.sin(math.pi * (n - k) / (2 * n))) for k in range(1, n + 1)]
    R = (w * w / 4 + rise * rise) / w                    # each arc's radius; its centre on the springing line
    lc = cx - w / 2 + R                                   # the left arc's centre
    top = math.asin(rise / R)
    left = [(lc - R * math.cos(top * k / n), z0 + R * math.sin(top * k / n)) for k in range(n + 1)]
    right = [(2 * cx - x, z) for (x, z) in reversed(left[:-1])]
    return left + right


def opening(cx, zb, w, z0, rise, n=12):
    """An arched opening's outline: up the left side from the sill, over the arch, down the right."""
    return [(cx - w / 2, zb)] + arch_pts(cx, z0, w, rise, n) + [(cx + w / 2, zb)]


def glass(m, pts, mat, y=-0.06):
    """A pane of glass in the outline `pts` (x, z), set back a little from the face of what holds it."""
    m.prism([(x, z) for (x, z) in reversed(pts)], 0.02, at=(0, y, 0), rot=(90, 0, 0), mat=mat)


def bars_along(m, pts, w, d, mat, y=-0.12, closed=False):
    """A bar of section w x d along a polyline in the window's plane (tracery, glazing bars, a frame)."""
    seq = pts + ([pts[0]] if closed else [])
    for (x0, z0), (x1, z1) in zip(seq, seq[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        if L < 1e-4:
            continue
        a = math.degrees(math.atan2(z1 - z0, x1 - x0))
        m.box((L + w * 0.9, d, w), at=((x0 + x1) / 2, y, (z0 + z1) / 2), rot=(0, -a, 0), mat=mat)


def band(m, outer, inner, depth, mat, y=-0.12):
    """A flat band between two curves running the same way (an arch's moulding, half a ring), `depth` deep, its face
    at y: one outline, out along the outer curve and back along the inner."""
    pts = outer + list(reversed(inner))
    m.prism([(x, z) for (x, z) in reversed(pts)], depth, at=(0, y + depth / 2, 0), rot=(90, 0, 0), mat=mat)


def arch_band(m, cx, z0, w, rise, thick, depth, mat, y=-0.12, n=12):
    """An arch's moulding `thick` wide over the span w, its inner edge on the arch of that span and rise."""
    band(m, arch_pts(cx, z0, w + 2 * thick, rise + thick, n), arch_pts(cx, z0, w, rise, n), depth, mat, y)


def ring_band(m, cx, cz, r, thick, depth, mat, y=-0.12, n=24):
    """A ring (a rose window's rim) in two halves, each a band."""
    for k in (0, 1):
        o = [(cx + (r + thick / 2) * math.cos(math.pi * (k + j / n)), cz + (r + thick / 2) * math.sin(math.pi * (k + j / n))) for j in range(n + 1)]
        i = [(cx + (r - thick / 2) * math.cos(math.pi * (k + j / n)), cz + (r - thick / 2) * math.sin(math.pi * (k + j / n))) for j in range(n + 1)]
        band(m, o, i, depth, mat, y)


def circle_pts(cx, cz, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ---------------------------------------------------------------- the tall windows, by look
def window_cathedral(storeys):
    """Stained glass in stone, two lancets and a rose in a pointed arch (three lancets three storeys up), its
    tracery and mouldings in grey stone, the glass in reds, blues, golds and greens."""
    m = Mesh('gr_window_cathedral_%d' % storeys)
    H = storeys * STOREY - 0.3
    w, zb = 6.6, 0.7
    rise = w * 0.62
    z0 = H - rise - 0.25
    m.box((W2, 0.5, 0.6), at=(0, -0.25, 0.3), mat='gr_stone_dark', bevel=0.03)                     # the plinth
    m.box((W2 - 0.3, 0.7, 0.14), at=(0, -0.3, zb - 0.07), mat='gr_stone', bevel=0.03)              # the sill
    for s in (-1, 1):
        m.box((0.55, 0.55, z0 - 0.6), at=(s * (W2 / 2 - 0.27), -0.27, 0.6 + (z0 - 0.6) / 2), mat='gr_stone', bevel=0.04)   # the jambs
        for k in range(int((z0 - 0.6) / 0.9)):
            m.box((0.6, 0.6, 0.06), at=(s * (W2 / 2 - 0.27), -0.27, 1.0 + k * 0.9), mat='gr_stone_dark')
    outline = opening(0, zb, w, z0, rise, 14)
    glass(m, outline, 'gr_glass_cath')
    arch_band(m, 0, z0, w + 0.3, rise + 0.15, 0.45, 0.55, 'gr_stone', y=-0.27, n=16)            # the outer moulding
    arch_band(m, 0, z0, w - 0.05, rise - 0.03, 0.18, 0.32, 'gr_stone_dark', y=-0.16, n=16)
    n = 2 if storeys < 3 else 3
    lw = w / n
    lz = z0 - 0.2 * (n - 2) if n == 3 else z0 - 0.4
    lrise = lw * 0.72
    for k in range(n):                                                                              # the lancets
        cx = -w / 2 + lw * (k + 0.5)
        arch_band(m, cx, lz, lw - 0.3, lrise - 0.1, 0.15, 0.24, 'gr_stone', y=-0.14, n=10)
        if k:
            m.box((0.22, 0.26, lz - zb), at=(-w / 2 + lw * k, -0.14, zb + (lz - zb) / 2), mat='gr_stone')   # mullions
    for k in range(1, storeys):                                                                     # a transom each storey
        m.box((w, 0.2, 0.16), at=(0, -0.13, k * STOREY - 0.1), mat='gr_stone')
    rr = min(lw * 0.55, (z0 + rise - (lz + lrise)) * 0.48)                                         # the rose, over them
    rc = (lz + lrise + z0 + rise) / 2 - 0.1
    ring_band(m, 0, rc, rr, 0.18, 0.26, 'gr_stone', y=-0.15)
    ring_band(m, 0, rc, rr * 0.35, 0.12, 0.24, 'gr_stone', y=-0.15, n=14)
    for k in range(8):
        a = k * math.pi / 4
        bars_along(m, [(rr * 0.35 * math.cos(a), rc + rr * 0.35 * math.sin(a)), (rr * math.cos(a), rc + rr * math.sin(a))], 0.09, 0.2, 'gr_stone', y=-0.15)
    m.box((0.5, 0.4, 0.5), at=(0, -0.4, z0 + rise + 0.2), mat='gr_stone_dark', bevel=0.05)        # the keystone
    return P(m, 'Stained Glass Window', (W2, H, 0.6), mount='wall', dark=['gr_glass_cath'],
             light=LAMP((0, -1.6, H * 0.55), 1.4, 12.0 + 3 * storeys, (1.0, 0.55, 0.4)))


def window_ballroom(storeys):
    """A ballroom's tall window: a round arch in white plaster between fluted pilasters, gilt glazing bars and a
    fanlight, leaded diamonds glowing warm behind; a garland over the keystone."""
    m = Mesh('gr_window_ballroom_%d' % storeys)
    H = storeys * STOREY - 0.3
    w, zb = 5.6, 0.55
    z0 = H - w / 2 - 0.35
    outline = opening(0, zb, w, z0, w / 2, 16)
    glass(m, outline, 'gr_glass_ball')
    m.box((W2, 0.45, 0.5), at=(0, -0.22, 0.25), mat='gr_plaster', bevel=0.04)                      # the dado
    m.box((w + 0.6, 0.6, 0.12), at=(0, -0.3, zb - 0.06), mat='gr_gilt', bevel=0.02)
    for s in (-1, 1):
        px = s * (W2 / 2 - 0.45)
        m.box((0.7, 0.4, H - 0.5), at=(px, -0.2, 0.5 + (H - 0.5) / 2), mat='gr_plaster', bevel=0.03)   # the pilasters
        for f in (-0.2, 0.0, 0.2):
            m.box((0.07, 0.05, H - 1.6), at=(px + f, -0.42, 0.5 + (H - 0.5) / 2), mat='gr_gilt')        # its flutes
        m.box((0.85, 0.5, 0.35), at=(px, -0.25, H - 0.2), mat='gr_gilt', bevel=0.05)                    # its capital
        m.box((s * (W2 / 2 - 0.8) - s * (w / 2 + 0.2), 0.32, z0 - zb + 0.2), at=(s * (w / 2 + 0.25 + (W2 / 2 - 0.8 - w / 2 - 0.2) / 2), -0.16, zb + (z0 - zb) / 2), mat='gr_plaster')
    arch_band(m, 0, z0, w + 0.2, w / 2 + 0.1, 0.4, 0.5, 'gr_plaster', y=-0.25, n=18)           # the architrave
    arch_band(m, 0, z0, w, w / 2, 0.1, 0.42, 'gr_gilt', y=-0.22, n=18)
    for k in range(1, 4):                                                                           # glazing bars, upright
        x = -w / 2 + w * k / 4
        m.box((0.08, 0.14, z0 - zb), at=(x, -0.1, zb + (z0 - zb) / 2), mat='gr_gilt')
    z = zb + 1.3
    while z < z0 - 0.3:                                                                             # and across
        m.box((w, 0.12, 0.07), at=(0, -0.1, z), mat='gr_gilt')
        z += 1.3
    m.box((w, 0.16, 0.12), at=(0, -0.1, z0), mat='gr_gilt')
    for k in range(1, 8):                                                                           # the fanlight
        a = math.pi * k / 8
        bars_along(m, [(0.35 * math.cos(a), z0 + 0.35 * math.sin(a)), (w / 2 * math.cos(a), z0 + w / 2 * math.sin(a))], 0.06, 0.12, 'gr_gilt', y=-0.1)
    arch_band(m, 0, z0, 0.62, 0.31, 0.08, 0.14, 'gr_gilt', y=-0.1, n=8)
    m.box((0.45, 0.4, 0.6), at=(0, -0.35, z0 + w / 2 + 0.15), mat='gr_gilt', bevel=0.06)          # the keystone
    for s in (-1, 1):                                                                               # its garland
        m.tube([(0, -0.5, z0 + w / 2 + 0.1), (s * 0.7, -0.52, z0 + w / 2 - 0.25), (s * 1.4, -0.5, z0 + w / 2 - 0.05)], 0.07, mat='gr_gilt', seg=6)
    return P(m, 'Ballroom Window', (W2, H, 0.6), mount='wall', dark=['gr_glass_ball'],
             light=LAMP((0, -1.6, H * 0.55), 1.3, 12.0 + 3 * storeys, (1.0, 0.82, 0.55)))


def window_atrium(storeys):
    """A corporate atrium's curtain wall: a grid of brushed aluminium mullions and transoms over panes of a pale sky,
    a deeper sill and head, the company's seal in a lit roundel high up, and a cleaning cradle's rail along the top."""
    m = Mesh('gr_window_atrium_%d' % storeys)
    H = storeys * STOREY - 0.3
    w, zb = W2 - 0.2, 0.3
    glass(m, [(-w / 2, zb), (-w / 2, H - 0.3), (w / 2, H - 0.3), (w / 2, zb)], 'gr_glass_atrium')
    m.box((W2, 0.55, 0.3), at=(0, -0.27, 0.15), mat='gr_alu', bevel=0.02)                          # the sill
    m.box((W2, 0.55, 0.35), at=(0, -0.27, H - 0.15), mat='gr_alu', bevel=0.02)                     # the head
    n = 6
    for k in range(n + 1):                                                                          # mullions
        x = -w / 2 + w * k / n
        m.box((0.12 if k % n else 0.25, 0.3, H - 0.5), at=(x, -0.15, zb + (H - 0.5) / 2), mat='gr_alu', bevel=0.01)
    z = zb + 2.0
    while z < H - 0.6:                                                                              # transoms
        m.box((w, 0.26, 0.1), at=(0, -0.13, z), mat='gr_alu')
        z += 2.0
    rz = H - 1.9                                                                                    # the seal
    m.cyl(0.95, 0.12, at=(0, -0.34, rz), rot=(90, 0, 0), mat='gr_alu', seg=32)
    m.cyl(0.8, 0.13, at=(0, -0.36, rz), rot=(90, 0, 0), mat='gr_glow_cool', seg=32)
    m.ring(0.55, 0.07, at=(0, -0.44, rz), rot=(90, 0, 0), mat='gr_alu', seg=28, tseg=6)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        m.box((0.12, 0.05, 0.75), at=(0.25 * math.cos(a), -0.45, rz + 0.25 * math.sin(a)), rot=(0, -math.degrees(a) + 90, 0), mat='gr_alu')
    m.box((W2, 0.12, 0.12), at=(0, -0.62, H - 0.05), mat='gr_steel_dark')                          # the cradle's rail
    for x in (-3.0, 0.0, 3.0):
        m.box((0.08, 0.5, 0.08), at=(x, -0.36, H - 0.05), mat='gr_steel_dark')
    return P(m, 'Atrium Curtain Wall', (W2, H, 0.6), mount='wall', dark=['gr_glass_atrium', 'gr_glow_cool'],
             light=LAMP((0, -1.6, H * 0.55), 1.2, 12.0 + 3 * storeys, (0.8, 0.9, 1.0)))


def window_works(storeys):
    """A works' window: heavy riveted steel round a grid of small wired panes, two storeys of them on a steel beam
    when it is three tall, a pivot pane hanging open, rust down from the sill, a chain for the opener."""
    m = Mesh('gr_window_works_%d' % storeys)
    H = storeys * STOREY - 0.3
    w, zb = W2 - 0.5, 0.9
    glass(m, [(-w / 2, zb), (-w / 2, H - 0.35), (w / 2, H - 0.35), (w / 2, zb)], 'gr_glass_works')
    edge = [(-w / 2, zb), (-w / 2, H - 0.35), (w / 2, H - 0.35), (w / 2, zb)]
    bars_along(m, edge, 0.32, 0.32, 'gr_steel_dark', y=-0.16, closed=True)                        # the frame
    for k in range(1, 8):                                                                           # muntins
        x = -w / 2 + w * k / 8
        m.box((0.05, 0.1, H - 0.35 - zb), at=(x, -0.06, zb + (H - 0.35 - zb) / 2), mat='gr_steel_dark')
    z = zb + 0.8
    while z < H - 0.6:
        m.box((w, 0.08, 0.05), at=(0, -0.06, z), mat='gr_steel_dark')
        z += 0.8
    for k in range(1, storeys):                                                                     # a beam each storey
        m.box((W2, 0.4, 0.35), at=(0, -0.2, k * STOREY - 0.15), mat='gr_steel_dark', bevel=0.02)
        for x in range(-9, 10):
            m.cyl(0.035, 0.04, at=(x * 0.4, -0.41, k * STOREY - 0.15), rot=(90, 0, 0), mat='gr_rust', seg=6)
    for s in (-1, 1):                                                                               # rivets up the sides
        for k in range(int((H - zb) / 0.45)):
            m.cyl(0.035, 0.04, at=(s * (w / 2 + 0.05), -0.34, zb + 0.2 + k * 0.45), rot=(90, 0, 0), mat='gr_rust', seg=6)
    m.box((w * 0.25, 0.04, 0.78), at=(w * 0.19, -0.25, zb + 1.2), rot=(30, 0, 0), mat='gr_glass_works')   # the pivot pane, open
    bars_along(m, [(w * 0.065, zb + 0.8), (w * 0.065, zb + 1.6), (w * 0.315, zb + 1.6), (w * 0.315, zb + 0.8)], 0.06, 0.06, 'gr_steel_dark', y=-0.25, closed=True)
    m.tube([(w * 0.19, -0.3, zb + 1.3), (w * 0.19 + 0.1, -0.35, zb - 0.2), (w * 0.19 + 0.05, -0.32, 0.9)], 0.015, mat='gr_steel_dark', seg=4)
    m.box((W2 - 0.2, 0.55, 0.16), at=(0, -0.27, zb - 0.08), mat='gr_steel_dark')                   # the sill
    for x in (-2.6, -0.4, 1.9):
        m.box((0.4, 0.02, 0.7), at=(x, -0.01, zb - 0.5), mat='gr_rust')                             # rust run down from it
    return P(m, 'Works Window', (W2, H, 0.6), mount='wall', dark=['gr_glass_works'],
             light=LAMP((0, -1.6, H * 0.55), 1.0, 12.0 + 3 * storeys, (0.85, 1.0, 0.85)))


# ---------------------------------------------------------------- screen walls
def screens(cells):
    """A wall of screens `cells` wide, two rows of them in black bezels on a steel frame, each panel showing its own
    feed (engine/shaders/feed.gdshader), a lit strip along the top, cables down to a cabinet at either end."""
    m = Mesh('gr_screens_%d' % cells)
    W = cells * CELL - 0.1
    cols = cells * 2
    pw, ph, z0 = 1.95, 1.5, 0.35
    sw = cols * pw
    m.box((W, 0.35, z0), at=(0, -0.18, z0 / 2), mat='gr_steel_dark', bevel=0.02)                  # the plinth
    m.box((sw + 0.2, 0.25, 2 * ph + 0.2), at=(0, -0.13, z0 + ph), mat='gr_bezel', bevel=0.02)     # the back plate
    m.box((sw, 0.02, 2 * ph), at=(0, -0.27, z0 + ph), mat='gr_feed')                              # the screens
    for k in range(cols + 1):                                                                       # their bezels
        m.box((0.07, 0.06, 2 * ph + 0.05), at=(-sw / 2 + k * pw, -0.29, z0 + ph), mat='gr_bezel')
    for k in range(3):
        m.box((sw + 0.05, 0.06, 0.07), at=(0, -0.29, z0 + k * ph), mat='gr_bezel')
    m.box((sw + 0.4, 0.3, 0.12), at=(0, -0.2, z0 + 2 * ph + 0.16), mat='gr_steel_dark')           # the top rail
    m.box((sw + 0.2, 0.05, 0.05), at=(0, -0.36, z0 + 2 * ph + 0.1), mat='gr_glow_cool')
    for s in (-1, 1):
        cx = s * (W / 2 - 0.2)
        if W / 2 - sw / 2 > 0.3:
            m.box((W / 2 - sw / 2 - 0.1, 0.5, 1.2), at=(s * (sw / 2 + (W / 2 - sw / 2) / 2), -0.25, z0 + 0.6), mat='gr_steel_dark', bevel=0.02)
        m.tube([(s * sw / 2, -0.1, z0 + 2 * ph), (s * (sw / 2 + 0.1), -0.15, z0 + ph), (cx, -0.2, z0 + 0.3)], 0.04, mat='gr_cable', seg=5)
    return P(m, 'Screen Wall', (W, z0 + 2 * ph + 0.3, 0.4), mount='wall', dark=['gr_feed', 'gr_glow_cool'],
             light=LAMP((0, -1.4, z0 + ph), 0.7, 8.0 + 2 * cells, (0.4, 0.8, 0.9)))


def _fn(f, *a):
    g = lambda: f(*a)
    g.__name__ = '%s_%s' % (f.__name__, '_'.join(str(x) for x in a))
    return g


PROPS = {}
for look in (window_cathedral, window_ballroom, window_atrium, window_works):
    for st in (2, 3):
        PROPS['gr_%s_%d' % (look.__name__, st)] = _fn(look, st)
for c in (2, 3, 4):
    PROPS['gr_screens_%d' % c] = _fn(screens, c)
KITS = {'grand': dict(mats=GR_MATS, tiles={}, meta={}, props=PROPS)}
