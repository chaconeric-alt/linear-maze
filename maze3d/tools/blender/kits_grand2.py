"""The Grand kit, second half (the grandeur design's step 5): what stands on the floor across several cells or rises
through storeys, and the glass ceiling. Machine blocks two cells square (a works' turbine and its press, a lab's
scanner and its engine), fountains two cells square (a ballroom's tiered basin, an atrium's pool with a sheet of
falling water), columns one, two and three storeys tall in three looks (classical, modern, works), and glass ceilings
in three looks (an atrium's grid, a winter garden's iron lattice, a works' sawtooth roof), each plain and lit.

A floor piece stands on the floor (z = 0), centred on its footprint; "cells" [across, deep] in its meta says how many
cells that is (the engine centres it there and blocks them all). A ceiling tile is modelled upward from the ceiling's
face (z = 0) into the rock above, as every kit's are. Its parts that spin are objects of their own, turning about
their own vertical axis (the engine stops them when the power is off)."""
import math
from mz import Mesh
import kits_grand as G

CELL, STOREY = G.CELL, G.STOREY
F2 = 2 * CELL - 0.5            # a two-cell footprint, with room to walk round it inside the cells

MATS = {
    'gr_marble':     dict(color=(0.9, 0.88, 0.84), metal=0.0, rough=0.3, shader='worn', grime=0.25),
    'gr_granite':    dict(color=(0.09, 0.09, 0.1), metal=0.1, rough=0.2, shader='worn', grime=0.2),
    'gr_white':      dict(color=(0.86, 0.88, 0.9), metal=0.1, rough=0.35, shader='worn', grime=0.3),
    'gr_teal':       dict(color=(0.12, 0.42, 0.45), metal=0.5, rough=0.4, shader='worn', grime=0.45),
    'gr_olive':      dict(color=(0.3, 0.33, 0.2), metal=0.5, rough=0.6, shader='worn', grime=0.7),
    'gr_copper':     dict(color=(0.72, 0.4, 0.22), metal=0.9, rough=0.35, shader='worn', grime=0.5),
    'gr_glow_core':  dict(color=(0.6, 0.95, 1.0), emit=(0.45, 0.9, 1.0), energy=3.5, shader='glow', pulse=0.25),
    'gr_glow_hot':   dict(color=(1.0, 0.5, 0.2), emit=(1.0, 0.45, 0.15), energy=3.0, shader='glow', pulse=0.15, flicker=0.1),
    'gr_glow_pool':  dict(color=(0.5, 0.85, 1.0), emit=(0.4, 0.8, 1.0), energy=1.6, shader='glow', pulse=0.04),
    'gr_glass':      dict(color=(0.55, 0.85, 0.95), alpha=0.18, shader='glass'),
    # water (engine/shaders/water.gdshader): still in a basin, or falling
    'gr_water':      dict(color=(0.22, 0.5, 0.6), alpha=0.6, shader='water', flow=0.0, energy=0.35),
    'gr_water_fall': dict(color=(0.6, 0.8, 0.88), alpha=0.22, shader='water', flow=1.0, energy=0.6),
    # the glass ceilings, lit from above (stained: the atrium's panes with their sky, the works' wired glass)
    'gr_sky':        dict(color=(0.6, 0.8, 1.0), emit=(0.6, 0.8, 1.0), shader='stained', look=2, energy=1.2,
                          c2=(0.45, 0.66, 0.95), lead=(0.55, 0.57, 0.6)),
    'gr_sky_works':  dict(color=(0.8, 0.9, 0.85), emit=(0.8, 0.9, 0.85), shader='stained', look=3, energy=1.0,
                          c4=(0.6, 0.72, 0.62), lead=(0.12, 0.12, 0.12)),
}
HUM = dict(sound='machine_hum', db=-10.0)
WATER = dict(sound='fountain', db=-12.0)


def FLOOR(m, name, solid, cells, extra=(), **meta):
    return dict(objects=[m.to_object()] + list(extra), meta=dict(type='prop', name=name, solid=solid, cells=list(cells), **meta))


