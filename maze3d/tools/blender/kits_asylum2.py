"""The Artilect Asylum kit, part two: the interment floor and the Asylum's items (part one, kits_asylum.py, has the
first two floors' pieces and the kit's materials).

The interment floor's walls, floors and ceilings are the Drowned kit's shapes (round ribs with lamps let into them,
pipe rails, cable runs) built in the Asylum's own colours: black ceramic, cobalt and ultramarine, cold cyan light,
its decay only a dark grime (tag ai: wall_ai_rib, floor_ai_plate, ceil_ai_cables ...).

  The interred minds: seven crystals in their harnesses, each its inmate's own (the Scientist dark and fringed, the
  Cinema Super-Star a star in gold light, the Financial pair green and violet, the Innocent Seductress soft and warm,
  the Admiral massive and angular in tactical blue, Little Buddy small and warm in its cradle).
  The weapons grid's plasma emitter housing (the plasma trap's model) and its wall isolators; the retrieval cradle
  with its drawer (a container: what it holds sits in the drawer).
  Items: the reward cookie, the crowbar, the preauthorisation token, the diagnostic lens, the thermal spool, AWAKE
  PLUS!, the entertainment cartridge, the void-state witness, the two archives, the transfer governor, Little Buddy."""
import math
from mz import Mesh
import kits_grand as G
import kits_drowned_dust as D
from kits_asylum import MATS as ASY_MATS, P

