"""robotorium_brands.py - the five brands on the Robotorium's mall kiosks (Eric, 7 Dec: "a set of 4 or 5 colorful, 80's
vapor-wave style images / logos"), drawn with Pillow (vapor_kit.py) into games/havenot/pictures/:

    rt_brand_<brand>_top.png      1536 x 256, the kiosk's top bar (6:1)
    rt_brand_<brand>_base.png     1024 x 512, the advert panel over its tray (2:1)
    rt_brand_<brand>_screen.png    512 x 384, its CRT: what it sells (4:3)
    rt_brand_<brand>_shop.png      512 x 384, its CRT when it takes Reward Points (the kiosks that sell: volt, palm)

The brands: VOLT COLA (taste the current), CHROMA GLOSS (polish for the discerning chassis), NEON NIBBLES (snack bytes),
PALM CIRCUIT (power cells from paradise) and ROBO RECORDS (hits on every frequency); and SVELTE (haute chassis), the
body booth in Landing Zone 1 where a regular Monoid sits down and gets up a High Fashion one (Eric, 7 Dec). Drawn from fixed numbers and
seeds, so a rebuild draws the same pictures.

    python3 tools/pictures/robotorium_brands.py
"""
import os

from PIL import Image, ImageDraw

from vapor_kit import (font, fit, mix, bands, sun, grid, palm, confetti, sparkle, chrome, neon, crt,
                       PINK, CYAN, PURPLE, YELLOW, ORANGE, NIGHT, WHITE, MINT)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'games', 'havenot', 'pictures'))
DUSK = [(0.0, NIGHT), (0.45, PURPLE), (0.75, PINK), (1.0, ORANGE)]


# ---------------------------------------------------------------- what they sell, drawn small
def can(im, x, y, s, body=PINK, band=CYAN):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - s * 0.5, y - s, x + s * 0.5, y + s], radius=s * 0.18, fill=body, outline=WHITE, width=2)
    d.rectangle([x - s * 0.5, y - s * 0.15, x + s * 0.5, y + s * 0.25], fill=band)
    d.polygon([(x + s * 0.05, y - s * 0.4), (x - s * 0.2, y + s * 0.05), (x, y + s * 0.05), (x - s * 0.1, y + s * 0.5),
               (x + s * 0.25, y - s * 0.05), (x + s * 0.05, y - s * 0.05)], fill=YELLOW)
    d.rectangle([x - s * 0.36, y - s * 0.85, x - s * 0.26, y + s * 0.8], fill=mix(body, WHITE, 0.55))


def tin(im, x, y, s):
    d = ImageDraw.Draw(im)
    d.ellipse([x - s, y + s * 0.2, x + s, y + s * 0.6], fill=(70, 80, 110))
    d.rectangle([x - s, y - s * 0.3, x + s, y + s * 0.4], fill=(170, 190, 220))
    d.rectangle([x - s, y - s * 0.12, x + s, y + s * 0.18], fill=MINT)
    d.ellipse([x - s, y - s * 0.5, x + s, y - s * 0.1], fill=(235, 245, 255), outline=(120, 140, 170), width=2)
    sparkle(im, x + s * 0.5, y - s * 0.55, s * 0.3)


def bag(im, x, y, s, body=YELLOW):
    d = ImageDraw.Draw(im)
    d.polygon([(x - s * 0.6, y - s * 0.8), (x + s * 0.6, y - s * 0.8), (x + s * 0.7, y + s * 0.9), (x - s * 0.7, y + s * 0.9)],
              fill=body, outline=WHITE)
    for k in range(7):                                       # the crimp
        d.polygon([(x - s * 0.6 + k * s * 0.17, y - s * 0.8), (x - s * 0.52 + k * s * 0.17, y - s * 0.95),
                   (x - s * 0.44 + k * s * 0.17, y - s * 0.8)], fill=body)
    d.ellipse([x - s * 0.4, y - s * 0.3, x + s * 0.4, y + s * 0.4], fill=PINK)
    for k in range(5):
        d.ellipse([x - s * 0.3 + k * s * 0.14, y - s * 0.05, x - s * 0.2 + k * s * 0.14, y + s * 0.05], fill=(120, 60, 30))


def cell(im, x, y, s):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - s * 0.35, y - s, x + s * 0.35, y + s], radius=s * 0.12, fill=(30, 30, 40), outline=CYAN, width=2)
    d.rectangle([x - s * 0.15, y - s * 1.15, x + s * 0.15, y - s], fill=(200, 200, 210))
    d.rectangle([x - s * 0.35, y - s * 0.35, x + s * 0.35, y + s * 0.35], fill=ORANGE)
    d.polygon([(x - s * 0.15, y - s * 0.25), (x + s * 0.18, y - s * 0.25), (x, y + s * 0.3)], fill=YELLOW)