def plinth(m, w, d, h, mat, stripe=None):
    m.box((w, d, h), at=(0, 0, h / 2), mat=mat, bevel=0.04)
    if stripe:
        for s in (-1, 1):
            m.box((w + 0.02, 0.12, 0.08), at=(0, s * (d / 2 - 0.05), h - 0.12), mat=stripe)
            m.box((0.12, d + 0.02, 0.08), at=(s * (w / 2 - 0.05), 0, h - 0.12), mat=stripe)


# ---------------------------------------------------------------- machine blocks (two cells square)
def machine_turbine():
    """A works' turbine: a great drum on a hazard-striped plinth, ribbed and riveted, its rotor spinning in a cage on
    top, pipes in and out, gauges glowing amber. A storey tall."""
    m = Mesh('gr_machine_turbine')
    plinth(m, F2, F2, 0.45, 'gr_steel_dark', 'gr_hazard')
    m.cyl(2.4, 2.0, at=(0, 0, 1.45), mat='gr_olive', seg=24)                                     # the drum
    for k in range(7):
        m.ring(2.42, 0.07, at=(0, 0, 0.55 + k * 0.31), mat='gr_steel_dark', seg=24, tseg=5)
    m.cyl(2.2, 0.25, at=(0, 0, 2.55), mat='gr_steel_dark', seg=24, r2=1.4)
    m.cyl(1.45, 0.18, at=(0, 0, 2.75), mat='gr_rust', seg=20)
    for k in range(8):                                                                               # the cage posts
        a = k * math.pi / 4
        m.box((0.1, 0.1, 0.8), at=(1.3 * math.cos(a), 1.3 * math.sin(a), 3.2), mat='gr_steel_dark')
    m.ring(1.3, 0.05, at=(0, 0, 3.6), mat='gr_hazard', seg=20, tseg=4)
    for s in (-1, 1):                                                                                # pipes in and out
        m.tube([(s * 2.3, -0.8, 1.2), (s * 3.0, -0.8, 1.2), (s * 3.3, -0.8, 0.45)], 0.32, mat='gr_rust', seg=10)
        m.cyl(0.42, 0.2, at=(s * 2.5, -0.8, 1.2), rot=(0, 90, 0), mat='gr_steel_dark', seg=12)
        m.cyl(0.42, 0.2, at=(s * 3.3, -0.8, 0.55), mat='gr_steel_dark', seg=12)
    for k in range(3):                                                                               # gauges
        a = -math.pi / 2 + (k - 1) * 0.45
        m.cyl(0.2, 0.08, at=(2.45 * math.cos(a), 2.45 * math.sin(a), 1.8), rot=(90, 0, math.degrees(a) + 90), mat='gr_bezel', seg=12)
        m.cyl(0.15, 0.09, at=(2.47 * math.cos(a), 2.47 * math.sin(a), 1.8), rot=(90, 0, math.degrees(a) + 90), mat='gr_glow_amber', seg=12)
    r = Mesh('spin0')                                                                                # the rotor
    r.cyl(0.25, 0.7, at=(0, 0, 3.2), mat='gr_steel_dark', seg=12)
    for k in range(6):
        r.box((1.1, 0.35, 0.05), at=(0.6 * math.cos(k * math.pi / 3), 0.6 * math.sin(k * math.pi / 3), 3.25), rot=(25, 0, k * 60), mat='gr_alu')
    return FLOOR(m, 'Turbine', (F2, 3.7, F2), (2, 2), extra=[r.to_object(origin=(0, 0, 3.2))], spin={'spin0': 240},
                 dark=['gr_glow_amber'], hum=HUM, light=G.LAMP((0, 0, 2.6), 1.2, 9.0, (1.0, 0.65, 0.3)))