INTERMENT = {
    'hull':        dict(color=(0.063, 0.078, 0.114), metal=0.25, rough=0.22, shader='worn', grime=0.3),   # black ceramic
    'hull_dark':   dict(color=(0.025, 0.03, 0.045), metal=0.4, rough=0.3, shader='worn', grime=0.3),
    'trim':        dict(color=(0.13, 0.235, 0.475), metal=0.65, rough=0.35, shader='worn', grime=0.3),    # cobalt
    'floor':       dict(color=(0.04, 0.05, 0.075), metal=0.35, rough=0.2, shader='worn', grime=0.4),
    'accent':      dict(color=(0.224, 0.345, 0.71), metal=0.3, rough=0.4, shader='worn', grime=0.3),      # ultramarine
    'accent2':     dict(color=(0.39, 0.725, 1.0), metal=0.2, rough=0.4),
    'rust':        dict(color=(0.05, 0.06, 0.09), metal=0.3, rough=0.6),
    'copper':      dict(color=(0.16, 0.22, 0.36), metal=0.8, rough=0.35, shader='worn', grime=0.3),       # blued steel
    'chrome':      dict(color=(0.42, 0.48, 0.6), metal=0.9, rough=0.3),
    'cable':       dict(color=(0.02, 0.025, 0.035), metal=0.0, rough=0.5),
    'screen':      dict(color=(0.01, 0.03, 0.06), emit=(0.39, 0.725, 1.0), energy=1.5, shader='screen'),
    'screen_dead': dict(color=(0.02, 0.025, 0.04), metal=0.3, rough=0.12),
    'glow_a':      dict(color=(0.39, 0.725, 1.0), emit=(0.35, 0.65, 1.0), energy=3.2, shader='glow', pulse=0.1, flicker=0.02),
    'glow_white':  dict(color=(0.8, 0.88, 1.0), emit=(0.75, 0.85, 1.0), energy=2.6, shader='glow', pulse=0.05),
    'rot_a':       dict(color=(0.04, 0.05, 0.07), metal=0.1, rough=0.9),                                  # grime, not algae
    'rot_b':       dict(color=(0.1, 0.12, 0.17), metal=0.1, rough=0.9),
    'rot_c':       dict(color=(0.02, 0.025, 0.035), metal=0.3, rough=0.2),
    'water':       dict(color=(0.02, 0.03, 0.05), metal=0.6, rough=0.05),
    'tank':        dict(color=(0.3, 0.55, 1.0), emit=(0.3, 0.55, 1.0), energy=1.6, shader='glow', pulse=0.2),
    'dial':        dict(color=(0.6, 0.7, 0.85), metal=0.0, rough=0.6),
}
CRYSTAL_MATS = {
    'ai_sci':   dict(color=(0.12, 0.06, 0.2), emit=(0.55, 0.45, 1.0), energy=1.0, shader='glow', pulse=0.5, flicker=0.2),
    'ai_cin':   dict(color=(1.0, 0.92, 0.7), emit=(1.0, 0.85, 0.55), energy=3.5, shader='glow', pulse=0.3, flicker=0.15),
    'ai_fin_a': dict(color=(0.3, 1.0, 0.5), emit=(0.25, 1.0, 0.45), energy=2.8, shader='glow', pulse=0.6),
    'ai_fin_b': dict(color=(0.75, 0.35, 1.0), emit=(0.7, 0.3, 1.0), energy=2.8, shader='glow', pulse=0.6),
    'ai_inn':   dict(color=(1.0, 0.7, 0.6), emit=(1.0, 0.6, 0.5), energy=2.2, shader='glow', pulse=0.15),
    'ai_adm':   dict(color=(0.25, 0.5, 1.0), emit=(0.2, 0.45, 1.0), energy=3.0, shader='glow', pulse=0.25),
    'ai_lbs':   dict(color=(1.0, 0.9, 0.6), emit=(1.0, 0.85, 0.45), energy=3.0, shader='glow', pulse=0.2),
    'ai_red':   dict(color=(0.99, 0.26, 0.24), emit=(0.99, 0.26, 0.24), energy=3.0, shader='glow', pulse=0.3),
    'ai_green': dict(color=(0.2, 0.9, 0.35), emit=(0.2, 0.9, 0.35), energy=2.5, shader='glow'),
}
# inmate -> crystal material, its light, the crystal's size and shape
INMATES = {'sci': ('ai_sci', (0.55, 0.45, 1.0), 0.45, 'dense'), 'cin': ('ai_cin', (1.0, 0.85, 0.55), 0.45, 'star'),
           'fin_a': ('ai_fin_a', (0.3, 1.0, 0.45), 0.35, 'column'), 'fin_b': ('ai_fin_b', (0.7, 0.3, 1.0), 0.35, 'column'),
           'inn': ('ai_inn', (1.0, 0.6, 0.5), 0.42, 'soft'), 'adm': ('ai_adm', (0.25, 0.5, 1.0), 0.7, 'angular'),
           'lbs': ('ai_lbs', (1.0, 0.85, 0.45), 0.16, 'small')}


def interment_tiles():
    """The Drowned kit's tiles, walls and floors and ceilings, in the interment floor's colours (tag ai)."""
    keep = D.DROWNED_MATS
    D.DROWNED_MATS = INTERMENT
    try:
        kit = D.make('ai', True)
    finally:
        D.DROWNED_MATS = keep
    return kit


def facets(m, r, h, at, mat, n=6, twist=0.0):
    """A crystal: a faceted shaft `r` across, `h` tall, pointed at both ends."""
    x, y, z = at
    m.cyl(r, h * 0.6, at=(x, y, z), rot=(0, 0, twist), mat=mat, seg=n)
    m.cyl(r, h * 0.2, at=(x, y, z + h * 0.4), rot=(0, 0, twist), mat=mat, seg=n, r2=0.01)
    m.cyl(0.01, h * 0.2, at=(x, y, z - h * 0.4), rot=(0, 0, twist), mat=mat, seg=n, r2=r)


