"""kits_robotorium_kiosk.py - the Robotorium's mall kiosk, from Eric's drawing (7 Dec: "a mall kiosk ... to replace the
current hot dog stand"), and the Volt Cola can it sells. Part of the Robotorium kit (kits_robotorium.py's PROPS).

The kiosk: a cream cabinet with rounded edges and teal pinstripes; a top bar over a recess where a red console leans
back, its green CRT on the left, a little readout and lit buttons on the right; a sloping keypad ledge with a joystick;
vents on the right post, a grille on the left side; below, side doors, an advert panel and the vending tray. Three
places on it take a picture from the level's entry (its meta's "pictures", SPEC 2.3): the top bar's face ("top"), the
advert panel ("base") and the CRT ("screen"); without one, each shows the model's own blank. Its screen, lamps and lit
pictures go dark without the level's power ("dark").

A piece stands on the floor (z = 0) centred on its cell and faces -Y; its back is at +Y.
"""
from mathutils import Vector
from mz import Mesh, T, R
import kits_grand as G
from kits_curios2 import ITEM

P, LAMP = G.P, G.LAMP
TILT = 10.0                       # the console leans back this far (degrees)
CONSOLE = T(0, 0.2, 1.42) @ R(-TILT, 0, 0)      # the console's own frame: its face at local y = -0.08
LEDGE = 19.6                      # the keypad ledge's slope (degrees)
KEYS = T(0, -0.16, 1.1) @ R(LEDGE, 0, 0)        # the ledge's top face, at local z = 0


def _at(M, p):
    return tuple(round(c, 4) for c in (M @ Vector(p)))


def mall_kiosk():
    m = Mesh('rt_mall_kiosk')
    _body(m)
    _console(m)
    _keypad(m)
    _cabinet(m)
    pictures = {
        'top': dict(at=(0, -0.53, 2.02), size=(1.16, 0.2), tilt=0, glow=0.9),
        'base': dict(at=(0, -0.43, 0.665), size=(0.76, 0.38), tilt=0, glow=0.75),
        'screen': dict(at=_at(CONSOLE, (-0.12, -0.104, 0.06)), size=(0.42, 0.315), tilt=-TILT, glow=1.0),
    }
    return P(m, 'Mall Kiosk', (1.3, 2.2, 0.9), light=LAMP((0, -0.75, 1.45), 0.35, 2.8, (0.45, 1.0, 0.85)),
             pictures=pictures, dark=['screen', 'glow_amber', 'glow_red', 'picture_lit'])


def _body(m):
    """The shell: the left side, the right post with its vents, the back of the recess, the top bar."""
    m.box((0.12, 0.9, 2.0), at=(-0.59, 0, 1.0), mat='rt_cream', bevel=0.05)          # the left side, front to back
    m.box((0.15, 0.9, 2.0), at=(0.575, 0, 1.0), mat='rt_cream', bevel=0.05)         # the right post
    m.box((1.06, 0.12, 0.96), at=(0, 0.39, 1.4), mat='rt_cream')                     # the back of the recess
    m.box((1.36, 0.98, 0.3), at=(0, -0.03, 2.02), mat='rt_cream', bevel=0.07)        # the top bar
    m.box((1.2, 0.01, 0.24), at=(0, -0.522, 2.02), mat='rt_teal')                    # its frame, round the picture
    m.box((1.0, 0.04, 0.02), at=(0, -0.42, 1.86), mat='glow_amber')                  # a strip lamp under its lip
    for z in (2.155, 1.885):                                                         # pinstripes along its face
        m.box((1.28, 0.012, 0.01), at=(0, -0.522, z), mat='rt_teal')
    for x in (-0.66, 0.66):                                                          # and down its ends
        m.box((0.012, 0.86, 0.01), at=(x, -0.03, 2.1), mat='rt_teal')
    for z in (1.6, 1.16):                                                            # the right post's vents
        m.box((0.11, 0.02, 0.15), at=(0.575, -0.452, z), mat='hull_dark')
        for k in range(4):
            m.box((0.1, 0.02, 0.012), at=(0.575, -0.462, z - 0.05 + k * 0.033), mat='rt_cream')
    m.box((0.02, 0.14, 0.32), at=(-0.652, 0.12, 1.45), mat='hull_dark')              # the grille on the left side
    for k in range(6):
        m.box((0.02, 0.012, 0.3), at=(-0.66, 0.06 + k * 0.024, 1.45), mat='rt_cream')


