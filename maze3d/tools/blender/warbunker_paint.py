"""warbunker_paint.py - the War Bunker picture's printed parts and its two big screens (warbunker_art.py lays the sheet
out and paints the instrument screens): the stencilled header plates, hazard stripes, the emblem, the pads and the
keypad, the leader's broadcast, the InterTain show, the cassettes, the crates' labels, the deck plate and a warning.

Marco's InterTain shows a pin-up on its screen; ours shows an evening's variety: a singer at a microphone under a
spotlight, the curtains, the audience's heads. The leader is a profile in cyan duotone, rays behind him, the citadel
and its banners over a crowd: the screen people are made to listen to."""
import math
from cafe_art import fit, scanlines, grunge, BIG
from warbunker_art import (glyphs, text_rows, citadel, rust, glass, STEEL, STEEL_D, PAINT as PALE, RUST_D, GLASS, CYAN, CYAN_D,
                           AMBER, RED, YELLOW, INK)


def header(img, d, b, rnd, kind):
    """A header band's plate: the emblem, the place's name in glyphs, a rule, a sign of what the machine is for."""
    from PIL import ImageDraw
    rust(img, b, rnd)
    x0, y0, x1, y1 = b
    d = ImageDraw.Draw(img)
    citadel(d, x0 + 46, y1 - 18, 62, PALE, arc=PALE if kind == 1 else None)
    if kind == 2:                                                       # a laurel round it
        for s in (-1, 1):
            for k in range(5):
                a = math.radians(200 + k * 22) if s < 0 else math.radians(340 - k * 22)
                cx, cy = x0 + 46 + 40 * math.cos(a), y1 - 44 + 34 * math.sin(a) * -1
                d.ellipse((cx - 5, cy - 3, cx + 5, cy + 3), fill=PALE)
    glyphs(d, x0 + 96, y0 + 18, 30, 5, PALE, rnd, w=5)
    text_rows(d, x0 + 96, y0 + 60, x0 + 280, 1, 14, 16, PALE, rnd)
    d.rectangle((x0 + 296, y0 + 14, x0 + 300, y1 - 14), fill=PALE)
    cx, cy = x0 + 336, y0 + 46
    if kind == 1:                                                       # a sight
        d.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), outline=PALE, width=4)
        d.rectangle((cx - 6, cy - 6, cx + 6, cy + 6), outline=PALE, width=3)
    elif kind == 2:                                                     # a shield
        d.polygon([(cx - 18, cy - 22), (cx + 18, cy - 22), (cx + 18, cy), (cx, cy + 24), (cx - 18, cy)], outline=PALE, width=4)
        d.line([(cx, cy - 14), (cx, cy + 12)], fill=PALE, width=4)
    else:                                                               # a triangle
        d.polygon([(cx, cy - 22), (cx + 22, cy + 18), (cx - 22, cy + 18)], outline=PALE, width=4)
    text_rows(d, x0 + 372, y0 + 20, x1 - 14, 3, 12, 22, PALE, rnd)


def hazard(img, d, b, rnd):
    """Yellow and black, worn through to the steel at the edges and where boots and crates hit it."""
    from PIL import ImageDraw
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=INK)
    for k in range(-4, 12):
        x = x0 + k * 36
        d.polygon([(x, y1), (x + 18, y1), (x + 18 + (y1 - y0), y0), (x + (y1 - y0), y0)], fill=YELLOW)
    dd = ImageDraw.Draw(img, 'RGBA')
    for _ in range(140):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(1, 5)
        dd.ellipse((x - r, y - r, x + r, y + r), fill=STEEL + (rnd.randint(60, 200),))
    grunge(img, b, rnd, 1.0)


def emblem(img, d, b, rnd):
    from PIL import ImageDraw
    rust(img, b, rnd)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = b
    d.ellipse((x0 + 8, y0 + 8, x1 - 8, y1 - 8), outline=PALE, width=5)
    citadel(d, (x0 + x1) / 2, y1 - 28, 76, PALE)


