"""robotorium_lz1_pictures.py - Landing Zone 1's lit panels, drawn with Pillow into games/havenot/pictures/ (the
Robotorium design's "Landing zone signage"):

- rt_totem_head.png, rt_totem_a.png, rt_totem_b.png, rt_totem_c.png: the directory totem's four panels (YOU ARE HERE;
  Concourse A's shops and their taglines; Concourse B's, with SEALED AGAINST INFECTION stuck across them; Concourse C's,
  dead, cracked, NO scratched into the glass);
- rt_plate_map.png: the Security Office's plan of the plate, its threat status (A amber, B white and sealed, C red,
  Area X black) and Landing Zone 1 marked YOU ARE HERE.

Their words are the words file's (games/havenot/words/robotorium.json, rt.lz1.totem.* and rt.lz1.map.*): change them
there and draw again. A panel's first line is its heading; each line after it is a shop, "Name: tagline"; a line in
[brackets] is for the panel that reads it out, not drawn. Drawn from fixed seeds, so a rebuild draws the same pictures.

    python3 tools/pictures/robotorium_lz1_pictures.py
"""
import json
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'havenot', 'pictures')
FONTS = os.path.join(ROOT, 'tools', 'blender', 'fonts')
BOLD = os.path.join(FONTS, 'BigShoulders-Bold.ttf')
ROUND = os.path.join(FONTS, 'Righteous-Regular.ttf')
WORDS = json.load(open(os.path.join(ROOT, 'games', 'havenot', 'words', 'robotorium.json')))
NAVY, GOLD, CREAM = (16, 22, 54), (232, 184, 74), (244, 236, 214)
AMBER, RED, WHITE, PINK = (255, 170, 40), (225, 40, 30), (235, 240, 245), (255, 110, 190)


def word(key):
    return WORDS['rt.lz1.' + key]


def font(path, size):
    return ImageFont.truetype(path, size)


def panel(w, h, top=(28, 36, 84), bottom=NAVY):
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    d.rectangle([6, 6, w - 7, h - 7], outline=GOLD, width=4)
    return im, d


def pyramid(d, cx, cy, r, fill):
    """The Robotorium's mark: an upside-down pyramid, a point down."""
    d.polygon([(cx - r, cy - r * 0.7), (cx + r, cy - r * 0.7), (cx, cy + r * 0.8)], fill=fill)
    d.line([(cx - r * 0.5, cy - r * 0.15), (cx + r * 0.5, cy - r * 0.15)], fill=NAVY, width=max(2, int(r / 8)))


def fit(d, text, path, size, width):
    """The biggest font at most `size` that sets `text` within `width`."""
    while size > 10:
        f = font(path, size)
        if d.textlength(text, font=f) <= width:
            return f
        size -= 2
    return font(path, 10)


def head():
    w, h = 1024, 286
    im, d = panel(w, h)
    pyramid(d, 120, 143, 70, GOLD)
    d.ellipse([200, 115, 256, 171], fill=RED)                        # the red dot: you
    d.ellipse([214, 129, 242, 157], fill=(255, 120, 100))
    f = fit(d, word('totem.head'), BOLD, 120, w - 320)
    d.text((290, 143), word('totem.head'), font=f, fill=CREAM, anchor='lm')
    im.save(os.path.join(OUT, 'rt_totem_head.png'))


def shops(key):
    lines = [l for l in word(key).split('\n') if not l.startswith('[')]
    return lines[0], [tuple(l.split(': ', 1)) if ': ' in l else (l, '') for l in lines[1:]]


def concourse(key, accent, path, h=693):
    title, rows = shops(key)
    return listing(title, rows, accent, h)


