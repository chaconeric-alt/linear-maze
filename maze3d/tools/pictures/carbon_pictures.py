"""carbon_pictures.py - the Carbon House's panel pictures (SPEC.md 4.12, "Pictures"), drawn with Pillow into
games/havenot/pictures/:

- carbon_house_crest.png: Garrison 7's letterhead, the shield with the carbon ring and the tower, and the House's name;
- citadel_seal.png: the Citadel's round seal (FEEDS YOU, KEEPS YOU) on the Loyalty Evaluation's screen;
- cam_ordnance.jpg: Security Control's camera 14, the Ordnance Store and the rubble in the Armory's side door, made
  from a screenshot of the game with --still (the screenshot is taken with:
  godot --rendering-driver opengl3 --path . --resolution 1280x720 -- --level=carbon_house --at=44,19,1.2,-1.4
  --yaw=80 --pitch=-16 --calm --god --nohud --frames=40 --shot=/tmp/ordnance.png).

Everything is drawn at twice the size and shrunk, for smooth edges. Fonts are the repository's own.

    python3 tools/pictures/carbon_pictures.py [--still /tmp/ordnance.png]
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'havenot', 'pictures')
BOLD = os.path.join(ROOT, 'tools', 'blender', 'fonts', 'BigShoulders-Bold.ttf')
PIXEL = os.path.join(ROOT, 'tools', 'blender', 'fonts', 'Silkscreen-Regular.ttf')

BONE = (235, 224, 199, 255)
AMBER = (232, 162, 58, 255)
CHAR = (30, 32, 30, 255)
RED = (196, 38, 28, 255)
DARK_RED = (52, 12, 10, 255)


def font(path, size):
    return ImageFont.truetype(path, size)


def spaced(d, xy, text, f, fill, track):
    """Text with `track` pixels between its letters; returns the x it ends at."""
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + track
    return x - track


def spaced_width(d, text, f, track):
    return sum(d.textlength(ch, font=f) for ch in text) + track * (len(text) - 1)


# ------------------------------------------------------------------ the crest
def shield(cx, top, w, h):
    """A heater shield's outline: straight sides for half its height, then curving to the point."""
    pts = [(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h * 0.48)]
    for i in range(1, 25):
        t = i / 24.0
        pts.append((cx + w / 2 * (1 - t) ** 1.6, top + h * 0.48 + h * 0.52 * math.sin(t * math.pi / 2)))
    pts += [(cx - x + cx, y) for (x, y) in reversed(pts[2:-1])]
    return pts


def hexagon(cx, cy, r, turn=0.0):
    return [(cx + r * math.cos(math.radians(60 * i + turn)), cy + r * math.sin(math.radians(60 * i + turn))) for i in range(6)]


def tower(d, cx, base, w, h, fill, hole):
    """A squat tower with three merlons and an arched door."""
    d.rectangle((cx - w / 2, base - h, cx + w / 2, base), fill=fill)
    m = w / 5.0
    for i in (0, 2, 4):
        x = cx - w / 2 + i * m
        d.rectangle((x, base - h - m * 0.9, x + m, base - h), fill=fill)
    dw = w * 0.32
    d.rectangle((cx - dw / 2, base - h * 0.42, cx + dw / 2, base), fill=hole)
    d.ellipse((cx - dw / 2, base - h * 0.42 - dw / 2, cx + dw / 2, base - h * 0.42 + dw / 2), fill=hole)
    d.rectangle((cx - w * 0.33, base - h * 0.78, cx - w * 0.2, base - h * 0.62), fill=hole)     # arrow slits
    d.rectangle((cx + w * 0.2, base - h * 0.78, cx + w * 0.33, base - h * 0.62), fill=hole)


