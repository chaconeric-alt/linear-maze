"""The Aftermath kit: what a place's later life leaves over its purpose (the grandeur design's step 6, its overlays:
"one or two layers of history over the lot: flooded, burned, a cult moved in, robots still renovating, a scavenger
camp, overgrown"). Every other kit borrows it through the Fittings kit.

  - burned: scorch on the floor and soot up a wall, rubble, a charred husk of furniture;
  - overgrown: creepers down a wall, weeds and fungus, a sapling broken up through the floor;
  - a scavenger camp: a tent, a bedroll, a fire in a drum, a heap of salvage;
  - robots renovating: scaffolding, a barrier with cones, dust sheeting over a wall;
  - a cult: a sigil painted on the floor, a banner, offerings with candles.

A floor piece stands on the floor (z = 0) centred on its cell and faces -Y. A wall piece hangs by its back (+Y, at
y = 0). A mark on the floor or a wall (scorch, soot, a sigil) is a few millimetres thick and has no "solid": it is
walked over and shot through. Its shapes come from fixed numbers, so a rebuild makes the same model."""
import math
from mz import Mesh
import kits_grand as G

MATS = {
    'af_char':     dict(color=(0.035, 0.03, 0.028), metal=0.0, rough=0.95),
    'af_ash':      dict(color=(0.13, 0.125, 0.12), metal=0.0, rough=1.0),
    'af_ember':    dict(color=(1.0, 0.35, 0.08), emit=(1.0, 0.3, 0.05), energy=2.2, shader='glow', pulse=0.3, flicker=0.25),
    'af_concrete': dict(color=(0.5, 0.49, 0.46), metal=0.0, rough=0.9, shader='worn', grime=0.8),
    'af_rebar':    dict(color=(0.35, 0.17, 0.08), metal=0.6, rough=0.8, shader='worn', grime=0.7),
    'af_leaf':     dict(color=(0.16, 0.36, 0.12), metal=0.0, rough=0.7),
    'af_leaf_dk':  dict(color=(0.08, 0.2, 0.07), metal=0.0, rough=0.8),
    'af_stem':     dict(color=(0.27, 0.19, 0.1), metal=0.0, rough=0.9),
    'af_fungus':   dict(color=(0.85, 0.8, 0.62), emit=(0.55, 0.75, 0.35), energy=0.5, shader='glow', pulse=0.1),
    'af_canvas':   dict(color=(0.42, 0.4, 0.27), metal=0.0, rough=0.95, shader='worn', grime=0.8),
    'af_blanket':  dict(color=(0.2, 0.25, 0.4), metal=0.0, rough=1.0),
    'af_drum':     dict(color=(0.16, 0.24, 0.36), metal=0.6, rough=0.6, shader='worn', grime=0.9),
    'af_flame':    dict(color=(1.0, 0.6, 0.15), emit=(1.0, 0.5, 0.1), energy=4.0, shader='glow', pulse=0.4, flicker=0.6),
    'af_wood':     dict(color=(0.45, 0.32, 0.18), metal=0.0, rough=0.85, shader='worn', grime=0.6),
    'af_galv':     dict(color=(0.62, 0.64, 0.66), metal=0.8, rough=0.45, shader='worn', grime=0.5),
    'af_orange':   dict(color=(0.95, 0.38, 0.05), metal=0.1, rough=0.6),
    'af_white':    dict(color=(0.9, 0.9, 0.88), metal=0.1, rough=0.6),
    'af_sheet':    dict(color=(0.85, 0.88, 0.9), alpha=0.35, shader='glass'),
    'af_sigil':    dict(color=(0.7, 0.04, 0.03), emit=(0.9, 0.05, 0.02), energy=1.6, shader='glow', pulse=0.35),
    'af_cloth':    dict(color=(0.42, 0.04, 0.05), metal=0.0, rough=0.9, shader='worn', grime=0.5),
    'af_wax':      dict(color=(0.9, 0.86, 0.72), metal=0.0, rough=0.6),
    'af_bone':     dict(color=(0.82, 0.78, 0.66), metal=0.0, rough=0.8),
}
WARM = (1.0, 0.62, 0.3)