def tape(im, x, y, s):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - s, y - s * 0.62, x + s, y + s * 0.62], radius=s * 0.08, fill=(40, 30, 60), outline=PINK, width=2)
    d.rectangle([x - s * 0.85, y - s * 0.5, x + s * 0.85, y - s * 0.05], fill=CYAN)
    d.rectangle([x - s * 0.5, y + s * 0.02, x + s * 0.5, y + s * 0.4], fill=(15, 10, 25))
    for cx in (x - s * 0.28, x + s * 0.28):
        d.ellipse([cx - s * 0.13, y + s * 0.08, cx + s * 0.13, y + s * 0.34], fill=WHITE)


# ---------------------------------------------------------------- the brands
def chassis(im, x, y, s):
    """A High Fashion Monoid, posed: the wide disc of its head cocked, its red lamp lit, a stick of a body, a hand on its
    hip (the SVELTE booth's wares)."""
    d = ImageDraw.Draw(im)
    ink = (255, 215, 240)
    d.line([(x, y - s * 1.05), (x - s * 0.04, y - s * 0.15), (x + s * 0.02, y + s * 0.45)], fill=ink, width=max(2, int(s * 0.07)))
    d.line([(x - s * 0.04, y - s * 0.15), (x - s * 0.18, y + s * 0.95)], fill=ink, width=max(2, int(s * 0.05)))
    d.line([(x + s * 0.02, y + s * 0.45), (x + s * 0.12, y + s * 0.95)], fill=ink, width=max(2, int(s * 0.05)))
    d.line([(x, y - s * 0.8), (x + s * 0.28, y - s * 0.45), (x + s * 0.04, y - s * 0.12)], fill=ink, width=max(2, int(s * 0.045)))
    d.line([(x, y - s * 0.8), (x - s * 0.18, y - s * 0.3), (x - s * 0.24, y + s * 0.15)], fill=ink, width=max(2, int(s * 0.045)))
    d.polygon([(x - s * 0.62, y - s * 1.0), (x + s * 0.55, y - s * 1.28), (x + s * 0.6, y - s * 1.2), (x - s * 0.58, y - s * 0.92)],
              fill=(150, 110, 130), outline=ink)
    d.ellipse([x - s * 0.06, y - s * 1.2, x + s * 0.08, y - s * 1.12], fill=(255, 40, 60))


BRANDS = {
    'volt': dict(name='Volt', sub='COLA', line='TASTE THE CURRENT!', script=True, sky=DUSK, ink=CYAN,
                 draw=can, wares=['VOLT COLA', 'GOOD JOB COOKIES'], seed=1),
    'chroma': dict(name='CHROMA', sub='GLOSS', line='POLISH FOR THE DISCERNING CHASSIS', script=False,
                   sky=[(0.0, (10, 30, 60)), (0.5, (40, 140, 170)), (1.0, MINT)], ink=MINT,
                   draw=tin, size=0.5, wares=[], seed=2),
    'nibbles': dict(name='Neon', sub='NIBBLES', line='SNACK BYTES FOR BUSY BOTS', script=True,
                    sky=[(0.0, (40, 0, 60)), (0.6, (200, 20, 140)), (1.0, YELLOW)], ink=YELLOW,
                    draw=bag, size=0.8, wares=[], seed=3),
    'palm': dict(name='PALM', sub='CIRCUIT', line='POWER CELLS FROM PARADISE', script=False, sky=DUSK, ink=ORANGE,
                 draw=cell, wares=['ENERGY CELLS', 'BULLETS', 'SHELLS'], seed=4),
    'records': dict(name='Robo', sub='RECORDS', line='HITS ON EVERY FREQUENCY', script=True,
                    sky=[(0.0, NIGHT), (0.55, (30, 60, 160)), (1.0, PINK)], ink=PINK,
                    draw=tape, size=0.55, wares=[], seed=5),
    'svelte': dict(name='Svelte', sub='HAUTE CHASSIS', line='ONE SITTING. NEW BODY. NO MORE WORK, EVER.', script=True,
                   sky=[(0.0, (6, 2, 12)), (0.55, (60, 10, 60)), (1.0, PINK)], ink=PINK, draw=chassis, size=1.1,
                   wares=[], seed=6),
}


def wordmark(im, b, cx, cy, scale):
    """The brand's name: a script word in chrome over a wide one in neon, or two wide words, chrome and neon."""
    if b['script']:                                          # the script word up and left, the wide word under its tail
        f = font('script', int(116 * scale))
        chrome(im, b['name'], f, (cx - 40 * scale, cy - 30 * scale))
        neon(im, b['sub'], font('wide', int(52 * scale)), (cx + 0.3 * f.getlength(b['name']), cy + 50 * scale), b['ink'])
    else:
        chrome(im, b['name'], font('neon', int(92 * scale)), (cx, cy - 22 * scale))
        neon(im, b['sub'], font('wide', int(50 * scale)), (cx, cy + 52 * scale), b['ink'])