def listing(title, rows, accent, h=693):
    """A totem's panel of shops: the heading on a band of `accent`, then each (name, tagline) in one column or two
    (Concourse A's own totems use it too, robotorium_a_pictures.py)."""
    w = 1024
    im, d = panel(w, h)
    d.rectangle([6, 6, w - 7, 112], fill=accent)
    d.text((w // 2, 60), title, font=fit(d, title, BOLD, 84, w - 80), fill=NAVY, anchor='mm')
    n = len(rows)
    col = 2 if n > 5 else 1
    per = math.ceil(n / col)
    cw = (w - 80) // col
    rh = (h - 150) // per
    fn, ft = font(ROUND, min(36, int(rh * 0.42))), font(ROUND, min(26, int(rh * 0.32)))
    for i, (name, tag) in enumerate(rows):
        x = 44 + (i // per) * cw
        y = 134 + (i % per) * rh
        d.ellipse([x, y + 10, x + 14, y + 24], fill=accent)
        d.text((x + 26, y), name, font=fit(d, name, ROUND, fn.size, cw - 40), fill=CREAM)
        if tag:
            d.text((x + 26, y + int(rh * 0.48)), tag, font=fit(d, tag, ROUND, ft.size, cw - 40), fill=accent)
    return im, d


def sticker(im, text):
    """A red sticker slapped across the whole panel, a little crooked, its corners lifting."""
    w, h = im.size
    s = Image.new('RGBA', (int(w * 1.1), 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.rectangle([0, 0, s.width - 1, 149], fill=(205, 28, 22, 245))
    d.rectangle([10, 10, s.width - 11, 139], outline=(255, 235, 220, 255), width=5)
    d.text((s.width // 2, 75), text, font=fit(d, text, BOLD, 104, s.width - 80), fill=(255, 245, 235, 255), anchor='mm')
    s = s.rotate(-9, expand=True, resample=Image.BICUBIC)
    im.paste(s, ((w - s.width) // 2, (h - s.height) // 2 + 30), s)


def dead_c():
    """Concourse C's panel, dead: its heading half lit, the glass cracked from a blow, NO gouged into it."""
    w, h = 1024, 572
    rnd = random.Random(3)
    im, d = panel(w, h, top=(10, 10, 14), bottom=(4, 4, 6))
    title = word('totem.c').split('\n')[0]
    f = fit(d, title, BOLD, 84, w - 80)
    d.rectangle([6, 6, w - 7, 112], fill=(60, 14, 12))
    d.text((w // 2, 60), title, font=f, fill=(120, 40, 34), anchor='mm')
    cx, cy = 690, 330                                                  # the cracks, from where it was struck
    for k in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        x, y = cx, cy
        for s in range(rnd.randint(4, 8)):
            nx, ny = x + math.cos(a) * rnd.uniform(30, 90), y + math.sin(a) * rnd.uniform(30, 90)
            d.line([(x, y), (nx, ny)], fill=(150, 155, 165), width=2)
            x, y, a = nx, ny, a + rnd.uniform(-0.5, 0.5)
    for r in (22, 46):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(140, 145, 150), width=2)
    no = word('totem.c_scratch')                                       # gouged in: thin, doubled, ragged strokes
    s = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(s)
    for k in range(4):
        sd.text((300 + rnd.randint(-5, 5), 340 + rnd.randint(-4, 4)), no, font=font(BOLD, 300),
                fill=(0, 0, 0, 0), stroke_width=2, stroke_fill=(215, 215, 205, 200), anchor='mm')
    im.paste(s, (0, 0), s)
    im.save(os.path.join(OUT, 'rt_totem_c.png'))


def plate_map():
    """The plate seen from above, a triangle: the landing zones at its corners, the concourses along its edges, Area X
    the triangle in its middle; each coloured as its threat stands, and a key."""
    w, h = 1200, 800
    im, d = panel(w, h, top=(10, 14, 30), bottom=(6, 8, 18))
    for x in range(30, w - 30, 40):                                    # a plan's grid
        d.line([(x, 20), (x, h - 20)], fill=(22, 30, 56))
    for y in range(20, h - 20, 40):
        d.line([(20, y), (w - 20, y)], fill=(22, 30, 56))
    d.text((40, 30), word('map.title'), font=font(BOLD, 56), fill=CREAM)
    lz1, lz2, lz3 = (150, 690), (790, 690), (470, 136)                 # counter-clockwise from Landing Zone 1
    cx, cy = (lz1[0] + lz2[0] + lz3[0]) / 3, (lz1[1] + lz2[1] + lz3[1]) / 3
    inner = lambda p, k: (cx + (p[0] - cx) * k, cy + (p[1] - cy) * k)
    edges = (('a', lz1, lz2, AMBER, NAVY), ('b', lz2, lz3, WHITE, NAVY), ('c', lz3, lz1, RED, CREAM))
    for name, p, q, colour, ink in edges:                               # each concourse a band along its edge
        d.polygon([p, q, inner(q, 0.66), inner(p, 0.66)], fill=colour, outline=(10, 14, 30))
        mx, my = (p[0] + q[0] + inner(p, 0.66)[0] + inner(q, 0.66)[0]) / 4, (p[1] + q[1] + inner(p, 0.66)[1] + inner(q, 0.66)[1]) / 4
        ang = math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))
        ang = ang if -90 <= ang <= 90 else ang + 180
        lab = Image.new('RGBA', (440, 64), (0, 0, 0, 0))
        text = word('map.' + name) + ('  ' + word('map.sealed') if name == 'b' else '')
        ImageDraw.Draw(lab).text((220, 32), text, font=fit(ImageDraw.Draw(lab), text, BOLD, 44, 420), fill=ink, anchor='mm')
        lab = lab.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.paste(lab, (int(mx - lab.width / 2), int(my - lab.height / 2)), lab)
    tri = [inner(lz1, 0.52), inner(lz2, 0.52), inner(lz3, 0.52)]       # Area X: the triangle in the middle, black
    d.polygon(tri, fill=(0, 0, 0), outline=GOLD)
    d.text((cx, cy + 18), word('map.x'), font=font(BOLD, 40), fill=GOLD, anchor='mm')
    for key, (x, y) in (('lz1', lz1), ('lz2', lz2), ('lz3', lz3)):
        d.ellipse([x - 46, y - 46, x + 46, y + 46], fill=(40, 60, 120), outline=GOLD, width=4)
        d.text((x, y), word('map.' + key), font=font(BOLD, 36), fill=CREAM, anchor='mm')
    d.ellipse([lz1[0] - 64, lz1[1] - 64, lz1[0] + 64, lz1[1] + 64], outline=RED, width=6)     # you
    d.text((lz1[0] + 72, lz1[1] + 62), word('map.here'), font=font(BOLD, 36), fill=RED, anchor='lm')
    kx, ky = 880, 170
    for (line, colour) in zip(word('map.key'), (AMBER, WHITE, RED, (0, 0, 0))):
        d.rectangle([kx, ky, kx + 40, ky + 40], fill=colour, outline=GOLD, width=2)
        d.text((kx + 54, ky + 20), line, font=fit(d, line, BOLD, 30, w - kx - 90), fill=CREAM, anchor='lm')
        ky += 70
    pyramid(d, w - 90, h - 90, 46, GOLD)
    im.save(os.path.join(OUT, 'rt_plate_map.png'))


def main():
    head()
    im, d = concourse('totem.a', AMBER, 'a')
    im.save(os.path.join(OUT, 'rt_totem_a.png'))
    im, d = concourse('totem.b', (245, 205, 220), 'b')
    sticker(im, word('totem.b_sticker'))
    im.save(os.path.join(OUT, 'rt_totem_b.png'))
    dead_c()
    plate_map()
    print('wrote the totem panels and the plate map')


if __name__ == '__main__':
    main()
