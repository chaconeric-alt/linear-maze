"""cafe_art.py - paints kits/cafe/art/cf_graphics.png, the one picture the Exalted Cup kit's printed and lit surfaces share.

    python3 tools/blender/cafe_art.py            (needs Pillow; the fonts are in tools/blender/fonts, SIL Open Font Licence)

Marco's guides (Dec 2026) put graphics first: posters, menus, branding, labels and data plates give a simple model a
history. They are drawn here once, into a 1024 px sheet, so every model that shows one uses the same texture (one
picture in video memory, however many pieces use it). REGIONS says where each picture is; the model scripts map a flat
panel onto one with `art()` (kits_cafe.py). The drawing is seeded, so running this again gives the same file.
The painting itself is in cafe_paint.py; this file holds the sheet's layout and the drawing tools both use."""
import math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'kits', 'cafe', 'art', 'cf_graphics.png')
SIZE = 1024

# name -> (x, y, w, h) in pixels from the top left. A model's panel should have the same shape as its picture.
REGIONS = {
    'poster_cup': (0, 0, 288, 384), 'poster_sleep': (288, 0, 288, 384),
    'menu': (576, 0, 448, 256), 'sign': (576, 256, 448, 128),
    'stim': (0, 384, 320, 64), 'cookie': (0, 448, 320, 64),
    'order': (320, 384, 256, 128), 'juke': (576, 384, 256, 128), 'badge': (832, 384, 128, 128),
    'badge_teal': (0, 512, 128, 128), 'tips': (128, 512, 192, 64), 'orderhere': (128, 576, 192, 64),
    'brand': (320, 512, 256, 64), 'drone': (320, 576, 256, 64),
    'plate1': (576, 512, 256, 32), 'plate2': (576, 544, 256, 32), 'plate3': (576, 576, 256, 32), 'plate4': (576, 608, 256, 32),
    'hazard': (832, 512, 192, 64), 'eye': (960, 384, 64, 64), 'gauge': (960, 448, 64, 64),
    'hang': (0, 640, 384, 256), 'slogan': (384, 640, 640, 128),
    'medallion': (384, 768, 256, 256), 'tile_cup': (640, 768, 256, 256), 'wake': (896, 768, 128, 256),
}

# Marco's sheet: warm ivory, tangerine, cherry red, faded teal, putty grey; cyan, amber and magenta neon.
CREAM, CREAM_D, PAPER = (226, 210, 178), (196, 176, 142), (238, 228, 204)
RED, RED_D, ORANGE = (168, 44, 34), (110, 26, 22), (214, 96, 40)
TEAL, TEAL_D, INK = (40, 118, 108), (18, 62, 60), (30, 26, 24)
AMBER, CYAN, MAGENTA, GREEN = (255, 178, 70), (80, 236, 224), (240, 84, 196), (120, 255, 130)
STEEL, STEEL_D = (150, 150, 146), (88, 88, 86)


def font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(HERE, 'fonts', name), max(6, int(size)))


BIG, ERICA, PIXEL = 'BigShoulders-Bold.ttf', 'EricaOne-Regular.ttf', 'Silkscreen-Regular.ttf'


def fit(d, text, fname, box, fill, most=220, anchor='mm', spacing=0.12, stroke=None, align='center'):
    """Writes `text` as large as fits in box (x0, y0, x1, y1), centred unless `anchor` says otherwise; `stroke`
    (width, colour) outlines the letters, as sign painters do so lettering reads on a busy ground."""
    x0, y0, x1, y1 = box
    sw, sc = stroke or (0, None)
    size = most
    while size > 6:
        f = font(fname, size)
        l, t, r, b = d.multiline_textbbox((0, 0), text, font=f, spacing=int(size * spacing), align=align, stroke_width=sw)
        if r - l <= x1 - x0 and b - t <= y1 - y0:
            break
        size -= 1
    at = {'mm': ((x0 + x1) / 2, (y0 + y1) / 2), 'lm': (x0, (y0 + y1) / 2), 'rm': (x1, (y0 + y1) / 2)}[anchor]
    d.multiline_text(at, text, font=f, fill=fill, anchor=anchor, spacing=int(size * spacing), align=align,
                     stroke_width=sw, stroke_fill=sc)
    return size