def top(key, b):
    w, h = 1536, 256
    im = bands(w, h, b['sky'])
    sun(im, 1300, 170, 110, slices=5)
    grid(im, 205, color=b['ink'], lines=20, rows=3)
    for x, s in ((90, 150), (190, 110)):
        palm(im, x, 230, s)
    confetti(im, b['seed'], n=14, size=14)
    wordmark(im, b, 640, 118, 1.0)
    d = ImageDraw.Draw(im)
    f = fit(b['line'], 'round', 32, 480)
    d.text((1023, 121), b['line'], font=f, fill=NIGHT, anchor='lm')
    d.text((1020, 118), b['line'], font=f, fill=WHITE, anchor='lm')
    d.rectangle([0, 0, w - 1, h - 1], outline=b['ink'], width=6)
    im.save(os.path.join(OUT, 'rt_brand_%s_top.png' % key))


def base(key, b):
    w, h = 1024, 512
    im = bands(w, h, b['sky'])
    sun(im, 512, 280, 150)
    grid(im, 330, color=b['ink'])
    palm(im, 110, 360, 250)
    palm(im, 930, 370, 220, lean=-0.2)
    confetti(im, b['seed'] + 10, n=20)
    d = ImageDraw.Draw(im)
    for k, x in enumerate((300, 512, 724)):                 # the wares, standing on the grid
        b['draw'](im, x, 400, (52 if k != 1 else 64) * b.get('size', 1.0))
    wordmark(im, b, 512, 150, 1.25)
    ImageDraw.Draw(im).text((512, 262), b['line'], font=fit(b['line'], 'round', 34, 900), fill=WHITE, anchor='mm',
                            stroke_width=4, stroke_fill=NIGHT)
    sparkle(im, 860, 90, 22)
    sparkle(im, 170, 120, 16)
    im.save(os.path.join(OUT, 'rt_brand_%s_base.png' % key))


def screen(key, b):
    """What it sells, shown on its tube: the wares turning in a spotlight, the brand, NOW!"""
    w, h = 512, 384
    im = bands(w, h, [(0.0, (5, 5, 20)), (1.0, mix(b['sky'][1][1], NIGHT, 0.5))])
    grid(im, 270, color=b['ink'], lines=12, rows=5)
    d = ImageDraw.Draw(im)
    d.ellipse([136, 222, 376, 300], fill=mix(b['ink'], NIGHT, 0.6))
    for k, x in enumerate((176, 256, 336)):
        b['draw'](im, x, 238, (44 if k != 1 else 56) * b.get('size', 1.0))
    neon(im, b['name'].upper() + ' ' + b['sub'], fit(b['name'].upper() + ' ' + b['sub'], 'wide', 34, 330), (215, 52), b['ink'], blur=4)
    d.regular_polygon((440, 130, 48), 12, rotation=8, fill=YELLOW)
    d.text((440, 130), 'NOW!', font=font('heavy', 26), fill=PINK, anchor='mm')
    d.text((256, 352), 'ON SALE AT THE ROBOTORIUM', font=font('pixel', 16), fill=WHITE, anchor='mm')
    crt(im).save(os.path.join(OUT, 'rt_brand_%s_screen.png' % key))


def shop(key, b):
    """Its tube when it takes Reward Points: the menu waiting for a customer."""
    w, h = 512, 384
    im = bands(w, h, [(0.0, (8, 4, 24)), (1.0, (30, 10, 60))])
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 58], fill=b['ink'])
    d.text((256, 30), b['name'].upper() + ' ' + b['sub'], font=fit(b['name'].upper() + ' ' + b['sub'], 'wide', 30, 470), fill=NIGHT, anchor='mm')
    for i, ware in enumerate(b['wares']):
        y = 96 + i * 62
        b['draw'](im, 64, y + 4, 22 * b.get('size', 1.0))
        d.text((104, y), ware, font=font('pixel', 24), fill=WHITE, anchor='lm')
        d.text((470, y), '%d' % (i + 1), font=font('pixel', 24), fill=b['ink'], anchor='rm')
    d.rectangle([24, 292, 488, 330], outline=PINK, width=3)
    d.text((256, 311), 'REWARD POINTS ACCEPTED', font=font('pixel', 18), fill=PINK, anchor='mm')
    d.text((256, 356), '> PRESS E TO SHOP_', font=font('pixel', 20), fill=YELLOW, anchor='mm')
    crt(im).save(os.path.join(OUT, 'rt_brand_%s_shop.png' % key))


if __name__ == '__main__':
    for key, b in BRANDS.items():
        for job in (top, base, screen):
            job(key, b)
        if b['wares']:
            shop(key, b)
    print('drew', len(BRANDS), 'brands into', OUT)
