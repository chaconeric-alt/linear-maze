"""carbon_kit.py - what the Carbon House's scripts share (carbon_house.py and the sector files carbon_s12.py, carbon_s34.py,
carbon_s567.py): the House being built, its panels and messages. The plan is carbon_plan.py; the spec is the project
doc claude/carbon-house-spec.md (4 Dec).
"""
import levelkit as lk
from asylum_kit import msg, flag, fx, opt, panel, read          # the same panel and effect shapes as the Asylum's
import carbon_plan as P
from carbon_sectors import dress

META = lk.models('hightech', 'robots', 'loot', 'fittings', 'bunker', 'warbunker', 'clinic', 'executive', 'drowned',
                 'aftermath', 'grand', 'curios', 'anomalous', 'arms')
KICK = 'The Carbon House'
CREST = dict(file='pictures/carbon_house_crest.png', height=96)         # Garrison 7's letterhead (tools/pictures/)
SEAL = dict(file='pictures/citadel_seal.png', at='side', width=190)    # the Citadel's seal
STENCIL = (0.95, 0.92, 0.82)
RED = (1.0, 0.25, 0.15)
AMBER = (1.0, 0.7, 0.25)
BASE = 'base'                     # the House's own robots and soldiers: its traps spare them, the wildlife fights them
LOCK = {'lockdown': 'engaged'}    # what every machine and soldier of the base needs: stood down, it powers down


class House:
    """The Carbon House being built: storey 0 from carbon_plan.py, solid until carved; storey -1 under Sector 6."""

    def __init__(self):
        self.g = lk.grid(P.W, P.H)
        self.g1 = lk.grid(P.W, P.H)                  # storey -1
        self.rooms, self.rooms1 = [], []
        self.T = lk.Things(META, gap=0.3)
        self.tags = {}
        self.legend = lk.Legend()
        self.triggers = []
        self.sector = {}                              # room name -> its sector
        for (name, x, y, w, h, style, threat, sec) in P.ROOMS:
            lk.carve(self.g, x, y, w, h)
            r = lk.room(name, x, y, w, h, style, threat=threat)
            r['lights'] = lk.lights_for(x, y, w, h, None, 3 if sec != 7 else 2)
            dress(r, sec)                             # the sector's colour: its bands and its lamps
            self.rooms.append(r)
            self.sector[name] = sec
        for (x, y) in P.OPEN:
            self.g[y][x] = '.'

    def room_below(self, name, x, y, w, h, style, threat=3):
        lk.carve(self.g1, x, y, w, h)
        r = lk.room(name, x, y, w, h, style, threat=threat)
        r['lights'] = lk.lights_for(x, y, w, h, None, 3)
        dress(r, 6)                                   # under Sector 6, and part of it
        self.rooms1.append(r)

    def names(self, *sectors):
        """The rooms of these sectors, for the systems that serve them."""
        return [n for n, s in self.sector.items() if s in sectors]

    def open(self, *cells):
        for (x, y) in cells:
            self.g[y][x] = '.'

    def door(self, x, y, **spec):
        spec.setdefault('door', 'door_split')
        self.g[y][x] = self.legend.letter(spec)

    def window(self, *cells):
        for (x, y) in cells:
            self.g[y][x] = self.legend.letter({'window': True})

    def tag(self, name, *cells):
        lk.tag(self.tags, name, *cells)

    def put(self, model, at, wall=None, along=0.0, out=0.0, **kw):
        return self.T.put(model, at, wall, along, out, **kw)

    def lay_on(self, model, at, under, wall, top, **kw):
        """`model` lying on `under`, a piece put in `at` against `wall`: in the same place, facing the same way, `top`
        metres up (its upper surface: a bed's mattress)."""
        off = lk.wall_offset(self.T.meta[under], wall, gap=self.T.gap) or [0, 0, 0]
        return self.T.put(model, at, face=lk.FACE[wall], offset=[off[0], top, off[2]], **kw)

    def actor(self, kind, at, **kw):
        return self.T.actor(kind, at, **kw)

    def base(self, kind, at, **kw):
        """One of the base's own: its faction, and it powers down when the base is stood down."""
        kw.setdefault('faction', BASE)
        kw.setdefault('needs', LOCK)
        return self.T.actor(kind, at, **kw)

    def cradle(self, model, kind, at, face, **kw):
        """A robot of the base waiting in its station."""
        return self.T.add(dict(station=model, actor=kind, at=list(at), face=face, faction=BASE, robot_needs=LOCK, **kw))

    def item(self, kind, at, **kw):
        return self.T.item(kind, at, **kw)

    def trap(self, kind, at, **kw):
        return self.T.trap(kind, at, **kw)

    def sign(self, text, at, face, size=40, y=3.0, color=STENCIL, **kw):
        return self.T.sign(text, at, face, size, y, color, **kw)

    def trigger(self, on, do, **kw):
        t = dict(on=on, do=do)
        t.update(kw)
        self.triggers.append(t)

    def cache(self, model, at, wall, prompt, text, loot, **kw):
        """A container that opens and throws out what is in it."""
        return self.put(model, at, wall, use=dict(type='cache', prompt=prompt, text=text,
                                                 loot=[dict(item=i) for i in loot]), **kw)

    def locked(self, model, at, wall, prompt, title, text, key, items, result, **kw):
        """A container that wants a key: with it, what is inside drops out."""
        return self.put(model, at, wall, use=panel(prompt, title, text, [opt('Open it', [fx('drop', items=items)],
                        result, carrying=key, once=True)], kicker=KICK), **kw)


def sector_off(n):
    """The effect that switches a sector's defenses to a state."""
    return fx('system', system='def_%d' % n, to='off')


def sector_on(n):
    return fx('system', system='def_%d' % n, to='active')
