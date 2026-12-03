"""clinic_paint.py - the rest of the Age of War Clinic's picture (clinic_art.py): the cross plates, the tank's fluid and
the shape asleep in it, a keypad, a lock, a wireless mark, data plates, the coral and sage stripes, the studded rubber
floor, the speckled acoustic ceiling, a bar chart and the ward's sign. Painter signature as in cafe_paint.py."""
import math
from PIL import Image, ImageDraw, ImageFilter
from cafe_art import fit, frame, scanlines, grunge, BIG, PIXEL
from clinic_art import (IVORY, IVORY_D, SAGE, SAGE_D, CORAL, CORAL_D, GRAPHITE, INK, GLASS, CYAN, CYAN_D, AMBER,
                        screen, plus, lines)


def _cross(ground, mark):
    def paint(img, d, b, rnd):
        x0, y0, x1, y1 = b
        d.rectangle(b, fill=ground)
        plus(d, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.66, mark)
        grunge(img, b, rnd, 0.5)
    return paint


def fluid(img, d, b, rnd):
    """The treatment tank's fluid: teal, lighter at the top where the lamp is, rising bubbles."""
    x0, y0, x1, y1 = b
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0)
        d.line([(x0, y), (x1, y)], fill=(int(60 - 30 * t), int(200 - 90 * t), int(190 - 80 * t)))
    for _ in range(70):
        x, y, r = rnd.uniform(x0 + 10, x1 - 10), rnd.uniform(y0 + 10, y1 - 10), rnd.uniform(1.5, 5)
        d.ellipse((x - r, y - r, x + r, y + r), outline=(200, 255, 245), width=1)
    for k in range(3):
        x = x0 + (x1 - x0) * (0.25 + 0.25 * k)
        d.polygon([(x - 6, y0), (x + 6, y0), (x + 30, y1), (x - 30, y1)], fill=(110, 230, 215))
    img.paste(img.crop(b).filter(ImageFilter.GaussianBlur(1.2)), (x0, y0))


def body(img, d, b, rnd):
    """What floats in the regeneration tank: a sleeper drawn as a dark shape in the glow, ribbons of light round it."""
    fluid(img, d, b, rnd)
    x0, y0, x1, y1 = b
    cx, w = (x0 + x1) / 2, x1 - x0
    shade = (30, 110, 100)
    d.ellipse((cx - 18, y0 + 30, cx + 18, y0 + 74), fill=shade)
    d.polygon([(cx - 34, y0 + 84), (cx + 34, y0 + 84), (cx + 26, y0 + 190), (cx - 26, y0 + 190)], fill=shade)
    for s in (-1, 1):
        d.line([(cx + s * 34, y0 + 90), (cx + s * 46, y0 + 180)], fill=shade, width=14)
        d.line([(cx + s * 14, y0 + 190), (cx + s * 18, y1 - 30)], fill=shade, width=18)
    for k in range(3):
        pts = [(cx + 50 * math.sin(t * 0.21 + k * 2.1), y0 + 20 + t * 2.8) for t in range(100)]
        d.line(pts, fill=(160, 255, 230), width=2)


def keypad(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=GRAPHITE)
    w, h = (x1 - x0 - 20) / 3, (y1 - y0 - 16) / 2
    for i in range(3):
        for j in range(2):
            c = AMBER if (i + j) % 3 else IVORY
            d.rounded_rectangle((x0 + 6 + i * (w + 4), y0 + 6 + j * (h + 4), x0 + 6 + i * (w + 4) + w, y0 + 6 + j * (h + 4) + h), 5, fill=c)


def lock(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=GRAPHITE)
    d.arc((x0 + 18, y0 + 8, x1 - 18, y0 + 40), 180, 360, fill=AMBER, width=5)
    d.rounded_rectangle((x0 + 12, y0 + 26, x1 - 12, y1 - 8), 4, fill=AMBER)
    d.ellipse((x0 + 28, y0 + 36, x0 + 36, y0 + 44), fill=GRAPHITE)


def wave(img, d, b, rnd):
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    for k in range(3):
        r = 10 + k * 9
        d.arc((x0 + 14 - r, y0 + 32 - r, x0 + 14 + r, y0 + 32 + r), 300, 60, fill=CYAN, width=3)


def _plate(text):
    def paint(img, d, b, rnd):
        x0, y0, x1, y1 = b
        d.rectangle(b, fill=IVORY_D)
        frame(d, b, SAGE_D, 2)
        for x in (x0 + 8, x1 - 9):
            d.ellipse((x - 3, y0 + 13, x + 3, y0 + 19), fill=SAGE_D)
        fit(d, text, PIXEL, (x0 + 16, y0 + 6, x1 - 16, y1 - 6), INK, most=12)
        grunge(img, b, rnd, 0.4)
    return paint


def stripe(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=IVORY)
    for x in range(x0 - 64, x1 + 64, 32):
        d.polygon([(x, y1), (x + 14, y1), (x + 14 + (y1 - y0), y0), (x + (y1 - y0), y0)], fill=CORAL)
    grunge(img, b, rnd, 0.6)


def studs(img, d, b, rnd):
    """Studded rubber flooring, graphite, eight studs a side, so that it tiles."""
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(66, 68, 70))
    s = (x1 - x0) / 8
    for i in range(8):
        for j in range(8):
            cx, cy = x0 + (i + 0.5) * s, y0 + (j + 0.5) * s
            d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=(84, 86, 88), outline=(44, 46, 48), width=2)
            d.arc((cx - 8, cy - 8, cx + 8, cy + 8), 200, 290, fill=(110, 112, 114), width=2)
    grunge(img, b, rnd, 0.6)


def acoustic(img, d, b, rnd):
    """A speckled acoustic ceiling tile: ivory, pitted, a little uneven."""
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(222, 212, 192))
    for _ in range(900):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0.6, 1.8)
        v = rnd.randint(110, 170)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(v, v - 6, v - 16))
    grunge(img, b, rnd, 0.3)


def bars(img, d, b, rnd):
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    for k in range(7):
        h = 12 + (k * 17) % 50
        d.rectangle((x0 + 16 + k * 19, y1 - 14 - h, x0 + 28 + k * 19, y1 - 14), fill=CYAN if k % 3 else AMBER)
    scanlines(img, b)


def sign(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=IVORY)
    d.rectangle((x0, y1 - 26, x1, y1 - 14), fill=SAGE)
    plus(d, x0 + 40, (y0 + y1) / 2 - 8, 52, CORAL)
    fit(d, 'MANDATORY\nWELLNESS', BIG, (x0 + 80, y0 + 10, x1 - 12, y1 - 32), SAGE_D, spacing=0.0)
    frame(d, b, SAGE_D, 4)
    grunge(img, b, rnd, 0.7)


PAINT = {'cross': _cross(IVORY, CORAL), 'cross_sage': _cross(SAGE, IVORY), 'fluid': fluid, 'body': body, 'keypad': keypad,
         'lock': lock, 'wave': wave, 'stripe': stripe, 'studs': studs, 'acoustic': acoustic, 'bars': bars, 'sign': sign,
         'plate1': _plate('PROPERTY OF THE MINISTRY OF WELLNESS'), 'plate2': _plate('STERILE FIELD · DO NOT TOUCH'),
         'plate3': _plate('TREATMENT IS NOT OPTIONAL')}
