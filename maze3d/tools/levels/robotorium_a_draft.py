#!/usr/bin/env python3
"""robotorium_a_draft.py - writes games/havenot/levels/robotorium_a_draft.json: Concourse A, drafted as a strip of test
bays (Eric, 9 Dec: "create a draft of Area A for us to try out a series of basic stores / bays in the post-future retail
environment"). Not the Concourse A of the design (the wreck, its fire shutter, its Insult Factory): a clean, stocked,
lit concourse with eight shops along it, each laid out one of the eight ways a shop can be (retail_layouts.py, from
artisticdisplayny.com's "retail store layouts"), furnished with the Robotorium's generic shop fixtures
(kits_robotorium_retail*.py), so the fixtures, the spacing and the layouts can be walked and judged before real shops
are made from them. The shops borrow names from Concourse A's design where one fits.

North of the concourse (their fronts to the south), west to east:
  A1 Custodial Supply Co.      GRID          tall runs front to back, aisles a cell wide, kiosks by the door
  A2 Everything Mart           LOOP          one aisle round an island of departments; two checkout islands
  A3 Chassis Couture           FREE-FLOW     a clothes shop: gallery rails and wardrobes round the walls, fitting
                                             rooms at the back, dress forms, arch racks and waterfalls on the floor
  A4 While-U-Wait Fabrication  HERRINGBONE   one aisle, fabricators and short runs angled off it
South of it (their fronts to the north), west to east:
  A5 Coolant Sticks & Tagger Guns  DIAGONAL  runs at 45 degrees, chessboard, the checkout sees every aisle
  A6 Distressed Chassis Boutique   BOUTIQUE  the walls sell; heroes on plinths; a kiosk for a cash wrap
  A7 Cash 4 Cores                  ANGULAR   cases in chevrons, cabinets all round
  A8 The Department Store          MIXED     a grid, free-flow and a print corner; three places to pay

Each shop wears its own colour scheme (tools/blender/robotorium_schemes.py; Eric, 9 Dec: "stores will have different
branding and colors"): its fixtures, its goods, its headers, its fascia, the band round its walls.

Inside each door a marker says the bay and its layout; used, it says what the layout is for and how it is spaced (the
words file, rt.adraft.bay.*). A few Monoids stand about as shoppers, for scale; nothing here fights.

    python3 tools/levels/robotorium_a_draft.py
"""
import robotorium_kit as K
from robotorium_kit import W
from retail_bays import Bay
from retail_layouts import LAYOUTS
from robotorium_g_kiosks import brand

A = 'adraft'

# key, room, layout, x0, y0, w, depth, front, style, the categories on its headers, its colour scheme
BAYS = (
    ('a1', 'A1 Custodial Supply Co.', 'grid', 1, 1, 7, 6, 's', 'rt_store', ['cleaning', 'parts', 'organic'], 'custodial'),
    ('a2', 'A2 Everything Mart', 'loop', 9, 1, 9, 6, 's', 'rt_store', ['snacks', 'power', 'coolant', 'chassis', 'upgrades'],
     'everything'),
    ('a3', 'A3 Chassis Couture', 'free_flow', 19, 1, 5, 6, 's', 'rt_store', ['evening', 'outerwear', 'fashion'], 'couture'),
    ('a4', 'A4 While-U-Wait Fabrication', 'herringbone', 25, 1, 3, 6, 's', 'rt_store', ['print', 'parts'], 'fab'),
    ('a5', 'A5 Coolant Sticks & Tagger Guns', 'diagonal', 1, 12, 6, 6, 'n', 'rt_store', ['coolant', 'upgrades', 'snacks'],
     'coolant'),
    ('a6', 'A6 Distressed Chassis Boutique', 'boutique', 8, 12, 5, 6, 'n', 'rt_boutique', ['chassis'], 'boutique'),
    ('a7', 'A7 Cash 4 Cores', 'angular', 14, 12, 5, 6, 'n', 'rt_store', ['upgrades'], 'pawn'),
    ('a8', 'A8 The Department Store', 'mixed', 20, 12, 9, 6, 'n', 'rt_store', ['power', 'snacks', 'upgrades'], 'department'),
)

