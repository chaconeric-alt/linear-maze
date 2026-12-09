"""robotorium_retail_headers.py - the shop fixtures' generic collateral (Eric, 9 Dec: "store layouts, plans and
collateral we should generate to make the various bays more interesting"): the pictures a placement puts on the
fixtures' headers (kits_robotorium_retail*.py), drawn with Pillow (vapor_kit.py) into games/havenot/pictures/:

    rt_hdr_<category>.png    1536 x 256 (6:1): a gondola's or wall bay's header: the category, a sign of it, a line
    rt_promo_<kind>.png       768 x 256 (3:1): an end unit's, a dump bin's, a checkout's crown
    rt_aisle_<n>.png          560 x 400: an aisle marker's number
    rt_bay_<layout>.png       560 x 400: the marker inside a test bay's door: its number and its layout

Navy enamel and the mall's teal pinstripe (the fixtures' own), a coloured tab for the category with its sign in it; the
promotions loud. And each shop scheme's own (tools/blender/robotorium_schemes.py, Eric, 9 Dec: "stores will have
different branding and colors"): every header, promotion and aisle number again in the scheme's base, accent and text
colours, its tabs and neon from its own colours, three quarters the size, `rt_hdr_<category>_<scheme>.png`,
`rt_promo_<kind>_<scheme>.png`, `rt_aisle_<n>_<scheme>.png`. Drawn from fixed numbers, so a rebuild draws the same
pictures.

    python3 tools/pictures/robotorium_retail_headers.py
"""
import math
import os
import sys

from PIL import Image, ImageDraw

from vapor_kit import font, fit, mix, neon, sparkle, PINK, CYAN, YELLOW, ORANGE, WHITE, MINT, PURPLE

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender'))
import robotorium_schemes as SC                                                 # (the shops' colour schemes)

OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'games', 'havenot', 'pictures'))
NAVY, NAVY_D, TEAL, CREAM = (22, 30, 74), (12, 16, 40), (30, 150, 150), (236, 224, 196)
HOUSE = dict(ground=NAVY, dark=NAVY_D, accent=TEAL, text=CREAM, tabs=None, neon=None)
SCHEME_SCALE = 0.75                                                             # a scheme's pictures: 3/4 the size

# category: (name, line, tab colour, sign)
CATEGORIES = {
    'power': ('POWER CELLS', 'STAY CHARGED. STAY VALUED.', YELLOW, 'cell'),
    'coolant': ('COOLANT & FLUIDS', 'RUN COLD. RUN LONG.', CYAN, 'drop'),
    'parts': ('SPARE PARTS', "YOU ARE ONLY AS GOOD AS YOUR PARTS", ORANGE, 'gear'),
    'chassis': ('CHASSIS CARE', 'POLISH. BUFF. IMPRESS.', PINK, 'spark'),
    'upgrades': ('UPGRADES', 'BE MORE THAN YOU WERE SHIPPED AS', MINT, 'chip'),
    'snacks': ('SNACK BYTES', 'FOR THE DISCERNING PROCESSOR', ORANGE, 'can'),
    'cleaning': ('CLEANING', 'CLEAN LIKE YOU MEAN IT', CYAN, 'spray'),
    'organic': ('ORGANIC SUPPLIES', 'DISCONTINUED. NO DEMAND.', (170, 170, 170), 'cross'),
    'print': ('PRINT ON DEMAND', 'ANYTHING. WHILE YOU WAIT.', PURPLE, 'nozzle'),
    'fashion': ('CHASSIS COUTURE', 'WEAR YOUR WORTH', PINK, 'hanger'),
    # the clothing stores' (Eric, 9 Dec: "collateral for clothing stores"; kits_robotorium_apparel.py)
    'evening': ('EVENING WEAR', 'ARRIVE. BE SEEN. POWER DOWN EARLY.', PINK, 'gown'),
    'outerwear': ('OUTERWEAR', 'WEATHERPROOF YOUR INVESTMENT', CYAN, 'coat'),
    'newseason': ('NEW SEASON', 'LAST SEASON IS SCRAP', YELLOW, 'star'),
    'accessories': ('ACCESSORIES', 'IT IS ALL IN THE FITTINGS', MINT, 'gem'),
}
PROMOS = {'sale': ('SALE', PINK, YELLOW), 'new': ('NEW!', CYAN, WHITE), 'checkout': ('SELF-CHECKOUT', MINT, WHITE),
          'deal': ('2 FOR 1', YELLOW, PINK), 'fitting': ('FITTING ROOM', PURPLE, WHITE)}


