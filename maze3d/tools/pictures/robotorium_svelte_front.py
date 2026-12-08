"""robotorium_svelte_front.py - SVELTE's shop front signs (Eric, 7 Dec: "svelt should have something special--branded
signage!"): the pictures on its fascia (rt_fascia_svelte, tools/blender/kits_robotorium_vitrine.py), drawn with Pillow
in the brand's own look (robotorium_brands.py: its wordmark, sky and neon; vapor_kit.py). Into games/havenot/pictures/:

    rt_brand_svelte_fascia.png   1536 x 320, the lit sign over the doorway: the wordmark over a dusk, a striped sun
                                 and the grid, palms either side
    rt_brand_svelte_band_l.png   1088 x 160, the band over the west window: the brand's line, its first half, in neon
    rt_brand_svelte_band_r.png   1088 x 160, over the east window: its second half

Drawn from fixed numbers and seeds, so a rebuild draws the same pictures.

    python3 tools/pictures/robotorium_svelte_front.py
"""
import os

from PIL import ImageDraw

from vapor_kit import bands, sun, grid, palm, confetti, sparkle, neon, fit, mix, NIGHT, WHITE, PINK, CYAN
from robotorium_brands import BRANDS, OUT, wordmark

B = BRANDS['svelte']


def fascia():
    w, h = 1536, 320
    im = bands(w, h, B['sky'])
    sun(im, 1180, 230, 120, slices=5)
    grid(im, 262, color=B['ink'], lines=24, rows=3)
    for x, s, lean in ((70, 190, 0.18), (170, 140, 0.12), (1460, 180, -0.18), (1370, 130, -0.1)):
        palm(im, x, 300, s, lean=lean)
    confetti(im, B['seed'] + 20, n=18, size=16)
    wordmark(im, B, 700, 140, 1.45)
    sparkle(im, 1010, 70, 20)
    sparkle(im, 380, 60, 14)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=B['ink'], width=8)
    d.rectangle([12, 12, w - 13, h - 13], outline=mix(B['ink'], WHITE, 0.5), width=2)
    im.save(os.path.join(OUT, 'rt_brand_svelte_fascia.png'))


def band(side, text):
    w, h = 1088, 160
    im = bands(w, h, [(0.0, (8, 2, 16)), (1.0, (40, 6, 44))])
    confetti(im, B['seed'] + (31 if side == 'l' else 32), n=8, size=10)
    neon(im, text, fit(text, 'wide', 64, 900), (w // 2, h // 2), PINK, blur=7)
    for x in (40, w - 40):                                                 # a neon chevron at each end
        d = ImageDraw.Draw(im)
        s = -1 if x < w // 2 else 1
        d.line([(x - s * 18, 50), (x, 80), (x - s * 18, 110)], fill=CYAN, width=6)
    ImageDraw.Draw(im).rectangle([0, 0, w - 1, h - 1], outline=NIGHT, width=4)
    im.save(os.path.join(OUT, 'rt_brand_svelte_band_%s.png' % side))


if __name__ == '__main__':
    fascia()
    first, second = B['line'].split('. ', 2)[:2], B['line'].split('. ', 2)[2]    # ONE SITTING. NEW BODY. | NO MORE WORK, EVER.
    band('l', '. '.join(first) + '.')
    band('r', second)
    print('drew SVELTE\'s shop front into', OUT)
