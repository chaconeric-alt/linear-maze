"""levelkit.py - what the level scripts in tools/levels have in common.

Each script lays one level out in Python and writes it as an ordinary level file (SPEC section 4). They all need the
same few things: a map grid to carve rooms into, room entries, the model list of the kits (for how deep a piece is and
whether it hangs on a wall), things stood against walls, monsters, items, traps and signs, tags, door letters in the
legend, and the file written out. Those live here; the scripts keep only their own layout.

    from levelkit import Things, grid, carve, rows, room, write
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
GAME = os.path.join(ROOT, 'games', 'havenot')
SIDE = {'n': (0, -1), 'e': (1, 0), 's': (0, 1), 'w': (-1, 0)}     # where a wall of the cell is, from its middle
FACE = {'n': 's', 's': 'n', 'e': 'w', 'w': 'e'}                 # something standing against that wall faces this way


def load(*parts):
    return json.load(open(os.path.join(*parts)))


def models(*kits):
    """The models of these kits, later kits winning: id -> meta (solid, mount, ...). A kit's generated.json, then its
    hand-written kit.json's "models" over it (outside furniture, tools/blender/adopt_props.py), as the engine reads them."""
    meta = {}
    for k in kits:
        meta.update(load(ROOT, 'kits', k, 'generated.json')['models'])
        kj = os.path.join(ROOT, 'kits', k, 'kit.json')
        if os.path.exists(kj):
            meta.update(json.load(open(kj)).get('models', {}))
    return meta


def grid(w, h, ch='#'):
    """A map w cells wide and h high, all `ch` (solid rock)."""
    return [[ch] * w for _ in range(h)]


def carve(g, x, y, w, h, ch='.'):
    """Open a rectangle of the map (floor, unless `ch` says otherwise)."""
    for j in range(y, y + h):
        for i in range(x, x + w):
            g[j][i] = ch


def rows(g):
    """The map as the level file has it: one string per row."""
    return [''.join(r) for r in g]


def room(name, x, y, w, h, style, height=1, **kw):
    """A room entry (it does not carve the map)."""
    return dict(name=name, rect=[x, y, w, h], style=style, height=height, **kw)


