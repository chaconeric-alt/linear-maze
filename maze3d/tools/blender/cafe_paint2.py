"""cafe_paint2.py - the rest of the Exalted Cup's graphics sheet: livery, data plates, hazard stripes, the machine's eye,
a gauge, the slogan banners, the floor medallion and the cup-mural tile. Same painter signature as cafe_paint.py."""
import math
from cafe_art import (fit, cup, frame, scanlines, grunge, BIG, ERICA, PIXEL, CREAM, CREAM_D, PAPER, RED, RED_D, ORANGE,
                      TEAL, TEAL_D, INK, AMBER, CYAN, STEEL, STEEL_D)


def drone(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=TEAL)
    for x in range(x0 - 40, x0 + 40, 16):                       # red and cream stripes at each end
        d.polygon([(x, y1), (x + 8, y1), (x + 40, y0), (x + 32, y0)], fill=RED)
        d.polygon([(x1 - (x - x0) - 40, y1), (x1 - (x - x0) - 32, y1), (x1 - (x - x0), y0), (x1 - (x - x0) - 8, y0)], fill=RED)
    d.rectangle((x0 + 44, y0 + 6, x1 - 44, y1 - 6), fill=TEAL)
    fit(d, 'EXALTED CUP · DELIVERY', BIG, (x0 + 50, y0 + 10, x1 - 50, y1 - 10), CREAM)
    grunge(img, b, rnd, 0.6)


def _plate(text):
    def paint(img, d, b, rnd):
        x0, y0, x1, y1 = b
        for y in range(y0, y1):                                 # brushed steel: a stripe of grain per row
            v = 160 + int(18 * math.sin(y * 1.7)) + rnd.randint(-6, 6)
            d.line([(x0, y), (x1 - 1, y)], fill=(v, v, v - 4))
        frame(d, b, STEEL_D, 2)
        for x in (x0 + 8, x1 - 9):
            d.ellipse((x - 3, y0 + 13, x + 3, y0 + 19), fill=STEEL_D)
        fit(d, text, PIXEL, (x0 + 16, y0 + 6, x1 - 16, y1 - 6), INK, most=12)
        grunge(img, b, rnd, 0.4)
    return paint


def hazard(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=CREAM)
    for x in range(x0 - 64, x1 + 64, 32):
        d.polygon([(x, y1), (x + 16, y1), (x + 16 + (y1 - y0), y0), (x + (y1 - y0), y0)], fill=RED)
    grunge(img, b, rnd, 0.8)


def eye(img, d, b, rnd):
    """The order machine's eye: a red lens in a black ring, lit from inside."""
    x0, y0, x1, y1 = b
    c, r = ((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) / 2
    d.rectangle(b, fill=(20, 20, 22))
    for k, col in enumerate([(70, 70, 74), (16, 10, 10), (120, 10, 8), (230, 30, 16), (255, 120, 60)]):
        rr = r * (0.98 - k * 0.19)
        d.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), fill=col)
    d.ellipse((c[0] - r * 0.42, c[1] - r * 0.46, c[0] - r * 0.22, c[1] - r * 0.26), fill=(255, 220, 200))


