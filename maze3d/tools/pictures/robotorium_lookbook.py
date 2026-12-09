"""robotorium_lookbook.py - the clothing stores' lookbook posters (Eric, 9 Dec: "Let's create some collateral for
clothing stores"), for the poster stand's `poster` (rt_shop_poster_stand, tools/blender/kits_robotorium_apparel.py),
drawn with Pillow (vapor_kit.py) into games/havenot/pictures/, 512 x 768 (2:3):

    rt_look_evening.png     the season's gown on a tall chrome figure, a moon behind it: EVENING
    rt_look_outerwear.png   a long coat with its collar up, rain across it: OUTERWEAR
    rt_look_season.png      three figures in a line, dress, coat, cape: NEW SEASON
    rt_look_svelte.png      SVELTE's own: its window's chrome mannequin (Eric's picture, tools/pictures/source/
                            rt_window_svelte.png) under the wordmark, THE CHROME COLLECTION in its neon; and from
                            his two luxury windows (rt_window_svelte_arches.png, _drapes.png),
    rt_look_svelte_crystal.png  the crystal arms on their pedestals under the arches: THE CRYSTAL COLLECTION
    rt_look_svelte_blue.png     the three pedestals before the blue drapes: THE BLUE HOUR

The generic three drawn flat, like a fashion house's print (a few colours, hard shapes), in the house's colours and in
each shop scheme's (tools/blender/robotorium_schemes.py), three quarters the size: `rt_look_<kind>_<scheme>.png`. The
figures are mannequins, not people: the High Fashion Monoids' shape, long, small-headed, chrome. Drawn from fixed
numbers, so a rebuild draws the same pictures.

    python3 tools/pictures/robotorium_lookbook.py
"""
import math
import os
import random

from PIL import Image, ImageDraw

from vapor_kit import font, fit, mix, neon, sparkle, PINK, CYAN, WHITE
from robotorium_brands import BRANDS, wordmark
import robotorium_retail_headers as H                                         # (OUT, the house's colours, palette)

HERE = os.path.dirname(os.path.abspath(__file__))
W, HT = 512, 768
LOOKS = {'evening': ('EVENING', 'THE LOOKBOOK  ·  NO. 1'), 'outerwear': ('OUTERWEAR', 'THE LOOKBOOK  ·  NO. 2'),
         'season': ('NEW SEASON', 'THE LOOKBOOK  ·  NO. 3')}
HOUSE = dict(ground=(20, 22, 58), dark=(10, 12, 32), accent=PINK, text=(236, 224, 196), tabs=[PINK, CYAN, (255, 225, 70)],
             neon=[PINK, CYAN])


def _colours(P):
    """A look's colours: its ground, a moon, the figure's chrome, two garments' colours, the words'."""
    tabs = P['tabs'] or HOUSE['tabs']
    return dict(ground=P['ground'], far=mix(P['ground'], P['accent'], 0.22), moon=mix(P['accent'], WHITE, 0.15),
                chrome=(214, 218, 230), shade=(150, 156, 176), a=tabs[0], b=tabs[1 % len(tabs)], c=tabs[2 % len(tabs)],
                text=P['text'], rule=P['accent'])


