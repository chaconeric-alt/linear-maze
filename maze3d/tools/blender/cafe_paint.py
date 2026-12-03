"""cafe_paint.py - the pictures on the Exalted Cup's graphics sheet, one painter per region of cafe_art.REGIONS.

Every painter takes (img, draw, box, rnd): box is (x0, y0, x1, y1) in pixels, rnd a generator seeded by the region's
name. The words are the brand's own (an Age of War coffee chain that drugs its coffee and calls it patriotism); none is
quoted from anywhere. Printed things get grunge; lit screens get scanlines and stay clean."""
import math
from PIL import Image, ImageDraw
from cafe_art import (fit, cup, sunburst, frame, scanlines, grunge, BIG, ERICA, PIXEL, CREAM, CREAM_D, PAPER, RED, RED_D,
                      ORANGE, TEAL, TEAL_D, INK, AMBER, CYAN, MAGENTA, GREEN, STEEL, STEEL_D)


def poster_cup(img, d, b, rnd):
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    sunburst(d, b, x0 + w / 2, y0 + h * 0.6, 28, RED, (196, 72, 40))
    d.polygon([(x0, y1), (x0, y0 + h * 0.84), (x0 + w * 0.3, y0 + h * 0.78), (x0 + w * 0.7, y0 + h * 0.8), (x1, y0 + h * 0.76), (x1, y1)], fill=INK)
    cup(d, x0 + w / 2, y0 + h * 0.6, w * 0.52, CREAM, band=RED, steam=CREAM, line=INK)
    fit(d, 'THE\nEXALTED CUP', ERICA, (x0 + 14, y0 + 14, x1 - 14, y0 + h * 0.3), CREAM, stroke=(3, INK), spacing=0.02)
    d.rectangle((x0, y1 - h * 0.11, x1, y1), fill=CREAM)
    fit(d, 'A GRATEFUL NATION IS AN AWAKE NATION', BIG, (x0 + 12, y1 - h * 0.1, x1 - 12, y1 - 6), INK)
    frame(d, b, INK, 6)
    grunge(img, b, rnd, 1.2)


def _profile(d, x, y, s):
    """A helmeted face in profile, looking up and to the right: the war poster's hero, as flat cut shapes."""
    P = lambda pts: [(x + px * s / 100, y + py * s / 100) for px, py in pts]
    W = lambda k: max(2, int(s / k))
    d.polygon(P([(14, 100), (26, 88), (46, 85), (72, 91), (92, 95), (100, 100)]), fill=TEAL_D)              # the collar
    d.polygon(P([(42, 46), (82, 44), (84, 48), (86, 52), (88, 54), (95, 61), (89, 63), (90, 66), (86, 68), (88, 70),
                 (87, 76), (83, 80), (71, 84), (70, 92), (72, 100), (44, 100), (46, 84), (43, 62)]), fill=CREAM)
    d.polygon(P([(42, 46), (56, 47), (55, 72), (62, 84), (46, 84), (43, 62)]), fill=CREAM_D)              # the shaded side
    d.ellipse(P([(53, 57), (62, 71)]), fill=(180, 150, 116))                                            # the ear
    d.polygon(P([(26, 48), (24, 34), (30, 18), (44, 8), (60, 6), (74, 12), (82, 24), (85, 36), (94, 40), (92, 45),
                 (60, 47), (40, 48)]), fill=RED)                                                       # the helmet
    d.line(P([(34, 18), (50, 10), (66, 12)]), fill=(214, 92, 72), width=W(30))
    d.line(P([(30, 46), (90, 43)]), fill=RED_D, width=W(40))
    d.line(P([(75, 54), (82, 53)]), fill=INK, width=W(45))                                            # the eye, looking up
    d.line(P([(74, 51), (83, 49)]), fill=(120, 80, 50), width=W(60))
    d.line(P([(86, 68), (89, 68)]), fill=RED_D, width=W(60))