def leader(img, d, b, rnd):
    """The broadcast: the leader in profile, looking up and out, in cyan duotone; rays, the citadel, banners, a crowd."""
    x0, y0, x1, y1 = b
    P = lambda pts: [(x0 + px, y0 + py) for px, py in pts]
    lit, mid, dark, deep = (170, 250, 240), (70, 190, 184), (14, 70, 74), (6, 30, 34)
    d.rectangle(b, fill=(8, 44, 48))
    cx, cy = x0 + 236, y0 + 40
    for k in range(18):                                                 # rays
        a0, a1 = math.radians(k * 20), math.radians(k * 20 + 10)
        d.polygon([(cx, cy), (cx + 500 * math.cos(a0), cy + 500 * math.sin(a0)), (cx + 500 * math.cos(a1), cy + 500 * math.sin(a1))],
                  fill=(16, 72, 76))
    citadel(d, x0 + 262, y1 - 40, 112, (50, 150, 146))
    for bx in (x0 + 196, x0 + 306):                                     # banners on their poles
        d.rectangle((bx - 1, y0 + 10, bx + 1, y1 - 40), fill=(50, 150, 146))
        d.polygon([(bx + 1, y0 + 22), (bx + 17, y0 + 22), (bx + 17, y0 + 84), (bx + 9, y0 + 76), (bx + 1, y0 + 84)], fill=mid)
        citadel(d, bx + 9, y0 + 56, 22, deep)
    for k in range(26):                                                 # the crowd
        hx, hy = x0 + 120 + k * 8 + rnd.uniform(-2, 2), y1 - 28 + rnd.uniform(-3, 3)
        d.ellipse((hx - 5, hy - 5, hx + 5, hy + 5), fill=deep)
        d.rectangle((hx - 6, hy + 3, hx + 6, y1), fill=deep)
    face = [(132, 68), (136, 80), (140, 88), (136, 93), (142, 101), (155, 113), (147, 118), (148, 124), (144, 128), (146, 133),
            (144, 142), (136, 150), (114, 153), (114, 164), (124, 178)]
    d.polygon(P([(66, 178), (58, 150), (52, 120), (54, 92), (64, 72), (100, 62)] + face + [(196, 188), (214, 224), (0, 224), (0, 192), (40, 182)]),
              fill=mid)
    d.polygon(P([(66, 178), (58, 150), (52, 120), (54, 92), (64, 74), (78, 100), (76, 140), (90, 160), (100, 182)]), fill=dark)   # shadow
    d.line(P(face[:13]), fill=lit, width=4)
    d.ellipse(P([(86, 98), (100, 120)]), fill=dark)                                                                    # the ear
    d.polygon(P([(124, 86), (136, 84), (136, 92), (126, 92)]), fill=deep)                                              # eye, brow
    d.line(P([(120, 82), (138, 78)]), fill=deep, width=3)
    d.line(P([(132, 136), (120, 140)]), fill=dark, width=2)
    d.polygon(P([(50, 84), (54, 54), (78, 36), (124, 32), (148, 42), (142, 64), (62, 86)]), fill=deep)                 # the cap
    d.polygon(P([(120, 62), (162, 64), (158, 72), (120, 72)]), fill=deep)
    d.line(P([(56, 78), (142, 64)]), fill=lit, width=3)
    citadel(d, x0 + 100, y0 + 58, 20, lit)
    d.polygon(P([(64, 162), (118, 158), (128, 184), (62, 188)]), fill=deep)                                            # the collar
    d.polygon(P([(4, 190), (54, 180), (60, 192), (8, 204)]), fill=lit)                                                 # an epaulette
    for k in range(3):                                                                                                # medals
        d.rectangle(P([(140 + k * 12, 196), (148 + k * 12, 208)]), fill=lit)
    glyphs(d, x1 - 66, y0 + 96, 18, 3, lit, rnd, w=4)
    d.rectangle((x0 + 4, y1 - 20, x1 - 4, y1 - 4), fill=deep)
    glyphs(d, x0 + 12, y1 - 18, 12, 14, CYAN, rnd)
    scanlines(img, b)


