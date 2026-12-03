"""clinic_art.py - paints kits/clinic/art/md_graphics.png, the one picture the Age of War Clinic's screens, plates,
studded rubber and acoustic tiles share (as cafe_art.py does for the Exalted Cup).

    python3 tools/blender/clinic_art.py

From Marco's medical sheets (Dec 2026): ivory enamel, sage, muted coral and graphite, with cyan screens and amber
lamps. Every screen is a cyan line drawing on dark teal glass: a heart trace, a body scanned, a brain, a helix, the
cameras on the wards, and the smiling nurse the robots wear for a face. The painting of the screens is here; the
plates, the cross, the floor and ceiling surfaces and the tank's fluid are in clinic_paint.py. Seeded: the same file
every time."""
import math, os, random
from cafe_art import fit, frame, scanlines, grunge, BIG, PIXEL

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'kits', 'clinic', 'art', 'md_graphics.png'))
SIZE = 1024

REGIONS = {
    'ecg': (0, 0, 256, 160), 'pills': (256, 0, 256, 160), 'dna': (512, 0, 192, 128), 'person': (704, 0, 192, 128),
    'cross': (896, 0, 128, 128), 'vitals': (0, 160, 384, 224), 'cams': (384, 160, 256, 224), 'brain': (640, 128, 192, 192),
    'cross_sage': (896, 128, 128, 128), 'xray': (832, 256, 192, 256), 'nurse': (0, 384, 256, 320), 'fluid': (256, 384, 256, 320),
    'body': (512, 384, 160, 320), 'keypad': (672, 384, 128, 96), 'lock': (672, 480, 64, 64), 'wave': (736, 480, 64, 64),
    'plate1': (512, 704, 256, 32), 'plate2': (512, 736, 256, 32), 'plate3': (512, 768, 256, 32), 'stripe': (512, 800, 256, 64),
    'studs': (0, 704, 256, 256), 'acoustic': (256, 704, 256, 256), 'bars': (672, 544, 160, 96), 'sign': (768, 864, 256, 128),
}

# flat colours for the small parts that would otherwise each be a material (mz.ATLAS; clinic_parts.ATLAS): 32 px each
SWATCH = {'cyan': (102, 242, 230), 'amber': (255, 184, 77), 'red': (255, 77, 64), 'vial_c': (89, 217, 209),
          'vial_w': (178, 198, 198), 'vial_r': (230, 107, 92), 'black': (13, 13, 13), 'steel': (148, 150, 153),
          'mattress': (102, 135, 112)}