def blob(r, k=24, seed=1.0, rough=0.22):
    """A ragged outline round the origin, radius about r (fixed numbers: the same every build)."""
    return [(r * (1 + rough * math.sin(3 * a + seed) + rough * 0.5 * math.sin(7 * a + 2 * seed)) * math.cos(a),
             r * (1 + rough * math.sin(3 * a + seed) + rough * 0.5 * math.sin(7 * a + 2 * seed)) * math.sin(a))
            for a in (2 * math.pi * i / k for i in range(k))]


def MARK(m, name, **meta):
    return dict(objects=[m.to_object()], meta=dict(type='prop', name=name, **meta))


# ---------------------------------------------------------------- burned
def scorch():
    """Scorch on the floor: a ragged black burn with ash in it and a few embers still glowing."""
    m = Mesh('af_scorch')
    m.prism(blob(1.3, 28, 0.7), 0.008, at=(0, 0, 0.006), mat='af_char')
    for k, (x, y, r) in enumerate(((0.4, 0.2, 0.2), (-0.5, -0.3, 0.16), (0.1, -0.6, 0.13), (-0.2, 0.55, 0.17))):
        m.prism(blob(r, 14, k + 1.5, 0.3), 0.006, at=(x, y, 0.014), mat='af_ash')
    for k in range(5):
        a = k * 1.3
        m.ball(0.04, at=(0.7 * math.cos(a), 0.6 * math.sin(a), 0.03), mat='af_ember', seg=6, scale=(1, 1, 0.5))
    return MARK(m, 'Scorch Mark')


def soot():
    """Soot up a wall where a fire burned against it: black at the foot, thinning upward in tongues."""
    m = Mesh('af_soot')
    pts = [(-1.4, 0.0), (1.4, 0.0), (1.2, 0.8), (0.9, 1.6), (1.0, 2.4), (0.5, 3.3), (0.2, 2.6), (-0.1, 3.6),
           (-0.4, 2.7), (-0.8, 3.1), (-0.9, 2.1), (-1.3, 1.2)]
    m.prism(pts, 0.006, at=(0, -0.008, 0), rot=(90, 0, 0), mat='af_char')
    return MARK(m, 'Soot', mount='wall')


def rubble():
    """Rubble: slabs of a fallen ceiling broken over each other, rebar out of them, chunks round the foot."""
    m = Mesh('af_rubble')
    for k, (x, y, w, d, rx, ry) in enumerate(((0, 0, 1.4, 1.0, 14, -8), (0.35, 0.25, 0.9, 0.7, -22, 12),
                                              (-0.4, -0.2, 0.8, 0.6, 30, 18), (0.1, -0.35, 0.6, 0.5, -10, -30))):
        m.box((w, d, 0.16), at=(x, y, 0.12 + 0.18 * k), rot=(rx, ry, k * 37), mat='af_concrete', bevel=0.02)
    for k in range(4):
        a = k * 1.7
        m.tube([(0.2 * math.cos(a), 0.2 * math.sin(a), 0.4), (0.7 * math.cos(a + 0.4), 0.6 * math.sin(a + 0.4), 0.95 - 0.1 * k)], 0.015, mat='af_rebar', seg=5)
    for k in range(9):
        a = k * 0.71
        m.box((0.18, 0.15, 0.12), at=(0.85 * math.cos(a), 0.7 * math.sin(a), 0.06), rot=(k * 23, k * 11, k * 41), mat='af_concrete')
    return G.P(m, 'Rubble', (1.3, 0.9, 1.1))