def show(img, d, b, rnd):
    """InterTain: an evening's variety. A singer in a long gown at a standing microphone, a spotlight, curtains, an audience."""
    from PIL import ImageDraw
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(40, 10, 52))
    dd = ImageDraw.Draw(img, 'RGBA')
    dd.polygon([(x0 + 150, y0), (x0 + 190, y0), (x0 + 250, y1 - 40), (x0 + 90, y1 - 40)], fill=(255, 200, 255, 60))      # the spotlight
    dd.ellipse((x0 + 90, y1 - 58, x0 + 250, y1 - 26), fill=(255, 210, 250, 90))
    d.rectangle((x0, y1 - 44, x1, y1), fill=(70, 20, 60))                                                             # the stage
    for s, xs in ((-1, x0), (1, x1)):                                                                                # the curtains
        for k in range(4):
            x = xs - s * (k * 14)
            d.polygon([(x, y0), (x - s * 16, y0), (x - s * 26 + s * k * 2, y1 - 44), (x - s * 8, y1 - 44)], fill=(150 - k * 15, 20, 60 + k * 6))
    for k in range(10):
        d.chord((x0 + k * 32 - 4, y0 - 18, x0 + k * 32 + 40, y0 + 22), 0, 180, fill=(170, 26, 70))
    sx, sy = x0 + 170, y1 - 42                                                                                        # the singer
    gown = (238, 120, 210)
    d.polygon([(sx - 8, sy - 92), (sx + 8, sy - 92), (sx + 12, sy - 60), (sx + 30, sy), (sx - 30, sy), (sx - 12, sy - 60)], fill=gown)
    d.ellipse((sx - 9, sy - 116, sx + 9, sy - 96), fill=(250, 210, 190))
    d.chord((sx - 12, sy - 122, sx + 14, sy - 98), 180, 360, fill=(60, 20, 30))                                       # her hair, up
    d.line([(sx + 6, sy - 86), (sx + 22, sy - 100)], fill=gown, width=5)                                             # an arm raised
    d.line([(sx - 6, sy - 86), (sx - 18, sy - 72), (sx - 26, sy - 84)], fill=gown, width=5)
    d.line([(sx - 26, sy - 84), (sx - 30, sy)], fill=(200, 200, 210), width=2)                                       # the stand
    d.ellipse((sx - 31, sy - 92, sx - 21, sy - 82), fill=(200, 200, 210))
    for k in range(6):                                                                                                # notes in the air
        nx, ny = sx + 40 + k * 18, sy - 110 + 12 * math.sin(k)
        d.ellipse((nx, ny, nx + 8, ny + 6), fill=(120, 240, 230))
        d.line([(nx + 8, ny + 3), (nx + 8, ny - 14)], fill=(120, 240, 230), width=2)
    for k in range(18):                                                                                               # the audience
        hx = x0 + 8 + k * 18 + rnd.uniform(-3, 3)
        d.ellipse((hx - 8, y1 - 24, hx + 8, y1 - 6), fill=(16, 4, 22))
        d.rectangle((hx - 10, y1 - 10, hx + 10, y1), fill=(16, 4, 22))
    glyphs(d, x0 + 214, y0 + 30, 16, 4, (255, 140, 230), rnd, w=4)
    citadel(d, x1 - 40, y0 + 80, 36, (255, 140, 230))
    scanlines(img, b)


def hand(img, d, b, rnd):
    glass(d, b)
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 14
    d.rounded_rectangle((cx - 24, cy - 14, cx + 24, cy + 34), 10, outline=CYAN, width=3)
    for k, (dx, L) in enumerate(((-21, 30), (-8, 44), (5, 46), (18, 38))):
        d.rounded_rectangle((cx + dx - 5, cy - 14 - L, cx + dx + 5, cy - 10), 5, outline=CYAN, width=3)
    d.line([(cx - 24, cy + 6), (cx - 42, cy - 18)], fill=CYAN, width=8)
    d.ellipse((cx - 6, cy + 4, cx + 6, cy + 16), outline=CYAN, width=2)
    for c in ((x0 + 8, y0 + 8), (x1 - 8, y0 + 8), (x0 + 8, y1 - 8), (x1 - 8, y1 - 8)):
        sx, sy = (1 if c[0] < cx else -1), (1 if c[1] < cy else -1)
        d.line([(c[0], c[1] + sy * 14), c, (c[0] + sx * 14, c[1])], fill=CYAN, width=3)
    scanlines(img, b)