REGIONS.update({'sw_' + n: (832 + 32 * (i % 6), 544 + 32 * (i // 6), 32, 32) for i, n in enumerate(SWATCH)})

IVORY, IVORY_D, SAGE, SAGE_D = (226, 214, 190), (196, 182, 156), (124, 152, 122), (72, 102, 82)
CORAL, CORAL_D, GRAPHITE, INK = (206, 110, 90), (150, 70, 58), (58, 58, 62), (24, 26, 28)
GLASS, CYAN, CYAN_D, AMBER = (8, 34, 36), (90, 236, 224), (40, 130, 126), (255, 182, 72)


def uv(name, inset=1.0):
    x, y, w, h = REGIONS[name]
    return ((x + inset) / SIZE, 1 - (y + h - inset) / SIZE, (x + w - inset) / SIZE, 1 - (y + inset) / SIZE)


def screen(img, d, b, rnd):
    """Dark teal glass with a lighter rim: every screen starts here."""
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=GLASS)
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 4, y1 - 4), 10, outline=CYAN_D, width=3)


def trace(d, x0, x1, y, h, c=CYAN, w=3, beats=2):
    """A heart's trace: flat, a blip, a spike, a dip, flat again."""
    pts, step = [], (x1 - x0) / (beats * 12)
    for k in range(beats * 12):
        t = k % 12
        dy = {4: -0.15, 5: 0.0, 6: -1.0, 7: 0.55, 8: 0.0, 10: -0.2}.get(t, 0)
        pts.append((x0 + k * step, y + dy * h))
    d.line(pts, fill=c, width=w, joint='curve')


def plus(d, cx, cy, s, c=CYAN):
    d.rectangle((cx - s / 6, cy - s / 2, cx + s / 6, cy + s / 2), fill=c)
    d.rectangle((cx - s / 2, cy - s / 6, cx + s / 2, cy + s / 6), fill=c)


def lines(d, x0, y0, x1, n, gap=12, c=CYAN_D, rnd=None):
    for k in range(n):
        w = (x1 - x0) * (0.5 + 0.5 * (rnd.random() if rnd else 1))
        d.rectangle((x0, y0 + k * gap, x0 + w, y0 + k * gap + 4), fill=c)


def ecg(img, d, b, rnd):
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    plus(d, x0 + 46, y0 + 50, 54)
    lines(d, x0 + 96, y0 + 30, x1 - 20, 4, rnd=rnd)
    trace(d, x0 + 16, x1 - 16, y0 + 122, 34)
    scanlines(img, b)


def pills(img, d, b, rnd):
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    d.rounded_rectangle((x0 + 22, y0 + 40, x0 + 96, y0 + 74), 17, outline=CYAN, width=4)
    d.line([(x0 + 59, y0 + 40), (x0 + 59, y0 + 74)], fill=CYAN, width=4)
    plus(d, x0 + 58, y0 + 112, 40)
    lines(d, x0 + 118, y0 + 30, x1 - 20, 5, gap=14, rnd=rnd)
    d.rectangle((x0 + 118, y1 - 30, x1 - 24, y1 - 18), outline=CYAN, width=2)
    d.rectangle((x0 + 121, y1 - 27, x0 + 121 + (x1 - x0 - 148) * 0.7, y1 - 21), fill=CYAN)
    scanlines(img, b)


def dna(img, d, b, rnd):
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    cx, h = x0 + 120, y1 - y0 - 30
    for k in range(40):
        t = k / 39
        y = y0 + 15 + t * h
        a, c = 28 * math.sin(t * 9.0), 28 * math.sin(t * 9.0 + math.pi)
        d.ellipse((cx + a - 3, y - 3, cx + a + 3, y + 3), fill=CYAN)
        d.ellipse((cx + c - 3, y - 3, cx + c + 3, y + 3), fill=CYAN)
        if k % 4 == 0:
            d.line([(cx + a, y), (cx + c, y)], fill=CYAN_D, width=2)
    plus(d, x0 + 46, y0 + 64, 48)
    scanlines(img, b)


def person(img, d, b, rnd):
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    d.ellipse((x0 + 26, y0 + 22, x0 + 62, y0 + 58), outline=CYAN, width=4)
    d.chord((x0 + 14, y0 + 62, x0 + 74, y0 + 118), 180, 360, outline=CYAN, width=4)
    for k in range(5):
        h = 20 + 14 * ((k * 7) % 5)
        d.rectangle((x0 + 100 + k * 16, y1 - 22 - h, x0 + 110 + k * 16, y1 - 22), fill=CYAN)
    lines(d, x0 + 100, y0 + 22, x1 - 16, 2, rnd=rnd)
    scanlines(img, b)


def vitals(img, d, b, rnd):
    """The ward's big monitor: a patient in bed with a drip, their heart, their breathing, their lungs and temperature."""
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    d.line([(x0 + 24, y0 + 120), (x0 + 150, y0 + 120)], fill=CYAN, width=4)                    # the bed
    d.line([(x0 + 24, y0 + 96), (x0 + 24, y0 + 134)], fill=CYAN, width=4)
    d.ellipse((x0 + 40, y0 + 84, x0 + 64, y0 + 108), outline=CYAN, width=4)                    # the head on its pillow
    d.line([(x0 + 64, y0 + 104), (x0 + 140, y0 + 106)], fill=CYAN, width=6)
    d.line([(x0 + 130, y0 + 40), (x0 + 130, y0 + 118)], fill=CYAN_D, width=3)                  # the drip
    d.rounded_rectangle((x0 + 120, y0 + 30, x0 + 140, y0 + 58), 5, outline=CYAN, width=3)
    trace(d, x0 + 190, x1 - 20, y0 + 56, 30)
    d.arc((x0 + 190, y0 + 92, x1 - 20, y0 + 132), 180, 360, fill=CYAN, width=3)
    hx, hy = x0 + 205, y0 + 164                                                               # a heart, then the readings
    d.polygon([(hx, hy + 14), (hx - 14, hy), (hx - 8, hy - 10), (hx, hy - 4), (hx + 8, hy - 10), (hx + 14, hy)], fill=CYAN)
    lines(d, x0 + 230, y0 + 156, x1 - 24, 3, gap=14, rnd=rnd)
    for k, (cx, cy) in enumerate(((x0 + 40, y0 + 180), (x0 + 110, y0 + 180))):
        d.rounded_rectangle((cx - 22, cy - 20, cx + 22, cy + 20), 6, outline=CYAN_D, width=3)
        plus(d, cx, cy, 22, CYAN if k else CYAN_D)
    d.line([(x0 + 175, y0 + 140), (x0 + 175, y1 - 16)], fill=CYAN_D, width=2)
    scanlines(img, b)


def cams(img, d, b, rnd):
    """Four camera pictures of the wards: a room in perspective, a bed in each, one empty."""
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    w, h = (x1 - x0 - 30) / 2, (y1 - y0 - 30) / 2
    for i in range(2):
        for j in range(2):
            cx0, cy0 = x0 + 10 + i * (w + 10), y0 + 10 + j * (h + 10)
            d.rectangle((cx0, cy0, cx0 + w, cy0 + h), fill=(14, 52, 54), outline=CYAN_D, width=2)
            vx, vy = cx0 + w * (0.4 + 0.2 * rnd.random()), cy0 + h * 0.45
            for px, py in ((cx0, cy0), (cx0 + w, cy0), (cx0, cy0 + h), (cx0 + w, cy0 + h)):
                d.line([(px, py), (vx, vy)], fill=CYAN_D, width=1)
            if (i, j) != (1, 1):
                d.rectangle((vx - 14, vy + 18, vx + 22, vy + 28), fill=CYAN)
    scanlines(img, b)


def brain(img, d, b, rnd):
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) / 2, y0 + 80
    d.ellipse((cx - 58, cy - 44, cx + 58, cy + 44), outline=CYAN, width=4)
    d.line([(cx, cy - 44), (cx, cy + 44)], fill=CYAN, width=3)
    for k in range(4):
        r = 14 + k * 9
        d.arc((cx - 50, cy - r, cx - 4, cy + r), 100, 260, fill=CYAN_D, width=2)
        d.arc((cx + 4, cy - r, cx + 50, cy + r), 280, 80, fill=CYAN_D, width=2)
    for k in range(6):
        h = 10 + (k * 13) % 34
        d.rectangle((x0 + 30 + k * 22, y1 - 20 - h, x0 + 42 + k * 22, y1 - 20), fill=CYAN)
    scanlines(img, b)