def poster_sleep(img, d, b, rnd):
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    sunburst(d, b, x0 + w * 0.76, y0 + h * 0.6, 24, ORANGE, (236, 156, 80))
    _profile(d, x0 + w * 0.2, y0 + h * 0.42, w * 0.78)
    t = Image.new('RGBA', (w, int(h * 0.62)), (0, 0, 0, 0))
    fit(ImageDraw.Draw(t), 'SLEEP\nIS FOR\nTHE\nWEAK', ERICA, (52, 8, int(w * 0.74), t.height - 8), CREAM, stroke=(3, INK),
        spacing=0.0, anchor='lm', align='left')
    t = t.transform(t.size, Image.AFFINE, (1, 0.18, 0, 0, 1, 0), resample=Image.BICUBIC)      # leaning forward
    img.paste(t, (x0, y0 + 6), t)
    frame(d, b, INK, 6)
    grunge(img, b, rnd, 1.2)


def menu(img, d, b, rnd):
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    d.rectangle(b, fill=(10, 34, 34))
    d.rounded_rectangle((x0 + 5, y0 + 5, x1 - 6, y1 - 6), 10, outline=CYAN, width=3)
    fit(d, 'THE EXALTED CUP', BIG, (x0 + 20, y0 + 12, x1 - 20, y0 + 52), (250, 232, 196))
    d.line([(x0 + 20, y0 + 58), (x1 - 20, y0 + 58)], fill=CYAN, width=2)
    cup(d, x0 + w * 0.17, y0 + h * 0.6, w * 0.19, CYAN, band=(10, 34, 34), steam=CYAN)
    items = [('STIM-COFFEE', '0.75'), ('FOCUS BLEND', '1.00'), ('WAR FUEL', '1.25'), ('OBEDIENCE BLEND', '2.00'),
             ('WAKE-SERUM', '2.50'), ('REWARD COOKIE', '0.50')]
    lx, rx, top, step = x0 + w * 0.34, x1 - 22, y0 + 70, (h - 106) / len(items)
    for i, (name, price) in enumerate(items):
        y = top + i * step + step / 2
        fit(d, name, PIXEL, (lx, y - step * 0.4, lx + w * 0.42, y + step * 0.4), (236, 226, 200), most=18, anchor='lm')
        fit(d, price, PIXEL, (rx - 60, y - step * 0.4, rx, y + step * 0.4), AMBER, most=18, anchor='rm')
        for k in range(10):
            d.point((lx + w * 0.44 + k * 6, y + 4), fill=(90, 140, 130))
    fit(d, 'ALL BLENDS CONTAIN APPROVED STIMULANTS', PIXEL, (x0 + 20, y1 - 30, x1 - 20, y1 - 12), MAGENTA, most=14)
    scanlines(img, b)


def sign(img, d, b, rnd):
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    d.rectangle(b, fill=INK)
    d.rounded_rectangle((x0 + 6, y0 + 6, x1 - 7, y1 - 7), 18, fill=RED, outline=CYAN, width=6)
    d.ellipse((x0 + 18, y0 + 16, x0 + 18 + h - 32, y1 - 16), fill=CREAM, outline=AMBER, width=4)
    cup(d, x0 + 18 + (h - 32) / 2, y0 + h * 0.56, (h - 32) * 0.5, RED, steam=RED, saucer=True)
    fit(d, 'COFFEE', BIG, (x0 + h + 4, y0 + 14, x1 - 20, y1 - 14), CREAM, stroke=(3, RED_D))


def hang(img, d, b, rnd):
    """The hanging sign: a steaming cup over a lozenge with the name in it."""
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    d.rectangle(b, fill=INK)
    ly0, ly1 = y0 + h * 0.56, y1 - 10
    d.rounded_rectangle((x0 + 10, ly0, x1 - 10, ly1), int((ly1 - ly0) / 2), fill=RED, outline=AMBER, width=6)
    fit(d, 'THE EXALTED CUP', BIG, (x0 + 40, ly0 + 8, x1 - 40, ly1 - 8), CREAM, stroke=(2, RED_D))
    cup(d, x0 + w / 2, y0 + h * 0.36, w * 0.36, AMBER, band=RED, steam=AMBER, line=RED_D)


def stim(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=INK)
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 4, y1 - 4), 10, fill=RED, outline=CREAM, width=3)
    fit(d, 'STIM-COFFEE™', BIG, (x0 + 30, y0 + 8, x1 - 30, y1 - 8), CREAM, stroke=(1, RED_D))
    for x in (x0 + 16, x1 - 16):
        d.ellipse((x - 6, y0 + 26, x + 6, y0 + 38), fill=GREEN)


