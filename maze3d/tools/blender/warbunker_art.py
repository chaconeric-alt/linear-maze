"""warbunker_art.py - paints kits/warbunker/art/aw_graphics.png, the one picture the War Bunker's plates, screens and
labels share (as cafe_art.py does for the Exalted Cup and clinic_art.py for the Clinic).

    python3 tools/blender/warbunker_art.py

From Marco's Age of War bunker sheet (Dec 2026): rusted, riveted steel stencilled in pale paint, hazard stripes, and
screens of cyan line drawing on dark teal glass. The bunker writes in a script of its own (glyphs(), angular strokes
on a grid of three by five, seeded, so a word is the same word every time) under the citadel's emblem. The screens
are painted here; the plates, the pads, the broadcast and the show, the crates' labels and the deck in
warbunker_paint.py. Seeded: the same file every time."""
import math, os, random
from cafe_art import fit, scanlines, grunge, BIG, PIXEL

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'kits', 'warbunker', 'art', 'aw_graphics.png'))
SIZE = 1024

REGIONS = {
    'header1': (0, 0, 512, 96), 'header2': (512, 0, 512, 96), 'header3': (0, 96, 512, 96),
    'hazard': (512, 96, 256, 64), 'legend': (768, 96, 128, 96), 'emblem': (896, 96, 128, 128),
    'idscan': (0, 192, 256, 160), 'radar': (256, 192, 160, 160), 'port': (416, 192, 256, 160), 'drones': (672, 192, 256, 160),
    'finger': (928, 224, 96, 128),
    'req': (0, 352, 256, 160), 'lock': (256, 352, 256, 160), 'hand': (512, 352, 128, 128), 'keypad': (640, 352, 128, 128),
    'warn': (768, 352, 128, 128), 'tapes': (896, 352, 128, 128),
    'button': (512, 480, 128, 32), 'arrows': (640, 480, 128, 32),
    'map': (0, 512, 320, 224), 'leader': (320, 512, 320, 224), 'show': (640, 512, 320, 224),
    'icon0': (960, 512, 64, 64), 'icon1': (960, 576, 64, 64), 'icon2': (960, 640, 64, 64),
    'deck': (0, 736, 256, 256), 'nodeview': (256, 736, 192, 96), 'stencil': (256, 832, 256, 64),
    'icon3': (448, 736, 64, 64), 'icon4': (512, 736, 64, 64), 'icon5': (576, 736, 64, 64),
}

# flat colours for the small lights and the cables (mz.ATLAS; warbunker_parts.ATLAS): 32 px each
SWATCH = {'cyan': (102, 242, 230), 'amber': (255, 184, 77), 'red': (255, 77, 51), 'green': (102, 255, 102),
          'black': (13, 13, 15), 'cable_r': (128, 20, 15), 'cable_y': (191, 140, 26)}
REGIONS.update({'sw_' + n: (256 + 32 * i, 896, 32, 32) for i, n in enumerate(SWATCH)})

STEEL, STEEL_D, PAINT = (112, 104, 94), (60, 56, 52), (214, 204, 180)
RUST, RUST_D, RUST_L = (122, 66, 36), (78, 44, 28), (150, 92, 52)
GLASS, CYAN, CYAN_D = (6, 30, 32), (90, 236, 224), (34, 120, 116)
AMBER, RED, YELLOW, INK = (255, 176, 64), (240, 70, 50), (226, 170, 40), (22, 20, 18)


def uv(name, inset=1.0):
    x, y, w, h = REGIONS[name]
    return ((x + inset) / SIZE, 1 - (y + h - inset) / SIZE, (x + w - inset) / SIZE, 1 - (y + inset) / SIZE)


# ---------------------------------------------------------------------------------------------------- the script
def _alphabet(n=36):
    """Each glyph: 2 to 4 strokes between points of a 3 x 5 grid, most hanging off an upright, as Marco's letters do."""
    out = []
    for i in range(n):
        r = random.Random('glyph %d' % i)
        x = r.choice((0, 1, 2))
        strokes = [((x, 0), (x, 4))] if r.random() < 0.7 else [((0, 4), (2, 0))]
        for _ in range(r.randint(1, 3)):
            a = (r.randint(0, 2), r.randint(0, 4))
            b = (a[0] + r.choice((-2, -1, 1, 2)), a[1] + r.choice((-2, -1, 0, 1, 2)))
            b = (min(2, max(0, b[0])), min(4, max(0, b[1])))
            if a != b:
                strokes.append((a, b))
        out.append(strokes)
    return out