OPTIONS = {'a3': dict(clothes=True)}                     # A3 a clothes shop: free-flow with the clothing fixtures


def build(level_id, title, wreck=None, intro=(A, 'intro')):
    """Lay the concourse and its eight bays out and write the level. `wreck`, a function of a Bay (retail_wreck.py
    bound to each bay's state), is laid over each bay once it is furnished, and its wear collected for the level."""
    F = K.Floor(30, 19)
    F.room('Concourse A', 1, 8, 28, 3, 'rt_lobby', lamps=2)
    bays, wear = {}, []
    for key, name, layout, x0, y0, w, depth, front, style, cats, scheme in BAYS:
        B = Bay(F, key, name, x0, y0, w, depth, front, style, area=A, scheme=scheme)
        LAYOUTS[layout](B, cats, **OPTIONS.get(key, {}))
        B.fascia(0, 'shop.' + key)
        door_i = [i for i in range(w) if B.cell(i, 0)[0] == B.doors[0][0]][0]
        B.plaque(door_i, 'pictures/rt_bay_%s.png' % layout, 'bay.%s.title' % key, 'bay.%s.text' % key)
        F.tag(key + '_cells', *[B.cell(i, j) for i in range(w) for j in range(depth)])
        F.tag(key + '_door', *B.doors)
        if wreck:
            wear.append(wreck(B))
        bays[key] = B

    # ---------------------------------------------------------------- the concourse
    F.T.add({"start": True, "at": [1, 9], "face": "e"})
    for x, b in ((8, 'volt'), (18, 'palm'), (24, 'nibbles')):
        F.put('rt_mall_kiosk', (x, 9), None, face='s' if x % 2 else 'n', blocks=True, pictures=brand(b), tag='concourse')
    for x in (4, 13, 21, 27):
        F.put('mp_bench', (x, 9), None, face='n', offset=[0, 0, 0.9], tag='concourse')
    F.T.sign(W('sign.lz1', A), [1, 9], 'e', 40, 3.2, list(K.ENAMEL), plate=K.NAVY_PLATE)
    F.T.sign(W('sign.lz2', A), [28, 9], 'w', 40, 3.2, list(K.ENAMEL), plate=K.NAVY_PLATE)

    # ---------------------------------------------------------------- shoppers, for scale
    for (x, y, face) in ((3, 4, 'n'), (11, 2, 'e'), (20, 3, 's'), (26, 3, 'n'), (4, 13, 's'), (10, 15, 'w'), (16, 14, 'n'),
                         (22, 13, 'e'), (14, 9, 's')):
        F.actor('monoid', (x, y), off_duty=True, lounge='none', face=face, tag='shopper')

    L = {"id": level_id, "name": title, "kit": "robotorium",
         "style": "rt_lobby", "intro": W(*reversed(intro)), "ambient_energy": 0.5, "threat": 1,
         "factions": {"neutral": {"name": "Neutral", "hostile": []}}}
    return F, L, bays, [w for w in wear if w]


def write(F, L, wear=()):
    L["legend"] = dict(F.legend)
    L["map"] = K.lk.rows(F.g)
    L["rooms"] = F.rooms
    L["tags"] = F.tags
    L["things"] = F.T
    L["triggers"] = F.triggers
    if wear:
        L["wear"] = list(wear)
    F.check(L)
    K.lk.write(L, ensure_ascii=False)
    print('\n'.join(L["map"]))
    print('wrote %s: %d things' % (L["id"], len(F.T)))


if __name__ == '__main__':
    F, L, _, _ = build("robotorium_a_draft", "The Robotorium: Concourse A (draft bays)")
    write(F, L)
