"""robotorium_a_shops.py - Concourse A's sixteen shops (the design doc's tab "3 Concourse A: area spec", section 4: The
stores). Each is a Bay (retail_bays.py) laid out by one of the eight layouts (retail_layouts.py) or by a recipe of its
own here, in its colour scheme, its name on its fascia, then wrecked to its state (retail_wreck.py): the nearer
Landing Zone 1, the more it was looted; the far end of the East Arcade, which few scavengers reached, the least.

The shops' own set pieces (the Composer, the arena, the Echo Chamber's booths, the shelter's vault door...) are not
built yet: their places are kept by what the kits have (pods, desks, recliners, stations), so the shops can be walked
and judged now and the pieces swapped in later.

    north of the arcades (fronts south)            south of them (fronts north)
    A1 Custodial Supply Co.        grid            A5 Coolant Sticks & Tagger Guns   diagonal
    A2 The Global Cleanliness Pr.  its own         A6 Distressed Chassis Boutique    boutique
    A3 (too wrecked to name)       its own         A7 Cash 4 Cores                   angular
    A4 Everything Mart             loop            A8 Chassis Couture                free-flow clothes
    A9 Kill the Humanoid Arcade    its own         A13 The Infinite Feed Lounge      its own
    A10 The Echo Chamber           its own         A14 Bunker Down                   grid, stripped
    A11 While-U-Wait Fabrication   herringbone     A15 Meat Drag                     free-flow clothes
    A12 Extended Warranty          its own         A16 The Department Store          grid
"""
from retail_bays import Bay
from retail_layouts import LAYOUTS, LOOT
import retail_wreck as RW
import robotorium_a_plan as P
from robotorium_kit import W

A = 'a'
# key, name, recipe and its options, x0, w, front, style, header categories, scheme, state
SHOPS = (
    ('a1', 'A1 Custodial Supply Co.', ('grid', dict(door=3)), 1, 7, 's', 'rt_store', ['cleaning', 'parts', 'organic'],
     'custodial', 'ransacked'),
    ('a2', 'A2 The Global Cleanliness Project', ('cleanliness', {}), 9, 5, 's', 'rt_store', ['cleaning'], None, 'spared'),
    ('a3', 'A3', ('burnt', {}), 15, 4, 's', 'rt_store_wreck', ['snacks'], None, 'ruined'),
    ('a4', 'A4 Everything Mart', ('loop', dict(doors=(3, 5))), 20, 9, 's', 'rt_store',
     ['snacks', 'power', 'coolant', 'chassis', 'upgrades'], 'everything', 'ruined'),
    ('a9', 'A9 Kill the Humanoid Fun Arcade', ('arcade', {}), 43, 9, 's', 'rt_store', ['upgrades'], None, 'touched'),
    ('a10', 'A10 The Echo Chamber', ('echo', {}), 53, 4, 's', 'rt_boutique', ['upgrades'], None, 'spared'),
    ('a11', 'A11 While-U-Wait Fabrication', ('herringbone', dict(door=1)), 58, 4, 's', 'rt_store', ['print', 'parts'],
     'fab', 'ransacked'),
    ('a12', 'A12 Extended Warranty', ('warranty', {}), 63, 7, 's', 'rt_store', ['upgrades'], None, 'touched'),
    ('a5', 'A5 Coolant Sticks & Tagger Guns', ('diagonal', dict(door=2)), 1, 6, 'n', 'rt_store',
     ['coolant', 'upgrades', 'snacks'], 'coolant', 'ransacked'),
    ('a6', 'A6 Distressed Chassis Boutique', ('boutique', dict(door=2)), 8, 5, 'n', 'rt_boutique', ['chassis'], 'boutique',
     'touched'),
    ('a7', 'A7 Cash 4 Cores', ('angular', dict(door=2)), 14, 5, 'n', 'rt_store', ['upgrades'], 'pawn', 'ruined'),
    ('a8', 'A8 Chassis Couture', ('free_flow', dict(door=2, clothes=True)), 20, 9, 'n', 'rt_store',
     ['evening', 'outerwear', 'fashion'], 'couture', 'spared'),
    ('a13', 'A13 The Infinite Feed Lounge', ('feed', {}), 43, 7, 'n', 'rt_store_soft', ['snacks'], None, 'touched'),
    ('a14', 'A14 Bunker Down', ('grid', dict(door=2, tall=False)), 51, 6, 'n', 'rt_store', ['power', 'snacks', 'organic'],
     None, 'ruined'),
    ('a15', 'A15 Meat Drag', ('free_flow', dict(door=2, clothes=True)), 58, 5, 'n', 'rt_store', ['fashion', 'evening'],
     None, 'touched'),
    ('a16', 'A16 The Department Store', ('grid', dict(door=2)), 64, 6, 'n', 'rt_store', ['power', 'snacks', 'upgrades'],
     'department', 'spared'),
)
STATE = {s[0]: s[-1] for s in SHOPS}
THREAT = {'a9': 2, 'a10': 2, 'a12': 2, 'a14': 2, 'a15': 2, 'a16': 2}


