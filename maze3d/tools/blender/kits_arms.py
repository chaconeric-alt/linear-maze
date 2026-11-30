"""The Arms kit: the books' weapons and armour by level (HaveNot Vols. 1 and 3; the grandeur design's step 7: "the
character finds better armour and weapons and becomes able to fight more powerful monsters"). The high-tech kit uses
it, so every kit has it.

Weapons are held: the barrel points at -Y, the origin is at the grip, and "muzzle" is where shots leave.
  - L2: the Sharkha 15-gauge combat shotgun; the Varja Class-S energy pistol.
  - L3: the BlackCat Gauss rifle (a drum cell, a rail with running lights); the .41 Desert Raptor (a chrome hand cannon).
  - L4: the Aftermath rail pistol (twin rails, coils); the Polonium laser carbine (a green-glowing cell).
  - L5: the pulse cannon (a violet coil barrel); the Wasteland hand-cannon (one shot, loaded down the muzzle).
Armour is an item, a torso on its own middle, a little under the size it is worn:
  - L1 mesh armour; L2 the hard jacket; L3 smart mesh; L4 Lambda Confederacy battle dress; L5 the assault shell.
Their shapes come from fixed numbers, so a rebuild makes the same model."""
import math
from mz import Mesh
import palette

MATS = {k: palette.MATERIALS[k] for k in ('hull', 'hull_dark', 'trim', 'accent', 'accent2', 'hazard', 'rubber', 'copper',
                                          'gold', 'chrome', 'glass', 'screen', 'glow_cyan', 'glow_amber', 'glow_red',
                                          'glow_green', 'glow_violet', 'canvas', 'webbing', 'brass')}
MATS.update({
    'ar_camo':    dict(color=(0.30, 0.32, 0.20), metal=0.0, rough=0.8, shader='worn', grime=0.5),
    'ar_gloss':   dict(color=(0.02, 0.02, 0.025), metal=0.3, rough=0.15),
    'ar_blued':   dict(color=(0.10, 0.13, 0.20), metal=0.9, rough=0.3, shader='worn', grime=0.35),
    'ar_mesh':    dict(color=(0.26, 0.28, 0.30), metal=0.2, rough=0.75, shader='worn', grime=0.4),
    'ar_leather': dict(color=(0.24, 0.13, 0.07), metal=0.0, rough=0.7, shader='worn', grime=0.45),
    'ar_carbon':  dict(color=(0.05, 0.05, 0.055), metal=0.4, rough=0.35),
    'ar_olive':   dict(color=(0.22, 0.25, 0.14), metal=0.1, rough=0.7, shader='worn', grime=0.5),
})


def _grip(m, y=0.03, rake=-14, mat='rubber'):
    m.box((0.046, 0.1, 0.16), at=(0, y, -0.07), rot=(rake, 0, 0), mat=mat, bevel=0.012)


def _stock(m, y=0.24, mat='rubber'):
    m.box((0.07, 0.28, 0.1), at=(0, y, -0.005), rot=(-8, 0, 0), mat=mat, bevel=0.02)


def _weapon(m, muzzle):
    return dict(objects=[m.to_object()], meta=dict(type='weapon', muzzle=muzzle))


# ---------------------------------------------------------------- weapons
def w_sharkha():
    """L2: a combat shotgun with a free-floating blued barrel, a pump, and a camo synthetic stock."""
    m = Mesh('sharkha')
    _grip(m, 0.05, -18, 'ar_camo')
    m.box((0.07, 0.34, 0.09), at=(0, -0.07, 0.03), mat='ar_blued', bevel=0.012)
    m.cyl(0.026, 0.62, at=(0, -0.5, 0.055), rot=(90, 0, 0), mat='ar_blued', seg=12)
    m.cyl(0.022, 0.5, at=(0, -0.46, 0.005), rot=(90, 0, 0), mat='trim', seg=10)           # the magazine tube
    m.box((0.08, 0.16, 0.07), at=(0, -0.42, 0.0), mat='ar_camo', bevel=0.015)            # the pump
    _stock(m, 0.21, 'ar_camo')
    m.box((0.012, 0.03, 0.025), at=(0, -0.8, 0.09), mat='glow_amber')                    # the bead sight
    return _weapon(m, (0, -0.82, 0.055))


