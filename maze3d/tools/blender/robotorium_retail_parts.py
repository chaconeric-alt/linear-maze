"""robotorium_retail_parts.py - what the Robotorium's shop fixtures share (kits_robotorium_retail.py, _retail2.py,
_retail3.py; Eric, 9 Dec: "generic, but high-tech, have-not-looking assets for shelving units, end-units, display cases
or tables ... consider putting small, simple items on shelves or in cabinets"): their materials, the goods on their
shelves, and the parts every fixture is made of.

The family look: a navy plinth with a cyan light along its toe, cream panels with a teal pinstripe (the mall kiosk's
cream and teal), brushed steel shelves each with a lit price rail along its lip, and a navy header that takes a picture
(a category, a brand, SALE) from the placement, so one model serves every shop. The goods are hundreds of small boxes,
cans, bottles and gadgets in blocks of one product, as a shop faces them up; all of them are one material, `rt_goods`,
each colour a swatch on art/rt_goods.png (robotorium_goods_art.py, mz.ATLAS). Seeded by the model's name: the same
shelves every build.

A piece faces -Y; goods face the front of whatever frame they are made in (push a turn on the Mesh for the back)."""
import random
from mz import T, R
import robotorium_goods_art as GA

MATS = {
    'rt_goods': dict(color=(0.8, 0.8, 0.8), texture='art/rt_goods.png', rough=0.5),
}
ATLAS = {'rt_gd_' + n: ('rt_goods', GA.swatch(n)) for n, _ in GA.COLOURS}

LOUD = ['pink', 'cyan', 'yellow', 'orange', 'red', 'lime', 'green', 'violet', 'blue', 'magenta', 'coral', 'mint', 'sky',
        'teal', 'hazard', 'purple']
DULL = ['white', 'cream', 'grey', 'charcoal', 'black', 'silver', 'kraft', 'sand', 'navy', 'olive', 'brown', 'copper',
        'gold', 'lilac', 'peach', 'rust']
KINDS = ('box', 'box', 'can', 'bottle', 'gadget', 'jar')
SHELF_T = 0.025                   # a shelf's thickness
LIP = 0.035                       # the lit price rail along a shelf's lip: its height


def g(name):
    """The swatched material of a colour of goods."""
    return 'rt_gd_' + name


# ---------------------------------------------------------------------------------------------------- one item
def item(m, kind, x, y, z, s, c1, c2):
    """One piece of goods standing at (x, y, z), its front at y - s['d'] / 2, in sizes `s` (w, d, h). `c2` None: one
    colour (half the triangles; a block of one product often is)."""
    w, d, h = s['w'], s['d'], s['h']
    if kind == 'box':                                                         # a carton: its colour, a band at the top
        if c2 is None:
            m.box((w, d, h), at=(x, y, z + h / 2), mat=g(c1))
            return
        m.box((w, d, h * 0.8), at=(x, y, z + h * 0.4), mat=g(c1))
        m.box((w, d, h * 0.2), at=(x, y, z + h * 0.9), mat=g(c2))
    elif kind in ('can', 'jar'):                                              # a can, a jar: its lid another colour
        r = w / 2
        if c2 is None:
            m.cyl(r, h, at=(x, y, z + h / 2), mat=g(c1), seg=6)
            return
        m.cyl(r, h * 0.8, at=(x, y, z + h * 0.4), mat=g(c1), seg=6, caps=False)
        m.cyl(r * (1.06 if kind == 'jar' else 1.0), h * 0.2, at=(x, y, z + h * 0.9), mat=g(c2), seg=6)
    elif kind == 'bottle':                                                    # a body, a shoulder narrowing to its neck
        r = w / 2
        m.cyl(r, h * 0.62, at=(x, y, z + h * 0.31), mat=g(c1), seg=6, caps=False)
        m.cyl(r, h * 0.38, r2=r * 0.35, at=(x, y, z + h * 0.81), mat=g(c2 or c1), seg=6)
    elif kind == 'gadget':                                                    # a boxed gadget: a window on its front
        m.box((w, d, h), at=(x, y, z + h / 2), mat=g(c2 if c2 in DULL else 'charcoal'))
        m.box((w * 0.62, 0.008, h * 0.5), at=(x, y - d / 2 - 0.004, z + h * 0.55), mat=g(c1))
    elif kind == 'fold':                                                      # folded things, a stack of three
        for k in range(3):
            m.box((w, d, h / 3 - 0.004), at=(x, y, z + h / 6 + k * h / 3), mat=g(c1 if k % 2 == 0 or not c2 else c2))