ALPHABET = _alphabet()


def glyphs(d, x, y, h, n, c, rnd, w=None):
    """`n` glyphs of height `h` from (x, y) (their top left), picked with `rnd`; returns where the word ends."""
    w = w or max(2, int(h / 7))
    gw = h * 0.42
    for _ in range(n):
        for (ax, ay), (bx, by) in rnd.choice(ALPHABET):
            d.line([(x + ax * gw / 2, y + ay * h / 4), (x + bx * gw / 2, y + by * h / 4)], fill=c, width=w)
        x += gw + h * 0.28
    return x


def text_rows(d, x0, y0, x1, rows, h, gap, c, rnd):
    """Rows of words of glyphs, each row ragged, from (x0, y0) no further right than x1."""
    for k in range(rows):
        x = x0
        while x < x1 - h * 2:
            x = glyphs(d, x, y0 + k * gap, h, rnd.randint(2, 5), c, rnd) + h * 0.7


def citadel(d, cx, by, h, c, arc=None):
    """The citadel's emblem: a stepped spire between two pairs of lesser towers, on a base; `arc`, a ring behind."""
    if arc:
        d.arc((cx - 0.48 * h, by - 0.95 * h, cx + 0.48 * h, by + 0.0 * h), 180, 360, fill=arc, width=max(2, int(h / 18)))
    for dx, tw, th in ((0, 0.16, 0.74), (0.2, 0.1, 0.52), (-0.2, 0.1, 0.52), (0.33, 0.08, 0.34), (-0.33, 0.08, 0.34)):
        x = cx + dx * h
        d.rectangle((x - tw * h / 2, by - th * h, x + tw * h / 2, by), fill=c)
        d.polygon([(x - tw * h / 2, by - th * h), (x, by - (th + tw * 0.9) * h), (x + tw * h / 2, by - th * h)], fill=c)
    d.rectangle((cx - 0.05 * h, by - 0.9 * h, cx + 0.05 * h, by - 0.7 * h), fill=c)
    d.polygon([(cx - 0.05 * h, by - 0.9 * h), (cx, by - 1.0 * h), (cx + 0.05 * h, by - 0.9 * h)], fill=c)
    d.rectangle((cx - 0.44 * h, by - 0.05 * h, cx + 0.44 * h, by), fill=c)


def rust(img, box, rnd, base=STEEL, amount=1.0):
    """Rusted plate: the steel's grey, blotched with rust, streaked where water ran, speckled."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img, 'RGBA')
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=base)
    area = (x1 - x0) * (y1 - y0)
    for _ in range(int(area / 260 * amount)):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(1.5, 9)
        c = rnd.choice((RUST, RUST_D, RUST_L, (90, 84, 76)))
        d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=c + (rnd.randint(30, 110),))
    for _ in range(int((x1 - x0) / 14 * amount)):
        x, L = rnd.uniform(x0, x1), rnd.uniform(8, (y1 - y0) * 0.8)
        y = rnd.uniform(y0, y1 - L)
        d.line([(x, y), (x + rnd.uniform(-2, 2), y + L)], fill=RUST_D + (rnd.randint(20, 60),), width=rnd.randint(1, 3))
    grunge(img, box, rnd, 0.6)


def glass(d, b):
    """Dark teal glass with a lighter rim: every screen starts here."""
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=GLASS)
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 4, y1 - 4), 9, outline=CYAN_D, width=3)


def person(d, x, y, s, c, w=3):
    """A head and shoulders in outline, `s` high, its top left at (x, y)."""
    d.ellipse((x + s * 0.3, y, x + s * 0.7, y + s * 0.4), outline=c, width=w)
    d.chord((x + s * 0.08, y + s * 0.45, x + s * 0.92, y + s * 1.25), 180, 360, outline=c, width=w)


def bars(d, x0, y1, n, w, hs, c):
    for k, h in enumerate(hs[:n]):
        d.rectangle((x0 + k * w * 1.6, y1 - h, x0 + k * w * 1.6 + w, y1), fill=c)


# ---------------------------------------------------------------------------------------------------- the screens
def idscan(img, d, b, rnd):
    """The wall scanner's: the face it is looking for, a chart of how sure it is, a trace and the verdict."""
    glass(d, b)
    x0, y0, x1, y1 = b
    d.rectangle((x0 + 16, y0 + 18, x0 + 76, y0 + 84), outline=CYAN, width=2)
    person(d, x0 + 22, y0 + 24, 54, CYAN)
    bars(d, x0 + 92, y0 + 84, 9, 9, [10, 16, 26, 40, 58, 44, 30, 20, 12], CYAN)
    text_rows(d, x0 + 18, y0 + 98, x1 - 20, 2, 12, 18, CYAN_D, rnd)
    pts = [(x0 + 18 + k * 7, y1 - 26 + 8 * math.sin(k * 0.9) * math.sin(k * 0.23)) for k in range(31)]
    d.line(pts, fill=CYAN, width=2)
    glyphs(d, x1 - 60, y1 - 34, 14, 2, CYAN, rnd)
    scanlines(img, b)