def finger(img, d, b, rnd):
    glass(d, b)
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) / 2, y0 + 54
    for k in range(7):
        r = 6 + k * 5
        d.arc((cx - r * 0.8, cy - r, cx + r * 0.8, cy + r), 200 - k * 6, 520 - k * 9, fill=CYAN, width=2)
    d.rectangle((x0 + 18, y1 - 20, x1 - 18, y1 - 12), fill=AMBER)
    scanlines(img, b)


def keypad(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(24, 26, 26))
    for k in range(9):
        kx, ky = x0 + 10 + (k % 3) * 38, y0 + 10 + (k // 3) * 38
        d.rounded_rectangle((kx, ky, kx + 32, ky + 32), 5, fill=GLASS, outline=CYAN_D, width=2)
        glyphs(d, kx + 10, ky + 7, 18, 1, CYAN, rnd, w=3)


def tapes(img, d, b, rnd):
    """InterTain's library: cassette spines in a row, every colour of an evening in."""
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(20, 18, 16))
    cols = [(150, 40, 40), (170, 40, 110), (110, 50, 150), (50, 70, 160), (40, 130, 140), (60, 140, 70), (140, 130, 40), (190, 100, 30)]
    w = (x1 - x0 - 8) / len(cols)
    for k, c in enumerate(cols):
        sx = x0 + 4 + k * w
        d.rectangle((sx + 1, y0 + 6, sx + w - 2, y1 - 6), fill=c)
        d.rectangle((sx + 3, y0 + 14, sx + w - 4, y0 + 24), fill=(230, 220, 200))
        for j in range(5):
            glyphs(d, sx + 3, y0 + 32 + j * 16, 9, 1, (230, 220, 200), rnd, w=2)


def icon(d, k, cx, cy, s, c):
    """The six things the requisition station hands out, as stencils: a vest, a rifle, a grenade, a medkit, a round
    of ammunition, a ration."""
    h = s / 2
    if k == 0:
        d.polygon([(cx - h * 0.8, cy - h), (cx - h * 0.3, cy - h), (cx, cy - h * 0.6), (cx + h * 0.3, cy - h), (cx + h * 0.8, cy - h),
                   (cx + h * 0.8, cy + h), (cx - h * 0.8, cy + h)], outline=c, width=3)
    elif k == 1:
        d.rectangle((cx - h, cy - h * 0.15, cx + h * 0.6, cy + h * 0.15), fill=c)
        d.rectangle((cx + h * 0.6, cy - h * 0.08, cx + h, cy + h * 0.02), fill=c)
        d.polygon([(cx - h * 0.2, cy + h * 0.15), (cx, cy + h * 0.15), (cx - h * 0.1, cy + h * 0.7), (cx - h * 0.35, cy + h * 0.7)], fill=c)
        d.polygon([(cx - h, cy - h * 0.15), (cx - h * 0.6, cy), (cx - h, cy + h * 0.5)], fill=c)
    elif k == 2:
        d.ellipse((cx - h * 0.6, cy - h * 0.4, cx + h * 0.6, cy + h), outline=c, width=3)
        d.rectangle((cx - h * 0.25, cy - h * 0.75, cx + h * 0.25, cy - h * 0.4), fill=c)
        d.arc((cx, cy - h, cx + h * 0.7, cy - h * 0.4), 180, 360, fill=c, width=3)
    elif k == 3:
        d.rectangle((cx - h * 0.25, cy - h * 0.8, cx + h * 0.25, cy + h * 0.8), fill=c)
        d.rectangle((cx - h * 0.8, cy - h * 0.25, cx + h * 0.8, cy + h * 0.25), fill=c)
    elif k == 4:
        for dx in (-h * 0.5, 0, h * 0.5):
            d.rectangle((cx + dx - h * 0.15, cy - h * 0.4, cx + dx + h * 0.15, cy + h * 0.9), fill=c)
            d.pieslice((cx + dx - h * 0.15, cy - h * 0.9, cx + dx + h * 0.15, cy - h * 0.1), 180, 360, fill=c)
    else:
        d.rectangle((cx - h * 0.8, cy - h * 0.5, cx + h * 0.8, cy + h * 0.7), outline=c, width=3)
        d.line([(cx - h * 0.8, cy - h * 0.1), (cx + h * 0.8, cy - h * 0.1)], fill=c, width=3)