def gauge(img, d, b, rnd):
    x0, y0, x1, y1 = b
    c, r = ((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) / 2
    d.rectangle(b, fill=STEEL_D)
    d.ellipse((x0 + 2, y0 + 2, x1 - 3, y1 - 3), fill=INK)
    d.ellipse((x0 + 6, y0 + 6, x1 - 7, y1 - 7), fill=PAPER)
    for k in range(9):
        a = math.radians(135 + k * 33.75)
        d.line([(c[0] + r * 0.62 * math.cos(a), c[1] + r * 0.62 * math.sin(a)), (c[0] + r * 0.78 * math.cos(a), c[1] + r * 0.78 * math.sin(a))],
               fill=RED if k > 6 else INK, width=2)
    a = math.radians(135 + 7.4 * 33.75)                          # the needle, in the red: always
    d.line([c, (c[0] + r * 0.7 * math.cos(a), c[1] + r * 0.7 * math.sin(a))], fill=RED, width=3)
    d.ellipse((c[0] - 4, c[1] - 4, c[0] + 4, c[1] + 4), fill=INK)


def slogan(img, d, b, rnd):
    x0, y0, x1, y1 = b
    h = y1 - y0
    d.rectangle(b, fill=CREAM)
    d.rectangle((x0, y0, x1, y0 + 12), fill=TEAL)
    d.rectangle((x0, y1 - 13, x1, y1), fill=TEAL)
    fit(d, 'STAY AWAKE · STAY GRATEFUL', BIG, (x0 + 90, y0 + 18, x1 - 90, y1 - 18), RED)
    for x in (x0 + 46, x1 - 46):
        cup(d, x, y0 + h * 0.54, 54, RED, steam=RED)
    grunge(img, b, rnd, 0.9)


def medallion(img, d, b, rnd):
    """The floor's inlaid medallion: a red cup at the middle of teal and red rings, diamonds round it."""
    x0, y0, x1, y1 = b
    w = x1 - x0
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    d.rectangle(b, fill=CREAM_D)
    for rr, col in ((0.5, TEAL), (0.44, CREAM), (0.35, RED), (0.31, CREAM)):
        d.ellipse((c[0] - w * rr, c[1] - w * rr, c[0] + w * rr, c[1] + w * rr), fill=col)
    for k in range(8):
        a = k * math.pi / 4
        px, py = c[0] + w * 0.395 * math.cos(a), c[1] + w * 0.395 * math.sin(a)
        d.polygon([(px, py - 9), (px + 6, py), (px, py + 9), (px - 6, py)], fill=RED_D)
    cup(d, c[0], c[1] + w * 0.03, w * 0.3, RED, band=CREAM, steam=RED)
    grunge(img, b, rnd, 1.4)


def tile_cup(img, d, b, rnd):
    """Glazed teal tiles with the brand's cup laid into them in cream, as in Marco's wall tile."""
    x0, y0, x1, y1 = b
    n, s = 4, (x1 - x0) / 4
    for i in range(n):
        for j in range(n):
            v = rnd.randint(-8, 8)
            d.rectangle((x0 + i * s, y0 + j * s, x0 + (i + 1) * s - 1, y0 + (j + 1) * s - 1), fill=(TEAL[0] + v, TEAL[1] + v, TEAL[2] + v))
            d.line([(x0 + i * s + 6, y0 + j * s + 5), (x0 + i * s + s * 0.4, y0 + j * s + 5)], fill=(90, 170, 160), width=2)
    for k in range(n + 1):
        d.line([(x0 + k * s, y0), (x0 + k * s, y1)], fill=TEAL_D, width=3)
        d.line([(x0, y0 + k * s), (x1, y0 + k * s)], fill=TEAL_D, width=3)
    cup(d, (x0 + x1) / 2, y0 + (y1 - y0) * 0.58, (x1 - x0) * 0.5, CREAM, band=RED, steam=CREAM)
    grunge(img, b, rnd, 0.7)


def wake(img, d, b, rnd):
    """A tall pennant for a wall: AWAKE IS A DUTY."""
    x0, y0, x1, y1 = b
    w = x1 - x0
    d.rectangle(b, fill=INK)
    d.polygon([(x0 + 4, y0 + 4), (x1 - 4, y0 + 4), (x1 - 4, y1 - 30), (x0 + w / 2, y1 - 4), (x0 + 4, y1 - 30)], fill=RED)
    d.rectangle((x0 + 4, y0 + 4, x1 - 4, y0 + 16), fill=CREAM)
    fit(d, 'AWAKE\nIS A\nDUTY', ERICA, (x0 + 12, y0 + 26, x1 - 12, y1 - 50), CREAM, spacing=0.02)
    grunge(img, b, rnd, 0.8)


PAINT2 = {'drone': drone, 'hazard': hazard, 'eye': eye, 'gauge': gauge, 'slogan': slogan, 'medallion': medallion,
          'tile_cup': tile_cup, 'wake': wake,
          'plate1': _plate('EXALTED CUP MFG. · MODEL XC-7 · SER. 0447-B'),
          'plate2': _plate('SERVICE PANEL · AUTHORISED TECHNICIANS ONLY'),
          'plate3': _plate('CAUTION: HOT · CONTAINS APPROVED STIMULANT'),
          'plate4': _plate('INSPECTED: MINISTRY OF WAKEFULNESS')}