def charred():
    """The charred husk of a desk or a bench: its frame, its top warped and broken, ash heaped under it."""
    m = Mesh('af_charred')
    for x in (-0.7, 0.7):
        for y in (-0.3, 0.3):
            m.box((0.06, 0.06, 0.72), at=(x, y, 0.36), rot=(4 * x, -5 * y, 0), mat='af_char')
    m.box((0.85, 0.7, 0.04), at=(-0.35, 0, 0.76), rot=(0, 6, 0), mat='af_char')
    m.box((0.6, 0.7, 0.04), at=(0.45, 0, 0.62), rot=(0, -24, 0), mat='af_char')
    m.box((1.4, 0.04, 0.3), at=(0, 0.33, 0.45), rot=(0, 0, 2), mat='af_char')
    m.prism(blob(0.6, 16, 2.0), 0.05, at=(0.1, 0, 0), mat='af_ash')
    return G.P(m, 'Charred Furniture', (1.5, 0.8, 0.7))


# ---------------------------------------------------------------- overgrown
def vines():
    """Creepers down a wall: stems from the top of the wall, leaves along them, thicker near the foot."""
    m = Mesh('af_vines')
    for k in range(11):
        x = -1.75 + k * 0.35 + 0.08 * math.sin(k * 2.1)
        low = 0.3 + 1.6 * (0.5 + 0.5 * math.sin(k * 1.7))
        path = [(x + 0.12 * math.sin(z * 2 + k), -0.05, z) for z in (3.95, 3.2, 2.4, 1.6, max(low, 0.9), low)]
        m.tube(path, 0.025, mat='af_stem', seg=5)
        for j in range(9):
            z = 3.9 - j * (3.9 - low) / 9
            if z < low:
                break
            m.ball(0.11, at=(x + 0.12 * math.sin(z * 2 + k) + 0.08 * ((j % 2) * 2 - 1), -0.1, z), mat='af_leaf' if j % 3 else 'af_leaf_dk',
                   seg=6, scale=(1.3, 0.35, 0.8), rot=(0, 25 * ((j % 2) * 2 - 1), 0))
    return MARK(m, 'Creepers', mount='wall', solid=[3.8, 3.95, 0.25], blocks=False)


def weeds():
    """Weeds through the cracks: ferns fanned out and a ring of pale fungus that glows a little."""
    m = Mesh('af_weeds')
    for k in range(9):
        a = k * 2 * math.pi / 9
        m.prism([(0, -0.04), (0.55, 0), (0, 0.04)], 0.01, at=(0.15 * math.cos(a), 0.15 * math.sin(a), 0.02), rot=(0, -35, math.degrees(a)), mat='af_leaf')
        m.prism([(0, -0.03), (0.4, 0), (0, 0.03)], 0.01, at=(0.1 * math.cos(a + 0.3), 0.1 * math.sin(a + 0.3), 0.02), rot=(0, -55, math.degrees(a + 0.3)), mat='af_leaf_dk')
    for k in range(6):
        a = k * 1.05 + 0.4
        x, y = 0.75 * math.cos(a), 0.65 * math.sin(a)
        h = 0.08 + 0.05 * (k % 3)
        m.cyl(0.02, h, at=(x, y, h / 2), mat='af_wax', seg=6)
        m.lathe([(0.0, h + 0.05), (0.09, h + 0.02), (0.1, h), (0.0, h - 0.01)], at=(x, y, 0), mat='af_fungus', seg=10)
    return MARK(m, 'Weeds')


