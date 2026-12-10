"""robotorium_a_plan.py - Concourse A's shape, on three storeys (the design doc's tab "3 Concourse A: area spec", Eric,
10 Dec: "This is great! Let's build it!"). The mall's long south arcade from Landing Zone 1 to Landing Zone 2, 72 x 32
cells: the West Arcade and the East Arcade, two storeys tall, either side of a three-storey court; the shops along both
sides (robotorium_a_shops.py lays them out); behind the north shops a service corridor and its rooms, behind the south
shops the rim along the outer windows (the back of house, robotorium_a_back.py furnishes it); upstairs the Catwalk over
the north back of house, the Eye in the Sky walks behind one-way glass over the shopfronts, and three rooms over the
shops; downstairs the Undercroft, the only way across behind the court on the south side.

The back of house makes no sense on purpose (Growth rebuilt it so the staff walk more steps): the north corridor is
bricked across behind A3 and its stair goes up and over the wall; rooms fill the corridor's line so the way on is
through them; the rim's floor has fallen in behind Cash 4 Cores; the east rim is flooded.

Rows (y): 1-5 the north back of house, 7-12 the north shops (13 their fronts), 14-17 the arcades, 19-24 the south
shops (18 their fronts), 26-29 the south back of house, 30 the rim, 31 the outer windows. Columns (x): 1-29 the West
Arcade, 30-41 the court, 42-69 the East Arcade; the fire shutter on its east wall. The outer windows onto the sky are
not built yet (they want a backdrop beyond the map's edge).
"""
import levelkit as lk
import robotorium_kit as K

W, H = 72, 32
ARCADE_Y = 14                       # the arcades' first row (four rows)
BOH = 'rt_core'                     # the back of house: staff rooms
SERVICE = 'rt_ring'                 # its corridors, the rim and the Undercroft: bare concrete
EMERGENCY = dict(dead=0.45, flicker=0.3, tint=[1.0, 0.22, 0.16, 0.7])       # red emergency lamps, most dead

# (key, name, x, y, w, h, style, lamps) on storey 0, in the order the rooms are listed (the first to hold a cell wins)
NORTH = (
    ('stair_w', 'The West Stair', 12, 5, 2, 1, SERVICE, None),
    ('receiving', 'Receiving', 1, 1, 3, 5, SERVICE, 3),
    ('corr_w', 'Service Corridor (west)', 5, 5, 7, 1, SERVICE, 3),
    ('cust_stock', 'Custodial Stockroom', 5, 1, 4, 3, BOH, 2),
    ('wellness', 'The Staff Wellness Room', 10, 1, 4, 3, BOH, 2),
    ('compactor', 'The Compactor Room', 15, 1, 4, 5, SERVICE, 3),
    ('vent_w', 'The West Vent', 20, 1, 3, 3, SERVICE, 3),
    ('corr_m', 'Service Corridor', 20, 5, 3, 1, SERVICE, 3),
    ('em_stock', 'Everything Mart Stock Hall', 24, 1, 5, 5, SERVICE, 3),
    ('kitchen', 'Heavy Fuel Kitchen', 30, 1, 5, 5, BOH, 3),
    ('footfall', 'The Footfall Office', 37, 1, 5, 5, BOH, 3),
    ('stair_e', 'The East Stair', 44, 5, 2, 1, SERVICE, None),
    ('backstage', 'Arena Backstage', 43, 1, 5, 5, BOH, 3),
    ('vent_e', 'The East Vent', 49, 1, 3, 3, SERVICE, 3),
    ('corr_e', 'Service Corridor (east)', 49, 5, 13, 1, SERVICE, 3),
    ('agreement', 'The Agreement Engine', 53, 1, 4, 3, BOH, 2),
    ('printfarm', 'The Print Farm', 58, 1, 4, 3, BOH, 2),
    ('switchboard', 'The Switchboard', 63, 1, 8, 5, BOH, 3),
)
SOUTH = (
    ('hotbox', 'The Hotbox', 1, 26, 5, 3, BOH, 3),
    ('dentshop', 'The Dent Shop', 7, 26, 5, 3, BOH, 3),
    ('counting', 'The Counting Room', 13, 26, 5, 3, BOH, 3),
    ('toilets', 'Staff Toilets', 19, 26, 3, 3, BOH, 3),
    ('couture_stock', 'Couture Stockroom', 23, 26, 6, 3, BOH, 3),
    ('rim_w', 'The Rim (west)', 1, 30, 26, 1, SERVICE, 3),
    ('feed', 'The Feed Closet', 43, 26, 4, 3, BOH, 3),
    ('receipts', 'The Receipt Archive', 48, 26, 3, 3, BOH, 3),
    ('shelter', 'The Display Shelter', 52, 26, 5, 3, BOH, 3),
    ('meatdrag_ws', 'Meat Drag Workshop', 58, 26, 5, 3, BOH, 3),
    ('dept_stock', 'Department Store Stock Hall', 64, 26, 7, 3, SERVICE, 3),
    ('rim_e', 'The Rim (east)', 45, 30, 26, 1, SERVICE, 3),
)
# doors on storey 0: (x, y, spec)
DOORS = (
    (4, 5, {}), (6, 4, {}), (19, 3, {}), (21, 4, {}), (23, 2, {}), (29, 2, {}),      # north, west
    (42, 3, {}), (48, 5, {}), (50, 4, {}), (54, 4, {}), (60, 4, {}), (62, 2, {}),    # north, east
    (2, 29, {}), (6, 27, {}), (10, 29, {}), (21, 29, {}), (22, 27, {}), (26, 29, {}),  # south, west
    (47, 27, {}), (49, 29, {}), (59, 29, {}), (66, 29, {}),                          # south, east
)
BOLTED = {               # the safe rooms' doors: (x, y, storey) -> the bolt's tag (the Display Shelter's is its vault door)
    (11, 4, 0): 'bolt_wellness', (14, 2, 0): 'bolt_wellness',
    (15, 25, 0): 'bolt_counting', (16, 29, 0): 'bolt_counting',
    (54, 25, 0): 'shelter_vault', (66, 11, 1): 'bolt_retention',
}
# the shops' back doors and the other ways between shops and the back of house or the court (the layouts put the fronts)
BACK = ((6, 6), (22, 6), (26, 6), (45, 6), (54, 6), (59, 6), (66, 6),            # north shops into the corridor's rooms
        (3, 25), (9, 25), (24, 25), (45, 25), (60, 25), (67, 25))                # south shops into their back rooms