def machine_press():
    """A works' press two storeys tall: two columns and a crown over a bed, the ram hanging between them, hydraulic
    cylinders on the crown, a furnace-red glow in the throat, hazard stripes, a catwalk round the crown."""
    m = Mesh('gr_machine_press')
    plinth(m, F2, F2 - 1.2, 0.6, 'gr_steel_dark', 'gr_hazard')
    m.box((F2 - 1.0, F2 - 2.2, 0.9), at=(0, 0, 1.05), mat='gr_rust', bevel=0.05)                      # the bed
    m.box((3.0, 1.8, 0.1), at=(0, 0, 1.55), mat='gr_glow_hot')
    for s in (-1, 1):                                                                                 # the columns
        m.box((1.0, 1.6, 6.4), at=(s * 2.75, 0, 3.8), mat='gr_olive', bevel=0.06)
        for k in range(10):
            m.box((1.04, 0.08, 0.1), at=(s * 2.75, -0.82, 1.2 + k * 0.6), mat='gr_steel_dark')
    m.box((F2, 2.2, 1.3), at=(0, 0, 6.95), mat='gr_olive', bevel=0.08)                               # the crown
    m.box((F2 + 0.05, 2.25, 0.12), at=(0, 0, 6.5), mat='gr_hazard')
    m.box((4.4, 1.5, 1.2), at=(0, 0, 4.6), mat='gr_steel_dark', bevel=0.05)                           # the ram
    m.box((4.0, 1.3, 0.2), at=(0, 0, 3.9), mat='gr_rust')
    for x in (-1.2, 0, 1.2):                                                                          # its cylinders
        m.cyl(0.32, 1.4, at=(x, 0, 5.85), mat='gr_alu', seg=12)
        m.cyl(0.45, 0.9, at=(x, 0, 7.9), mat='gr_steel_dark', seg=12)
    for s in (-1, 1):                                                                                 # the catwalk
        m.box((F2, 0.6, 0.06), at=(0, s * 1.4, 6.3), mat='gr_steel_dark')
        m.box((F2, 0.04, 0.04), at=(0, s * 1.68, 7.1), mat='gr_hazard')
    for k in range(2):
        m.cyl(0.14, 0.12, at=(-1.0 + 2.0 * k, -1.12, 7.0), rot=(90, 0, 0), mat='gr_glow_amber', seg=10)
    return FLOOR(m, 'Press', (F2, 7.7, F2 - 1.2), (2, 2), dark=['gr_glow_hot', 'gr_glow_amber'], hum=HUM,
                 light=G.LAMP((0, -2.0, 2.0), 1.4, 10.0, (1.0, 0.45, 0.2)))


def machine_scanner():
    """A lab's scanner: a white ring as tall as a storey on a plinth, a couch sliding into it, a glowing band inside
    the ring and a console beside it. Medical, or something worse."""
    m = Mesh('gr_machine_scanner')
    plinth(m, F2, F2 - 1.6, 0.25, 'gr_white')
    m.cyl(1.75, 1.6, at=(0, 0.6, 1.95), rot=(90, 0, 0), mat='gr_white', seg=32)                      # the ring
    m.cyl(1.05, 1.7, at=(0, 0.6, 1.95), rot=(90, 0, 0), mat='gr_bezel', seg=28)
    m.ring(1.12, 0.06, at=(0, -0.22, 1.95), rot=(90, 0, 0), mat='gr_glow_core', seg=28, tseg=5)
    m.ring(1.12, 0.06, at=(0, 1.42, 1.95), rot=(90, 0, 0), mat='gr_glow_core', seg=28, tseg=5)
    m.box((3.0, 1.6, 0.4), at=(0, 1.0, 0.45), mat='gr_white', bevel=0.08)                            # its foot
    m.box((0.9, 3.4, 0.6), at=(0, -1.6, 0.55), mat='gr_white', bevel=0.08)                           # the couch
    m.box((0.8, 3.3, 0.12), at=(0, -1.5, 0.9), mat='gr_teal', bevel=0.04)
    m.box((1.0, 0.7, 1.2), at=(2.6, -2.2, 0.85), mat='gr_white', bevel=0.05)                          # the console
    m.box((0.85, 0.05, 0.5), at=(2.6, -2.56, 1.25), rot=(-15, 0, 0), mat='gr_feed')
    return FLOOR(m, 'Scanner', (F2, 3.8, F2 - 1.6), (2, 2), dark=['gr_glow_core', 'gr_feed'], hum=HUM,
                 light=G.LAMP((0, -1.0, 2.2), 0.9, 8.0, (0.5, 0.9, 1.0)))