def crest():
    S = 2
    W, H = 1800 * S, 400 * S
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, top, sw, sh = 200 * S, 24 * S, 300 * S, 352 * S
    d.polygon(shield(cx, top, sw + 28 * S, sh + 18 * S), fill=AMBER)
    d.polygon(shield(cx, top + 9 * S, sw, sh), fill=CHAR)
    hx, hy, hr = cx, top + 150 * S, 104 * S
    d.polygon(hexagon(hx, hy, hr, 30), outline=AMBER, width=14 * S)
    inner = hexagon(hx, hy, hr - 30 * S, 30)
    for i in (0, 2, 4):                                    # the ring's double bonds
        a, b = inner[i], inner[(i + 1) % 6]
        a = (a[0] + (b[0] - a[0]) * 0.18, a[1] + (b[1] - a[1]) * 0.18)
        b = (b[0] + (a[0] - b[0]) * 0.18, b[1] + (a[1] - b[1]) * 0.18)
        d.line([a, b], fill=AMBER, width=9 * S)
    tower(d, hx, hy + 44 * S, 70 * S, 70 * S, BONE, CHAR)
    f7 = font(BOLD, 64 * S)
    w7 = d.textlength('VII', font=f7)
    d.text((cx - w7 / 2, top + 262 * S), 'VII', font=f7, fill=BONE)
    # the name
    x0 = 420 * S
    big = font(BOLD, 132 * S)
    spaced(d, (x0, 52 * S), 'THE CARBON HOUSE', big, BONE, 6 * S)
    end = x0 + spaced_width(d, 'THE CARBON HOUSE', big, 6 * S)
    d.rectangle((x0, 214 * S, end, 222 * S), fill=AMBER)
    mid = font(BOLD, 54 * S)
    spaced(d, (x0, 238 * S), 'GARRISON 7 · CENTRAL COMMAND', mid, AMBER, 9 * S)
    small = font(BOLD, 40 * S)
    spaced(d, (x0, 312 * S), 'BY ORDER OF THE CITADEL', small, RED, 12 * S)
    box = img.getbbox()
    img = img.crop((0, 0, box[2] + 16 * S, H))
    return img.resize((img.width // S, img.height // S), Image.LANCZOS)


# ------------------------------------------------------------------ the seal
def arc_text(img, text, f, cx, cy, r, centre_deg, fill, outward=True, track=0):
    """Letters round a circle, centred on `centre_deg` (clockwise from the top): read clockwise with their tops out
    (the upper arc), or anticlockwise with their tops in (the lower arc, so it reads upright)."""
    d = ImageDraw.Draw(img)
    widths = [d.textlength(ch, font=f) + track for ch in text]
    total = sum(widths) - track
    span = math.degrees(total / r)
    a = centre_deg - span / 2 if outward else centre_deg + span / 2
    asc = f.getbbox('H')[3]
    for ch, w in zip(text, widths):
        step = math.degrees(w / r)
        mid = a + (step / 2 if outward else -step / 2)
        tile = Image.new('RGBA', (int(w * 2 + 40), int(asc * 2 + 40)), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((tile.width / 2 - (w - track) / 2, tile.height / 2 - asc * 0.55), ch, font=f, fill=fill)
        rot = tile.rotate(-mid if outward else -(mid - 180), resample=Image.BICUBIC)
        t = math.radians(mid)
        px, py = cx + r * math.sin(t), cy - r * math.cos(t)
        img.alpha_composite(rot, (int(px - rot.width / 2), int(py - rot.height / 2)))
        a += step if outward else -step


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        t = math.radians(i * 36 - 90)
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    d.polygon(pts, fill=fill)


def seal():
    S = 2
    N = 800 * S
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = N / 2
    d.ellipse((8 * S, 8 * S, N - 8 * S, N - 8 * S), fill=RED)
    d.ellipse((24 * S, 24 * S, N - 24 * S, N - 24 * S), fill=DARK_RED)
    d.ellipse((150 * S, 150 * S, N - 150 * S, N - 150 * S), outline=RED, width=8 * S)
    d.ellipse((164 * S, 164 * S, N - 164 * S, N - 164 * S), fill=(30, 8, 7, 255))
    f = font(BOLD, 84 * S)
    arc_text(img, 'THE CITADEL FEEDS YOU', f, c, c, 312 * S, 0, BONE, True, 6 * S)
    arc_text(img, 'THE CITADEL KEEPS YOU', f, c, c, 296 * S, 180, BONE, False, 6 * S)
    for deg in (90, 270):
        t = math.radians(deg)
        star(d, c + 302 * S * math.sin(t), c - 302 * S * math.cos(t), 30 * S, AMBER)
    # the sun behind the citadel, and its rays
    sy = c + 10 * S
    for i in range(17):
        t = math.radians(-90 - 80 + i * 10)
        r0, r1 = 120 * S, 210 * S if i % 2 == 0 else 180 * S
        d.line([(c + r0 * math.cos(t), sy + r0 * math.sin(t)), (c + r1 * math.cos(t), sy + r1 * math.sin(t))],
               fill=AMBER, width=10 * S)
    d.pieslice((c - 104 * S, sy - 104 * S, c + 104 * S, sy + 104 * S), 180, 360, fill=AMBER)
    # the citadel: four tiers and a gate
    base = c + 150 * S
    for i, (w, h) in enumerate(((420, 58), (320, 54), (220, 50), (120, 46))):
        y1 = base - sum(hh for _, hh in ((420, 58), (320, 54), (220, 50), (120, 46))[:i]) * S
        d.rectangle((c - w / 2 * S, y1 - h * S, c + w / 2 * S, y1), fill=BONE)
        d.line([(c - w / 2 * S, y1 - 3 * S), (c + w / 2 * S, y1 - 3 * S)], fill=(150, 140, 120, 255), width=4 * S)
    gw = 54 * S
    d.rectangle((c - gw / 2, base - 70 * S, c + gw / 2, base), fill=(30, 8, 7, 255))
    d.ellipse((c - gw / 2, base - 70 * S - gw / 2, c + gw / 2, base - 70 * S + gw / 2), fill=(30, 8, 7, 255))
    # the eye at its top
    ey = base - 208 * S - 52 * S
    d.ellipse((c - 46 * S, ey - 22 * S, c + 46 * S, ey + 22 * S), fill=DARK_RED, outline=RED, width=5 * S)
    d.ellipse((c - 15 * S, ey - 15 * S, c + 15 * S, ey + 15 * S), fill=AMBER)
    return img.resize((N // S, N // S), Image.LANCZOS)


# ------------------------------------------------------------------ the camera still
def still(shot):
    """A security camera's frame from a screenshot: the room cropped away from the player's gun, brightened, turned
    green and grey, grained, lined and lettered."""
    rnd = random.Random(14)
    src = Image.open(shot).convert('RGB').crop((110, 60, 740, 414)).resize((960, 540), Image.BICUBIC)
    g = ImageOps.autocontrast(ImageOps.grayscale(src), cutoff=1)
    g = g.point(lambda v: int(255 * (v / 255.0) ** 0.62))
    g = g.filter(ImageFilter.GaussianBlur(0.8))
    img = ImageOps.colorize(g, (4, 14, 8), (196, 236, 200)).convert('RGBA')
    px = img.load()
    for y in range(img.height):                         # grain, and every other line darker
        dim = 0.78 if y % 3 == 0 else 1.0
        for x in range(0, img.width):
            r, gg, b, a = px[x, y]
            n = rnd.randint(-14, 14)
            px[x, y] = (max(0, min(255, int(r * dim) + n)), max(0, min(255, int(gg * dim) + n)),
                        max(0, min(255, int(b * dim) + n)), 255)
    vig = Image.new('L', img.size, 0)
    ImageDraw.Draw(vig).ellipse((-180, -140, img.width + 180, img.height + 140), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(90))
    img = Image.composite(img, Image.new('RGBA', img.size, (0, 0, 0, 255)), vig)
    d = ImageDraw.Draw(img)
    f = font(PIXEL, 22)
    d.text((24, 18), 'CAM 14   ORDNANCE STORE', font=f, fill=(220, 255, 220, 255))
    d.text((24, 496), 'SECTOR 3 · ARMORY SIDE DOOR', font=f, fill=(220, 255, 220, 255))
    d.ellipse((img.width - 132, 22, img.width - 114, 40), fill=(230, 40, 30, 255))
    d.text((img.width - 104, 18), 'REC', font=f, fill=(230, 40, 30, 255))
    d.text((img.width - 196, 496), '03:17:42', font=f, fill=(220, 255, 220, 255))
    for (x, y, sx, sy) in ((16, 12, 1, 1), (img.width - 16, 12, -1, 1), (16, img.height - 12, 1, -1),
                           (img.width - 16, img.height - 12, -1, -1)):
        d.line([(x, y), (x + 40 * sx, y)], fill=(220, 255, 220, 255), width=3)
        d.line([(x, y), (x, y + 40 * sy)], fill=(220, 255, 220, 255), width=3)
    return img.convert('RGB')


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    crest().save(os.path.join(OUT, 'carbon_house_crest.png'))
    seal().save(os.path.join(OUT, 'citadel_seal.png'))
    if '--still' in argv:
        still(argv[argv.index('--still') + 1]).save(os.path.join(OUT, 'cam_ordnance.jpg'), quality=72)
    print('pictures written to', OUT)


if __name__ == '__main__':
    main(sys.argv[1:])