def _console(m):
    """The red console leaning back in the recess: the CRT in its bezel, the readout, the lit buttons."""
    m.push(CONSOLE)
    m.box((0.96, 0.16, 0.66), at=(0, 0, 0), mat='rt_red', bevel=0.03)
    m.box((0.5, 0.02, 0.39), at=(-0.12, -0.085, 0.06), mat='hull_dark', bevel=0.01)  # the bezel
    m.box((0.43, 0.01, 0.325), at=(-0.12, -0.096, 0.06), mat='screen')               # the CRT, when nothing is on it
    m.box((0.1, 0.012, 0.17), at=(0.25, -0.088, 0.13), mat='trim')                   # the little readout
    m.box((0.08, 0.008, 0.1), at=(0.25, -0.095, 0.15), mat='glow_cyan')
    for (x, z, mat) in ((0.22, -0.04, 'glow_amber'), (0.3, -0.04, 'glow_red'), (0.22, -0.12, 'glow_amber'),
                        (0.3, -0.12, 'rt_yellow')):
        m.box((0.05, 0.02, 0.05), at=(x, -0.09, z), mat=mat, bevel=0.008)
    m.pop()
    for x in (-0.5, 0.5):                                                            # its red cheeks
        m.box((0.05, 0.56, 0.9), at=(x, 0.06, 1.38), mat='rt_red', bevel=0.02)


def _keypad(m):
    """The ledge sloping down to the front, its keys, the joystick and a red lamp."""
    m.prism([(-0.44, 0.92), (0.14, 0.92), (0.14, 1.2), (-0.44, 1.0)], 0.96, at=(-0.48, 0, 0), rot=(90, 0, 90),
            mat='rt_red', bevel=0.015)
    m.push(KEYS)
    for r in range(4):                                                               # the number keys
        for c in range(3):
            m.box((0.05, 0.04, 0.02), at=(-0.1 + c * 0.065, 0.09 - r * 0.055, 0.012), mat='rt_cream', bevel=0.006)
    for r in range(2):                                                               # the big keys
        for c in range(2):
            m.box((0.08, 0.06, 0.022), at=(-0.36 + c * 0.1, 0.06 - r * 0.08, 0.013), mat='rt_cream', bevel=0.008)
    m.cyl(0.04, 0.02, at=(0.24, 0.0, 0.01), mat='hull_dark', seg=12)               # the joystick
    m.cyl(0.01, 0.12, at=(0.24, 0.0, 0.07), mat='chrome', seg=8)
    m.ball(0.026, at=(0.24, 0.0, 0.14), mat='rt_cream', seg=10)
    m.cyl(0.022, 0.016, at=(0.36, 0.05, 0.008), mat='glow_red', seg=10)
    m.cyl(0.014, 0.012, at=(0.17, 0.08, 0.006), mat='glow_amber', seg=8)
    m.pop()


def _cabinet(m):
    """The cabinet under it all: side doors with their handles, the advert panel in its frame, the vending tray."""
    m.box((1.26, 0.86, 0.92), at=(0, 0.02, 0.46), mat='rt_cream', bevel=0.04)     # (inside the sides: no faces shared)
    m.box((1.06, 0.012, 0.012), at=(0, -0.416, 0.905), mat='rt_teal')               # the waist pinstripe
    m.box((0.81, 0.012, 0.43), at=(0, -0.418, 0.665), mat='rt_teal')                # the advert's frame
    m.box((0.77, 0.01, 0.39), at=(0, -0.423, 0.665), mat='trim')                     # its blank, when nothing is on it
    for x in (-0.43, 0.43):                                                          # the side doors' seams
        m.box((0.008, 0.008, 0.84), at=(x, -0.414, 0.46), mat='hull_dark')
    for x in (-0.49, 0.49):
        m.box((0.022, 0.03, 0.13), at=(x, -0.428, 0.56), mat='chrome', bevel=0.006)
    m.box((0.12, 0.012, 0.04), at=(0.52, -0.416, 0.12), mat='rt_teal')              # the maker's badge
    m.box((0.56, 0.03, 0.26), at=(0, -0.41, 0.23), mat='rubber', bevel=0.02)        # the tray's mouth
    m.box((0.5, 0.03, 0.2), at=(0, -0.4, 0.23), mat='hull_dark')
    m.box((0.46, 0.14, 0.02), at=(0, -0.45, 0.13), mat='chrome')                     # the tray
    m.box((0.46, 0.015, 0.04), at=(0, -0.515, 0.15), mat='chrome')


def can():
    """A can of Volt Cola: hot pink, a cyan band, a ring pull (an item: centred on its own middle)."""
    m = Mesh('rt_volt_cola')
    m.cyl(0.04, 0.12, at=(0, 0, 0), mat='rt_pink', seg=14)
    m.cyl(0.0405, 0.035, at=(0, 0, 0.0), mat='glow_cyan', seg=14)
    m.cyl(0.033, 0.01, at=(0, 0, 0.064), mat='chrome', seg=14)
    m.box((0.025, 0.012, 0.004), at=(0.01, 0, 0.07), mat='chrome')
    return ITEM(m)
