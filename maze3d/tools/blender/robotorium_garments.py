"""robotorium_garments.py - the clothes on the Robotorium's clothing fixtures (Eric, 9 Dec: "collateral for clothing
stores -- display racks with hanging, high-end clothing for that environment"; kits_robotorium_apparel.py). The High
Fashion Monoids' wardrobe as stock: evening gowns, cocktail dresses, long coats with fur collars, belted trenches,
cropped puffers, capes, each on its hanger.

A garment hangs from its hanger's hook at (0, 0, 0), its shoulders HOOK below, its front looking -Y and its width
along X. Its body is a lathe flattened front to back (a dress's bodice, waist and flaring skirt; a coat's straight
fall), its sleeves tubes, its trim (a collar, a belt, a sash, a row of buttons) a second colour. Colours are the goods'
swatches (robotorium_retail_parts.g), so a shop's colour scheme dresses its stock too. About 300 triangles each.
"""
import math
from mz import T, R, S
from robotorium_retail_parts import g

HOOK = 0.12                      # from the hook down to the shoulders
FLAT = 0.5                       # how much of its width a garment keeps front to back (a skirt keeps more)


def hanger(m, w=0.42, mat='chrome'):
    """The hanger: its hook and the bar its shoulders sit on."""
    m.cyl(0.006, 0.06, at=(0, 0, -0.03), mat=mat, seg=6)
    m.tube([(-w / 2, 0, -HOOK), (0, 0, -0.07), (w / 2, 0, -HOOK)], 0.008, mat=mat, seg=5)


def _body(m, profile, mat, flat=FLAT, seg=12):
    """A garment's body: a profile [(radius, z), ...] from its hem up to its neck, spun and flattened."""
    m.push(S(1, flat, 1))
    m.lathe(profile, mat=mat, seg=seg)
    m.pop()


def _sleeves(m, length, mat, width=0.21, r=0.05):
    for s in (-1, 1):
        m.tube([(s * width, 0, -HOOK - 0.04), (s * (width + 0.03), 0, -HOOK - length)], lambda t: r * (1 - 0.15 * t),
               mat=mat, seg=6)


def gown(m, c1, c2, length=1.42):
    """An evening gown: a fitted bodice on thin straps, a sash at the waist, the skirt flaring to the floor."""
    z = -HOOK
    _body(m, [(0.0, z - length - 0.01), (0.34, z - length), (0.2, z - 0.9), (0.15, z - 0.58), (0.11, z - 0.4),
              (0.14, z - 0.22), (0.13, z - 0.05), (0.0, z - 0.04)], g(c1), flat=0.6)
    m.push(S(1, 0.6 * 1.05, 1))
    m.cyl(0.118, 0.05, at=(0, 0, z - 0.4), mat=g(c2), seg=12)
    m.pop()
    for s in (-1, 1):
        m.box((0.015, 0.012, 0.07), at=(s * 0.09, 0, z - 0.01), mat=g(c2))


def dress(m, c1, c2, length=0.95):
    """A cocktail dress: the same, to the knee, a band at the hem."""
    z = -HOOK
    _body(m, [(0.0, z - length - 0.01), (0.25, z - length), (0.24, z - length + 0.06), (0.16, z - 0.6),
              (0.11, z - 0.38), (0.14, z - 0.2), (0.15, z - 0.04), (0.0, z - 0.03)], g(c1), flat=0.56)
    m.push(S(1, 0.56 * 1.03, 1))
    m.cyl(0.25, 0.05, at=(0, 0, z - length + 0.035), mat=g(c2), seg=12)
    m.pop()


def coat(m, c1, c2, length=1.05, collar=True, belt=False):
    """A coat: shoulders, a straight fall a little wider at the hem, sleeves, its collar (fur, in the second colour)
    and a row of buttons; a trench is belted."""
    z = -HOOK
    _body(m, [(0.0, z - length - 0.01), (0.25, z - length), (0.21, z - 0.55), (0.22, z - 0.2), (0.21, z - 0.03),
              (0.06, z + 0.01), (0.0, z + 0.015)], g(c1))
    _sleeves(m, length * 0.62, g(c1))
    if collar:
        m.push(S(1, FLAT * 1.25, 1))
        m.ring(0.1, 0.045, at=(0, 0, z - 0.02), mat=g(c2), seg=12, tseg=6)
        m.pop()
    if belt:
        m.push(S(1, FLAT * 1.08, 1))
        m.cyl(0.215, 0.05, at=(0, 0, z - 0.5), mat=g(c2), seg=12)
        m.pop()
        m.box((0.04, 0.012, 0.24), at=(0.08, -0.22 * FLAT - 0.012, z - 0.62), rot=(0, 12, 0), mat=g(c2))
    for k in range(3):
        m.box((0.022, 0.012, 0.022), at=(0, -0.215 * FLAT - 0.008, z - 0.2 - k * 0.17), mat='chrome')


def puffer(m, c1, c2, rows=4):
    """A cropped puffer: quilted rows, swelling, round sleeves, a high collar."""
    z = -HOOK
    prof = [(0.0, z - 0.62), (0.2, z - 0.61)]
    for k in range(rows):                                         # a swell for each quilted row, bottom up
        a = z - 0.6 + k * 0.14
        prof += [(0.245, a + 0.07), (0.205, a + 0.14)]
    prof += [(0.08, z + 0.03), (0.0, z + 0.035)]
    _body(m, prof, g(c1), flat=0.5)
    _sleeves(m, 0.5, g(c1), r=0.07)
    m.push(S(1, 0.55, 1))
    m.cyl(0.1, 0.09, at=(0, 0, z + 0.03), mat=g(c2), seg=12)
    m.pop()


def cape(m, c1, c2, length=0.95):
    """A cape: from a jewelled clasp at the throat, falling wide."""
    z = -HOOK
    _body(m, [(0.0, z - length - 0.01), (0.4, z - length), (0.24, z - 0.3), (0.12, z - 0.02), (0.0, z + 0.01)],
          g(c1), flat=0.5)
    m.ball(0.03, at=(0, -0.07, z - 0.05), mat=g(c2), seg=8)


KINDS = {'gown': gown, 'dress': dress, 'coat': coat, 'trench': lambda m, a, b: coat(m, a, b, collar=False, belt=True),
         'puffer': puffer, 'cape': cape}
LENGTH = {'gown': 1.55, 'dress': 1.08, 'coat': 1.18, 'trench': 1.18, 'puffer': 0.75, 'cape': 1.08}   # hook to hem


def hang(m, kind, at, c1, c2, turn=0.0, hanger_mat='chrome'):
    """A garment on its hanger, its hook at `at`, turned `turn` degrees about the up axis (90: side-on)."""
    m.push(T(*at) @ R(0, 0, turn))
    hanger(m, mat=hanger_mat)
    KINDS[kind](m, c1, c2)
    m.pop()


def outfit(rng, loud, dull):
    """A garment's two colours: mostly the shop's neutrals with its loud colours for trim, now and then the other way
    round (the season's colour)."""
    if rng.random() < 0.35:
        return rng.choice(loud), rng.choice(dull)
    return rng.choice(dull), rng.choice(loud + dull)