def w_varja():
    """L2: a Kinetic-Kill soliton projector: shiny black composite, red charge lights down its side, a wide bore with
    chrome containment tracks."""
    m = Mesh('varja')
    _grip(m, 0.02, -12, 'ar_gloss')
    m.box((0.06, 0.32, 0.085), at=(0, -0.1, 0.035), mat='ar_gloss', bevel=0.02)
    m.cyl(0.032, 0.1, at=(0, -0.3, 0.035), rot=(90, 0, 0), mat='chrome', seg=12)
    m.cyl(0.024, 0.11, at=(0, -0.3, 0.035), rot=(90, 0, 0), mat='glow_red', seg=12, caps=False)
    for i in range(5):
        m.box((0.064, 0.02, 0.012), at=(0, -0.02 - i * 0.045, 0.06), mat='glow_red')
    for s in (-1, 1):
        m.box((0.006, 0.26, 0.012), at=(s * 0.032, -0.12, 0.012), mat='chrome')
    return _weapon(m, (0, -0.37, 0.035))


def w_gauss():
    """L3: the BlackCat Gauss rifle: a heavy monobloc steel frame, a gauss rail on top with running lights, a drum
    power cell under it, a rebuilt stock."""
    m = Mesh('gauss')
    _grip(m, 0.05, -18)
    m.box((0.08, 0.46, 0.11), at=(0, -0.12, 0.035), mat='hull_dark', bevel=0.015)
    m.box((0.05, 0.6, 0.03), at=(0, -0.3, 0.105), mat='trim', bevel=0.006)              # the rail
    for i in range(6):
        m.box((0.054, 0.025, 0.012), at=(0, -0.08 - i * 0.09, 0.124), mat='glow_cyan')
    m.cyl(0.075, 0.08, at=(0, -0.12, -0.06), rot=(0, 90, 0), mat='accent', seg=18)      # the drum cell
    m.cyl(0.03, 0.12, at=(0, -0.66, 0.05), rot=(90, 0, 0), mat='hull_dark', seg=10)
    _stock(m, 0.24, 'hull_dark')
    m.box((0.03, 0.06, 0.03), at=(0.045, -0.02, 0.07), mat='hazard')                     # the warning glyphs
    return _weapon(m, (0, -0.72, 0.05))


def w_raptor():
    """L3: the .41 Desert Raptor: a large-frame handgun, thick-bodied, chrome with engraving and pearl grips."""
    m = Mesh('raptor')
    m.box((0.05, 0.11, 0.17), at=(0, 0.02, -0.075), rot=(-12, 0, 0), mat='hull', bevel=0.014)    # pearl grips
    m.box((0.066, 0.34, 0.095), at=(0, -0.1, 0.035), mat='chrome', bevel=0.014)
    m.box((0.07, 0.24, 0.03), at=(0, -0.12, 0.09), mat='trim', bevel=0.006)              # the mounting rail
    m.cyl(0.024, 0.1, at=(0, -0.3, 0.035), rot=(90, 0, 0), mat='chrome', seg=10)
    for i in range(3):
        m.box((0.068, 0.012, 0.05), at=(0, -0.04 - i * 0.06, 0.035), mat='gold')         # the engraving
    m.tube([(0, -0.05, -0.01), (0, -0.1, -0.04), (0, -0.14, -0.01)], 0.007, mat='trim', seg=5)
    return _weapon(m, (0, -0.37, 0.035))