# ---------------------------------------------------------------- the shops that are their own
def cleanliness(B, cats):
    """The Global Cleanliness Project's recruiting office: the pulpit, the posters, the evidence wall, the custodians'
    station rack. Spotless: its custodians clean it."""
    B.shopfront([2])
    B.put('lectern', 2, 4, 'front')
    for i in (1, 3):
        B.put('mp_seats', i, 2, 'back')
    for i in (0, 4):
        B.on_wall('cu_poster_work', i, 2, 'left' if i == 0 else 'right')
    B.on_wall('lt_shelf_hs', 2, 5, 'back', tag='evidence_wall', holds=['rt_locket', 'rt_coins', 'rt_spine'])
    for i in (0, 4):
        B.F.T.add({"station": "rb_station_custodian", "actor": "custodian", "at": list(B.cell(i, 5)), "face": 's',
                   "shut": True, "faction": "robots", "tag": "cleaners"})
    B.put('cu_plant_case', 1, 4, 'front', tag='diorama')


def burnt(B, cats):
    """A3: too wrecked to name. Its front smashed open, its back fallen into the Compactor Room; nothing left in it."""
    B.shopfront([1, 2])
    B.put('debris', 0, 2)
    B.put('debris', 3, 4)
    B.put('dead_scavenger', 1, 3, 'left', tag='chalker', use=cache('body', 'chalker', ['fuel_cell', 'health', 'chips']))


def arcade(B, cats):
    """Kill the Humanoid Fun Arcade: cabinets down both walls, the prize counter, the photo booth, and the arena in
    the middle with its bleachers (Fleshy Fred's place, waiting for Fred)."""
    B.shopfront([2, 6])
    for j in (1, 2, 3, 4):
        B.on_wall('aw_intertain', 0, j, 'left')
        B.on_wall('aw_intertain', 8, j, 'right')
    for i in (3, 4, 5):
        B.put('rt_shop_case', i, 5, 'front', blocks=True, holds=['rt_coins', 'rt_spine', 'rt_drive'], tag='prize_counter')
    B.on_wall('cu_eval_booth', 1, 5, 'back', tag='photo_booth')
    for i in (2, 6):
        B.put('mp_seats', i, 3, 'right' if i == 2 else 'left')
    B.put('debris', 4, 2)


def echo(B, cats):
    """The Echo Chamber: listening booths down both walls, a wall of screens at the back, the Consensus Fountain."""
    B.shopfront([1], window='rt_shopfront')
    for j in (1, 2, 3, 4):
        B.put('ag_pod', 0, j, 'right', across=0.4)
        B.put('ag_pod', 3, j, 'left', across=-0.4)
    for i in range(4):
        B.on_wall('terminal_wall', i, 5, 'back', tag='nodding_wall')
    B.put('cu_obelisk', 1, 3, 'front', across=1.8, tag='fountain')


def warranty(B, cats):
    """Extended Warranty's call floor: rows of cubicles (a desk and a chair), the board of calls made."""
    B.shopfront([3])
    for j in (1, 3):
        for i in (0, 2, 4, 6):
            B.put('terminal_desk', i, j, 'front', blocks=True, tag='cubicle')
    for i in (1, 3, 5):
        B.on_wall('terminal_wall', i, 5, 'back', tag='calls_board')
    B.checkout_kiosk(5, 0, 'back')


def feed(B, cats):
    """The Infinite Feed Lounge: recliner pods in rows, each facing a screen; dead robots still in some."""
    B.shopfront([3])
    for j in (1, 3):
        for i in (0, 2, 4, 6):
            B.put('cu_recliner', i, j, 'back', tag='feed_pod', use=cache('pod', 'pod', ['rt_coolant'] if (i + j) % 3 else ['cells']))
    for i in (1, 5):
        B.on_wall('an_tv', i, 5, 'back', tag='feed_screen')
    B.on_wall('lt_shelf_mp', 3, 5, 'back', tag='snack_bar')


def cache(prompt, text, loot):
    """A container's use: it opens, says `text` and throws out `loot`."""
    return dict(type='cache', prompt=W('prompt.' + prompt, A), text=W('text.' + text, A), loot=[dict(item=i) for i in loot])


RECIPES = dict(LAYOUTS, cleanliness=cleanliness, burnt=burnt, arcade=arcade, echo=echo, warranty=warranty, feed=feed)


def shops(F):
    """Lay out every shop; its wear for the level's `wear` list."""
    bays, wear = {}, []
    for key, name, (recipe, opts), x0, w, front, style, cats, scheme, state in SHOPS:
        y0 = 7 if front == 's' else 19
        B = Bay(F, key, name, x0, y0, w, 6, front, style, area=A, scheme=scheme)
        RECIPES[recipe](B, cats, **opts)
        if B.doors and key != 'a3':                  # (the north row's fronts are under the Eye in the Sky)
            B.fascia(0, 'shop.' + key, bulkhead=front == 's')
        F.tag(key + '_cells', *[B.cell(i, j) for i in range(w) for j in range(6)])
        F.tag(key + '_door', *B.doors)
        if THREAT.get(key):
            B.room['threat'] = THREAT[key]
        if state != 'spared':
            wear.append(RW.wreck(B, state))
        bays[key] = B
    clear(F)
    return bays, [w for w in wear if w]


def clear(F):
    """Nothing stands in the cells inside a shop's back or side door, or on the escalator: the layouts put shelving
    along the walls, and a doorway needs its cell."""
    cells = set()
    for (x, y) in P.BACK + P.SIDE:
        for (dx, dy) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            c = (x + dx, y + dy)
            if 7 <= c[1] <= 12 or 19 <= c[1] <= 24:
                cells.add(c)
    cells |= {(69, 21), (69, 22), (16, 7), (17, 7)}
    F.T[:] = [e for e in F.T if not ('prop' in e and tuple(e['at']) in cells and not e.get('level'))]