# ---------------------------------------------------------------------------------------------------- the signs
def sign(d, kind, cx, cy, s, c, hole=NAVY):
    """A category's sign, drawn in `c` on the tab, about s across."""
    w = max(3, int(s * 0.09))
    if kind == 'cell':
        d.rounded_rectangle([cx - s * 0.25, cy - s * 0.4, cx + s * 0.25, cy + s * 0.45], radius=s * 0.06, outline=c, width=w)
        d.rectangle([cx - s * 0.1, cy - s * 0.52, cx + s * 0.1, cy - s * 0.4], fill=c)
        d.polygon([(cx + s * 0.05, cy - s * 0.28), (cx - s * 0.12, cy + s * 0.05), (cx, cy + s * 0.05), (cx - s * 0.06, cy + s * 0.32),
                   (cx + s * 0.13, cy - s * 0.02), (cx + s * 0.02, cy - s * 0.02)], fill=c)
    elif kind == 'drop':
        d.polygon([(cx, cy - s * 0.5), (cx + s * 0.3, cy + s * 0.05), (cx - s * 0.3, cy + s * 0.05)], fill=c)
        d.ellipse([cx - s * 0.3, cy - s * 0.15, cx + s * 0.3, cy + s * 0.45], fill=c)
    elif kind == 'gear':
        for k in range(8):
            a = k * math.pi / 4
            d.line([(cx, cy), (cx + s * 0.46 * math.cos(a), cy + s * 0.46 * math.sin(a))], fill=c, width=int(s * 0.16))
        d.ellipse([cx - s * 0.34, cy - s * 0.34, cx + s * 0.34, cy + s * 0.34], fill=c)
        d.ellipse([cx - s * 0.13, cy - s * 0.13, cx + s * 0.13, cy + s * 0.13], fill=hole)
    elif kind == 'spark':
        sparkle(d._image, cx, cy, s * 0.48, c)
        sparkle(d._image, cx + s * 0.3, cy - s * 0.3, s * 0.18, c)
    elif kind == 'chip':
        d.rectangle([cx - s * 0.28, cy - s * 0.28, cx + s * 0.28, cy + s * 0.28], outline=c, width=w)
        for k in range(4):
            o = -s * 0.2 + k * s * 0.135
            for (a, b) in (((cx + o, cy - s * 0.28), (cx + o, cy - s * 0.45)), ((cx + o, cy + s * 0.28), (cx + o, cy + s * 0.45)),
                           ((cx - s * 0.28, cy + o), (cx - s * 0.45, cy + o)), ((cx + s * 0.28, cy + o), (cx + s * 0.45, cy + o))):
                d.line([a, b], fill=c, width=w)
    elif kind == 'can':
        d.rounded_rectangle([cx - s * 0.22, cy - s * 0.42, cx + s * 0.22, cy + s * 0.42], radius=s * 0.08, outline=c, width=w)
        d.rectangle([cx - s * 0.22, cy - s * 0.08, cx + s * 0.22, cy + s * 0.1], fill=c)
    elif kind == 'spray':
        d.rounded_rectangle([cx - s * 0.18, cy - s * 0.2, cx + s * 0.18, cy + s * 0.45], radius=s * 0.06, fill=c)
        d.rectangle([cx - s * 0.08, cy - s * 0.34, cx + s * 0.08, cy - s * 0.2], fill=c)
        for k in range(3):
            d.ellipse([cx + s * (0.2 + k * 0.1), cy - s * (0.4 + k * 0.04), cx + s * (0.25 + k * 0.1), cy - s * (0.35 + k * 0.04)], fill=c)
    elif kind == 'cross':
        d.line([(cx - s * 0.35, cy - s * 0.35), (cx + s * 0.35, cy + s * 0.35)], fill=c, width=int(s * 0.12))
        d.line([(cx - s * 0.35, cy + s * 0.35), (cx + s * 0.35, cy - s * 0.35)], fill=c, width=int(s * 0.12))
    elif kind == 'nozzle':
        d.polygon([(cx - s * 0.3, cy - s * 0.4), (cx + s * 0.3, cy - s * 0.4), (cx + s * 0.1, cy), (cx - s * 0.1, cy)], fill=c)
        for k in range(3):
            d.rectangle([cx - s * 0.32, cy + s * (0.12 + k * 0.12), cx + s * 0.32, cy + s * (0.18 + k * 0.12)], fill=c)
    elif kind == 'hanger':
        d.arc([cx - s * 0.08, cy - s * 0.48, cx + s * 0.08, cy - s * 0.3], 180, 90, fill=c, width=w)
        d.line([(cx, cy - s * 0.3), (cx - s * 0.42, cy + s * 0.2), (cx + s * 0.42, cy + s * 0.2), (cx, cy - s * 0.3)], fill=c, width=w)
    elif kind == 'gown':                                         # a gown on its straps: bodice, waist, the skirt flaring
        d.polygon([(cx - s * 0.12, cy - s * 0.4), (cx + s * 0.12, cy - s * 0.4), (cx + s * 0.08, cy - s * 0.12),
                   (cx + s * 0.34, cy + s * 0.48), (cx - s * 0.34, cy + s * 0.48), (cx - s * 0.08, cy - s * 0.12)], fill=c)
        for x in (-0.1, 0.1):
            d.line([(cx + s * x, cy - s * 0.4), (cx + s * x * 0.6, cy - s * 0.5)], fill=c, width=max(2, w // 2))
        d.rectangle([cx - s * 0.1, cy - s * 0.16, cx + s * 0.1, cy - s * 0.1], fill=hole)
    elif kind == 'coat':                                         # a coat: shoulders, sleeves, the fall, its lapels
        d.polygon([(cx - s * 0.2, cy - s * 0.4), (cx + s * 0.2, cy - s * 0.4), (cx + s * 0.24, cy + s * 0.48),
                   (cx - s * 0.24, cy + s * 0.48)], fill=c)
        for x in (-1, 1):
            d.polygon([(cx + x * s * 0.2, cy - s * 0.4), (cx + x * s * 0.36, cy + s * 0.25), (cx + x * s * 0.27, cy + s * 0.28),
                       (cx + x * s * 0.17, cy - s * 0.1)], fill=c)
        d.polygon([(cx - s * 0.08, cy - s * 0.4), (cx, cy - s * 0.12), (cx + s * 0.08, cy - s * 0.4)], fill=hole)
        d.line([(cx, cy - s * 0.12), (cx, cy + s * 0.48)], fill=hole, width=max(2, w // 2))
    elif kind == 'star':
        pts = [(cx + s * (0.48 if k % 2 == 0 else 0.2) * math.sin(k * math.pi / 5),
                cy - s * (0.48 if k % 2 == 0 else 0.2) * math.cos(k * math.pi / 5)) for k in range(10)]
        d.polygon(pts, fill=c)
    elif kind == 'gem':                                          # a ring with its stone
        d.ellipse([cx - s * 0.3, cy - s * 0.12, cx + s * 0.3, cy + s * 0.48], outline=c, width=w)
        d.polygon([(cx - s * 0.18, cy - s * 0.3), (cx + s * 0.18, cy - s * 0.3), (cx + s * 0.26, cy - s * 0.2),
                   (cx, cy + s * 0.02), (cx - s * 0.26, cy - s * 0.2)], fill=c)


def _frame(im, P=HOUSE):
    d = ImageDraw.Draw(im)
    w, h = im.size
    for t, col in ((6, P['accent']), (14, P['dark'])):
        d.rectangle([t, t, w - 1 - t, h - 1 - t], outline=col, width=3)
    return d


# ---------------------------------------------------------------------------------------------------- the pictures
def palette(scheme):
    """A scheme's colours for its pictures: its base for the ground, its accent for the frame and rules, its text
    colour for the words, its loud colours for the tabs, its lights for the neon."""
    S = SC.SCHEMES[scheme]
    hx = lambda c: tuple(int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    base = hx(S['base'])
    return dict(ground=base, dark=mix(base, (0, 0, 0), 0.45), accent=hx(S['accent']), text=hx(S['text']),
                tabs=[hx(c) for c in S['loud']], neon=[hx(S['light2']), hx(S['accent']), hx(S['light'])])


def _light(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] > 150


def _on(tab, c):
    """A sign's colour on its tab: `c`, unless it would vanish into the tab (a pink sign on a pink tab), then white."""
    return WHITE if sum(abs(a - b) for a, b in zip(tab, c)) < 150 else c


def header(key, P=HOUSE):
    name, line, tab, kind = CATEGORIES[key]
    if P['tabs']:
        tab = P['tabs'][list(CATEGORIES).index(key) % len(P['tabs'])]
    w, h = 1536, 256
    im = Image.new('RGB', (w, h), P['ground'])
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 300, h], fill=mix(tab, P['ground'], 0.15))
    d.polygon([(300, 0), (360, 0), (300, h)], fill=mix(tab, P['ground'], 0.15))
    sign(d, kind, 150, 128, 170, P['dark'] if P['tabs'] is None or _light(tab) else _on(tab, P['text']), hole=P['ground'])
    d = _frame(im, P)
    f = fit(name, 'tall', 150, w - 470)
    d.text((410, 112), name, font=f, fill=P['text'], anchor='lm')
    d.text((414, 205), line, font=fit(line, 'pixel', 34, w - 500), fill=mix(tab, WHITE, 0.3), anchor='lm')
    d.line([(410, 182), (w - 60, 182)], fill=P['accent'], width=3)
    return im


def promo(key, P=HOUSE):
    word, c, core = PROMOS[key]
    if P['neon']:
        c, core = P['neon'][list(PROMOS).index(key) % len(P['neon'])], WHITE
    w, h = 768, 256
    im = Image.new('RGB', (w, h), P['dark'])
    d = ImageDraw.Draw(im)
    for k in range(-4, 16):                                                      # loud diagonal stripes
        x = k * 70
        d.polygon([(x, 0), (x + 30, 0), (x - 70, h), (x - 100, h)], fill=mix(c, P['dark'], 0.78))
    _frame(im, P)
    neon(im, word, fit(word, 'wide', 140, w - 120), (w // 2, h // 2), c, core=core)
    return im


def aisle(n, P=HOUSE):
    w, h = 560, 400
    im = Image.new('RGB', (w, h), P['ground'])
    d = _frame(im, P)
    d.text((w // 2, 78), 'AISLE', font=font('wide', 64), fill=P['text'], anchor='mm')
    d.ellipse([w // 2 - 130, 130, w // 2 + 130, 390 - 20], fill=P['accent'])
    d.text((w // 2, 252), str(n), font=font('tall', 220), fill=WHITE if not _light(P['accent']) else P['dark'], anchor='mm')
    return im


BAYS = (('A1', 'grid', 'GRID'), ('A2', 'loop', 'LOOP'), ('A3', 'free_flow', 'FREE-FLOW'), ('A4', 'herringbone', 'HERRINGBONE'),
        ('A5', 'diagonal', 'DIAGONAL'), ('A6', 'boutique', 'BOUTIQUE'), ('A7', 'angular', 'ANGULAR'), ('A8', 'mixed', 'MIXED'))


def bay(number, word):
    w, h = 560, 400
    im = Image.new('RGB', (w, h), NAVY)
    d = _frame(im)
    d.rectangle([24, 24, w - 25, 150], fill=TEAL)
    d.text((w // 2, 90), 'BAY ' + number, font=font('wide', 76), fill=WHITE, anchor='mm')
    d.text((w // 2, 255), word, font=fit(word, 'tall', 150, w - 70), fill=CREAM, anchor='mm')
    d.text((w // 2, 350), 'LAYOUT TEST  ·  PRESS E', font=font('pixel', 26), fill=MINT, anchor='mm')
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    for k in CATEGORIES:
        header(k).save(os.path.join(OUT, 'rt_hdr_%s.png' % k))
    for k in PROMOS:
        promo(k).save(os.path.join(OUT, 'rt_promo_%s.png' % k))
    for n in range(1, 7):
        aisle(n).save(os.path.join(OUT, 'rt_aisle_%d.png' % n))
    for number, key, word in BAYS:
        bay(number, word).save(os.path.join(OUT, 'rt_bay_%s.png' % key))
    for sc in SC.SCHEMES:                                                        # each shop scheme's own
        P = palette(sc)
        for k in CATEGORIES:
            save_small(header(k, P), 'rt_hdr_%s_%s.png' % (k, sc))
        for k in PROMOS:
            save_small(promo(k, P), 'rt_promo_%s_%s.png' % (k, sc), flat=False)
        for n in range(1, 5):
            save_small(aisle(n, P), 'rt_aisle_%d_%s.png' % (n, sc))
    print('wrote %d headers, %d promotions, 6 aisle numbers, and each of %d schemes\' own, to %s'
          % (len(CATEGORIES), len(PROMOS), len(SC.SCHEMES), OUT))


def save_small(im, file, flat=True):
    """A scheme's picture, three quarters the size; a flat one (a header, a number) in 256 colours, which it has room
    for and which halves the file; the neon keeps its glow."""
    im = im.resize((int(im.width * SCHEME_SCALE), int(im.height * SCHEME_SCALE)), Image.LANCZOS)
    if flat:
        im = im.quantize(256, dither=Image.Dither.NONE)
    im.save(os.path.join(OUT, file), optimize=True)


if __name__ == '__main__':
    main()
