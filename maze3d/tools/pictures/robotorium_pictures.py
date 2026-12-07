"""robotorium_pictures.py - the Robotorium's pictures (the Ground Floor program spec, "Pictures"), drawn with Pillow
into games/havenot/pictures/:

- rt_edge_strip.png: what Lift 1's window shows going up the pyramid's edge (TravelShow, the "lift_ride" show): the
  edge's struts and rivets going by against a dusk sky, the wastes far below; it tiles top to bottom, so it scrolls;
- rt_stockroom_glimpse.png: the Stockroom through the cracked inner panel, half way up: racks in the dark, an amber
  glow, and something enormous shifting its weight;
- waste_strip.png: the bunker lift's window (the "bunker_ride" show): grey wastes and a broken skyline; it tiles side
  to side;
- rt_reward_card.png and rt_rewards_logo.png: the Reward Card's face and the Rewards logo (panel pictures).

Drawn from fixed seeds, so a rebuild draws the same pictures. Fonts are the repository's own.

    python3 tools/pictures/robotorium_pictures.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'havenot', 'pictures')
BOLD = os.path.join(ROOT, 'tools', 'blender', 'fonts', 'BigShoulders-Bold.ttf')


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def sky(w, h, top, bottom):
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=lerp(top, bottom, y / max(1, h - 1)))
    return im


def edge_strip():
    """The pyramid's edge, seen from the inclined car: a dusk sky, the wastes below, and the edge's girders and struts
    crossing the window again and again (it tiles vertically: whatever runs off the bottom comes in at the top)."""
    w, h = 512, 1024
    rnd = random.Random(41206)
    im = Image.new('RGB', (w, h))                        # dusk that tiles: dark, glowing, dark again
    for y in range(h):
        ImageDraw.Draw(im).line([(0, y), (w, y)], fill=lerp((38, 30, 48), (210, 120, 70), math.sin(math.pi * y / h)))
    d = ImageDraw.Draw(im)
    for k in range(40):                                  # far dunes, low in the window
        x = rnd.randint(0, w)
        y = rnd.randint(int(h * 0.55), h)
        d.ellipse([x - 120, y - 12, x + 120, y + 12], fill=(120 + rnd.randint(-10, 10), 82, 60))
    for k in range(8):                                   # the edge's struts, crossing on the diagonal
        y0 = k * h // 8
        d.polygon([(0, y0), (w, y0 + 90), (w, y0 + 120), (0, y0 + 30)], fill=(48, 44, 46))
        for r in range(6):
            cx = 40 + r * 85
            cy = y0 + 15 + r * 15
            d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(110, 100, 90))
    d.rectangle([0, 0, 26, h], fill=(30, 28, 30))        # the window's own frame, left and right
    d.rectangle([w - 26, 0, w, h], fill=(30, 28, 30))
    im.save(os.path.join(OUT, 'rt_edge_strip.png'))


def glimpse():
    """The Stockroom: racks into the dark, an amber glow, and something huge in it."""
    w, h = 512, 512
    rnd = random.Random(7)
    im = Image.new('RGB', (w, h), (8, 6, 6))
    d = ImageDraw.Draw(im)
    glow = Image.new('RGB', (w, h), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([140, 200, 400, 460], fill=(200, 120, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    im = Image.blend(im, glow, 0.7)
    d = ImageDraw.Draw(im)
    for k in range(9):                                   # racks going away
        x = 20 + k * 58
        d.rectangle([x, 60 + k * 6, x + 14, 470 - k * 6], fill=(22, 18, 16))
        for s in range(6):
            d.line([(x, 90 + s * 60), (x + 50, 96 + s * 60)], fill=(30, 25, 20), width=4)
    d.ellipse([170, 170, 360, 420], fill=(14, 10, 8))    # the thing: a shape like a hunched back
    for k in range(7):
        a = math.pi * (0.15 + k * 0.1)
        d.line([(265, 300), (265 + 160 * math.cos(a), 300 - 150 * math.sin(a))], fill=(12, 9, 7), width=9)
    for k in range(3):
        x = 230 + k * 22 + rnd.randint(-3, 3)
        d.ellipse([x, 250, x + 9, 258], fill=(255, 170, 40))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    im.save(os.path.join(OUT, 'rt_stockroom_glimpse.png'))


def waste_strip():
    """The bunker lift's window: the wastes, grey and endless, a broken skyline (tiles left to right)."""
    w, h = 1024, 512
    rnd = random.Random(3)
    im = sky(w, h, (70, 72, 76), (150, 140, 120))
    d = ImageDraw.Draw(im)
    x = 0
    while x < w:                                         # the broken skyline: towers, gaps, stumps
        bw = rnd.randint(20, 70)
        bh = rnd.randint(30, 160) if rnd.random() < 0.6 else rnd.randint(5, 25)
        d.rectangle([x, int(h * 0.62) - bh, x + bw, int(h * 0.62)], fill=(58, 58, 60))
        x += bw + rnd.randint(0, 30)
    d.rectangle([0, int(h * 0.62), w, h], fill=(96, 88, 76))
    for k in range(60):
        y = rnd.randint(int(h * 0.64), h)
        x = rnd.randint(0, w)
        d.line([(x, y), (x + rnd.randint(30, 120), y)], fill=(84, 78, 68), width=2)
    im.save(os.path.join(OUT, 'waste_strip.png'))


def card():
    """The Reward Card: cream and pink, the logo, MEMBER, a magnetic stripe."""
    w, h = 640, 400
    im = Image.new('RGB', (w, h), (245, 232, 210))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=(245, 232, 210), outline=(200, 80, 140), width=8)
    d.rectangle([0, 250, w, 300], fill=(40, 30, 40))
    f = ImageFont.truetype(BOLD, 64)
    f2 = ImageFont.truetype(BOLD, 34)
    d.text((40, 40), 'THE ROBOTORIUM', font=f, fill=(200, 60, 130))
    d.text((40, 120), 'REWARDS · MEMBER', font=f2, fill=(60, 50, 60))
    d.text((40, 320), 'EVERY STEP COUNTS', font=f2, fill=(120, 100, 110))
    d.polygon([(520, 60), (600, 60), (560, 140)], fill=(200, 60, 130))         # the pyramid on its point
    im.save(os.path.join(OUT, 'rt_reward_card.png'))


def logo():
    w, h = 512, 256
    im = Image.new('RGB', (w, h), (30, 20, 34))
    d = ImageDraw.Draw(im)
    d.polygon([(40, 40), (200, 40), (120, 200)], fill=(255, 120, 200))
    f = ImageFont.truetype(BOLD, 56)
    d.text((220, 70), 'REWARDS', font=f, fill=(255, 200, 235))
    d.text((220, 140), '25 POINTS!', font=ImageFont.truetype(BOLD, 40), fill=(255, 230, 120))
    im.save(os.path.join(OUT, 'rt_rewards_logo.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    edge_strip()
    glimpse()
    waste_strip()
    card()
    logo()
    print('drew 5 pictures into', OUT)