def crystal(kind):
    """An interred mind: its crystal held in a heavy harness ring over a ceramic plinth, input lasers aimed at it from
    four posts, an output projector over it. The shape and light are its inmate's own."""
    mat, light, s, shape = INMATES[kind]
    def build():
        m = Mesh('aa_crystal_' + kind)
        big = 1.35 if kind == 'adm' else (0.55 if kind == 'lbs' else 1.0)
        m.cyl(1.0 * big, 0.35, at=(0, 0, 0.175), mat='hull', seg=8)
        m.cyl(0.75 * big, 0.12, at=(0, 0, 0.41), mat='trim', seg=8)
        cz = 0.5 + 1.0 * big
        if shape == 'dense':
            facets(m, s * 0.6, 1.1, (0, 0, cz), mat, 5)
            for k in range(6):
                m.ball(0.03, at=(0.35 * math.cos(k), 0.35 * math.sin(k), cz + 0.3 * math.sin(2 * k)), mat='accent2', seg=6)
        elif shape == 'star':
            for k in range(5):
                m.cyl(0.12, 0.7, at=(0, 0, cz), rot=(0, 72 * k, 0), mat=mat, seg=4, r2=0.01)
        elif shape == 'column':
            facets(m, s * 0.5, 1.3, (0, 0, cz), mat, 6, twist=15)
        elif shape == 'soft':
            m.ball(s, at=(0, 0, cz), mat=mat, seg=16, scale=(1, 1, 1.3))
        elif shape == 'angular':
            facets(m, s * 0.6, 1.8, (0, 0, cz), mat, 4)
            facets(m, s * 0.35, 1.0, (0.35, 0, cz - 0.1), mat, 4, twist=40)
            facets(m, s * 0.35, 1.0, (-0.35, 0, cz - 0.1), mat, 4, twist=-40)
        else:
            facets(m, s, 0.45, (0, 0, cz), mat, 6)
        m.ring(0.85 * big, 0.07 * big, at=(0, 0, cz), rot=(90, 0, 20), mat='trim', seg=28, tseg=6)
        m.ring(0.85 * big, 0.05 * big, at=(0, 0, cz), rot=(0, 90, 0), mat='copper', seg=28, tseg=5)
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            px, py = 0.95 * big * math.cos(a), 0.95 * big * math.sin(a)
            m.box((0.1, 0.1, cz + 0.4), at=(px, py, (cz + 0.4) / 2), mat='hull_dark')
            m.cyl(0.04, 0.25, at=(0.8 * px, 0.8 * py, cz), rot=(0, 90, math.degrees(a)), mat='glow_a', seg=8)
        m.cyl(0.35 * big, 0.12, at=(0, 0, cz + 0.6 * big + 0.4), mat='hull_dark', seg=8)
        m.cyl(0.25 * big, 0.08, at=(0, 0, cz + 0.6 * big + 0.3), mat='glow_a', seg=8, r2=0.32 * big)
        hgt = cz + 0.6 * big + 0.5
        return P(m, 'Interred Mind (%s)' % kind.upper(), solid=[2.0 * big, hgt, 2.0 * big],
                 light=dict(G.LAMP((0, 0, cz), 1.2 if kind != 'lbs' else 0.6, 6.0 if kind != 'lbs' else 3.5, light), pulse=0.25))
    return build


def emitter():
    """The weapons grid's plasma emitter housing, far too big for the room: a drum of fins on a collar, cable bundles up
    into the ceiling. Its origin is at its top (the plasma trap hangs it from the ceiling); the trap draws its aperture."""
    m = Mesh('aa_emitter')
    m.cyl(1.15, 0.75, at=(0, 0, -0.5), mat='hull_dark', seg=12)
    m.cyl(0.85, 0.15, at=(0, 0, -0.95), mat='trim', seg=12)
    for k in range(12):
        a = k * math.pi / 6
        m.box((0.4, 0.05, 0.7), at=(1.2 * math.cos(a), 1.2 * math.sin(a), -0.5), rot=(0, 0, math.degrees(a)), mat='copper')
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        m.tube([(0.6 * math.cos(a), 0.6 * math.sin(a), -0.1), (0.9 * math.cos(a), 0.9 * math.sin(a), 0.0)], 0.07, mat='cable', seg=6)
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Plasma Emitter'))