def machine_core():
    """A lab's engine two storeys tall: a glass column of light between four white ribs, three rings spinning round it
    at different speeds, a base of black granite with a ring of light, cables running out across the floor."""
    m = Mesh('gr_machine_core')
    m.cyl(3.4, 0.5, at=(0, 0, 0.25), mat='gr_granite', seg=8)
    m.ring(3.0, 0.05, at=(0, 0, 0.52), mat='gr_glow_core', seg=32, tseg=4)
    m.cyl(1.6, 0.9, at=(0, 0, 0.95), mat='gr_white', seg=24, r2=1.2)
    m.cyl(0.55, 5.6, at=(0, 0, 4.2), mat='gr_glow_core', seg=16)                                     # the column of light
    m.cyl(0.75, 5.6, at=(0, 0, 4.2), mat='gr_glass', seg=16, caps=False)
    for k in range(4):                                                                               # the ribs
        a = k * math.pi / 2 + math.pi / 4
        m.tube([(1.2 * math.cos(a), 1.2 * math.sin(a), 1.3), (1.6 * math.cos(a), 1.6 * math.sin(a), 4.0), (1.0 * math.cos(a), 1.0 * math.sin(a), 7.0)], 0.16, mat='gr_white', seg=8)
        m.tube([(3.2 * math.cos(a), 3.2 * math.sin(a), 0.05), (2.0 * math.cos(a), 2.0 * math.sin(a), 0.1), (1.4 * math.cos(a), 1.4 * math.sin(a), 0.6)], 0.09, mat='gr_cable', seg=6)
    m.cyl(1.3, 0.6, at=(0, 0, 7.3), mat='gr_white', seg=24, r2=0.7)
    m.ring(1.0, 0.05, at=(0, 0, 7.0), mat='gr_glow_core', seg=24, tseg=4)
    spins = []
    for k, (z, r) in enumerate(((2.4, 1.25), (3.9, 1.4), (5.4, 1.15))):
        s = Mesh('spin%d' % k)
        s.ring(r, 0.07, at=(0, 0, z), mat='gr_alu', seg=28, tseg=6)
        for i in range(3):
            a = i * 2 * math.pi / 3 + k
            s.box((0.25, 0.25, 0.3), at=(r * math.cos(a), r * math.sin(a), z), rot=(0, 0, math.degrees(a)), mat='gr_glow_core', bevel=0.03)
        spins.append(s.to_object(origin=(0, 0, z)))
    return FLOOR(m, 'Engine', (F2 - 0.6, 7.7, F2 - 0.6), (2, 2), extra=spins, spin={'spin0': 40, 'spin1': -65, 'spin2': 90},
                 dark=['gr_glow_core'], hum=HUM, light=G.LAMP((0, 0, 4.0), 2.0, 14.0, (0.5, 0.9, 1.0)))