def sapling():
    """A sapling broken up through the floor: the floor's slabs heaved round it, a crooked trunk, a crown of leaves."""
    m = Mesh('af_sapling')
    for k in range(5):
        a = k * 2 * math.pi / 5
        m.box((0.7, 0.5, 0.06), at=(0.45 * math.cos(a), 0.45 * math.sin(a), 0.08), rot=(14 * math.sin(a), -14 * math.cos(a), math.degrees(a)), mat='af_concrete')
    m.tube([(0, 0, -0.1), (0.08, 0.05, 1.0), (-0.05, 0.1, 2.0), (0.1, 0, 2.7)], 0.09, mat='af_stem', seg=8)
    for k, (dx, dy, z) in enumerate(((0.6, 0.2, 2.3), (-0.5, 0.3, 2.5), (0.2, -0.5, 2.6), (-0.3, -0.3, 2.2))):
        m.tube([(0.0, 0.05, z - 0.4), (dx, dy, z)], 0.035, mat='af_stem', seg=6)
    for k, (x, y, z, r) in enumerate(((0.5, 0.2, 2.6, 0.55), (-0.45, 0.3, 2.75, 0.5), (0.15, -0.45, 2.9, 0.5),
                                      (-0.2, -0.25, 2.45, 0.45), (0.05, 0.05, 3.1, 0.55))):
        m.ball(r, at=(x, y, z), mat='af_leaf' if k % 2 else 'af_leaf_dk', seg=8, scale=(1, 1, 0.75))
    for k in range(4):
        a = k * 1.6
        m.tube([(0, 0, 0.05), (0.5 * math.cos(a), 0.5 * math.sin(a), 0.1), (0.8 * math.cos(a + 0.2), 0.8 * math.sin(a + 0.2), 0.02)], 0.04, mat='af_stem', seg=5)
    return G.P(m, 'Sapling', (0.6, 3.4, 0.6))


# ---------------------------------------------------------------- a scavenger camp
def tent():
    """A scavenger's tent: canvas over a ridge pole, pegged out with lines, its flap open at the front."""
    m = Mesh('af_tent')
    L, W, H = 2.2, 1.7, 1.35
    slope = math.hypot(W / 2, H)
    ang = math.degrees(math.atan2(H, W / 2))
    for s in (-1, 1):
        m.box((0.025, L, slope), at=(s * W / 4, 0.05, H / 2), rot=(0, -s * (90 - ang), 0), mat='af_canvas')   # leaning in to the ridge
    m.cyl(0.025, L + 0.2, at=(0, 0.05, H), rot=(90, 0, 0), mat='af_wood', seg=6)
    for y in (-L / 2 + 0.05, L / 2 + 0.05):
        m.cyl(0.025, H, at=(0, y, H / 2), mat='af_wood', seg=6)
    m.prism([(-W / 2, 0), (0, H), (W / 2, 0)], 0.02, at=(0, L / 2 + 0.05, 0), rot=(90, 0, 0), mat='af_canvas')
    m.prism([(-W / 2 + 0.05, 0), (-0.05, H - 0.1), (-0.25, 0)], 0.02, at=(0, -L / 2 + 0.05, 0), rot=(90, 0, 0), mat='af_canvas')
    for s in (-1, 1):
        m.tube([(0, s * (L / 2 + 0.05), H), (0, s * (L / 2 + 0.8), 0.02)], 0.008, mat='af_stem', seg=4)
    return G.P(m, 'Tent', (W + 0.1, H, L + 0.4))


def bedroll():
    """A bedroll on the floor: a mat, a blanket rolled back, a pack for a pillow."""
    m = Mesh('af_bedroll')
    m.box((0.75, 1.9, 0.04), at=(0, 0, 0.02), mat='af_canvas', bevel=0.01)
    m.box((0.7, 1.1, 0.06), at=(0, 0.25, 0.06), mat='af_blanket', bevel=0.02)
    m.cyl(0.11, 0.7, at=(0, -0.38, 0.13), rot=(0, 90, 0), mat='af_blanket', seg=10)
    m.box((0.45, 0.3, 0.25), at=(0, 0.85, 0.15), mat='af_canvas', bevel=0.04)
    return MARK(m, 'Bedroll')