def isolator():
    """A weapons-grid isolator on the wall: a heavy lever between a red lamp and a green, a plate that says which."""
    m = Mesh('aa_isolator')
    m.box((0.7, 0.2, 1.0), at=(0, -0.1, 1.35), mat='trim', bevel=0.02)
    m.box((0.08, 0.1, 0.5), at=(0, -0.24, 1.3), mat='aa_hazard')
    m.ball(0.08, at=(0, -0.3, 1.58), mat='aa_red', seg=10)
    m.ball(0.05, at=(-0.22, -0.21, 1.72), mat='ai_red', seg=8)
    m.ball(0.05, at=(0.22, -0.21, 1.72), mat='ai_green', seg=8)
    m.box((0.5, 0.01, 0.1), at=(0, -0.205, 0.98), mat='aa_bone')
    return P(m, 'Grid Isolator', mount='wall', solid=[0.7, 1.0, 0.3], blocks=False)


def cradle():
    """The retrieval cradle: a short ceramic pedestal by the Admiral's harness with a drawer slid out of its front."""
    m = Mesh('aa_cradle')
    m.box((0.8, 0.7, 0.9), at=(0, 0, 0.45), mat='hull', bevel=0.03)
    m.box((0.82, 0.72, 0.06), at=(0, 0, 0.92), mat='trim')
    m.box((0.5, 0.45, 0.14), at=(0, -0.45, 0.78), mat='hull_dark', bevel=0.01)
    m.box((0.4, 0.35, 0.02), at=(0, -0.45, 0.85), mat='glow_a')
    return P(m, 'Retrieval Cradle', solid=[0.85, 0.95, 0.75], slots=[[0, 0.9, 0.45]], light=G.LAMP((0, -0.45, 1.1), 0.4, 2.5, (1.0, 0.85, 0.45)))


# ---------------------------------------------------------------- items (centred on their origin, small)
def ITEM(m):
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def item_cookie():
    m = Mesh('aa_item_cookie')
    m.cyl(0.14, 0.04, mat='aa_coffee', seg=16)
    m.box((0.32, 0.31, 0.012), at=(0, 0, 0.026), rot=(0, 0, 12), mat='aa_glass')
    return ITEM(m)


def item_crowbar():
    m = Mesh('aa_item_crowbar')
    m.tube([(-0.35, 0, 0), (0.3, 0, 0), (0.38, 0, 0.06), (0.36, 0, 0.12)], 0.02, mat='aa_red', seg=6)
    return ITEM(m)


def item_chip(name, mat):
    def build():
        m = Mesh(name)
        m.cyl(0.1, 0.02, mat=mat, seg=12)
        m.ring(0.1, 0.01, mat='aa_brass', seg=16, tseg=3)
        return ITEM(m)
    return build


def item_lens():
    m = Mesh('aa_item_lens')
    m.ring(0.1, 0.025, rot=(90, 0, 0), mat='aa_steel', seg=16, tseg=4)
    m.cyl(0.09, 0.01, rot=(90, 0, 0), mat='aa_cyan', seg=16)
    m.box((0.04, 0.04, 0.12), at=(0, 0, -0.14), mat='aa_dark')
    return ITEM(m)


def item_spool():
    m = Mesh('aa_item_spool')
    m.cyl(0.12, 0.16, rot=(90, 0, 0), mat='aa_rust', seg=14)
    m.cyl(0.09, 0.18, rot=(90, 0, 0), mat='aa_hot', seg=14)
    return ITEM(m)


def item_coffee():
    m = Mesh('aa_item_coffee')
    m.cyl(0.07, 0.16, mat='aa_cream', seg=12, r2=0.06)
    m.cyl(0.072, 0.03, at=(0, 0, 0.09), mat='aa_coffee', seg=12)
    return ITEM(m)


def item_media():
    m = Mesh('aa_item_media')
    m.box((0.24, 0.16, 0.04), mat='aa_purple', bevel=0.01)
    m.box((0.14, 0.005, 0.03), at=(0, -0.08, 0), mat='aa_violet')
    return ITEM(m)


