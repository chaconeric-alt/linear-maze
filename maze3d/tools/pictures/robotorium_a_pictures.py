"""robotorium_a_pictures.py - Concourse A's directory, drawn with Pillow into games/havenot/pictures/ (Eric, 11 Dec:
"The directory bullet points are all in one paragraph making them hard to read--could we give an annotated map (not
showing the back areas)"):

- rt_a_plan_w.png, rt_a_plan_e.png: the plan on the directory's panel, YOU ARE HERE at the west or the east totem;
- rt_a_totem_plan_w.png, rt_a_totem_plan_e.png: the same plan on the totem's own face, the shops by number only;
- rt_a_totem_west.png, rt_a_totem_east.png: the totem's faces listing each arcade's shops.

Only the public floor is drawn: the arcades, the court and the shops (their fronts and doors), the ways out to the
landing zones, the escalator, the Troll Farm's deck upstairs. The back of house, the Eye in the Sky and the Undercroft
are not on it. The shops, their places, colours and doors come from the level (robotorium_a_shops.SHOPS and the built
level's `<shop>_door` tags), so build the level first; the words are the words file's (rt.a.map.*, rt.a.shop.*).

    python3 tools/levels/robotorium_a.py && python3 tools/pictures/robotorium_a_pictures.py
"""
import json
import os
import sys

from PIL import Image, ImageDraw

import robotorium_lz1_pictures as LZ
from robotorium_lz1_pictures import BOLD, ROUND, NAVY, GOLD, CREAM, AMBER, OUT, ROOT, font, fit, panel, pyramid

sys.path.insert(0, os.path.join(ROOT, 'tools', 'levels'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'blender'))
import robotorium_a_shops as SH                                                   # noqa: E402 (the shops' places)
import robotorium_schemes as SC                                                   # noqa: E402 (their colours)

LEVEL = json.load(open(os.path.join(ROOT, 'games', 'havenot', 'levels', 'robotorium_a.json')))
X1, X2, Y1, Y2 = 1, 70, 7, 31            # the public floor's cells: the West Arcade's end to the fire shutter, the
#                                          north shops' back walls to the Overlook
FLOOR, COURT, EDGE = (50, 64, 118), (60, 76, 138), (12, 16, 36)
HOUSE, GREY = (26, 34, 72), (44, 46, 54)
FUEL, FACTORY, TERRACE = (112, 70, 38), (150, 36, 64), (70, 88, 148)
TOTEMS = {'w': (3, 16), 'e': (44, 16)}
ESCALATOR = (69, 21, 1, 2)              # in A16's corner: up to its upper floor
HERE = (255, 84, 72)


def word(key):
    return LZ.WORDS['rt.a.' + key]


def colours(scheme):
    """A shop's block and its lettering: its scheme's dark base and its text colour, or the house navy and gold."""
    if not scheme:
        return HOUSE, GOLD
    s = SC.SCHEMES[scheme]
    return tuple(int(c * 255) for c in SC.rgb(s['base'])), tuple(int(c * 255) for c in SC.rgb(s['text']))


class Plan:
    """The floor drawn at `s` pixels a cell, its corner (`x0`, `y0`) on the picture."""

    def __init__(self, im, x0, y0, s):
        self.im, self.d, self.x0, self.y0, self.s = im, ImageDraw.Draw(im), x0, y0, s

    def p(self, x, y):
        return self.x0 + (x - X1) * self.s, self.y0 + (y - Y1) * self.s

    def box(self, x, y, w, h, fill, outline=EDGE, width=2):
        a, b = self.p(x, y)
        c, e = self.p(x + w, y + h)
        self.d.rectangle([a, b, c, e], fill=fill, outline=outline, width=width)

    def dashed(self, x, y, w, h, colour, dash=10):
        a, b = self.p(x, y)
        c, e = self.p(x + w, y + h)
        for (p, q) in (((a, b), (c, b)), ((c, b), (c, e)), ((c, e), (a, e)), ((a, e), (a, b))):
            n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1])) / dash)
            for k in range(0, n, 2):
                t0, t1 = k / n, min(1.0, (k + 1) / n)
                self.d.line([(p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0),
                             (p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1)], fill=colour, width=3)

    def text(self, x, y, text, size, colour, path=BOLD, width=None, anchor='mm'):
        f = fit(self.d, text, path, size, width * self.s) if width else font(path, size)
        self.d.text(self.p(x, y), text, font=f, fill=colour, anchor=anchor)

    def lines(self, x, y, words, size, colour, width, most=3):
        """Words wrapped to `width` cells, centred on (x, y), shrunk until they take at most `most` lines."""
        while True:
            f = font(ROUND, size)
            rows, row = [], ''
            for wd in words.split():
                t = (row + ' ' + wd).strip()
                if self.d.textlength(t, font=f) <= width * self.s or not row:
                    row = t
                else:
                    rows.append(row)
                    row = wd
            rows.append(row)
            if (len(rows) <= most and max(self.d.textlength(r, font=f) for r in rows) <= width * self.s) or size <= 11:
                break
            size -= 1
        cx, cy = self.p(x, y)
        top = cy - (len(rows) - 1) * size * 0.58
        for k, r in enumerate(rows):
            self.d.text((cx, top + k * size * 1.16), r, font=f, fill=colour, anchor='mm')

    def arrow(self, x, y, way, size, colour):
        """A filled arrowhead at cell point (x, y) pointing `way` (n, e, s, w)."""
        cx, cy = self.p(x, y)
        r = size * self.s
        pts = {'n': [(0, -1), (0.8, 0.6), (-0.8, 0.6)], 's': [(0, 1), (0.8, -0.6), (-0.8, -0.6)],
               'e': [(1, 0), (-0.6, 0.8), (-0.6, -0.8)], 'w': [(-1, 0), (0.6, 0.8), (0.6, -0.8)]}[way]
        self.d.polygon([(cx + a * r, cy + b * r) for a, b in pts], fill=colour)


