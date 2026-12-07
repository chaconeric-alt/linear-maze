"""vapor_kit.py - the 80s vaporwave look for the Robotorium's brands (robotorium_brands.py), drawn with Pillow: skies in
bands of colour, the striped sun, the perspective grid, palms, Memphis confetti, chrome and neon lettering, a CRT's
scanlines. Fonts are the repository's own (tools/blender/fonts, each with its OFL licence).
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.normpath(os.path.join(HERE, '..', 'blender', 'fonts'))
FACE = {'script': 'MrDafoe-Regular.ttf', 'wide': 'Audiowide-Regular.ttf', 'neon': 'Monoton-Regular.ttf',
        'round': 'Righteous-Regular.ttf', 'tall': 'BigShoulders-Bold.ttf', 'heavy': 'EricaOne-Regular.ttf',
        'pixel': 'Silkscreen-Regular.ttf'}

PINK, CYAN, PURPLE, YELLOW, ORANGE = (255, 60, 172), (50, 235, 255), (110, 40, 190), (255, 225, 70), (255, 130, 50)
NIGHT, WHITE, MINT = (22, 10, 48), (255, 255, 255), (120, 255, 200)


def font(kind, size):
    return ImageFont.truetype(os.path.join(FONTS, FACE[kind]), size)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def bands(w, h, stops):
    """A vertical gradient through colour stops [(0.0, rgb), ..., (1.0, rgb)]."""
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                d.line([(0, y), (w, y)], fill=mix(c0, c1, (t - t0) / max(1e-6, t1 - t0)))
                break
    return im


def sun(im, cx, cy, r, top=YELLOW, bottom=PINK, slices=6):
    """The synthwave sun: yellow into pink, its lower half cut by bands that thicken towards the horizon."""
    disc = bands(2 * r, 2 * r, [(0.0, top), (1.0, bottom)])
    mask = Image.new('L', (2 * r, 2 * r), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    for k in range(slices):                                  # (from a little above its middle, so they show over a horizon)
        y = int(r * (0.8 + 0.75 * k / slices))
        md.rectangle([0, y, 2 * r, y + int(2 + 3.2 * k * r / 120)], fill=0)
    glow = Image.new('RGB', im.size, (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25], fill=mix(bottom, top, 0.3))
    im.paste(ImageChops.add(im, glow.filter(ImageFilter.GaussianBlur(r * 0.35)).point(lambda v: v * 0.5)), (0, 0))
    im.paste(disc, (cx - r, cy - r), mask)


def grid(im, horizon, color=CYAN, floor=NIGHT, lines=14, rows=9):
    """The neon floor running to the horizon."""
    w, h = im.size
    d = ImageDraw.Draw(im)
    d.rectangle([0, horizon, w, h], fill=floor)
    for k in range(-lines, lines + 1):
        d.line([(w / 2 + k * w / 30, horizon), (w / 2 + k * w / 4.5, h)], fill=color, width=max(1, h // 220))
    for j in range(1, rows + 1):
        y = horizon + (h - horizon) * (j / rows) ** 2.1
        d.line([(0, y), (w, y)], fill=color, width=max(1, h // 260))
    d.line([(0, horizon), (w, horizon)], fill=mix(color, WHITE, 0.5), width=max(2, h // 160))


def palm(im, x, base, height, color=(30, 10, 50), lean=0.18):
    """A palm in silhouette: a curved trunk, fronds drooping from its crown."""
    d = ImageDraw.Draw(im)
    pts = [(x + lean * height * (t ** 2), base - height * t) for t in [k / 12 for k in range(13)]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d.line([(x0, y0), (x1, y1)], fill=color, width=max(2, int(height * 0.05)))
    cx, cy = pts[-1]
    for a in range(0, 360, 40):
        ra = math.radians(a)
        frond = [(cx + math.cos(ra) * height * 0.38 * t, cy - math.sin(ra) * height * 0.22 * t + (height * 0.2 * t) ** 1.0 * t)
                 for t in [k / 8 for k in range(9)]]
        for (x0, y0), (x1, y1) in zip(frond, frond[1:]):
            d.line([(x0, y0), (x1, y1)], fill=color, width=max(2, int(height * 0.035)))


def confetti(im, seed, n=24, colors=(PINK, CYAN, YELLOW, MINT), size=18):
    """Memphis confetti: triangles, squiggles, rings and dots."""
    rnd = random.Random(seed)
    d = ImageDraw.Draw(im)
    w, h = im.size
    for _ in range(n):
        x, y, c, s = rnd.uniform(0, w), rnd.uniform(0, h), rnd.choice(colors), size * rnd.uniform(0.6, 1.3)
        k = rnd.randrange(4)
        if k == 0:
            a = rnd.uniform(0, 6.3)
            d.polygon([(x + s * math.cos(a + i * 2.094), y + s * math.sin(a + i * 2.094)) for i in range(3)], outline=c, width=3)
        elif k == 1:
            d.line([(x + i * s / 3, y + (s / 3 if i % 2 else -s / 3)) for i in range(7)], fill=c, width=4, joint='curve')
        elif k == 2:
            d.ellipse([x - s / 2, y - s / 2, x + s / 2, y + s / 2], outline=c, width=3)
        else:
            d.ellipse([x - s / 5, y - s / 5, x + s / 5, y + s / 5], fill=c)


def fit(text, kind, size, width):
    """The font of that kind, as big as `size` but no wider than `width` for the text."""
    f = font(kind, size)
    while size > 8 and f.getlength(text) > width:
        size -= 2
        f = font(kind, size)
    return f


def sparkle(im, x, y, s, c=WHITE):
    d = ImageDraw.Draw(im)
    d.polygon([(x, y - s), (x + s * 0.18, y - s * 0.18), (x + s, y), (x + s * 0.18, y + s * 0.18), (x, y + s),
               (x - s * 0.18, y + s * 0.18), (x - s, y), (x - s * 0.18, y - s * 0.18)], fill=c)


def _mask(size, text, f, at, anchor, stroke=0):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).text(at, text, font=f, fill=255, anchor=anchor, stroke_width=stroke, stroke_fill=255)
    return m


def chrome(im, text, f, at, anchor='mm', stops=None, edge=PURPLE, glow=PINK, stroke=4):
    """Chrome lettering: sky-blue to white above a dark horizon line, then gold to pink below; an outline, a drop and
    a glow behind."""
    stops = stops or [(0.0, (120, 200, 255)), (0.46, WHITE), (0.5, (40, 20, 70)), (0.56, (255, 190, 90)), (1.0, PINK)]
    box = [int(v) for v in ImageDraw.Draw(im).textbbox(at, text, font=f, anchor=anchor, stroke_width=stroke)]
    halo = _mask(im.size, text, f, at, anchor, stroke + 6).filter(ImageFilter.GaussianBlur(10))
    im.paste(Image.new('RGB', im.size, glow), (0, 0), halo.point(lambda v: int(v * 0.8)))
    drop = _mask(im.size, text, f, (at[0] + 5, at[1] + 6), anchor, stroke)
    im.paste(Image.new('RGB', im.size, (15, 5, 30)), (0, 0), drop)
    im.paste(Image.new('RGB', im.size, edge), (0, 0), _mask(im.size, text, f, at, anchor, stroke))
    fill = Image.new('RGB', im.size)
    g = bands(box[2] - box[0] + 1, box[3] - box[1] + 1, stops)
    fill.paste(g, (box[0], box[1]))
    im.paste(fill, (0, 0), _mask(im.size, text, f, at, anchor))


def neon(im, text, f, at, color, anchor='mm', core=WHITE, blur=9):
    """Neon tubing: a wide coloured glow, the tube in its colour, a pale core."""
    m = _mask(im.size, text, f, at, anchor, 2)
    im.paste(Image.new('RGB', im.size, color), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, v * 2)))
    im.paste(Image.new('RGB', im.size, color), (0, 0), m)
    im.paste(Image.new('RGB', im.size, mix(color, core, 0.65)), (0, 0), _mask(im.size, text, f, at, anchor))


def crt(im, strength=0.22):
    """Scanlines and a dark vignette, as the kiosk's tube shows it."""
    w, h = im.size
    d = ImageDraw.Draw(im, 'RGBA')
    for y in range(0, h, 3):
        d.line([(0, y), (w, y)], fill=(0, 0, 0, int(255 * strength)))
    v = Image.new('L', (w, h), 0)
    ImageDraw.Draw(v).rectangle([w * 0.06, h * 0.08, w * 0.94, h * 0.92], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(min(w, h) * 0.08))
    return Image.composite(im, Image.new('RGB', (w, h), (0, 0, 0)), v)