def crate_label(k):
    def paint(img, d, b, rnd):
        x0, y0, x1, y1 = b
        d.rectangle(b, fill=(66, 70, 40))
        icon(d, k, (x0 + x1) / 2, (y0 + y1) / 2, 40, PALE)
        grunge(img, b, rnd, 1.2)
    return paint


def deck(img, d, b, rnd):
    """Diamond plate, rusted: the bunker's floors."""
    from PIL import ImageDraw
    rust(img, b, rnd, base=(92, 86, 78), amount=0.8)
    dd = ImageDraw.Draw(img, 'RGBA')
    x0, y0, x1, y1 = b
    for j in range(0, 16):
        for i in range(0, 16):
            cx, cy = x0 + i * 16 + (8 if j % 2 else 0), y0 + j * 16 + 8
            a = math.pi / 4 if (i + j) % 2 else -math.pi / 4
            p = [(cx + 6 * math.cos(a) + 2 * math.cos(a + math.pi / 2) * s1, cy + 6 * math.sin(a) + 2 * math.sin(a + math.pi / 2) * s1)
                 for s1 in (1, -1)]
            q = [(cx - 6 * math.cos(a) + 2 * math.cos(a + math.pi / 2) * s1, cy - 6 * math.sin(a) + 2 * math.sin(a + math.pi / 2) * s1)
                 for s1 in (-1, 1)]
            dd.polygon(p + q, fill=(150, 142, 130, 150))
            dd.line([q[1], p[0]], fill=(30, 26, 22, 120), width=1)


def stencil(img, d, b, rnd):
    from PIL import ImageDraw
    rust(img, b, rnd)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = b
    glyphs(d, x0 + 16, y0 + 12, 40, 4, PALE, rnd, w=7)
    fit(d, '7-B', BIG, (x1 - 70, y0 + 8, x1 - 10, y1 - 8), PALE)


def warn(img, d, b, rnd):
    from PIL import ImageDraw
    rust(img, b, rnd)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = b
    cx = (x0 + x1) / 2
    d.polygon([(cx, y0 + 12), (x1 - 10, y1 - 14), (x0 + 10, y1 - 14)], fill=YELLOW, outline=INK)
    for k in range(3):
        a = math.radians(-90 + k * 120)
        d.pieslice((cx - 26, y0 + 54 - 26 + 18, cx + 26, y0 + 54 + 26 + 18), math.degrees(a) - 30, math.degrees(a) + 30, fill=INK)
    d.ellipse((cx - 8, y0 + 64, cx + 8, y0 + 80), fill=YELLOW)
    d.ellipse((cx - 5, y0 + 67, cx + 5, y0 + 77), fill=INK)
    grunge(img, b, rnd, 1.0)


PAINT = dict(header1=lambda i, d, b, r: header(i, d, b, r, 1), header2=lambda i, d, b, r: header(i, d, b, r, 2),
             header3=lambda i, d, b, r: header(i, d, b, r, 3), hazard=hazard, emblem=emblem, leader=leader, show=show,
             hand=hand, finger=finger, keypad=keypad, tapes=tapes, deck=deck, stencil=stencil, warn=warn,
             **{'icon%d' % k: crate_label(k) for k in range(6)})