def floor(P):
    """The walkways: the arcades and the court, and what stands in the court."""
    P.box(1, 14, 29, 4, FLOOR)
    P.box(42, 14, 28, 4, FLOOR)
    P.box(30, 7, 12, 24, COURT)
    P.box(30, 9, 4, 4, FUEL, outline=None)                                 # Heavy Fuel, down the west side
    P.box(30, 28, 12, 3, TERRACE, outline=None)                            # the Overlook
    cx, cy = P.p(36, 16)
    r = 2.4 * P.s
    P.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=FACTORY, outline=GOLD, width=3)
    P.dashed(30.15, 7.15, 11.7, 1.7, GOLD)                                  # the Troll Farm's deck, upstairs
    a, b = P.p(35, Y1 - 0.35)
    c, e = P.p(37, Y1 + 0.1)
    P.d.rectangle([a, b, c, e], fill=(0, 0, 0))                            # Area X's gate, shut
    P.arrow(39.5, 10.6, 'n', 0.55, GOLD)                                   # the ramp up to the deck


def shop(P, key, x0, w, front, scheme, names):
    """One shop's block (its bay and its front row), its number, its name if `names`, its doors marked."""
    y0 = 7 if front == 's' else 18
    fill, ink = colours(scheme)
    if key == 'a3':
        fill, ink = GREY, (150, 150, 156)
    P.box(x0, y0, w, 7, fill, width=3)
    near = y0 + 5.9 if front == 's' else y0 + 1.1                        # the number by the arcade, the name behind
    far = y0 + 3.0 if front == 's' else y0 + 4.0
    ex, _, ew, _ = ESCALATOR
    room = w - ew if x0 <= ex < x0 + w else w                             # (the escalator's cells are not the shop's)
    P.text(x0 + room / 2, near, key.upper(), int(P.s * 1.5), ink, width=room - 0.4)
    if names:
        name = word('map.available') if key == 'a3' else word('shop.' + key)
        P.lines(x0 + room / 2, far, name, int(P.s * 0.95), CREAM if key != 'a3' else ink, room - 0.5)
    for x, y in LEVEL['tags'].get(key + '_door', []):                    # its doors: a gold bar on the front
        edge = 14 if front == 's' else 18
        a, b = P.p(x + 0.1, edge - 0.18)
        c, e = P.p(x + 0.9, edge + 0.18)
        P.d.rectangle([a, b, c, e], fill=GOLD)


def labels(P, big):
    """The walkways' names, the ways out, the court's places."""
    k = P.s / 22
    P.text(15.5, 16.0, word('map.west'), int(30 * k), GOLD, width=12)
    P.text(56.5, 16.0, word('map.east'), int(30 * k), GOLD, width=12)
    P.arrow(0.75, 16, 'w', 0.7, CREAM)                                     # the A shutter, to Landing Zone 1
    P.text(1.6, 14.7, word('map.lz1'), int(20 * k), CREAM, width=9, anchor='lm')
    P.arrow(70.25, 16, 'e', 0.7, CREAM)                                    # the fire shutter, to Landing Zone 2
    P.text(68.4, 14.7, word('map.lz2'), int(20 * k), CREAM, width=9, anchor='rm')
    P.box(*ESCALATOR, FLOOR)
    for n in range(3):                                                     # the escalator, up to A16's floor
        P.arrow(69.5, 22.5 - n * 0.6, 'n', 0.3, GOLD)
    if not big:
        return
    P.text(32, 10.6, word('map.heavy_fuel'), 20, CREAM, width=3.8)
    P.text(32, 11.6, word('map.food'), 16, CREAM, path=ROUND, width=3.8)
    P.lines(36, 16, word('map.factory'), 22, CREAM, 4.0)
    P.text(36, 7.65, word('map.troll'), 18, GOLD, width=8)
    P.text(36, 8.45, word('map.upstairs'), 15, GOLD, path=ROUND, width=8)
    P.text(36, 6.4, word('map.area_x'), 18, HERE, width=4)                # beyond the gate in the court's north wall
    P.text(36, 25.2, word('map.court'), 26, GOLD, width=10)
    P.text(36, 29.5, word('map.overlook'), 20, CREAM, width=10)
    P.arrow(69.5, 25.75, 'n', 0.35, GOLD)
    P.text(68.9, 25.8, word('map.escalator') + ': A16 ' + word('map.upstairs'), 17, GOLD, path=ROUND, anchor='rm')


