"""asylum_kit.py - what the Artilect Asylum's three floor scripts share (asylum_1.py, asylum_2.py, asylum_3.py).

Each floor is its own level, laid out by hand on a grid of 4 m cells: a Floor holds its map, rooms, things, tags,
legend and triggers, and writes the level file. The helpers below make the panels, messages and signs every floor
uses, so the floor scripts keep only their own rooms. Eric's prompt (1 Dec) is the brief; its room ids (A01, B12,
C11 ...) are kept in the comments.
"""
import levelkit as lk
from levelkit import SIDE, FACE

META = lk.models('hightech', 'robots', 'loot', 'fittings', 'bunker', 'executive', 'agency', 'works', 'anomalous',
                 'megaplex', 'hospital', 'curios', 'asylum')
KICK = 'The Artilect Asylum'
THREAT = 3
BUDDY = (1.0, 0.85, 0.45)           # Little Buddy's warm ivory and yellow, for his lines and his lamps
PINK = (1.0, 0.4, 0.67)
AMBER = (1.0, 0.75, 0.2)
CYAN = (0.39, 0.73, 1.0)
STENCIL = (0.95, 0.92, 0.82)
BRASS = (0.85, 0.7, 0.35)


class Floor:
    """One floor of the Asylum: a W x H map, solid until carved."""

    def __init__(self, w, h):
        self.g = lk.grid(w, h)
        self.rooms = []
        self.T = lk.Things(META, gap=0.3)
        self.tags = {}
        self.legend = lk.Legend()
        self.triggers = []

    def room(self, name, x, y, w, h, style, lamps=None, every=2, **kw):
        """A room: carved, with its lamps (one in the cell `lamps`, or every `every` cells)."""
        lk.carve(self.g, x, y, w, h)
        r = lk.room(name, x, y, w, h, style)
        r['lights'] = lk.lights_for(x, y, w, h, lamps, every)
        r.update(kw)
        self.rooms.append(r)
        return r

    def open(self, *cells):
        """Floor in these cells (a doorway with no door, a notch), part of no room."""
        for (x, y) in cells:
            self.g[y][x] = '.'

    def door(self, x, y, **spec):
        """A door in a wall cell: `spec` is its legend entry (door model, flag, need, tag, personnel ...)."""
        spec.setdefault('door', 'door_split')
        self.g[y][x] = self.legend.letter(spec)

    def window(self, *cells):
        for (x, y) in cells:
            self.g[y][x] = self.legend.letter({'window': True})

    def tag(self, name, *cells):
        lk.tag(self.tags, name, *cells)

    def put(self, model, at, wall=None, along=0.0, out=0.0, **kw):
        return self.T.put(model, at, wall, along, out, **kw)

    def actor(self, kind, at, **kw):
        return self.T.actor(kind, at, **kw)

    def item(self, kind, at, **kw):
        return self.T.item(kind, at, **kw)

    def trap(self, kind, at, **kw):
        return self.T.trap(kind, at, **kw)

    def belt(self, d, *cells, **kw):
        """Conveyor belt running `d` (E, W, N, S) across each cell."""
        for (x, y) in cells:
            self.T.add(dict(belt=d, at=[x, y], **kw))

    def sign(self, text, at, face, size=48, y=3.0, color=STENCIL, **kw):
        return self.T.sign(text, at, face, size, y, color, **kw)

    def start(self, name, at, face):
        self.T.append(dict(start=name, at=list(at), face=face))

    def poster(self, at, wall, title, text, model='an_poster_a', along=0.0, ink=STENCIL):
        """A poster on the wall that can be read, its title lettered across its band."""
        self.put(model, at, wall, along, use=dict(type='read', prompt='Read the poster', kicker=KICK, title=title, text=text))
        dx, dz = SIDE[wall]
        ax, az = (0, 1) if dx else (1, 0)
        self.sign(title, at, FACE[wall], size=34, y=2.76, color=ink, width=290, out=0.2, offset=[ax * along, 0, az * along])

    def trigger(self, on, do, **kw):
        t = dict(on=on, do=do)
        t.update(kw)
        self.triggers.append(t)

    def level(self, id, name, style, intro, objectives, **kw):
        """The level file's contents."""
        d = dict(id=id, name=name, kit='asylum', style=style, intro=intro, legend=dict(self.legend),
                 map=lk.rows(self.g), rooms=self.rooms, tags=self.tags, things=[t for t in self.T if t],
                 objectives=objectives, triggers=self.triggers, threat=dict(level=THREAT))
        d.update(kw)
        return d


# ---- effects and panels ---------------------------------------------------------------------------------------------
def msg(text, kind='info', **kw):
    return dict(type='message', text=text, kind=kind, **kw)


def buddy(text, **kw):
    """Little Buddy over the service speakers."""
    return msg('LITTLE BUDDY: “%s”' % text, 'good', **kw)


def flag(name, **kw):
    return dict(type='flag', name=name, **kw)


def fx(type_, **kw):
    """Any effect: fx('open', tag='vault')."""
    return dict(type=type_, **kw)


def opt(label, effects=None, result=None, **kw):
    """One option of a panel."""
    o = dict(label=label)
    if effects:
        o['effects'] = effects
    if result:
        o['result'] = result
    o.update(kw)
    return o


def panel(prompt, title, text, options=(), kicker=KICK, **kw):
    """A terminal: a panel of options."""
    return dict(type='terminal', prompt=prompt, kicker=kicker, title=title, text=text, options=list(options), **kw)


def read(prompt, title, text, kicker=KICK):
    return dict(type='read', prompt=prompt, kicker=kicker, title=title, text=text)


def stairs(level, arrive, label, words):
    """The way to the floor above or below: used, it takes the expedition on (section 5.19), saying `words`."""
    return dict(type='effects', prompt=label, sound='door_heavy', effects=[msg(words), fx('travel', level=level, arrive=arrive)])


def write(level):
    out = lk.write(level, ensure_ascii=False)
    print('wrote', level['id'], '%d things' % len(level['things']))
    print('\n'.join(level['map']))
    return out