def figure(d, cx, top, h, C, kind, col, trim):
    """A mannequin h tall from the top of its head, standing at cx, wearing `kind` in `col` with `trim`."""
    u = h / 100.0
    X = lambda x: cx + x * u
    Y = lambda y: top + y * u
    for s in (-1, 1):                                                          # its legs, long
        d.polygon([(X(s * 2.2), Y(52)), (X(s * 5.2), Y(52)), (X(s * 3.2), Y(97)), (X(s * 2.0), Y(97))], fill=C['shade'])
        d.polygon([(X(s * 1.6), Y(97)), (X(s * 4.4), Y(97)), (X(s * 4.0), Y(100)), (X(s * 1.4), Y(100))], fill=C['chrome'])
    d.ellipse([X(-3.6), Y(0), X(3.6), Y(9.5)], fill=C['chrome'])               # the head, small, a highlight
    d.ellipse([X(-2.0), Y(1.4), X(0.2), Y(4.5)], fill=WHITE)
    d.polygon([(X(-1.3), Y(9)), (X(1.3), Y(9)), (X(1.6), Y(15)), (X(-1.6), Y(15))], fill=C['chrome'])
    if kind == 'gown':
        for s in (-1, 1):                                                      # bare chrome arms
            d.line([(X(s * 7), Y(16)), (X(s * 9.5), Y(38)), (X(s * 8.5), Y(56))], fill=C['shade'], width=max(2, int(1.6 * u)))
        d.polygon([(X(-6.5), Y(15)), (X(6.5), Y(15)), (X(4.4), Y(33)), (X(20), Y(99)), (X(-20), Y(99)), (X(-4.4), Y(33))],
                  fill=col)
        d.polygon([(X(4.4), Y(33)), (X(20), Y(99)), (X(12), Y(99)), (X(2.5), Y(50))], fill=mix(col, (0, 0, 0), 0.25))
        d.rectangle([X(-4.6), Y(31), X(4.6), Y(34)], fill=trim)
    elif kind in ('coat', 'cape'):
        hem = 80 if kind == 'coat' else 74
        if kind == 'coat':
            for s in (-1, 1):
                d.polygon([(X(s * 8.5), Y(15)), (X(s * 12.5), Y(50)), (X(s * 9.2), Y(52)), (X(s * 6.0), Y(24))], fill=col)
        d.polygon([(X(-8.5), Y(14)), (X(8.5), Y(14)), (X(11 if kind == 'coat' else 17), Y(hem)),
                   (X(-11 if kind == 'coat' else -17), Y(hem))], fill=col)
        d.polygon([(X(-6), Y(10.5)), (X(6), Y(10.5)), (X(8.5), Y(17)), (X(0), Y(24)), (X(-8.5), Y(17))], fill=trim)
        d.line([(X(0), Y(24)), (X(0), Y(hem))], fill=mix(col, (0, 0, 0), 0.35), width=max(2, int(u)))
    else:                                                                      # a dress, to the knee
        for s in (-1, 1):
            d.line([(X(s * 7), Y(16)), (X(s * 9.5), Y(38)), (X(s * 8.5), Y(56))], fill=C['shade'], width=max(2, int(1.6 * u)))
        d.polygon([(X(-6.5), Y(15)), (X(6.5), Y(15)), (X(4.6), Y(33)), (X(12), Y(66)), (X(-12), Y(66)), (X(-4.6), Y(33))],
                  fill=col)
        d.rectangle([X(-12), Y(63), X(12), Y(66)], fill=trim)