SIDE = ((29, 9), (42, 9), (29, 21), (42, 21), (19, 22))                         # into the court; A7 into A8
COURT_STAFF = ((32, 6), (40, 6))                                                  # the kitchen and the Footfall Office


def court(F):
    """The court first (it is three storeys; listed first, its cells are its own where the arcades cross it), then the
    arcades and the fire shutter's bay."""
    r = F.room('The Court', 30, 7, 12, 24, 'rt_atrium', height=3, lamps=6)
    r['lights'] = lk.lights_for(30, 7, 12, 24, None, 6)
    F.room('The West Arcade', 1, ARCADE_Y, 29, 4, 'rt_lobby', height=2, lamps=6)
    F.room('The East Arcade', 42, ARCADE_Y, 28, 4, 'rt_lobby', height=2, lamps=6)
    F.room('The Escalator', 69, 21, 1, 2, 'rt_store', height=2, lamps=2)      # up to the Department Store's floor


def back_of_house(F):
    rooms = {}
    for key, name, x, y, w, h, style, lamps in NORTH + SOUTH:
        tall = key.startswith('stair')
        r = F.room(name, x, y, w, h, style, height=2 if tall else 1, lamps=lamps or 2)
        if style in (BOH, SERVICE) and not tall:
            r['lights'].update(EMERGENCY)
        rooms[key] = r
    for x, y, spec in DOORS:
        F.door(x, y, **spec)
    for (x, y, s), tag in BOLTED.items():
        if s == 0 and tag == 'shelter_vault':                          # sealed since its owner went in
            F.door(x, y, door='door_bk_blast', sealed=True, tag=tag)
        elif s == 0:
            F.door(x, y, door='door_bk_blast', tag=tag)
    for x, y in BACK + SIDE + COURT_STAFF:
        F.door(x, y)
    F.open((17, 6))                                                    # A3's back wall, fallen into the Compactor Room
    F.g[5][14] = '#'                                                   # the corridor, bricked across
    for x in (18, 19, 20):                                             # the rim's floor, fallen in
        F.g[30][x] = '#'
    F.fluid(*[(x, 30) for x in range(52, 57)])                         # the east rim, flooded
    return rooms


