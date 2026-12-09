"""robotorium_scheme_cards.py - one sheet showing every shop colour scheme (tools/blender/robotorium_schemes.py) as a
card: its name and feel, the fixtures' colours (base, body, accent, metal, trim, the two lights), the goods' colours
(its loud ones and neutrals) and one of its headers and promotions. For choosing and talking about schemes; not used
by the game.

    python3 tools/pictures/robotorium_scheme_cards.py /tmp/schemes.png
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender'))
import robotorium_schemes as SC                                                 # noqa: E402
import robotorium_goods_art as GA                                               # noqa: E402
from vapor_kit import font                                                       # noqa: E402

PICS = os.path.normpath(os.path.join(HERE, '..', '..', 'games', 'havenot', 'pictures'))
CW, CH = 760, 330
ROLES = ('base', 'body', 'accent', 'metal', 'trim', 'light', 'light2')


def hx(c):
    c = c[0] if isinstance(c, tuple) else c
    return tuple(int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))


def card(key, S, shop, cat):
    im = Image.new('RGB', (CW, CH), (30, 30, 36))
    d = ImageDraw.Draw(im)
    d.text((16, 12), S['title'].upper(), font=font('wide', 30), fill=(240, 236, 226))
    d.text((18, 50), shop, font=font('pixel', 18), fill=(170, 170, 180))
    for i, role in enumerate(ROLES):
        x = 16 + i * 104
        d.rectangle([x, 80, x + 96, 140], fill=hx(S[role]), outline=(70, 70, 78))
        d.text((x + 2, 146), role, font=font('pixel', 15), fill=(200, 200, 210))
    for row, pool in enumerate(('loud', 'dull')):
        for i, c in enumerate(S[pool]):
            x, y = 16 + i * 52, 176 + row * 34
            d.rectangle([x, y, x + 46, y + 28], fill=hx(c), outline=(10, 10, 12))
        d.text((16 + 7 * 52 + 6, 182 + row * 34), 'goods, ' + pool, font=font('pixel', 15), fill=(200, 200, 210))
    sfx = '' if key == 'house' else '_' + key
    h = Image.open(os.path.join(PICS, 'rt_hdr_%s%s.png' % (cat, sfx))).convert('RGB').resize((468, 78))
    p = Image.open(os.path.join(PICS, 'rt_promo_sale%s.png' % sfx)).convert('RGB').resize((234, 78))
    im.paste(h, (16, 246))
    im.paste(p, (16 + 468 + 10, 246))
    return im


def main(out):
    shops = {'custodial': ('Custodial Supply Co.', 'cleaning'), 'everything': ('Everything Mart', 'snacks'),
             'couture': ('Chassis Couture', 'fashion'), 'fab': ('While-U-Wait Fabrication', 'print'),
             'coolant': ('Coolant Sticks & Tagger Guns', 'coolant'), 'boutique': ('Distressed Chassis Boutique', 'chassis'),
             'pawn': ('Cash 4 Cores', 'upgrades'), 'department': ('The Department Store', 'power')}
    col = dict(GA.COLOURS)
    house = dict(SC.HOUSE, loud=['#%02x%02x%02x' % col[n] for n in GA.LOUD[:7]],
                 dull=['#%02x%02x%02x' % col[n] for n in GA.DULL[:5]])
    schemes = dict(house=house, **SC.SCHEMES)
    shops['house'] = ('The house colours: every shop without a scheme', 'power')
    keys = list(schemes)
    sheet = Image.new('RGB', (2 * CW + 30, ((len(keys) + 1) // 2) * (CH + 10) + 10), (18, 18, 22))
    for i, k in enumerate(keys):
        shop, cat = shops.get(k, ('', 'power'))
        sheet.paste(card(k, schemes[k], shop, cat), (10 + (i % 2) * (CW + 10), 10 + (i // 2) * (CH + 10)))
    sheet.save(out)
    print('wrote', out, sheet.size)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/schemes.png')
