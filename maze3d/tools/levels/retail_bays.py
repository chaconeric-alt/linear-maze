"""retail_bays.py - a shop bay being laid out, in its own terms (Eric, 9 Dec: "create some generic ... assets ... so we
can quickly create and test various retail bays, understand spacing and distance and so-on"). The eight layouts that lay
one out are retail_layouts.py; the Robotorium's shop fixtures are kits_robotorium_retail*.py.

A Bay is a rectangle of cells with its front on a concourse. Its own coordinates are (i, j): i across from its left
(as you walk in), j deep from its front row (0) to its back row (depth - 1), so a recipe lays out a bay the same
whichever side of the concourse it is on. Its walls are 'back', 'left' and 'right'; its front is the shopfront row of
the concourse wall, windows and doorways.

The spacing rules (what the fixtures were made to): a cell is 4 m. A fixture that blocks (a gondola run, a checkout
island, a fabricator) fills its cell, so an aisle is a cell: 4.5 m between a gondola's face and the wall shelving
across from it, 5.8 m between two runs a cell apart (face to face). The low gondola (1.5 m) is seen over, the tall one
(2.1 m) makes the aisle a corridor. Pieces that do not block (tables, rails, plinths, bins, markers) stand off the
middle of their cell, so the monsters' way through it stays clear.

A bay given a `scheme` (tools/blender/robotorium_schemes.py) is that shop's colours: every piece it puts carries the
scheme (the engine dresses it in the scheme's materials), its headers, promotions and aisle numbers are the scheme's
pictures, its fascia and the lettering of its name are the scheme's, and its walls have a band of its accent colour
and its lamps a touch of its light.
"""
import os
import random
import sys
import robotorium_kit as K
from robotorium_kit import W, ENAMEL, NAVY_PLATE
from asylum_kit import read

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
import robotorium_schemes as SC                                                 # noqa: E402 (the shops' colours)

TURN = {'n': 0, 'e': 1, 's': 2, 'w': 3}
FACES = 'nesw'
HALF = 2.0              # half a cell: from a cell's middle to its edge, where a slab over it ends
BULKHEAD_UP = 0.22      # the fascia's band (3.08-3.68 m) raised to the middle of a slab's face (3.2-4.0 m)


def turned(face, k):
    """A compass face turned k quarters clockwise."""
    return FACES[(TURN[face] + k) % 4]