def storey_up(F):
    """Storey 1: the Catwalk, the Eye in the Sky walks, the upper stock, the Customer Experience Lab, the Retention
    Suite and the Department Store's upper floor. Returns the floor entry."""
    g = lk.grid(W, H)
    rooms = []

    def room(name, x, y, w, h, style=BOH, **kw):
        lk.carve(g, x, y, w, h)
        r = lk.room(name, x, y, w, h, style, **kw)
        r['lights'] = lk.lights_for(x, y, w, h, None, 3)
        rooms.append(r)
        return r

    room('The Catwalk', 14, 5, 30, 1, SERVICE)['lights'].update(EMERGENCY)
    room('Eye in the Sky (west)', 1, 12, 28, 1)
    room('Upper Stock', 20, 7, 9, 4, SERVICE)['lights'].update(EMERGENCY)
    room('Eye in the Sky (east)', 43, 12, 27, 1)
    room('The Customer Experience Lab', 53, 7, 9, 4, 'rt_boutique')['lights'].update(dead=0.6, flicker=0.4)
    room('The Retention Suite', 63, 7, 7, 4)
    room('The Department Store (upstairs)', 64, 19, 6, 6, 'rt_store')
    for (x, y) in ((69, 21), (69, 22)):                                # the escalator's air, from below
        g[y][x] = '#'

    def door(x, y, **spec):
        spec.setdefault('door', 'door_split')
        g[y][x] = F.legend.letter(spec)

    for x, y in ((24, 6), (24, 11), (29, 12), (42, 12), (57, 11), (35, 6)):
        door(x, y)
    door(66, 11, door='door_bk_blast', tag='bolt_retention')
    win = F.legend.letter({'window': True})
    for x in list(range(1, 29)) + list(range(43, 70)):                 # the one-way glass over the arcades
        g[13][x] = win
    decks = [{"rect": [30, 7, 12, 3], "level": 1}, {"rect": [30, 10, 2, 3], "level": 1},
             {"rect": [40, 10, 2, 3], "level": 1}]                       # the Troll Farm and its two galleries
    decks += [{"at": [x, y], "level": 1} for x in range(34, 38) for y in range(14, 18)
              if not (35 <= x <= 36 and 15 <= y <= 16)]                 # the Composer's gallery, round it
    return dict(level=1, map=lk.rows(g), rooms=rooms), decks


def storey_down(F):
    """Storey -1: the Undercroft, under the Overlook, and the Sump with the third vent."""
    g = lk.grid(W, H)
    rooms = []
    for name, x, y, w, h, height in (('The Undercroft Stair (west)', 27, 30, 2, 1, 2),
                                     ('The Undercroft Stair (east)', 43, 30, 2, 1, 2),
                                     ('The Undercroft', 27, 29, 18, 2, 1), ('The Sump', 33, 26, 6, 3, 1)):
        lk.carve(g, x, y, w, h)
        r = lk.room(name, x, y, w, h, SERVICE, height=height)
        r['lights'] = dict(lk.lights_for(x, y, w, h, None, 4), **EMERGENCY)
        rooms.append(r)
    wet = F.legend.letter({'fluid': True})
    for x in (30, 31, 32):
        g[29][x] = wet
    ramps = [{"at": [28, 30], "dir": "w", "from": 0, "to": 2}, {"at": [27, 30], "dir": "w", "from": 2, "to": 4},
             {"at": [43, 30], "dir": "e", "from": 0, "to": 2}, {"at": [44, 30], "dir": "e", "from": 2, "to": 4}]
    for x in (27, 28, 43, 44):                                         # storey 0 over the stairs is their air
        F.g[30][x] = '#'
    return dict(level=-1, map=lk.rows(g), rooms=rooms, ramps=ramps)


RAMPS = [{"at": [12, 5], "dir": "e", "from": 0, "to": 2}, {"at": [13, 5], "dir": "e", "from": 2, "to": 4},   # west stair
         {"at": [45, 5], "dir": "w", "from": 0, "to": 2}, {"at": [44, 5], "dir": "w", "from": 2, "to": 4},   # east stair
         {"at": [39, 11], "dir": "n", "from": 0, "to": 2}, {"at": [39, 10], "dir": "n", "from": 2, "to": 4},  # Troll Farm
         {"at": [35, 19], "dir": "n", "from": 0, "to": 2}, {"at": [35, 18], "dir": "n", "from": 2, "to": 4},  # Composer
         {"at": [69, 22], "dir": "n", "from": 0, "to": 2}, {"at": [69, 21], "dir": "n", "from": 2, "to": 4}]  # escalator