def radar(img, d, b, rnd):
    glass(d, b)
    x0, y0, x1, y1 = b
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - 14
    for k in (1, 2, 3):
        d.ellipse((cx - r * k / 3, cy - r * k / 3, cx + r * k / 3, cy + r * k / 3), outline=CYAN_D, width=2)
    d.line([(cx - r, cy), (cx + r, cy)], fill=CYAN_D, width=1)
    d.line([(cx, cy - r), (cx, cy + r)], fill=CYAN_D, width=1)
    for k in range(18):
        a = math.radians(-60 + k * 2)
        d.polygon([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a)), (cx + r * math.cos(a + 0.04), cy + r * math.sin(a + 0.04))],
                  fill=tuple(int(c * (0.25 + 0.75 * k / 17)) for c in CYAN))
    for bx, by in ((0.35, -0.3), (-0.4, 0.2), (0.15, 0.5), (0.55, 0.1)):
        d.polygon([(cx + bx * r, cy + by * r - 5), (cx + bx * r + 5, cy + by * r), (cx + bx * r, cy + by * r + 5),
                   (cx + bx * r - 5, cy + by * r)], fill=CYAN)
    scanlines(img, b)


def port(img, d, b, rnd):
    """The access port's: the coupling, stacked, in wireframe, and what each line carries."""
    glass(d, b)
    x0, y0, x1, y1 = b
    cx, cy = x0 + 74, y0 + 82
    for k in range(4):
        y = cy - 30 + k * 18
        d.ellipse((cx - 52, y - 12, cx + 52, y + 12), outline=CYAN if k in (0, 3) else CYAN_D, width=2)
    for s in (-1, 1):
        d.line([(cx + s * 52, cy - 30), (cx + s * 52, cy + 24)], fill=CYAN, width=2)
    d.rectangle((x0 + 14, y0 + 14, x0 + 30, y0 + 30), outline=CYAN, width=2)
    for k in range(5):
        y = y0 + 22 + k * 26
        d.rectangle((x0 + 146, y, x0 + 158, y + 12), fill=(AMBER, CYAN, CYAN, RED, CYAN)[k])
        glyphs(d, x0 + 166, y, 12, rnd.randint(3, 5), CYAN, rnd)
    scanlines(img, b)