class Bay:
    """A shop bay: cells x0..x0+w-1 by y0..y0+depth-1 on the grid, its front (the side the concourse is on) `front`."""

    def __init__(self, F, key, name, x0, y0, w, depth, front, style='rt_store', area='adraft', scheme=None):
        self.F, self.key, self.area = F, key, area
        self.x0, self.y0, self.w, self.depth, self.front = x0, y0, w, depth, front
        self.back = turned(front, 2)
        self.rng = random.Random(key)
        self.room = F.room(name, x0, y0, w, depth, style, lamps=2)
        self.doors = []
        self.scheme = scheme
        if scheme:                                   # the shop's colours on its walls and in its light
            S = SC.SCHEMES[scheme]
            self.room['trim'] = {"color": list(SC.rgb(S['accent'])), "base": 0.3, "top": 0.15, "glow": 0}
            self.room['lights']['tint'] = list(SC.rgb(S['light'])) + [0.15]

    # ------------------------------------------------------------------------------------------ its pictures
    def _pic(self, kind, what):
        return 'pictures/rt_%s_%s%s.png' % (kind, what, '_' + self.scheme if self.scheme else '')

    def hdr(self, category):
        """A category's header picture, in the shop's scheme (tools/pictures/robotorium_retail_headers.py)."""
        return self._pic('hdr', category)

    def promo(self, kind):
        return self._pic('promo', kind)

    def aisle(self, n):
        return self._pic('aisle', n)

    def look(self, kind):
        """A lookbook poster, in the shop's scheme (tools/pictures/robotorium_lookbook.py)."""
        return self._pic('look', kind)

    # ------------------------------------------------------------------------------------------ the bay's own terms
    def cell(self, i, j):
        """The grid cell of bay cell (i, j)."""
        if self.front == 's':                        # (a bay north of its concourse: its front row is its last)
            return (self.x0 + i, self.y0 + self.depth - 1 - j)
        if self.front == 'n':
            return (self.x0 + self.w - 1 - i, self.y0 + j)
        raise ValueError('a bay fronts north or south')

    def wall(self, side):
        """The compass wall of the bay's 'back', 'left', 'right' or 'front'."""
        return {'back': self.back, 'front': self.front, 'left': turned(self.front, 1), 'right': turned(self.front, 3)}[side]

    def off(self, across=0.0, deep=0.0):
        """An offset in metres from a cell's middle, `across` to the bay's right and `deep` toward its back, as the
        placement's [x, 0, z]."""
        if self.front == 's':                        # deep is north (-z), right is east (+x)
            return [round(across, 2), 0, round(-deep, 2)]
        return [round(-across, 2), 0, round(deep, 2)]

    # ------------------------------------------------------------------------------------------ the shop front
    def shopfront(self, doors, window=None):
        """The front wall's cells: doorways at the bay columns `doors`, windows in the rest."""
        F = self.F
        yf = self.y0 + self.depth if self.front == 's' else self.y0 - 1
        for i in range(self.w):
            x = self.cell(i, 0)[0]
            if i in doors:
                F.open((x, yf))
                self.doors.append((x, yf))
            else:
                F.window((x, yf), model=window)

    def fascia(self, door, name_key, bulkhead=False):
        """The mall's plain fascia over the doorway (its three cells), the shop's name painted on it, read from the
        concourse (as Guest Services' in Landing Zone 1). `bulkhead`: a room upstairs over the shop's front row (a
        walkway along the concourse) brings the ceiling there down to the slab, which would hide a fascia at its usual
        height (Eric, 11 Dec: Custodial Supply's name behind the Eye in the Sky); the band goes on the slab's face over
        the concourse instead, where malls put their shop names under a gallery."""
        at = self.doors[door]
        way = 1 if self.front == 's' else -1
        out, up = (HALF, BULKHEAD_UP) if bulkhead else (0.35, 0)
        e = self.F.put('rt_fascia', at, None, face=self.front, offset=[0, up, way * out], tag=self.key + '_front')
        colour = list(ENAMEL)
        if self.scheme:                              # the fascia in the shop's colours, its name in its lettering
            e['scheme'] = self.scheme
            colour = list(SC.rgb(SC.SCHEMES[self.scheme]['text']))
        self.F.T.sign(W(name_key, self.area), list(at), self.front, 84, 3.38 + up, colour, painted=True, over=True,
                      out=out + 0.13)

    def plaque(self, i, picture, title, text):
        """The bay's marker just inside its door: its number and layout on a lit panel, and, used, what the layout is
        and how it is spaced (the words file's rt.<area>.bay.*), so a tester knows what to look for."""
        at = self.cell(i, 0)
        return self.F.put('rt_shop_marker', at, None, face=self.front, offset=self.off(1.3, 0.9), tag=self.key + '_plaque',
                          pictures={'top': picture, 'top_b': picture},
                          use=read(W('bay.prompt', self.area), W(title, self.area), W(text, self.area),
                                   kicker=W('bay.kicker', self.area)))

    # ------------------------------------------------------------------------------------------ fixtures
    def put(self, model, i, j, face=None, across=0.0, deep=0.0, turn=0, blocks=False, **kw):
        """A free-standing fixture in bay cell (i, j): `face` a compass face, or 'front', 'back', 'left', 'right' for
        the bay's own, its front looking that way."""
        face = self.wall(face) if face in ('front', 'back', 'left', 'right') else (face or self.front)
        kw.setdefault('tag', self.key)
        if self.scheme:
            kw.setdefault('scheme', self.scheme)
        e = self.F.put(model, self.cell(i, j), None, face=face, blocks=blocks, **kw)
        if across or deep:
            e['offset'] = self.off(across, deep)
        if turn:
            e['turn'] = turn
        return e

    def on_wall(self, model, i, j, side, out=-0.22, along=0.0, **kw):
        """A fixture with its back to the bay's `side` wall in bay cell (i, j), close to it (`out` pulls it in from
        the kit's usual gap)."""
        kw.setdefault('tag', self.key)
        if self.scheme:
            kw.setdefault('scheme', self.scheme)
        return self.F.put(model, self.cell(i, j), self.wall(side), along=along, out=out, **kw)

    def wall_run(self, side, cells, header, model='rt_shop_wall_bay', short=()):
        """Wall shelving along a wall, a section a cell, its header showing `header` (a category); in the cells
        `short`, the short section, pulled away from the corner it shares."""
        for (i, j) in cells:
            m, along = model, 0.0
            if (i, j) in short:
                m = 'rt_shop_wall_bay_short'
                along = self._away(side, i, j) * 0.36
            self.on_wall(m, i, j, side, along=along, pictures={'top': self.hdr(header)})

    def _away(self, side, i, j):
        """Along a wall, which way (+1: east or south) is away from the bay's nearer corner."""
        x, y = self.cell(i, j)
        if self.wall(side) in 'ns':
            return 1 if x - self.x0 < self.w / 2 else -1
        return 1 if y - self.y0 < self.depth / 2 else -1

    def run_deep(self, i, j0, j1, headers, tall=False, ends=('sale', 'new')):
        """A gondola run front to back down bay column i, rows j0..j1, end units at both ends (their headers `ends`),
        the run's headers both faces `headers` (a category each section, in turn)."""
        g = 'rt_shop_gondola_tall' if tall else 'rt_shop_gondola'
        back_end = self.deep_face()
        for j in range(j0, j1 + 1):
            h = self.hdr(headers[(j - j0) % len(headers)])
            pics = {'top': h, 'top_b': h}
            if j0 == j1:
                self.put(g, i, j, back_end, blocks=True, pictures=pics)
            elif j in (j0, j1):
                face = back_end if j == j1 else turned(back_end, 2)
                pics['end'] = self.promo(ends[0] if j == j1 else ends[1])
                self.put(g + '_end', i, j, face, blocks=True, pictures=pics)
            else:
                self.put(g, i, j, back_end, blocks=True, pictures=pics)

    def run_across(self, j, i0, i1, headers, tall=False, ends=('sale', 'deal')):
        """A gondola run across the bay along row j, bay columns i0..i1, end units at both ends."""
        g = 'rt_shop_gondola_tall' if tall else 'rt_shop_gondola'
        for i in range(i0, i1 + 1):
            h = self.hdr(headers[(i - i0) % len(headers)])
            pics = {'top': h, 'top_b': h}
            face = self._x_face(+1 if i == i1 else -1)
            if i0 != i1 and i in (i0, i1):
                pics['end'] = self.promo(ends[0] if i == i1 else ends[1])
                self.put(g + '_end', i, j, face, blocks=True, pictures=pics)
            else:
                self.put(g, i, j, face, blocks=True, pictures=pics)

    def deep_face(self):
        """The face that lays a gondola front to back (its local +X toward the back): a piece's local +X points a
        quarter round anticlockwise from the way it faces (face 's': +X east), so the face is a quarter clockwise."""
        return turned(self.back, 1)

    def _x_face(self, way):
        """The face that puts a gondola's local +X toward the bay's right (way +1) or left (-1)."""
        return turned(self.wall('right' if way > 0 else 'left'), 1)

    def checkout_island(self, i, j, queue=True):
        """A self-checkout island (it blocks its cell), its crown saying so all round, and the queue line to it."""
        pics = {k: self.promo('checkout') for k in ('top', 'top_b', 'top_e', 'top_w')}
        e = self.put('rt_shop_checkout', i, j, 'front', blocks=True, pictures=pics)
        if queue:                                    # the line, beside it, toward the back
            self.put('rt_shop_queue', i, j + 1, self.deep_face(), across=1.7, deep=-0.4)
        return e

    def checkout_kiosk(self, i, j, face='back', **kw):
        return self.put('rt_shop_checkout_one', i, j, face, pictures={'top': self.promo('checkout')}, **kw)