# ---------------------------------------------------------------- fountains (two cells square)
def fountain_classic():
    """A ballroom's fountain: an octagonal marble basin, a fluted pedestal and two gilt-rimmed bowls, water falling
    from each into the next, lamps under the water."""
    m = Mesh('gr_fountain_classic')
    oct_ = [(3.4 * math.cos(k * math.pi / 4 + math.pi / 8), 3.4 * math.sin(k * math.pi / 4 + math.pi / 8)) for k in range(8)]
    inner = [(p[0] * 0.88, p[1] * 0.88) for p in oct_]
    m.prism(oct_, 0.6, mat='gr_marble', bevel=0.04)                                                   # the basin's rim
    m.prism(inner, 0.12, at=(0, 0, 0.5), mat='gr_marble')
    m.prism(inner, 0.02, at=(0, 0, 0.42), mat='gr_water')
    m.prism([(p[0] * 0.86, p[1] * 0.86) for p in oct_], 0.02, at=(0, 0, 0.1), mat='gr_glow_pool')
    for s in range(8):
        m.box((0.3, 0.3, 0.05), at=(oct_[s][0] * 0.97, oct_[s][1] * 0.97, 0.63), mat='gr_gilt')
    m.lathe([(0.55, 0.4), (0.45, 0.6), (0.35, 1.2), (0.42, 1.5), (0.3, 1.9), (0.38, 2.3)], mat='gr_marble', seg=16)
    for z, r, below in ((1.5, 1.6, 0.45), (2.6, 0.9, 1.5)):                                            # the bowls
        m.lathe([(0.2, z - 0.35), (r * 0.6, z - 0.2), (r, z), (r + 0.06, z + 0.06)], mat='gr_marble', seg=20)
        m.ring(r + 0.04, 0.05, at=(0, 0, z + 0.05), mat='gr_gilt', seg=24, tseg=4)
        m.cyl(r - 0.05, 0.02, at=(0, 0, z - 0.02), mat='gr_water', seg=20)
        m.cyl(r + 0.16, z - below, at=(0, 0, (z + below) / 2), mat='gr_water_fall', seg=20, r2=r + 0.08, caps=False)   # over the rim, down to the next
    m.lathe([(0.25, 2.65), (0.12, 3.0), (0.2, 3.2), (0.0, 3.45)], mat='gr_gilt', seg=12)
    m.cyl(0.05, 0.6, at=(0, 0, 3.75), mat='gr_water_fall', seg=6)
    return FLOOR(m, 'Fountain', (6.8, 3.5, 6.8), (2, 2), dark=['gr_glow_pool'], hum=WATER,
                 light=G.LAMP((0, 0, 0.8), 0.8, 8.0, (0.6, 0.85, 1.0)))


def fountain_modern():
    """An atrium's water feature: a long black granite pool, a slab rising from it with a sheet of water falling down
    its face, a line of light under the lip, steel edges."""
    m = Mesh('gr_fountain_modern')
    m.box((F2, F2 - 2.0, 0.5), at=(0, 0, 0.25), mat='gr_granite', bevel=0.03)
    m.box((F2 - 0.4, F2 - 2.4, 0.04), at=(0, 0, 0.47), mat='gr_water')
    m.box((F2 - 0.5, F2 - 2.5, 0.02), at=(0, 0, 0.15), mat='gr_glow_pool')
    for s in (-1, 1):
        m.box((F2 + 0.02, 0.06, 0.06), at=(0, s * (F2 - 2.0) / 2, 0.5), mat='gr_alu')
    m.box((F2 - 1.2, 0.6, 3.3), at=(0, 1.0, 2.1), mat='gr_granite', bevel=0.02)                        # the slab
    m.box((F2 - 1.0, 0.9, 0.12), at=(0, 0.85, 3.8), mat='gr_alu')
    m.box((F2 - 1.3, 0.04, 3.3), at=(0, 0.66, 2.1), mat='gr_water_fall')                               # the sheet of water
    m.box((F2 - 1.3, 0.04, 0.05), at=(0, 0.42, 3.7), mat='gr_glow_pool')
    return FLOOR(m, 'Water Wall', (F2, 3.9, F2 - 2.0), (2, 2), dark=['gr_glow_pool'], hum=WATER,
                 light=G.LAMP((0, -1.2, 1.2), 0.8, 8.0, (0.55, 0.8, 1.0)))


