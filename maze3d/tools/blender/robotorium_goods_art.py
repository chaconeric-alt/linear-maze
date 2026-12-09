"""robotorium_goods_art.py - paints kits/robotorium/art/rt_goods.png, the flat colours every piece of stock on the
Robotorium's shop fixtures is coloured from (robotorium_retail_parts.py; Eric, 9 Dec: "consider putting small, simple
items on shelves or in cabinets"), and each shop scheme's own, rt_goods_<scheme>.png (robotorium_schemes.py): the same
32 swatches in the same places, each moved into the brand's family (its loud colours for the loud ones, its neutrals
for the dull, its accent for the fixtures' pinstripe), so a gondola stocked once is stocked in every shop's colours.

    python3 tools/blender/robotorium_goods_art.py

A shelf of goods is hundreds of little boxes, cans and bottles in thirty colours. Each colour its own material would be
thirty draws a fixture; instead each is a swatch here (mz.ATLAS), and all the goods on a fixture are one material,
`rt_goods`, their UVs on their colour's swatch. 32 px swatches, eight to a row, four rows. Fixed colours: the same file
every time."""
import colorsys
import os
from PIL import Image
import robotorium_schemes as SC

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'kits', 'robotorium', 'art', 'rt_goods.png'))
W, H, S = 256, 128, 32

# the colours of the goods: loud packaging, the mall's own cream and navy, metals and kraft for the dull stock
COLOURS = [
    ('pink', (240, 80, 160)), ('cyan', (60, 215, 235)), ('yellow', (250, 210, 40)), ('orange', (250, 130, 30)),
    ('red', (210, 40, 30)), ('lime', (150, 230, 60)), ('green', (40, 165, 80)), ('violet', (140, 80, 230)),
    ('purple', (90, 40, 140)), ('navy', (25, 35, 85)), ('blue', (50, 110, 230)), ('white', (240, 238, 230)),
    ('cream', (236, 224, 196)), ('grey', (150, 152, 158)), ('charcoal', (45, 46, 52)), ('black', (15, 15, 18)),
    ('silver', (195, 200, 208)), ('gold', (220, 170, 60)), ('copper', (190, 100, 50)), ('brown', (110, 70, 40)),
    ('kraft', (170, 130, 80)), ('mint', (150, 240, 200)), ('lilac', (200, 160, 240)), ('peach', (250, 180, 140)),
    ('coral', (250, 110, 100)), ('olive', (110, 120, 50)), ('sky', (130, 200, 250)), ('magenta', (220, 40, 200)),
    ('rust', (140, 60, 30)), ('sand', (210, 190, 140)), ('teal', (25, 140, 140)), ('hazard', (235, 175, 20)),
]

# which swatches the goods take as their loud colours and which as their neutrals (robotorium_retail_parts.stock);
# teal is neither: it is the fixtures' pinstripe, the scheme's accent
LOUD = ['pink', 'cyan', 'yellow', 'orange', 'red', 'lime', 'green', 'violet', 'blue', 'magenta', 'coral', 'mint', 'sky',
        'hazard', 'purple']
DULL = ['white', 'cream', 'grey', 'charcoal', 'black', 'silver', 'kraft', 'sand', 'navy', 'olive', 'brown', 'copper',
        'gold', 'lilac', 'peach', 'rust']


def swatch(name):
    """The middle of a colour's swatch, as (u, v)."""
    i = [n for n, _ in COLOURS].index(name)
    x, y = (i % 8) * S + S / 2, (i // 8) * S + S / 2
    return (x / W, 1 - y / H)


def _shade(rgb, k):
    """A colour a little lighter or darker (k: -1, 0, 1), so a brand's few colours still tell products apart."""
    h, l, s = colorsys.rgb_to_hls(*[c / 255.0 for c in rgb])
    l = min(0.92, max(0.06, l + 0.12 * k))
    return tuple(int(round(c * 255)) for c in colorsys.hls_to_rgb(h, l, s))


def _hex(h):
    return tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))


def scheme_colours(scheme):
    """The 32 swatches in a scheme's family: the n-th loud swatch its n-th loud colour (round again lighter, then
    darker), the dull ones its neutrals the same way, the pinstripe its accent."""
    S = SC.SCHEMES[scheme]
    out = []
    for name, rgb in COLOURS:
        for pool, names in ((S['loud'], LOUD), (S['dull'], DULL)):
            if name in names:
                i = names.index(name)
                rgb = _shade(_hex(pool[i % len(pool)]), (0, 1, -1)[(i // len(pool)) % 3])
        if name == 'teal':
            rgb = _hex(S['accent'])
        out.append((name, rgb))
    return out


def paint(colours, out):
    im = Image.new('RGB', (W, H), (0, 0, 0))
    for i, (_, rgb) in enumerate(colours):
        x, y = (i % 8) * S, (i // 8) * S
        im.paste(rgb, (x, y, x + S, y + S))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out)
    print('wrote', out)


if __name__ == '__main__':
    paint(COLOURS, OUT)
    for sc in SC.SCHEMES:
        paint(scheme_colours(sc), OUT.replace('rt_goods.png', 'rt_goods_%s.png' % sc))