def _words(im, C, title, line):
    d = ImageDraw.Draw(im)
    d.rectangle([0, HT - 150, W, HT], fill=mix(C['ground'], (0, 0, 0), 0.35))
    d.line([(40, HT - 112), (W - 40, HT - 112)], fill=C['rule'], width=3)
    d.text((W // 2, HT - 132), line, font=font('pixel', 20), fill=C['rule'], anchor='mm')
    d.text((W // 2, HT - 62), title, font=fit(title, 'tall', 96, W - 70), fill=C['text'], anchor='mm')
    for t, c in ((8, C['rule']), (16, mix(C['ground'], (0, 0, 0), 0.4))):
        d.rectangle([t, t, W - 1 - t, HT - 1 - t], outline=c, width=3)


def look(kind, P=HOUSE):
    C = _colours(P)
    im = Image.new('RGB', (W, HT), C['ground'])
    d = ImageDraw.Draw(im)
    rng = random.Random('look_' + kind)
    if kind == 'evening':
        d.ellipse([W // 2 - 190, 70, W // 2 + 190, 450], fill=C['far'])
        d.ellipse([W // 2 + 40, 60, W // 2 + 170, 190], fill=C['moon'])
        figure(d, W // 2, 92, 520, C, 'gown', C['a'], C['b'])
        for _ in range(6):
            sparkle(im, rng.randint(60, W - 60), rng.randint(60, 420), rng.randint(8, 16), C['moon'])
    elif kind == 'outerwear':
        for k in range(26):                                                    # rain, slanting
            x, y = rng.randint(-100, W), rng.randint(0, HT - 200)
            d.line([(x, y), (x + 40, y + 90)], fill=C['far'], width=3)
        d.rectangle([60, 120, W - 60, 600], outline=C['far'], width=10)
        figure(d, W // 2, 96, 520, C, 'coat', C['b'], C['a'])
    else:
        d.polygon([(0, 560), (W, 380), (W, 620), (0, 620)], fill=C['far'])
        for x, kind2, col, trim, h in ((150, 'dress', C['a'], C['c'], 430), (W // 2, 'coat', C['b'], C['a'], 470),
                                       (W - 150, 'cape', C['c'], C['b'], 430)):
            figure(d, x, 600 - h, h, C, kind2, col, trim)
    _words(im, C, *LOOKS[kind])
    return im


def svelte(source='rt_window_svelte.png', box=(410, 20, 1000, 905), lines=('THE CHROME', 'COLLECTION')):
    """SVELTE's own: one of Eric's windows cut to the poster (`box`, 2:3, in the picture `source`), under the brand,
    its collection's name in the brand's neon."""
    src = Image.open(os.path.join(HERE, 'source', source)).convert('RGB')
    im = src.crop(box).resize((W, HT), Image.LANCZOS)
    shade = Image.new('RGB', (W, 210), (10, 4, 22))
    im.paste(shade, (0, 0), Image.linear_gradient('L').rotate(180).resize((W, 210)).point(lambda v: int(v * 0.85)))
    im.paste(Image.new('RGB', (W, 190), (10, 4, 22)), (0, HT - 190),
             Image.linear_gradient('L').resize((W, 190)).point(lambda v: int(v * 0.9)))
    wordmark(im, BRANDS['svelte'], W // 2 - 50, 84, 0.62)
    for text, y, c in ((lines[0], HT - 120, PINK), (lines[1], HT - 62, CYAN)):
        neon(im, text, fit(text, 'wide', 54, W - 80), (W // 2, y), c, blur=7)
    d = ImageDraw.Draw(im)
    for t, c in ((8, PINK), (16, (10, 4, 22))):
        d.rectangle([t, t, W - 1 - t, HT - 1 - t], outline=c, width=3)
    return im


# SVELTE's three: its window's chrome mannequin, and Eric's two luxury windows (9 Dec: "concept art for other luxury
# windows you can also use for Svelt's interior"): the crystal arms on their pedestals under the arches, and the blue
# hour behind its drapes
SVELTE = {'svelte': ('rt_window_svelte.png', (410, 20, 1000, 905), ('THE CHROME', 'COLLECTION')),
          'svelte_crystal': ('rt_window_svelte_arches.png', (395, 80, 855, 770), ('THE CRYSTAL', 'COLLECTION')),
          'svelte_blue': ('rt_window_svelte_drapes.png', (390, 90, 850, 780), ('THE BLUE', 'HOUR'))}


def main():
    for k in LOOKS:
        look(k).save(os.path.join(H.OUT, 'rt_look_%s.png' % k), optimize=True)
        for sc in H.SC.SCHEMES:                                                # each shop scheme's own
            H.save_small(look(k, H.palette(sc)), 'rt_look_%s_%s.png' % (k, sc))
    for key, (source, box, lines) in SVELTE.items():
        svelte(source, box, lines).save(os.path.join(H.OUT, 'rt_look_%s.png' % key), optimize=True)
    print('wrote %d lookbook posters, each scheme\'s, and SVELTE\'s %d, to %s' % (len(LOOKS), len(SVELTE), H.OUT))


if __name__ == '__main__':
    main()