def fire_barrel():
    """A fire in an oil drum: holes punched round it glowing, flames over the rim, a grill on top."""
    m = Mesh('af_fire_barrel')
    m.cyl(0.3, 0.88, at=(0, 0, 0.44), mat='af_drum', seg=18, caps=False)
    m.cyl(0.3, 0.02, at=(0, 0, 0.01), mat='af_drum', seg=18)
    for z in (0.25, 0.6):
        m.ring(0.305, 0.015, at=(0, 0, z), mat='af_drum', seg=18, tseg=4)
    for k in range(8):
        a = k * math.pi / 4
        m.box((0.06, 0.02, 0.06), at=(0.302 * math.cos(a), 0.302 * math.sin(a), 0.35 + 0.15 * (k % 2)), rot=(0, 0, math.degrees(a) + 90), mat='af_ember')
    m.cyl(0.27, 0.05, at=(0, 0, 0.8), mat='af_ember', seg=14)
    for k in range(5):
        a = k * 1.25
        r = 0.12 if k else 0.0
        m.lathe([(0.12, 0.0), (0.09, 0.18), (0.04, 0.38), (0.0, 0.5 - 0.06 * k)], at=(r * math.cos(a), r * math.sin(a), 0.8), mat='af_flame', seg=8)
    for k in range(4):
        m.box((0.62, 0.02, 0.02), at=(0, -0.21 + 0.14 * k, 0.9), mat='af_rebar')
    return G.P(m, 'Fire Barrel', (0.65, 1.0, 0.65), light=dict(G.LAMP((0, 0, 1.3), 1.6, 8.0, WARM), pulse=0.35))


def junk():
    """A heap of salvage: crates, a wheel, pipes and cans, a tarp half over it."""
    m = Mesh('af_junk')
    m.box((0.6, 0.5, 0.45), at=(-0.3, 0.1, 0.22), rot=(0, 0, 12), mat='af_wood', bevel=0.02)
    m.box((0.5, 0.45, 0.4), at=(0.3, 0.15, 0.2), rot=(0, 0, -20), mat='af_wood', bevel=0.02)
    m.box((0.45, 0.4, 0.35), at=(-0.1, 0.1, 0.62), rot=(0, 0, 40), mat='af_galv', bevel=0.02)
    m.cyl(0.33, 0.12, at=(0.45, -0.35, 0.33), rot=(70, 0, 20), mat='gr_cable', seg=16)
    m.cyl(0.12, 0.13, at=(0.45, -0.35, 0.33), rot=(70, 0, 20), mat='af_galv', seg=10)
    for k in range(3):
        m.cyl(0.05, 1.1, at=(-0.2 + 0.12 * k, -0.35, 0.06 + 0.1 * k), rot=(0, 90, 15 * k), mat='af_rebar', seg=8)
    for k in range(4):
        m.cyl(0.05, 0.12, at=(-0.55 + 0.12 * k, -0.45, 0.06), mat='af_drum', seg=8)
    m.box((0.9, 0.7, 0.02), at=(-0.15, 0.2, 0.86), rot=(12, -18, 25), mat='af_canvas')
    return G.P(m, 'Salvage', (1.3, 0.95, 1.1))


# ---------------------------------------------------------------- robots renovating
def scaffold():
    """Scaffolding: a tower of galvanised poles, braced, with two decks of planks and a ladder up the side."""
    m = Mesh('af_scaffold')
    W, D, H = 1.9, 1.1, 3.6
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2):
            m.cyl(0.03, H, at=(x, y, H / 2), mat='af_galv', seg=8)
            m.box((0.14, 0.14, 0.03), at=(x, y, 0.015), mat='af_galv')
    for z in (1.6, 3.2):
        m.box((W + 0.1, D + 0.05, 0.05), at=(0, 0, z), mat='af_wood')
        for y in (-D / 2, D / 2):
            m.cyl(0.025, W, at=(0, y, z + 0.5), rot=(0, 90, 0), mat='af_galv', seg=6)
    for y in (-D / 2, D / 2):
        m.tube([(-W / 2, y, 0.1), (W / 2, y, 1.55)], 0.022, mat='af_galv', seg=6)
        m.tube([(W / 2, y, 1.65), (-W / 2, y, 3.15)], 0.022, mat='af_galv', seg=6)
    for z in [0.3 * k + 0.2 for k in range(11)]:
        m.cyl(0.015, D - 0.2, at=(W / 2 + 0.02, 0, z), rot=(90, 0, 0), mat='af_galv', seg=5)
    m.box((0.35, 0.25, 0.3), at=(0.4, 0, 1.78), mat='af_orange', bevel=0.02)
    return G.P(m, 'Scaffolding', (W, H, D))