def size(kind, rng, hmax, depth):
    """A product's size, by its kind, no taller than the shelf allows."""
    if kind == 'box':
        s = dict(w=rng.uniform(0.15, 0.28), d=rng.uniform(0.08, 0.2), h=rng.uniform(0.16, 0.34))
    elif kind in ('can', 'jar'):
        r = rng.uniform(0.045, 0.07) if kind == 'can' else rng.uniform(0.06, 0.085)
        s = dict(w=2 * r, d=2 * r, h=rng.uniform(0.1, 0.2) if kind == 'can' else rng.uniform(0.08, 0.15))
    elif kind == 'bottle':
        r = rng.uniform(0.04, 0.06)
        s = dict(w=2 * r, d=2 * r, h=rng.uniform(0.18, 0.32))
    elif kind == 'fold':
        s = dict(w=rng.uniform(0.28, 0.38), d=rng.uniform(0.22, 0.3), h=rng.uniform(0.1, 0.18))
    else:
        s = dict(w=rng.uniform(0.13, 0.2), d=rng.uniform(0.06, 0.12), h=rng.uniform(0.08, 0.16))
    s['h'] = min(s['h'], hmax)
    s['d'] = min(s['d'], depth)
    return s


# ---------------------------------------------------------------------------------------------------- a shelf of goods
def stock(m, rng, x0, x1, y, z, hmax, depth=0.4, fill=1.0, kinds=KINDS):
    """Goods along a shelf from x0 to x1, standing at height z, their fronts on the line y (looking -Y), in blocks of
    one product (as a shop faces them up). `fill` < 1 leaves runs of gaps and the odd one knocked over: picked over."""
    x = x0
    gaps = 0
    while x < x1 - 0.12:
        kind = rng.choice(kinds)
        s = size(kind, rng, hmax, depth)
        c1, c2 = rng.choice(LOUD), rng.choice(DULL + LOUD)
        if kind in ('box', 'can', 'jar') and rng.random() < 0.55:
            c2 = None                                                         # one colour: cheaper, and often so
        block = min(rng.uniform(0.45, 1.1), x1 - x)
        gap = rng.uniform(0.012, 0.03)
        n = max(1, int((block + gap) // (s['w'] + gap)))
        used = n * s['w'] + (n - 1) * gap
        for k in range(n):
            if fill < 1.0:
                if gaps > 0:
                    gaps -= 1
                    continue
                if rng.random() < (1.0 - fill) / 2.1:                  # (a gap is 1 + 1..4 items: so about `fill` stay)
                    gaps = rng.randint(1, 4)
                    continue
            cx = x + s['w'] / 2 + k * (s['w'] + gap)
            if fill < 1.0 and kind == 'box' and rng.random() < 0.08:        # knocked over, lying on its back
                m.push(T(cx, y + s['h'] / 2, z + s['d'] / 2) @ R(90, 0, 0))
                item(m, kind, 0, 0, -s['h'] / 2, s, c1, c2)
                m.pop()
                continue
            item(m, kind, cx, y + s['d'] / 2, z, s, c1, c2)
        x += used + rng.uniform(0.04, 0.09)


# ---------------------------------------------------------------------------------------------------- the family's parts
def plinth(m, x0, x1, d, h=0.12, back=True):
    """A navy plinth from x0 to x1, d deep, centred on y = 0, a cyan light along its toe (and its back's)."""
    m.box((x1 - x0, d, h), at=((x0 + x1) / 2, 0, h / 2), mat='rt_navy')
    for s in ((-1, 1) if back else (-1,)):
        m.box((x1 - x0 - 0.08, 0.012, 0.022), at=((x0 + x1) / 2, s * (d / 2 + 0.004), h * 0.4), mat='glow_cyan')


def shelf(m, x0, x1, y0, y1, z, lip=True):
    """A steel shelf from x0 to x1 and y0 (its front) to y1, its top at z, a lit price rail on its lip."""
    m.box((x1 - x0, y1 - y0, SHELF_T), at=((x0 + x1) / 2, (y0 + y1) / 2, z - SHELF_T / 2), mat='rt_steel')
    if lip:
        m.box((x1 - x0, 0.012, LIP), at=((x0 + x1) / 2, y0 - 0.008, z - SHELF_T + LIP / 2 - 0.004), mat='glow_cyan')


def header(m, w, h, at, d=0.06, place=None, both=False):
    """A navy header w x h, d deep, its middle at `at`, steel along its top and foot. With `place`, the place for a
    picture on its face (6:1 is the family's: tools/pictures/robotorium_retail_headers.py), returned as the meta's
    pictures; with `both`, its back takes one too (`place` + '_b', turned to face +Y)."""
    x, y, z = at
    m.box((w, d, h), at=(x, y, z), mat='rt_navy')
    for zz in (z + h / 2 + 0.012, z - h / 2 - 0.012):
        m.box((w + 0.02, d + 0.02, 0.024), at=(x, y, zz), mat='rt_steel')
    if not place:
        return {}
    pw, ph = min(w - 0.12, (h - 0.06) * 6), h - 0.06
    out = {place: dict(at=(x, y - d / 2 - 0.002, z), size=(pw, ph), tilt=0, glow=0.85)}
    if both:
        out[place + '_b'] = dict(at=(x, y + d / 2 + 0.002, z), size=(pw, ph), tilt=0, turn=180, glow=0.85)
    return out


def pinstripe(m, x0, x1, y, z, t=0.012):
    """The kiosk's teal pinstripe along a face at depth y."""
    m.box((x1 - x0, t, t), at=((x0 + x1) / 2, y, z), mat=g('teal'))