# ---------------------------------------------------------------- columns (a cell, as tall as the room)
def column(look, storeys):
    """A column as tall as a room of `storeys` storeys, in a cell of its own: `classic` (a fluted shaft on a base, a
    capital under the ceiling), `modern` (a white drum with a ring of light at eye height and another at the top), or
    `works` (a riveted steel stanchion with knee braces, hazard stripes at the foot)."""
    m = Mesh('gr_column_%s_%d' % (look, storeys))
    H = storeys * STOREY
    if look == 'classic':
        m.box((1.1, 1.1, 0.35), at=(0, 0, 0.175), mat='gr_marble', bevel=0.03)
        m.lathe([(0.48, 0.35), (0.48, 0.45), (0.42, 0.55), (0.4, 0.62)], mat='gr_marble', seg=20)
        m.cyl(0.36, H - 1.35, at=(0, 0, 0.62 + (H - 1.35) / 2), mat='gr_marble', seg=20, r2=0.32)
        for k in range(12):
            a = k * math.pi / 6
            m.box((0.05, 0.05, H - 1.45), at=(0.355 * math.cos(a), 0.355 * math.sin(a), 0.65 + (H - 1.45) / 2), rot=(0, 0, math.degrees(a)), mat='gr_stone')
        m.lathe([(0.34, H - 0.73), (0.42, H - 0.6), (0.55, H - 0.45), (0.58, H - 0.4)], mat='gr_marble', seg=20)
        m.box((1.2, 1.2, 0.4), at=(0, 0, H - 0.2), mat='gr_marble', bevel=0.03)
        m.ring(0.37, 0.04, at=(0, 0, H - 0.75), mat='gr_gilt', seg=20, tseg=4)
        solid = (0.9, H, 0.9)
    elif look == 'modern':
        m.cyl(0.45, H, at=(0, 0, H / 2), mat='gr_white', seg=24)
        m.cyl(0.5, 0.1, at=(0, 0, 0.05), mat='gr_alu', seg=24)
        m.cyl(0.47, 0.08, at=(0, 0, 1.6), mat='gr_glow_cool', seg=24)
        m.cyl(0.47, 0.08, at=(0, 0, H - 0.4), mat='gr_glow_cool', seg=24)
        m.cyl(0.6, 0.15, at=(0, 0, H - 0.075), mat='gr_alu', seg=24)
        solid = (0.9, H, 0.9)
    else:
        for s in (-1, 1):
            m.box((0.6, 0.06, H), at=(0, s * 0.27, H / 2), mat='gr_rust')
            for k in range(int(H / 0.5)):
                m.cyl(0.03, 0.03, at=(s * 0.22, s * 0.3, 0.25 + k * 0.5), rot=(90, 0, 0), mat='gr_steel_dark', seg=6)
        m.box((0.06, 0.54, H), at=(0, 0, H / 2), mat='gr_rust')
        m.box((0.9, 0.9, 0.08), at=(0, 0, 0.04), mat='gr_steel_dark')
        for k in range(4):
            m.box((0.66, 0.66, 0.12), at=(0, 0, 0.2 + k * 0.3), rot=(0, 0, 0), mat='gr_hazard' if k % 2 == 0 else 'gr_steel_dark')
        for s in (-1, 1):
            m.tube([(s * 0.3, 0, H - 1.3), (s * 1.2, 0, H - 0.1)], 0.07, mat='gr_rust', seg=6)
            m.tube([(0, s * 0.3, H - 1.3), (0, s * 1.2, H - 0.1)], 0.07, mat='gr_rust', seg=6)
        m.box((0.7, 0.7, 0.2), at=(0, 0, H - 0.1), mat='gr_steel_dark')
        solid = (0.8, H, 0.8)
    meta = dict(dark=['gr_glow_cool'], light=G.LAMP((0, 0, 1.6), 0.4, 5.0, (0.6, 0.85, 1.0))) if look == 'modern' else {}
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Column', solid=solid, **meta))