def item_void():
    m = Mesh('aa_item_void')
    m.ball(0.12, mat='aa_glass', seg=14)
    m.ball(0.03, mat='aa_black', seg=8)
    return ITEM(m)


def item_archive(name, mat):
    def build():
        m = Mesh(name)
        m.box((0.28, 0.2, 0.05), mat='hull_dark', bevel=0.01)
        m.box((0.2, 0.005, 0.03), at=(0, -0.1, 0), mat=mat)
        return ITEM(m)
    return build


def item_governor():
    m = Mesh('aa_item_governor')
    m.box((0.24, 0.2, 0.16), mat='aa_hazard', bevel=0.02)
    m.cyl(0.06, 0.06, at=(0, 0, 0.1), mat='aa_dark', seg=10)
    return ITEM(m)


def item_lbs():
    """Little Buddy: a small warm crystal in its carrier, a handle on top."""
    m = Mesh('aa_item_lbs')
    m.box((0.22, 0.22, 0.26), mat='trim', bevel=0.02)
    facets(m, 0.07, 0.24, (0, 0, 0.02), 'ai_lbs', 6)
    m.box((0.24, 0.005, 0.18), at=(0, -0.112, 0), mat='aa_glass')
    m.ring(0.07, 0.012, at=(0, 0, 0.16), rot=(90, 0, 0), mat='chrome', seg=12, tseg=3)
    return ITEM(m)


PROPS = {'aa_emitter': emitter, 'aa_isolator': isolator, 'aa_cradle': cradle,
         'aa_item_cookie': item_cookie, 'aa_item_crowbar': item_crowbar, 'aa_item_token': item_chip('aa_item_token', 'aa_cyan'),
         'aa_item_lens': item_lens, 'aa_item_spool': item_spool, 'aa_item_coffee': item_coffee, 'aa_item_media': item_media,
         'aa_item_void': item_void, 'aa_item_archive': item_archive('aa_item_archive', 'ai_adm'),
         'aa_item_publicity': item_archive('aa_item_publicity', 'ai_cin'), 'aa_item_governor': item_governor,
         'aa_item_lbs': item_lbs, 'aa_item_credential': item_chip('aa_item_credential', 'aa_amber')}
for _k in INMATES:
    PROPS['aa_crystal_' + _k] = crystal(_k)


# The Drowned kit's furniture, renamed for what it is here, its lamps the interment floor's cold cyan, not green.
CYAN = [0.39, 0.73, 1.0]
RENAME = {'ai_console': 'Containment Work Station', 'ai_bench': 'Technician Bench', 'ai_tank': 'Coolant Cylinder',
          'ai_pump': 'Coolant Pump', 'ai_rack': 'Containment Rack', 'ai_cart': 'Tool Trolley', 'ai_arm': 'Service Arm'}


def renamed(build, name):
    """The piece `build` makes, under `name`, any lamp it has cyan."""
    def again():
        piece = build()
        piece['meta']['name'] = name
        if 'light' in piece['meta']:
            piece['meta']['light'] = dict(piece['meta']['light'], color=CYAN)
        return piece
    return again


def kit():
    """The whole Asylum kit: part one's pieces and materials, the interment tiles, part two's pieces."""
    import kits_asylum
    tiles = interment_tiles()
    mats = dict(INTERMENT, **ASY_MATS, **CRYSTAL_MATS)
    props = dict(kits_asylum.PROPS, **PROPS)
    props.update(tiles['props'])                       # the Drowned kit's hatch, console, racks, in these colours
    for pid, name in RENAME.items():
        props[pid] = renamed(props[pid], name)
    for tid, meta in tiles['meta'].items():            # the wall tanks' glow too
        if 'light' in meta:
            meta['light'] = dict(meta['light'], color=CYAN)
    return dict(mats=mats, tiles=tiles['tiles'], props=props, meta=tiles['meta'])


KITS = {'asylum': kit()}