def xray(img, d, b, rnd):
    """A body scanned: a skeleton drawn in cyan, the lungs beside it."""
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    cx = x0 + 70
    d.ellipse((cx - 16, y0 + 18, cx + 16, y0 + 52), outline=CYAN, width=3)
    d.line([(cx, y0 + 52), (cx, y0 + 150)], fill=CYAN, width=4)
    for k in range(5):
        y = y0 + 66 + k * 13
        d.arc((cx - 30, y - 8, cx + 30, y + 14), 200, 340, fill=CYAN, width=2)
    d.line([(cx - 34, y0 + 62), (cx - 44, y0 + 140)], fill=CYAN, width=3)
    d.line([(cx + 34, y0 + 62), (cx + 44, y0 + 140)], fill=CYAN, width=3)
    d.ellipse((cx - 22, y0 + 142, cx + 22, y0 + 166), outline=CYAN, width=3)
    d.line([(cx - 14, y0 + 166), (cx - 18, y1 - 20)], fill=CYAN, width=3)
    d.line([(cx + 14, y0 + 166), (cx + 18, y1 - 20)], fill=CYAN, width=3)
    for s in (-1, 1):
        lx = x0 + 145 + s * 16
        d.ellipse((lx - 13, y0 + 40, lx + 13, y0 + 92), outline=CYAN, width=3)
    lines(d, x0 + 120, y0 + 120, x1 - 16, 6, gap=14, rnd=rnd)
    scanlines(img, b)


def nurse(img, d, b, rnd):
    """The face the nurse robots wear: a cheerful nurse drawn in cyan, her cap with a cross, a heartbeat under her."""
    screen(img, d, b, rnd)
    x0, y0, x1, y1 = b
    cx, cy, r = (x0 + x1) / 2, y0 + 150, 72
    d.chord((cx - r - 12, cy - r - 4, cx + r + 12, cy + r + 30), 180, 360, fill=CYAN_D)          # the hair
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GLASS, outline=CYAN, width=5)
    d.polygon([(cx - 58, cy - 64), (cx + 58, cy - 64), (cx + 44, cy - 112), (cx - 44, cy - 112)], fill=GLASS, outline=CYAN)
    d.line([(cx - 58, cy - 64), (cx + 58, cy - 64), (cx + 44, cy - 112), (cx - 44, cy - 112), (cx - 58, cy - 64)], fill=CYAN, width=5)
    plus(d, cx, cy - 88, 26, (255, 120, 110))
    for s in (-1, 1):                                                                          # eyes shut, smiling
        d.arc((cx + s * 28 - 16, cy - 16, cx + s * 28 + 16, cy + 12), 200, 340, fill=CYAN, width=5)
        d.ellipse((cx + s * 44 - 9, cy + 18, cx + s * 44 + 9, cy + 30), fill=(255, 140, 150))
    d.arc((cx - 30, cy + 10, cx + 30, cy + 50), 20, 160, fill=CYAN, width=5)
    trace(d, x0 + 20, x1 - 70, y1 - 52, 26)
    hx, hy = x1 - 44, y1 - 56
    d.polygon([(hx, hy + 16), (hx - 16, hy), (hx - 9, hy - 11), (hx, hy - 5), (hx + 9, hy - 11), (hx + 16, hy)], outline=CYAN, width=3)
    scanlines(img, b)


def main():
    from PIL import Image, ImageDraw
    import clinic_paint
    paint = dict(ecg=ecg, pills=pills, dna=dna, person=person, vitals=vitals, cams=cams, brain=brain, xray=xray, nurse=nurse)
    paint.update(clinic_paint.PAINT)
    paint.update({'sw_' + n: (lambda c: lambda img, d, b, rnd: d.rectangle(b, fill=c))(c) for n, c in SWATCH.items()})
    img = Image.new('RGB', (SIZE, SIZE), GRAPHITE)
    for name, (x, y, w, h) in REGIONS.items():
        card = Image.new('RGB', (w, h), GRAPHITE)
        paint[name](card, ImageDraw.Draw(card), (0, 0, w, h), random.Random(name))
        img.paste(card, (x, y))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, optimize=True)
    print('wrote', OUT)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, HERE)
    main()