def cup(d, cx, cy, s, body, band=None, steam=None, saucer=True, line=None):
    """The brand's cup: a tapered body, a ring handle, a saucer and three curls of steam; `s` is its width."""
    top, bot, h = s / 2, s * 0.36, s * 0.62
    pts = [(cx - top, cy - h / 2), (cx + top, cy - h / 2), (cx + bot, cy + h / 2), (cx - bot, cy + h / 2)]
    hw = max(2, int(s * 0.09))
    d.ellipse((cx + top * 0.72, cy - h * 0.32, cx + top * 1.32, cy + h * 0.22), outline=body, width=hw)
    d.polygon(pts, fill=body, outline=line)
    if band:
        d.polygon([(cx - top * 0.93, cy - h * 0.18), (cx + top * 0.93, cy - h * 0.18),
                   (cx + top * 0.86, cy - h * 0.02), (cx - top * 0.86, cy - h * 0.02)], fill=band)
    if saucer:
        d.ellipse((cx - s * 0.62, cy + h / 2 - s * 0.05, cx + s * 0.62, cy + h / 2 + s * 0.1), fill=body, outline=line)
    for k in (-1, 0, 1) if steam else ():
        x = cx + k * s * 0.2
        pts = [(x + s * 0.06 * math.sin(i * 0.9), cy - h / 2 - s * 0.08 - i * s * 0.07) for i in range(7)]
        d.line(pts, fill=steam, width=max(2, int(s * 0.05)), joint='curve')


def sunburst(d, box, cx, cy, n, c1, c2):
    """Rays from (cx, cy) across the box, alternating two colours: the poster's propaganda background."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=c1)
    r = 2 * max(x1 - x0, y1 - y0)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5) / n
        d.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * math.cos(a1), cy + r * math.sin(a1))], fill=c2)


def frame(d, box, c, w=6):
    x0, y0, x1, y1 = box
    d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=c, width=w)


def scanlines(img, box, dark=26, every=3):
    """A screen's fine dark lines, so a lit panel reads as a display and not a printed card."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img, 'RGBA')
    x0, y0, x1, y1 = box
    for y in range(y0, y1, every):
        d.line([(x0, y), (x1 - 1, y)], fill=(0, 0, 0, dark))


def grunge(img, box, rnd, amount=1.0):
    """Wear on a printed surface: speckles, a few scratches, and paler corners where hands and weather got at it."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img, 'RGBA')
    x0, y0, x1, y1 = box
    area = (x1 - x0) * (y1 - y0)
    for _ in range(int(area / 90 * amount)):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0.4, 1.6)
        v = rnd.choice((0, 255))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v, v, rnd.randint(10, 40)))
    for _ in range(int(6 * amount)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        a, L = rnd.uniform(0, math.pi), rnd.uniform(8, 40)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=(255, 255, 240, 50), width=1)
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        for k in range(6):
            r = 4 + k * 3
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 232, 210, int(14 * amount)))


def uv(name, inset=1.0):
    """The region's corners as Blender UVs (u0, v0, u1, v1): v counts up from the picture's bottom edge. `inset` pixels
    in from every side, so a mipmap of the neighbouring picture never bleeds in."""
    x, y, w, h = REGIONS[name]
    return ((x + inset) / SIZE, 1 - (y + h - inset) / SIZE, (x + w - inset) / SIZE, 1 - (y + inset) / SIZE)


def main():
    from PIL import Image, ImageDraw
    import cafe_paint
    img = Image.new('RGB', (SIZE, SIZE), STEEL_D)
    for name, (x, y, w, h) in REGIONS.items():          # each picture on a card of its own, so nothing spills over its edge
        card = Image.new('RGB', (w, h), STEEL_D)
        cafe_paint.PAINT[name](card, ImageDraw.Draw(card), (0, 0, w, h), random.Random(name))
        img.paste(card, (x, y))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, optimize=True)
    print('wrote', OUT)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, HERE)
    main()