def drones(img, d, b, rnd):
    """The drone magazine's: a drone in wireframe from above, its rotors, and the traces of its four motors."""
    glass(d, b)
    x0, y0, x1, y1 = b
    cx, cy = x0 + 170, y0 + 82
    d.rectangle((cx - 22, cy - 14, cx + 22, cy + 14), outline=CYAN, width=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ex, ey = cx + sx * 50, cy + sy * 34
            d.line([(cx + sx * 20, cy + sy * 12), (ex, ey)], fill=CYAN, width=3)
            d.ellipse((ex - 22, ey - 8, ex + 22, ey + 8), outline=CYAN_D, width=2)
    d.ellipse((cx - 6, cy + 4, cx + 6, cy + 16), fill=CYAN)
    for k in range(4):
        y = y0 + 22 + k * 30
        d.rectangle((x0 + 14, y, x0 + 24, y + 10), fill=(CYAN, CYAN, AMBER, CYAN)[k])
        d.line([(x0 + 32 + i * 6, y + 5 + 6 * math.sin(i * (0.6 + k * 0.3))) for i in range(12)], fill=CYAN, width=2)
    text_rows(d, x0 + 18, y1 - 26, x0 + 110, 1, 10, 14, CYAN_D, rnd)
    scanlines(img, b)


def req(img, d, b, rnd):
    """The requisition station's: what may be had, in a grid, and chevrons to the hatch."""
    glass(d, b)
    x0, y0, x1, y1 = b
    import warbunker_paint as wp
    for k in range(6):
        gx, gy = x0 + 16 + (k % 3) * 64, y0 + 14 + (k // 3) * 66
        d.rounded_rectangle((gx, gy, gx + 56, gy + 56), 6, outline=CYAN, width=2)
        wp.icon(d, k, gx + 28, gy + 28, 34, CYAN)
    for k in range(3):
        x = x1 - 46 + k * 12
        d.line([(x, y1 - 40), (x + 9, y1 - 30), (x, y1 - 20)], fill=CYAN, width=3)
    text_rows(d, x1 - 52, y0 + 18, x1 - 10, 4, 10, 18, CYAN_D, rnd)
    scanlines(img, b)


def lock(img, d, b, rnd):
    """The security station's: the lock, and the two cameras it answers to."""
    glass(d, b)
    x0, y0, x1, y1 = b
    lx, ly = x0 + 60, y0 + 86
    d.arc((lx - 20, ly - 58, lx + 20, ly - 18), 180, 360, fill=CYAN, width=6)
    d.line([(lx - 20, ly - 38), (lx - 20, ly - 22)], fill=CYAN, width=6)
    d.line([(lx + 20, ly - 38), (lx + 20, ly - 22)], fill=CYAN, width=6)
    d.rounded_rectangle((lx - 32, ly - 24, lx + 32, ly + 26), 6, fill=CYAN)
    d.ellipse((lx - 7, ly - 6, lx + 7, ly + 8), fill=GLASS)
    for k, cy in enumerate((y0 + 46, y0 + 112)):
        cx = x1 - 66
        d.line([(lx + 34, ly), (lx + 60, ly), (lx + 60, cy), (cx - 26, cy)], fill=CYAN_D, width=2)
        d.rectangle((cx - 26, cy - 22, cx + 26, cy + 22), outline=CYAN, width=2)
        d.polygon([(cx - 14, cy - 6), (cx + 6, cy - 6), (cx + 6, cy + 6), (cx - 14, cy + 6)], outline=CYAN, width=2)
        d.polygon([(cx + 6, cy - 2), (cx + 16, cy - 8), (cx + 16, cy + 8), (cx + 6, cy + 2)], fill=CYAN)
    text_rows(d, x0 + 16, y0 + 14, x0 + 140, 1, 10, 14, CYAN_D, rnd)
    scanlines(img, b)


def bigmap(img, d, b, rnd):
    """The CRT's: the citadel on its mountain in wireframe, three cameras down the side, and the garrison's figures."""
    glass(d, b)
    x0, y0, x1, y1 = b
    for k in range(9):                                                   # the mountain
        y = y0 + 150 - k * 6
        d.line([(x0 + 20, y + 20), (x0 + 60 + k * 6, y), (x0 + 110, y - 18 + k), (x0 + 160 - k * 4, y + 2), (x0 + 200, y + 22)],
               fill=CYAN_D, width=1)
    citadel(d, x0 + 112, y0 + 128, 100, None or CYAN)
    d.rectangle((x0 + 62, y0 + 122, x0 + 162, y0 + 128), fill=GLASS)
    for k in range(4):
        d.line([(x0 + 72 + k * 26, y0 + 60), (x0 + 72 + k * 26, y0 + 122)], fill=GLASS, width=2)
    citadel(d, x0 + 30, y0 + 34, 22, CYAN)
    glyphs(d, x0 + 50, y0 + 16, 14, 5, CYAN, rnd)
    for k in range(3):                                                   # the cameras
        fx, fy = x1 - 92, y0 + 14 + k * 64
        d.rectangle((fx, fy, fx + 78, fy + 50), outline=CYAN, width=2)
        d.polygon([(fx + 26, fy + 14), (fx + 52, fy + 14), (fx + 70, fy + 48), (fx + 8, fy + 48)], outline=CYAN_D, width=1)
        d.rectangle((fx + 30, fy + 18, fx + 48, fy + 30), outline=CYAN_D, width=1)
        glyphs(d, fx + 4, fy + 52, 8, 3, CYAN_D, rnd)
    for k in range(3):
        y = y1 - 50 + k * 15
        d.ellipse((x0 + 16, y, x0 + 26, y + 10), outline=CYAN, width=2)
        glyphs(d, x0 + 34, y, 10, 4, CYAN, rnd)
        d.rectangle((x0 + 120, y + 2, x0 + 120 + 18 * (3 - k), y + 8), fill=CYAN)
    scanlines(img, b)


def nodeview(img, d, b, rnd):
    """The scanning node's own: somebody walking, the warning, how strong the signal is."""
    glass(d, b)
    x0, y0, x1, y1 = b
    cx = x0 + 36
    d.ellipse((cx - 6, y0 + 16, cx + 6, y0 + 28), fill=CYAN)
    d.line([(cx, y0 + 28), (cx - 2, y0 + 52), (cx - 12, y0 + 72)], fill=CYAN, width=4)
    d.line([(cx - 2, y0 + 52), (cx + 10, y0 + 72)], fill=CYAN, width=4)
    d.line([(cx - 12, y0 + 40), (cx + 1, y0 + 34), (cx + 12, y0 + 44)], fill=CYAN, width=4)
    d.polygon([(x0 + 86, y0 + 18), (x0 + 108, y0 + 58), (x0 + 64, y0 + 58)], outline=CYAN, width=3)
    d.line([(x0 + 86, y0 + 32), (x0 + 86, y0 + 46)], fill=CYAN, width=3)
    bars(d, x0 + 122, y0 + 58, 5, 8, [14, 22, 34, 26, 40], CYAN)
    text_rows(d, x0 + 20, y1 - 22, x1 - 16, 1, 10, 14, CYAN_D, rnd)
    scanlines(img, b)


def legend(img, d, b, rnd):
    """Three status lights' labels: cyan, amber, red, each with its word."""
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(30, 28, 26))
    for k, c in enumerate((CYAN, AMBER, RED)):
        y = y0 + 12 + k * 28
        d.rectangle((x0 + 10, y, x0 + 26, y + 16), fill=c)
        glyphs(d, x0 + 36, y, 16, 3, PAINT, rnd)


def button(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=GLASS)
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 4, y1 - 4), 8, outline=CYAN, width=2)
    glyphs(d, x0 + 18, y0 + 8, 16, 5, CYAN, rnd)