def lights_for(x, y, w, h, lamp=None, every=2):
    """A room's ceiling lamps. The engine lights a cell when (x + ox) % every == 0 and (y + oy) % every == 0, so: with
    `lamp`, one lamp in that cell; otherwise every `every` cells, lined up on the room's middle."""
    if lamp:
        return dict(every=50, ox=50 - lamp[0], oy=50 - lamp[1])
    return dict(every=every, ox=(every - (x + (w - 1) // 2) % every) % every, oy=(every - (y + (h - 1) // 2) % every) % every)


def tag(tags, name, *cells):
    """Add cells to a tag (for spawns, triggers and effects)."""
    tags.setdefault(name, []).extend([list(c) for c in cells])


def wall_offset(meta, wall, along=0.0, out=0.0, gap=0.3):
    """How far to move a piece standing against `wall` of its cell: its back `gap` metres off the wall (by its depth,
    from the model's `solid`), `along` metres sideways (east or south is +), `out` metres further into the room. A
    wall-mounted model only moves sideways. None: it stays in the middle of the cell."""
    dx, dz = SIDE[wall]
    ax, az = (0, 1) if dx else (1, 0)
    if meta.get('mount') != 'wall':
        depth = meta.get('solid', [1, 1, 1])[2]
        d = 2.0 - depth / 2 - gap - out
        return [round(dx * d + ax * along, 2), 0, round(dz * d + az * along, 2)]
    if along:
        return [ax * along, 0, az * along]
    return None


class Things(list):
    """A level's things. Every helper adds one entry and returns it; `floor` (a storey) becomes its "level"."""

    def __init__(self, meta=None, gap=0.3):
        super().__init__()
        self.meta = meta or {}
        self.gap = gap                      # how far a piece's back stands off the wall it is put against

    def add(self, e, floor=0, **kw):
        if floor:
            e['level'] = floor
        e.update(kw)
        self.append(e)
        return e

    def put(self, model, at, wall=None, along=0.0, out=0.0, floor=0, **kw):
        """Stand `model` in cell `at`. With `wall`, its back goes against that wall (wall_offset)."""
        e = dict(prop=model, at=list(at), blocks=False)
        if floor:
            e['level'] = floor
        m = self.meta[model]
        if wall:
            e['face'] = FACE[wall]
            off = wall_offset(m, wall, along, out, self.gap)
            if off is not None:
                e['offset'] = off
        e.update(kw)
        self.append(e)
        return e

    def actor(self, kind, at, floor=0, **kw):
        return self.add(dict(actor=kind, at=list(at)), floor, **kw)

    def item(self, kind, at, floor=0, **kw):
        return self.add(dict(item=kind, at=list(at)), floor, **kw)

    def trap(self, kind, at, floor=0, **kw):
        return self.add(dict(trap=kind, at=list(at)), floor, **kw)

    def sign(self, text, at, face, size=60, y=3.2, color=(1.0, 0.3, 0.85), floor=0, **kw):
        """Lettering on the wall behind the cell (on a monitor of its own unless "plain")."""
        return self.add(dict(sign=text, at=list(at), face=face, size=size, y=y, color=list(color)), floor, **kw)


class Legend(dict):
    """A map legend that hands out a letter for each different door (or anything else) asked for."""
    LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.free = list(self.LETTERS)

    def letter(self, spec):
        """The letter for this entry: the one it already has, or the next free one."""
        ch = next((c for c, v in self.items() if v == spec), None)
        if ch is None:
            ch = self.free.pop(0)
            self[ch] = spec
        return ch


def _cut(x, y, p0, n):
    """How much of cell (x, y) is on the open side (n) of the line through p0, as the engine reckons it (LevelSlants):
    (open area 0..1, whether the line crosses the cell)."""
    corners = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
    g = [(cx - p0[0]) * n[0] + (cy - p0[1]) * n[1] for cx, cy in corners]
    poly = []
    for k in range(4):
        a, b, ga, gb = corners[k], corners[(k + 1) % 4], g[k], g[(k + 1) % 4]
        if ga >= -0.0005:
            poly.append(a)
        if (ga > 0.0005 and gb < -0.0005) or (ga < -0.0005 and gb > 0.0005):
            t = ga / (ga - gb)
            poly.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    area = abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2 if len(poly) >= 3 else 0.0
    return area, min(g) < -0.0005 and max(g) > 0.0005


def face(level, g, frm, to, open='right', storey=0, things=None):
    """A wall along a straight line at any angle (SPEC 4.2, "faces"): writes the face into the level and makes solid,
    in the map `g`, every cell wholly beyond it, or less than a quarter open beside it, within the line's reach. Warns of
    any thing standing in a cell the line crosses or beyond it (furniture there would stand across the wall)."""
    import math
    level.setdefault('faces', []).append({'from': list(frm), 'to': list(to), 'level': storey, 'open': open})
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    ln = math.hypot(dx, dy)
    n = (-dy / ln, dx / ln) if open == 'right' else (dy / ln, -dx / ln)
    cut = set()
    for y in range(len(g)):
        for x in range(len(g[0])):
            mx, my = x + 0.5, y + 0.5                # within the line's reach: its middle projects onto the segment
            t = ((mx - frm[0]) * dx + (my - frm[1]) * dy) / (ln * ln)
            if t < -0.05 or t > 1.05:
                continue
            area, crossed = _cut(x, y, frm, n)
            if g[y][x] != '#' and area < 0.25:
                g[y][x] = '#'
            elif crossed:
                cut.add((x, y))
    for t in things or []:
        at = tuple(t.get('at', (-1, -1)))
        if t.get('level', 0) == storey and at in cut and ('prop' in t or 'sign' in t):
            print('levelkit.face: %s at %s stands where the face crosses' % (t.get('prop', 'sign'), list(at)))
    return cut


YAW = {'s': 0.0, 'e': 90.0, 'n': 180.0, 'w': -90.0}     # the engine's turn for each way a thing faces (LevelData.face_yaw)


def _normal(f):
    """A face's line and the way its open side lies: (start, direction, length, normal)."""
    import math
    (x0, y0), (x1, y1) = f['from'], f['to']
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    n = (-dy / ln, dx / ln) if f.get('open', 'right') == 'right' else (dy / ln, -dx / ln)
    return (x0, y0), (dx, dy), ln, n


def face_at(level, at, storey=0):
    """The face (a wall at an angle, face()) that runs across cell `at` on that storey, or None. A face that only
    touches a corner of the cell does not count."""
    for f in level.get('faces', []):
        if f.get('level', 0) != storey:
            continue
        p0, (dx, dy), ln, n = _normal(f)
        t = ((at[0] + 0.5 - p0[0]) * dx + (at[1] + 0.5 - p0[1]) * dy) / (ln * ln)
        area, crossed = _cut(at[0], at[1], p0, n)
        if -0.05 <= t <= 1.05 and crossed and area < 0.98:
            return f
    return None


def on_face(f, meta, at, gap=0.15, cell=4.0):
    """Where a piece in cell `at` stands with its back against face `f`, `gap` metres off it and square to it, as the
    entry's (face, offset, turn): the engine stands a piece at its cell's middle plus its offset, turned the way it
    faces plus its turn. Its back goes against the point of the face nearest the cell's middle."""
    import math
    p0, (dx, dy), ln, n = _normal(f)
    cx, cy = at[0] + 0.5, at[1] + 0.5
    t = ((cx - p0[0]) * dx + (cy - p0[1]) * dy) / (ln * ln)
    k = (meta.get('solid', [1, 1, 1])[2] / 2 + gap) / cell
    off = [round((p0[0] + t * dx + n[0] * k - cx) * cell, 2), 0, round((p0[1] + t * dy + n[1] * k - cy) * cell, 2)]
    yaw = math.degrees(math.atan2(n[0], n[1]))
    way = min(YAW, key=lambda w: abs((yaw - YAW[w] + 180) % 360 - 180))
    return way, off, round((yaw - YAW[way] + 180) % 360 - 180, 1)


def unhung(level, meta):
    """What would hang in the air: every sign, wall charge and wall-mounted model ("mount": "wall") whose wall, the
    cell behind it as it faces, is not solid rock (an opening, a door, a window). A list of (what, cell, side)."""
    maps = {0: level['map']}
    for f in level.get('floors', []):
        maps[f['level']] = f['map']
    step = {'n': (0, -1), 's': (0, 1), 'e': (1, 0), 'w': (-1, 0)}
    out = []
    for t in level.get('things', []):
        what = 'sign' if 'sign' in t else 'charge' if t.get('trap') == 'charge' else t.get('prop')
        if 'face' not in t or what is None or (what not in ('sign', 'charge') and meta.get(what, {}).get('mount') != 'wall'):
            continue
        if t.get('over'):                            # over a door, a window or a shop front: hung on its frame
            continue
        wall = FACE[t['face']]                       # the side opposite the way it faces
        x, y = t['at']
        dx, dy = step[wall]
        m = maps[t.get('level', 0)]
        inside = 0 <= y + dy < len(m) and 0 <= x + dx < len(m[0])       # beyond the map's edge is rock
        if inside and m[y + dy][x + dx] != '#':
            out.append((what, (x, y), wall))
    return out


def write(level, ensure_ascii=True):
    """Write the level to games/havenot/levels/<id>.json; returns the path."""
    out = os.path.join(GAME, 'levels', level['id'] + '.json')
    json.dump(level, open(out, 'w'), indent=1, ensure_ascii=ensure_ascii)
    return out