def w_rail():
    """L4: the Aftermath rail pistol: twin rails with coils between them, a five-round block, a serious armourer's
    rebuild."""
    m = Mesh('rail')
    _grip(m, 0.02, -12)
    m.box((0.07, 0.2, 0.09), at=(0, -0.02, 0.03), mat='hull_dark', bevel=0.014)
    for s in (-1, 1):
        m.box((0.016, 0.42, 0.05), at=(s * 0.026, -0.27, 0.04), mat='trim', bevel=0.004)
    for i in range(5):
        m.ring(0.04, 0.008, at=(0, -0.14 - i * 0.065, 0.04), rot=(90, 0, 0), mat='copper', seg=12, tseg=5)
    m.box((0.02, 0.4, 0.012), at=(0, -0.27, 0.04), mat='glow_cyan')
    m.box((0.05, 0.08, 0.06), at=(0, 0.06, 0.05), mat='accent2', bevel=0.01)             # the five-round block
    return _weapon(m, (0, -0.5, 0.04))


def w_polonium():
    """L4: the polonium laser carbine: a salvage job, a long las-tube in a white shell, the rare polonium cell glowing
    green in its well."""
    m = Mesh('polonium')
    _grip(m, 0.05, -18)
    m.box((0.075, 0.5, 0.1), at=(0, -0.15, 0.035), mat='hull', bevel=0.025)
    m.cyl(0.03, 0.3, at=(0, -0.52, 0.04), rot=(90, 0, 0), mat='trim', seg=12)
    m.cyl(0.018, 0.04, at=(0, -0.68, 0.04), rot=(90, 0, 0), mat='glow_red', seg=10)
    m.cyl(0.035, 0.12, at=(0, -0.08, -0.04), mat='glass', seg=12, caps=False)            # the cell's window
    m.cyl(0.026, 0.11, at=(0, -0.08, -0.04), mat='glow_green', seg=12)
    _stock(m, 0.24, 'hull')
    m.box((0.08, 0.06, 0.05), at=(0, -0.3, 0.1), mat='screen')
    return _weapon(m, (0, -0.7, 0.04))


def w_pulse():
    """L5: the pulse cannon: heavy, carried low, a barrel wound with a coil that glows violet; a quarter of its bolts
    are said to explode."""
    m = Mesh('pulse')
    _grip(m, 0.06, -18)
    m.box((0.1, 0.5, 0.13), at=(0, -0.12, 0.04), mat='hull_dark', bevel=0.025)
    m.cyl(0.05, 0.42, at=(0, -0.52, 0.05), rot=(90, 0, 0), mat='trim', seg=14)
    for i in range(7):
        m.ring(0.058, 0.01, at=(0, -0.36 - i * 0.05, 0.05), rot=(90, 0, 0), mat='glow_violet', seg=14, tseg=5)
    m.box((0.12, 0.14, 0.09), at=(0, 0.02, -0.04), mat='accent', bevel=0.015)            # the power pack
    m.box((0.04, 0.12, 0.04), at=(0, -0.16, 0.13), mat='hazard')
    _stock(m, 0.27, 'hull_dark')
    return _weapon(m, (0, -0.76, 0.05))


def w_handcannon():
    """L5: the Wasteland hand-cannon: a raider captain's muzzle-loader, one power cell dropped down the barrel per
    shot; a brass-bound bore as wide as a fist."""
    m = Mesh('handcannon')
    m.box((0.055, 0.12, 0.17), at=(0, 0.03, -0.075), rot=(-14, 0, 0), mat='ar_leather', bevel=0.014)
    m.box((0.08, 0.22, 0.11), at=(0, -0.04, 0.04), mat='hull_dark', bevel=0.015)
    m.cyl(0.06, 0.4, at=(0, -0.33, 0.06), rot=(90, 0, 0), mat='ar_blued', seg=16, r2=0.05)
    for y in (-0.18, -0.36, -0.52):
        m.ring(0.062, 0.012, at=(0, y, 0.06), rot=(90, 0, 0), mat='brass', seg=16, tseg=6)
    m.cyl(0.038, 0.02, at=(0, -0.54, 0.06), rot=(90, 0, 0), mat='rubber', seg=14)        # the dark bore
    m.box((0.02, 0.05, 0.03), at=(0, -0.08, 0.11), mat='glow_amber')
    return _weapon(m, (0, -0.56, 0.06))