def arrows(img, d, b, rnd):
    x0, y0, x1, y1 = b
    d.rectangle(b, fill=(26, 18, 10))
    for k in range(4):
        x = x0 + 18 + k * 26
        d.polygon([(x, y0 + 6), (x + 12, y0 + 6), (x + 24, y0 + 16), (x + 12, y0 + 26), (x, y0 + 26), (x + 12, y0 + 16)], fill=AMBER)


def main():
    from PIL import Image, ImageDraw
    import warbunker_paint
    paint = dict(idscan=idscan, radar=radar, port=port, drones=drones, req=req, lock=lock, map=bigmap, nodeview=nodeview,
                 legend=legend, button=button, arrows=arrows)
    paint.update(warbunker_paint.PAINT)
    paint.update({'sw_' + n: (lambda c: lambda img, d, b, rnd: d.rectangle(b, fill=c))(c) for n, c in SWATCH.items()})
    img = Image.new('RGB', (SIZE, SIZE), STEEL_D)
    for name, (x, y, w, h) in REGIONS.items():
        card = Image.new('RGB', (w, h), STEEL_D)
        paint[name](card, ImageDraw.Draw(card), (0, 0, w, h), random.Random(name))
        img.paste(card, (x, y))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, optimize=True)
    print('wrote', OUT)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, HERE)
    main()