def barrier():
    """A striped barrier on trestles, a cone either side, a warning lamp blinking on top."""
    m = Mesh('af_barrier')
    for x in (-0.75, 0.75):
        m.tube([(x - 0.15, 0, 0.0), (x, 0, 0.85), (x + 0.15, 0, 0.0)], 0.02, mat='af_galv', seg=5)
    for k in range(6):
        m.box((0.28, 0.04, 0.22), at=(-0.7 + 0.28 * k, -0.03, 0.75), mat='af_orange' if k % 2 else 'af_white')
    m.box((1.7, 0.03, 0.04), at=(0, 0, 0.87), mat='af_galv')
    m.cyl(0.07, 0.12, at=(0.7, 0, 0.95), mat='gr_glow_amber', seg=10)
    for x in (-1.05, 1.05):
        m.cyl(0.14, 0.55, at=(x, -0.2, 0.3), mat='af_orange', seg=12, r2=0.03)
        m.box((0.32, 0.32, 0.03), at=(x, -0.2, 0.015), mat='af_orange')
        m.cyl(0.095, 0.08, at=(x, -0.2, 0.33), mat='af_white', seg=12, r2=0.07)
    return G.P(m, 'Barrier', (1.8, 1.0, 0.5), light=dict(G.LAMP((0.7, 0, 1.1), 0.4, 4.0, (1.0, 0.6, 0.2)), pulse=0.8))


def sheeting():
    """Dust sheeting taped over a wall: plastic in folds, a little apart from it, ragged at the foot."""
    m = Mesh('af_sheeting')
    for k in range(9):
        x = -1.7 + k * 0.425
        m.box((0.44, 0.012, 3.5 - 0.15 * (k % 3)), at=(x, -0.12 - 0.05 * (k % 2), 1.9 + 0.075 * (k % 3)), rot=(0, 0, 8 * ((k % 2) * 2 - 1)), mat='af_sheet')
    m.box((3.8, 0.03, 0.05), at=(0, -0.05, 3.7), mat='af_orange')
    return MARK(m, 'Dust Sheeting', mount='wall', solid=[3.8, 3.75, 0.2], blocks=False)


# ---------------------------------------------------------------- a cult
def sigil():
    """A sigil painted on the floor: two rings, a triangle and an eye in the middle, glowing a little."""
    m = Mesh('af_sigil')
    for r in (1.25, 1.05):
        m.ring(r, 0.035, at=(0, 0, 0.008), mat='af_sigil', seg=40, tseg=4, rot=(0, 0, 0))
    for k in range(3):
        a0, a1 = math.pi / 2 + k * 2 * math.pi / 3, math.pi / 2 + (k + 1) * 2 * math.pi / 3
        x0, y0, x1, y1 = 1.0 * math.cos(a0), 1.0 * math.sin(a0), 1.0 * math.cos(a1), 1.0 * math.sin(a1)
        m.box((math.hypot(x1 - x0, y1 - y0), 0.06, 0.006), at=((x0 + x1) / 2, (y0 + y1) / 2, 0.01),
              rot=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), mat='af_sigil')
    m.prism([(-0.35, 0), (0, 0.18), (0.35, 0), (0, -0.18)], 0.006, at=(0, 0, 0.01), mat='af_sigil')
    m.prism(blob(0.08, 10, 0.3, 0.05), 0.008, at=(0, 0, 0.012), mat='af_char')
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        m.box((0.14, 0.03, 0.006), at=(1.15 * math.cos(a), 1.15 * math.sin(a), 0.01), rot=(0, 0, math.degrees(a)), mat='af_sigil')
    return MARK(m, 'Sigil', light=dict(G.LAMP((0, 0, 0.4), 0.5, 4.5, (1.0, 0.1, 0.05)), pulse=0.5))


