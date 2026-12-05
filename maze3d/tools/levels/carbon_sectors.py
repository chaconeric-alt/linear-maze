"""carbon_sectors.py - telling the Carbon House's seven sectors apart (Eric's playtesters, 5 Dec: they could not tell
which sector they were in, or where one ended and the next began).

Every room of a sector wears the sector's colour: a band along the foot of its walls and another under its ceiling
(the room's "trim", drawn by the engine's LevelTrim), its lamps tinted towards it, and its floor tinted on the map.
At every way from one sector into another, a sign in the sector's colour hangs on the wall beside the opening on each
side, naming the sector the opening leads into: walking up to it you read where you are going, and once through, the
bands have changed colour.
"""
import carbon_plan as P

COLORS = {1: (0.3, 0.85, 0.35), 2: (0.25, 0.55, 1.0), 3: (1.0, 0.22, 0.15), 4: (0.2, 0.9, 0.9),
          5: (0.65, 0.4, 1.0), 6: (1.0, 0.55, 0.1), 7: (1.0, 0.88, 0.2)}
NAMES = {1: 'GARRISON', 2: 'ALPHA QUARTERS', 3: 'ARMORY', 4: 'CENTRAL COMMAND', 5: 'OFFICERS AND RECORDS',
         6: 'OPERATIONS', 7: 'COMMAND AND CONTROL'}
STEP = {'n': (0, -1), 'e': (1, 0), 's': (0, 1), 'w': (-1, 0)}
TURN = {'n': ('e', 'w'), 's': ('e', 'w'), 'e': ('n', 's'), 'w': ('n', 's')}
BACK = {'n': 's', 's': 'n', 'e': 'w', 'w': 'e'}


def dress(room, sector):
    """A room in its sector's colour: its bands and its lamps."""
    c = list(COLORS[sector])
    room['trim'] = dict(color=c, base=0.3, top=0.2)          # plain paint, not lit (Eric, 5 Dec)
    room.setdefault('lights', {})['tint'] = c + [0.3]


class Plan:
    """Which sector each open cell of storey 0 is in (none for a doorway or a neck between rooms), and what is open."""

    def __init__(self, C):
        self.g, self.legend = C.g, C.legend
        self.sec, self.room = {}, {}
        for r in C.rooms:
            x0, y0, w, h = r['rect']
            for y in range(y0, y0 + h):
                for x in range(x0, x0 + w):
                    self.sec[(x, y)] = C.sector[r['name']]
                    self.room[(x, y)] = r['name']

    def open(self, p):
        x, y = p
        if not (0 <= x < P.W and 0 <= y < P.H):
            return False
        ch = self.g[y][x]
        return ch not in '# ' and not self.legend.get(ch, {}).get('window')

    def solid(self, p):
        x, y = p
        return 0 <= x < P.W and 0 <= y < P.H and self.g[y][x] == '#'

    def beyond(self, a, d):
        """The sectors reached from room cell a through side d: the next room cell, or the rooms at the far end of the
        doorway or neck there."""
        q = (a[0] + STEP[d][0], a[1] + STEP[d][1])
        if not self.open(q):
            return set(), None
        if q in self.sec:
            return {self.sec[q]}, q
        seen, todo, found = {q}, [q], set()
        while todo:
            c = todo.pop()
            for s in STEP.values():
                n = (c[0] + s[0], c[1] + s[1])
                if n in seen or not self.open(n):
                    continue
                if n in self.sec:
                    found.add(self.sec[n])
                    continue
                seen.add(n)
                todo.append(n)
        return found, min(seen)


def crossings(plan):
    """Every opening from a sector's room towards another sector: (room cell, side, the sector it leads to), one for
    each opening (a doorway two cells wide is one)."""
    out, done = [], set()
    for a, sec in sorted(plan.sec.items()):
        for d in 'nesw':
            found, gap = plan.beyond(a, d)
            for other in sorted(found - {sec}):
                if (gap, sec, other) not in done:
                    done.add((gap, sec, other))
                    out.append((a, d, other))
    return out


def hang(C, plan, a, d, other, used):
    """A sign beside the opening, on the wall next to it, facing back into the room: naming the sector it leads to."""
    room = plan.room[a]
    spots = [((a[0] + STEP[t][0], a[1] + STEP[t][1]), d) for t in TURN[d]]           # the wall either side of it
    for k in range(3):                                                               # or the room's side walls, here
        back = (a[0] - STEP[d][0] * k, a[1] - STEP[d][1] * k)                        # or a step or two back from it
        spots += [(back, t) for t in TURN[d]]
    for cell, side in spots:
        wall = (cell[0] + STEP[side][0], cell[1] + STEP[side][1])
        face = BACK[side]
        if plan.room.get(cell) != room or not plan.solid(wall) or (cell, face) in used:
            continue
        used.add((cell, face))
        C.sign('SECTOR %d\n%s' % (other, NAMES[other]), cell, face, size=34, y=2.6, plain=True, color=COLORS[other])
        return True
    print('no wall for the sign to Sector %d beside %s (%s)' % (other, a, room))
    return False


def mark(C):
    """The signs at every boundary; run after everything else is in, so they keep off walls already hung."""
    plan = Plan(C)
    used = {(tuple(t['at']), t['face']) for t in C.T if 'face' in t and 'at' in t}
    n = 0
    for a, d, other in crossings(plan):
        n += hang(C, plan, a, d, other, used)
    return n