def here(P, end, big):
    """The two totems, gold, and this one marked: YOU ARE HERE."""
    for (x, y) in TOTEMS.values():
        a, b = P.p(x + 0.3, y + 0.3)
        c, e = P.p(x + 0.7, y + 0.7)
        P.d.rectangle([a, b, c, e], fill=GOLD)
    x, y = TOTEMS[end]
    cx, cy = P.p(x + 0.5, y + 0.5)
    r = P.s * 0.55
    P.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=HERE)
    P.d.ellipse([cx - r * 2, cy - r * 2, cx + r * 2, cy + r * 2], outline=HERE, width=4)
    P.text(x + 1.8, y + 1.1, word('map.here'), int(P.s * (1.1 if big else 1.3)), HERE, anchor='lm')


def key(P, x, y):
    """The key, in the empty floor under the West Arcade's south shops."""
    rows = ((HERE, word('map.here')), (GOLD, word('map.door')), (None, word('map.up')))
    for n, (colour, text) in enumerate(rows):
        cy = y + n * 1.3
        if colour == HERE:
            a, b = P.p(x + 0.1, cy - 0.4)
            c, e = P.p(x + 0.9, cy + 0.4)
            P.d.ellipse([a, b, c, e], fill=HERE)
        elif colour:
            a, b = P.p(x, cy - 0.18)
            c, e = P.p(x + 1, cy + 0.18)
            P.d.rectangle([a, b, c, e], fill=GOLD)
        else:
            P.arrow(x + 0.5, cy, 'n', 0.45, GOLD)
        P.text(x + 1.5, cy, text, 20, CREAM, path=ROUND, anchor='lm')
    P.dashed(x, y + 3.5, 1, 0.7, GOLD, dash=6)
    P.text(x + 1.5, y + 3.85, word('map.upstairs').upper(), 20, CREAM, path=ROUND, anchor='lm')


def plan(end, w, h, x0, y0, s, big):
    """The whole plan, at `s` pixels a cell, on a navy panel; `big` (the panel's) names the shops and places."""
    im, d = panel(w, h, top=(14, 20, 44), bottom=(8, 10, 26))
    P = Plan(im, x0, y0, s)
    floor(P)
    for key_, _, _, sx, sw, front, _, _, scheme, _ in SH.SHOPS:
        shop(P, key_, sx, sw, front, scheme, big)
    labels(P, big)
    here(P, end, big)
    return im, P


def panel_plan(end):
    im, P = plan(end, 1600, 700, 41, 112, 22, True)
    P.d.text((44, 58), word('map.title'), font=font(BOLD, 60), fill=CREAM, anchor='lm')
    pyramid(P.d, 1520, 58, 34, GOLD)
    P.arrow(65.2, 3.9, 'n', 0.8, CREAM)                                    # north, by the mark
    P.text(65.2, 5.4, 'N', 18, CREAM)
    key(P, 2, 26.6)
    im.save(os.path.join(OUT, 'rt_a_plan_%s.png' % end))


def totem_plan(end):
    """The totem's face (3:2, as Landing Zone 1's): the heading on amber, the plan, numbers only."""
    im, P = plan(end, 1024, 693, 29, 236, 14, False)
    P.d.rectangle([6, 6, 1017, 112], fill=AMBER)
    P.d.text((512, 60), word('map.title'), font=fit(P.d, word('map.title'), BOLD, 84, 940), fill=NAVY, anchor='mm')
    im.save(os.path.join(OUT, 'rt_a_totem_plan_%s.png' % end))


def wing(name, keys):
    """A totem's face listing an arcade's shops, with Landing Zone 1's taglines where its totem gives one."""
    tags = dict(tuple(l.split(': ', 1)) for l in LZ.WORDS['rt.lz1.totem.a'].split('\n')[1:] if ': ' in l)
    rows = []
    for k in keys:
        full = next(s[1] for s in SH.SHOPS if s[0] == k)
        title = full.split(' ', 1)[1] if ' ' in full else word('map.available').title()
        rows.append(('%s  %s' % (k.upper(), title), tags.get(title, '')))
    im, d = LZ.listing(word('map.' + name), rows, AMBER, h=693)
    return im


def main():
    for end in TOTEMS:
        panel_plan(end)
        totem_plan(end)
    wing('west', ['a%d' % n for n in range(1, 9)]).save(os.path.join(OUT, 'rt_a_totem_west.png'))
    wing('east', ['a%d' % n for n in range(9, 17)]).save(os.path.join(OUT, 'rt_a_totem_east.png'))
    print('wrote Concourse A\'s directory: two plans, two totem plans, two wing lists')


if __name__ == '__main__':
    main()
