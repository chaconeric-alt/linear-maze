"""robotorium_kit.py - what the Robotorium's level scripts share (robotorium_ground.py, robotorium_g_things.py,
robotorium_lz1.py): a floor being built, the faces, the panel and effect shapes, and the words. The design is the
project doc "The Robotorium - Dungeon Design" (its "1 Ground Floor" tab) and the Ground Floor program spec (Eric, 6 Dec).

Every line of text is a key into games/havenot/words/robotorium.json (Eric, 6 Dec: "keep all the blurbs and text as
easily editable"): W('sign.bunker_door') is "@rt.ground.sign.bunker_door", resolved by the engine (Words) as the game
boots. Change the words there, not here.
"""
import math
import levelkit as lk
from asylum_kit import msg, flag, fx, opt, panel, read

META = lk.models('robotorium', 'hightech', 'robots', 'loot', 'fittings', 'bunker', 'warbunker', 'executive', 'megaplex', 'works',
                 'curios', 'agency', 'anomalous', 'arms')
STENCIL = (0.95, 0.92, 0.82)
ENAMEL = (1.0, 0.8, 0.35)
RED = (1.0, 0.3, 0.2)
CYAN = (0.4, 0.9, 1.0)
PINK = (1.0, 0.5, 0.85)
DARK = (0.08, 0.08, 0.08)
# Words made to last stand on enamelled plates (SPEC 4.8; Eric's testers, 7 Dec: status signs on monitors, the rest
# physical and unchanging): the mall's own navy, red for a warning, yellow for a hazard.
NAVY_PLATE = [0.07, 0.09, 0.2]
RED_PLATE = [0.5, 0.06, 0.04]
YELLOW_PLATE = [0.85, 0.65, 0.08]


def W(key, area='ground'):
    """The words file's key for this line of the Robotorium (rt.<area>.<key>)."""
    return '@rt.%s.%s' % (area, key)


KICK = W('kicker')


def stand_in(model):
    """A model of the Robotorium's own kit before it is built stands as its stand-in (game.json "stand_ins") for the
    script's sums: its size from the first stand-in that exists."""
    if model in META:
        return model
    import json, os
    game = json.load(open(os.path.join(lk.GAME, 'game.json')))
    for m in game.get('stand_ins', {}).get(model, []):
        if m in META:
            META[model] = META[m]
            return model
    return model


class Floor:
    """A Robotorium level being built: its grid, rooms, legend, things, tags, triggers."""

    def __init__(self, w, h):
        self.g = lk.grid(w, h)
        self.w, self.h = w, h
        self.rooms = []
        self.T = lk.Things(META, gap=0.3)
        self.tags = {}
        self.legend = lk.Legend()
        self.triggers = []
        self.faces = []                     # the level's faces, once triangle() has laid them
        self.on_faces = set()               # (the ids of) the things stood against one (put_on_face)

    def room(self, name, x, y, w, h, style, height=1, lamps=3, **kw):
        lk.carve(self.g, x, y, w, h)
        r = lk.room(name, x, y, w, h, style, height=height, **kw)
        r['lights'] = lk.lights_for(x, y, w, h, None, lamps)
        self.rooms.append(r)
        return r

    def open(self, *cells):
        for (x, y) in cells:
            self.g[y][x] = '.'

    def door(self, x, y, **spec):
        spec.setdefault('door', 'door_split')
        self.g[y][x] = self.legend.letter(spec)

    def window(self, *cells, model=None):
        for (x, y) in cells:
            self.g[y][x] = self.legend.letter({'window': model or True})

    def fluid(self, *cells):
        for (x, y) in cells:
            self.g[y][x] = self.legend.letter({'fluid': True})

    def tag(self, name, *cells):
        lk.tag(self.tags, name, *cells)

    def tag_rect(self, name, x, y, w, h):
        self.tag(name, *[(i, j) for j in range(y, y + h) for i in range(x, x + w)])

    def triangle(self, level, cx, base_y, half):
        """The pyramid's two 60-degree faces (SPEC 4.2 "faces"), from the ends of its base to its apex: the inside open.
        The cells beyond them become rock; the cells they cross, with what stands in them."""
        top = (cx, base_y - half * math.sqrt(3))
        cut = lk.face(level, self.g, (cx - half, base_y), top, open='right', things=self.T)
        cut |= lk.face(level, self.g, (cx + half, base_y), top, open='left', things=self.T)
        self.faces = level['faces']
        return cut

    def put_on_face(self, model, at, gap=0.15, **kw):
        """Stand `model` in cell `at` with its back against the face that runs across the cell, square to it
        (lk.on_face): furniture along the pyramid's slanted walls (Eric, 7 Dec: a shelf put against the cell's own
        wall stood through the face)."""
        f = lk.face_at({'faces': self.faces}, at, kw.get('floor', 0))
        assert f, 'no face runs across %s' % (at,)
        way, off, turn = lk.on_face(f, META[stand_in(model)], at, gap)
        e = self.T.put(stand_in(model), at, None, face=way, offset=off, turn=turn, **kw)
        self.on_faces.add(id(e))
        return e

    def check(self, level):
        """Stop before writing a level with anything hanging in the air (a sign or a wall-mounted piece with no wall
        behind it, lk.unhung) or standing across a face, other than what was put against one."""
        bad = ['NO WALL behind %s at %s (its %s side)' % h for h in lk.unhung(level, META)]
        for t in self.T:
            if ('prop' in t or 'sign' in t) and id(t) not in self.on_faces and lk.face_at(level, t['at'], t.get('level', 0)):
                bad.append('%s at %s stands where a face runs across it' % (t.get('prop', 'sign'), t['at']))
        if bad:
            raise SystemExit('\n'.join(bad) + '\nnot written: put those against a wall')

    def put(self, model, at, wall=None, along=0.0, out=0.0, **kw):
        return self.T.put(stand_in(model), at, wall, along, out, **kw)

    def actor(self, kind, at, **kw):
        return self.T.actor(kind, at, **kw)

    def item(self, kind, at, **kw):
        return self.T.item(kind, at, **kw)

    def trap(self, kind, at, **kw):
        return self.T.trap(kind, at, **kw)

    def sign(self, key, at, face, size=36, y=3.0, color=ENAMEL, **kw):
        return self.T.sign(W(key), at, face, size, y, color, **kw)

    def trigger(self, on, do, **kw):
        t = dict(on=on, do=do)
        t.update(kw)
        self.triggers.append(t)

    def cache(self, model, at, wall, prompt, text, loot, **kw):
        """A container that opens and throws out what is in it."""
        return self.put(model, at, wall, use=dict(type='cache', prompt=W('prompt.' + prompt), text=W('text.' + text),
                                                 loot=[dict(item=i) for i in loot]), **kw)

    def reading(self, model, at, wall, prompt, title, text, **kw):
        """Something to read: a panel of its words."""
        return self.put(model, at, wall, use=read(W('prompt.' + prompt), W('title.' + title), text, kicker=KICK), **kw)