# ---------------------------------------------------------------- armour (items)
def _torso(m, body, plate=None, glow=None, w=0.4, h=0.48, d=0.2):
    """A torso of armour standing on its own middle: the body, shoulder pieces, and plates over the chest."""
    m.box((w, d, h), mat=body, bevel=0.05)
    for s in (-1, 1):
        m.box((0.13, d * 0.95, 0.12), at=(s * (w / 2 - 0.02), 0, h / 2 - 0.02), rot=(0, s * 12, 0), mat=plate or body, bevel=0.03)
    if plate:
        m.box((w * 0.7, 0.04, h * 0.42), at=(0, -d / 2 - 0.01, 0.06), mat=plate, bevel=0.02)
    if glow:
        m.box((w * 0.3, 0.02, 0.03), at=(0, -d / 2 - 0.035, 0.18), mat=glow)


def _item(m):
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def a_mesh():
    """L1: mesh armour, shock-absorbing and puncture-resistant: a grey weave with stitched seams."""
    m = Mesh('armor_mesh')
    _torso(m, 'ar_mesh', w=0.38)
    for i in range(4):
        m.box((0.36, 0.012, 0.008), at=(0, -0.104, -0.15 + i * 0.1), mat='webbing')
    return _item(m)


def a_jacket():
    """L2: the hard jacket: a rugged jacket with flexible smart plates in rows."""
    m = Mesh('armor_jacket')
    _torso(m, 'ar_leather')
    for r in range(3):
        for c in (-1, 1):
            m.box((0.12, 0.03, 0.08), at=(c * 0.08, -0.11, 0.12 - r * 0.11), mat='hull_dark', bevel=0.01)
    m.box((0.02, 0.022, 0.42), at=(0, -0.105, 0), mat='trim')                             # the zip
    return _item(m)


def a_smartmesh():
    """L3: smart mesh: a high-tech weave with liquid plates that move to meet a hit; a cyan sheen."""
    m = Mesh('armor_smartmesh')
    _torso(m, 'ar_mesh', plate='accent2', glow='glow_cyan')
    for s in (-1, 1):
        m.box((0.05, 0.03, 0.32), at=(s * 0.16, -0.105, -0.04), mat='accent2', bevel=0.01)
    return _item(m)


def a_battledress():
    """L4: Lambda Confederacy battle dress: a water-resistant combat uniform under armour plates, olive."""
    m = Mesh('armor_battledress')
    _torso(m, 'ar_olive', plate='hull_dark', w=0.42, h=0.5)
    for s in (-1, 1):
        m.box((0.1, 0.06, 0.1), at=(s * 0.13, -0.13, -0.16), mat='canvas', bevel=0.015)    # pouches
    m.box((0.08, 0.02, 0.05), at=(0, -0.13, 0.2), mat='hazard')                             # the insignia
    return _item(m)


def a_assault():
    """L5: the assault shell: molecularly reinforced carbon plates over a smart-liquid undercoat; black with orange."""
    m = Mesh('armor_assault')
    _torso(m, 'ar_carbon', plate='ar_carbon', glow='glow_amber', w=0.46, h=0.52, d=0.24)
    for s in (-1, 1):
        m.box((0.16, 0.2, 0.18), at=(s * 0.24, 0, 0.17), rot=(0, s * 20, 0), mat='ar_carbon', bevel=0.04)
        m.box((0.03, 0.03, 0.3), at=(s * 0.12, -0.135, -0.03), mat='accent')
    m.box((0.3, 0.05, 0.08), at=(0, -0.13, -0.2), mat='hull_dark', bevel=0.02)
    return _item(m)


PROPS = {'weapon_sharkha': w_sharkha, 'weapon_varja': w_varja, 'weapon_gauss': w_gauss, 'weapon_raptor': w_raptor,
         'weapon_rail': w_rail, 'weapon_polonium': w_polonium, 'weapon_pulse': w_pulse, 'weapon_handcannon': w_handcannon,
         'item_armor_mesh': a_mesh, 'item_armor_jacket': a_jacket, 'item_armor_smartmesh': a_smartmesh,
         'item_armor_battledress': a_battledress, 'item_armor_assault': a_assault}

KITS = {'arms': dict(mats=MATS, tiles={}, meta={}, props=PROPS)}