def banner():
    """A banner hung on a wall from a pole: red cloth to the floor's height, a gilt sign on it."""
    m = Mesh('af_banner')
    m.cyl(0.03, 1.5, at=(0, -0.12, 3.5), rot=(0, 90, 0), mat='af_bone', seg=8)
    m.box((1.2, 0.02, 2.6), at=(0, -0.1, 2.2), mat='af_cloth')
    m.prism([(-0.6, 0), (0, -0.35), (0.6, 0), (0.6, 0.02), (-0.6, 0.02)], 0.02, at=(0, -0.1, 0.92), rot=(90, 0, 0), mat='af_cloth')
    m.ring(0.32, 0.03, at=(0, -0.125, 2.6), rot=(90, 0, 0), mat='gr_gilt', seg=24, tseg=4)
    m.prism([(-0.22, -0.12), (0.22, -0.12), (0, 0.26)], 0.01, at=(0, -0.115, 2.6), rot=(90, 0, 0), mat='gr_gilt')
    for x in (-0.4, 0.4):
        m.tube([(x, -0.1, 3.5), (x, -0.1, 3.55)], 0.02, mat='af_bone', seg=5)
    return MARK(m, 'Banner', mount='wall', solid=[1.5, 3.6, 0.2], blocks=False)


def offering():
    """Offerings left at the foot of something: bowls, candles burning down, bones and trinkets on a cloth."""
    m = Mesh('af_offering')
    m.prism(blob(0.55, 16, 1.1, 0.1), 0.01, at=(0, 0, 0.005), mat='af_cloth')
    for k, (x, y) in enumerate(((-0.25, 0.1), (0.2, 0.2), (0.0, -0.2))):
        m.lathe([(0.0, 0.0), (0.12, 0.01), (0.14, 0.07), (0.12, 0.07), (0.0, 0.03)], at=(x, y, 0.01), mat='gr_gilt' if k == 1 else 'af_bone', seg=12)
    for k in range(5):
        a = k * 1.25 + 0.2
        x, y, h = 0.42 * math.cos(a), 0.38 * math.sin(a), 0.1 + 0.05 * (k % 3)
        m.cyl(0.025, h, at=(x, y, h / 2 + 0.01), mat='af_wax', seg=8)
        m.lathe([(0.012, 0.0), (0.008, 0.03), (0.0, 0.06)], at=(x, y, h + 0.01), mat='af_flame', seg=6)
    m.ball(0.07, at=(0.25, -0.15, 0.06), mat='af_bone', seg=8, scale=(1.1, 0.9, 0.8))
    m.cyl(0.015, 0.25, at=(-0.1, 0.3, 0.02), rot=(0, 90, 30), mat='af_bone', seg=5)
    return MARK(m, 'Offerings', light=dict(G.LAMP((0, 0, 0.3), 0.35, 3.5, WARM), pulse=0.3))


PROPS = {'af_scorch': scorch, 'af_soot': soot, 'af_rubble': rubble, 'af_charred': charred,
         'af_vines': vines, 'af_weeds': weeds, 'af_sapling': sapling,
         'af_tent': tent, 'af_bedroll': bedroll, 'af_fire_barrel': fire_barrel, 'af_junk': junk,
         'af_scaffold': scaffold, 'af_barrier': barrier, 'af_sheeting': sheeting,
         'af_sigil': sigil, 'af_banner': banner, 'af_offering': offering}
KITS = {'aftermath': dict(mats=dict(MATS, gr_gilt=G.GR_MATS['gr_gilt'], gr_cable=G.GR_MATS['gr_cable'],
                                    gr_glow_amber=G.GR_MATS['gr_glow_amber']), tiles={}, meta={}, props=PROPS)}