# ---------------------------------------------------------------- glass ceilings (tiles)
def ceil_glass(look, lit):
    """A glass ceiling tile, lit from above: `atrium`, an aluminium grid of big panes, deep coffered; `lattice`, a
    winter garden's iron lattice of small panes with gilt bosses; `works`, a sawtooth roof, its uprights glazed and
    its slopes rusted steel on trusses. `lit`: a lamp hung under it (the tile the room's lights use)."""
    m = Mesh('ceil_gr_%s%s' % (look, '_lit' if lit else ''))
    C = CELL
    if look == 'works':
        for k in range(2):                                                                           # two teeth to a cell
            y0 = -C / 2 + k * C / 2
            m.box((C, 0.08, 1.2), at=(0, y0 + C / 2 - 0.04, 0.6), mat='gr_sky_works')                # the glazed upright
            pts = [(y0 + 0.05, 0.05), (y0 + C / 2 - 0.08, 1.15)]
            m.box((C, math.hypot(C / 2, 1.1), 0.03), at=(0, y0 + C / 4, 0.62), rot=(math.degrees(math.atan2(1.1, C / 2)), 0, 0), mat='gr_rust')     # the roof's slope
            for x in (-C / 2 + 0.05, 0, C / 2 - 0.05):
                m.tube([(x, pts[0][0], pts[0][1]), (x, pts[1][0], pts[1][1])], 0.04, mat='gr_steel_dark', seg=4)
        m.box((C, 0.14, 0.14), at=(0, 0, 0.07), mat='gr_rust')
    else:
        glass_mat, frame = ('gr_sky', 'gr_alu') if look == 'atrium' else ('gr_glass_ball', 'gr_steel_dark')
        n = 2 if look == 'atrium' else 5
        m.box((C, C, 0.04), at=(0, 0, 1.0), mat=glass_mat)
        for k in range(n + 1):
            p = -C / 2 + k * C / n
            deep = 0.9 if k in (0, n) else (0.5 if look == 'atrium' else 0.12)
            m.box((0.12, C, deep), at=(p, 0, 1.0 - deep / 2), mat=frame)
            m.box((C, 0.12, deep), at=(0, p, 1.0 - deep / 2), mat=frame)
        if look == 'lattice':
            for i in range(n):
                for j in range(n):
                    m.ball(0.06, at=(-C / 2 + (i + 0.5) * C / n, -C / 2 + (j + 0.5) * C / n, 0.93), mat='gr_gilt', seg=6)
    if lit:
        m.cyl(0.02, 0.6, at=(0, 0, 0.3), mat='gr_steel_dark', seg=4)
        m.lathe([(0.0, -0.15), (0.35, -0.12), (0.25, 0.02), (0.05, 0.05)], mat='gr_glow_cool' if look != 'lattice' else 'gr_glow_amber', seg=16)
    return m


def _fn(f, *a):
    g = lambda: f(*a)
    g.__name__ = '%s_%s' % (f.__name__, '_'.join(str(x) for x in a))
    return g


PROPS = dict(G.PROPS)
PROPS.update({'gr_machine_turbine': machine_turbine, 'gr_machine_press': machine_press, 'gr_machine_scanner': machine_scanner,
              'gr_machine_core': machine_core, 'gr_fountain_classic': fountain_classic, 'gr_fountain_modern': fountain_modern})
for look in ('classic', 'modern', 'works'):
    for st in (1, 2, 3):
        PROPS['gr_column_%s_%d' % (look, st)] = _fn(column, look, st)
TILES, TILE_META = {}, {}
for look in ('atrium', 'lattice', 'works'):
    for lit in (False, True):
        name = 'ceil_gr_%s%s' % (look, '_lit' if lit else '')
        TILES[name] = _fn(ceil_glass, look, lit)
        if lit:
            TILE_META[name] = dict(light=dict(color=[1.0, 0.85, 0.6] if look == 'lattice' else [0.75, 0.88, 1.0], energy=2.4, range=14, at=[0, -0.4, 0]))
KITS = {'grand': dict(mats=dict(G.GR_MATS, **MATS), tiles=TILES, meta=TILE_META, props=PROPS)}