def cookie(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=INK)
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 4, y1 - 4), 10, fill=PAPER, outline=RED, width=4)
    fit(d, 'REWARD COOKIES™', BIG, (x0 + 18, y0 + 8, x1 - 18, y1 - 8), RED)


def order(img, d, b, rnd):
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    d.rectangle(b, fill=(6, 22, 12))
    fit(d, 'ORDER ACCEPTED', PIXEL, (x0 + 12, y0 + 12, x1 - 12, y0 + 46), GREEN)
    fit(d, 'PREPARING...', PIXEL, (x0 + 30, y0 + 52, x1 - 30, y0 + 76), (90, 200, 100))
    d.rectangle((x0 + 20, y1 - 38, x1 - 20, y1 - 20), outline=GREEN, width=2)
    d.rectangle((x0 + 24, y1 - 34, x0 + 24 + (w - 48) * 0.62, y1 - 24), fill=GREEN)
    scanlines(img, b)


def juke(img, d, b, rnd):
    x0, y0, x1, y1 = b
    w, h = x1 - x0, y1 - y0
    d.rectangle(b, fill=PAPER)
    fit(d, 'SELECTIONS', BIG, (x0 + 10, y0 + 4, x1 - 10, y0 + 26), RED)
    d.line([(x0 + 10, y0 + 28), (x1 - 10, y0 + 28)], fill=RED, width=2)
    songs = ['A1 MARCH OF THE MORNING SHIFT', 'A2 BEANS FOR THE FRONT', 'A3 MY BARISTA IS A ROBOT',
             'B1 DOUBLE SHOT, DOUBLE TIME', 'B2 SLEEPLESS AND GRATEFUL', 'B3 THE EXALTED CUP JINGLE']
    step = (h - 36) / len(songs)
    for i, s in enumerate(songs):
        y = y0 + 32 + i * step
        fit(d, s, PIXEL, (x0 + 10, y + 1, x1 - 10, y + step - 1), INK, most=11, anchor='lm')
    grunge(img, b, rnd, 0.5)


def badge(img, d, b, rnd, ground=RED, band=None):
    x0, y0, x1, y1 = b
    w = x1 - x0
    d.rectangle(b, fill=ground)
    d.ellipse((x0 + 3, y0 + 3, x1 - 4, y1 - 4), fill=ground, outline=CREAM, width=6)
    cup(d, x0 + w / 2, y0 + w * 0.55, w * 0.46, CREAM, band=band, steam=CREAM)


def tips(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(238, 196, 84))
    fit(d, 'TIPS = TEAMWORK', BIG, (x0 + 10, y0 + 8, x1 - 10, y1 - 8), INK)
    grunge(img, b, rnd, 0.6)


def orderhere(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=CREAM)
    fit(d, 'ORDER HERE', BIG, (x0 + 10, y0 + 6, x1 - 46, y1 - 6), RED)
    d.polygon([(x1 - 40, y0 + 20), (x1 - 12, y0 + 20), (x1 - 26, y1 - 16)], fill=RED)
    grunge(img, b, rnd, 0.6)


def brand(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=CREAM)
    d.rectangle((x0, y0, x1, y0 + 5), fill=TEAL)
    d.rectangle((x0, y1 - 6, x1, y1), fill=TEAL)
    fit(d, 'THE EXALTED CUP', BIG, (x0 + 44, y0 + 8, x1 - 44, y1 - 8), RED)
    for x in (x0 + 22, x1 - 22):
        cup(d, x, y0 + 34, 24, RED, steam=RED)
    grunge(img, b, rnd, 0.5)


def _badge_teal(img, d, b, rnd):
    badge(img, d, b, rnd, ground=TEAL, band=RED)


from cafe_paint2 import PAINT2                                     # (after the painters above: it needs only cafe_art)
PAINT = {'poster_cup': poster_cup, 'poster_sleep': poster_sleep, 'menu': menu, 'sign': sign, 'hang': hang, 'stim': stim,
         'cookie': cookie, 'order': order, 'juke': juke, 'badge': badge, 'badge_teal': _badge_teal, 'tips': tips,
         'orderhere': orderhere, 'brand': brand, **PAINT2}
