"""robotorium_a_stock.py - what is in Concourse A's shops once they are laid out and wrecked (robotorium_a_shops.py):
each shop's finds (the area spec's section 12, "Loot"), its own few pieces with a use (Cash 4 Cores' core reader, the
arena's cabinet, Bunker Down's board, Meat Drag's stock list) and its signs (section 13). Run after the shops, so
nothing here is stripped or knocked over by the wreck.
"""
from robotorium_kit import W
import robotorium_kit as K
import robotorium_a_talk as T
from robotorium_a_talk import cache, reading

A = 'a'


def w(key):
    return W(key, A)


def back_sign(F, B, i, key, size=22, color=K.ENAMEL, plate=K.NAVY_PLATE, y=3.1):
    """A sign on the shop's back wall, over bay column i, facing the door."""
    kw = dict(plate=plate) if plate else {}
    return F.T.sign(w(key), list(B.cell(i, B.depth - 1)), B.front, size, y, list(color), **kw)


def clear(F, *cells):
    """Take the shop's fixtures out of these cells (a piece with a use of its own goes in)."""
    cells = set(cells)
    F.T[:] = [e for e in F.T if not ('prop' in e and tuple(e['at']) in cells and not e.get('level') and 'use' not in e)]


def own(B, model, i, j, face, **kw):
    """A piece of the shop's own in bay cell (i, j), whatever the layout had there taken out first."""
    clear(B.F, B.cell(i, j))
    return B.put(model, i, j, face, **kw)


def free(B, i, j):
    """Bay cell (i, j) as a grid cell, or the nearest of the bay's cells that no standing fixture fills (an item or a
    monster put there is out on the floor, not inside a gondola)."""
    full = {tuple(e['at']) for e in B.F.T if e.get('blocks') and not e.get('tip') and not e.get('level')}
    cells = sorted(((abs(a - i) + abs(b - j), (a, b)) for a in range(B.w) for b in range(B.depth)))
    for _, (a, b) in cells:
        if B.cell(a, b) not in full:
            return B.cell(a, b)
    return B.cell(i, j)


def first(F, model, tag):
    return next((e for e in F.T if e.get('prop') == model and e.get('tag') == tag), None)


def place(F, bays):
    west(F, bays)
    east(F, bays)


def west(F, b):
    # A1 Custodial Supply: Resin-Off in the cage office, sanitizer, a stack of WET FLOOR signs by the door
    B = b['a1']
    own(B, 'cu_cage', 6, 5, 'front', blocks=True, tag='cage_office')
    clear(F, B.cell(0, 5))                           # its back to the back wall (Eric, 11 Dec: it stood out in the room)
    B.on_wall('lt_shelf_hs', 0, 5, 'back', tag='cage_shelf', holds=['rt_a_resin_off', 'rt_sanitizer', 'rt_sanitizer'])
    for k in range(4):
        F.item('rt_wet_floor_sign', B.cell(2, 0), offset=B.off(-0.6 + k * 0.4, 0.5))
    # A2 The Global Cleanliness Project: the evidence bags, the slogan
    B = b['a2']
    e = first(F, 'lt_shelf_hs', 'evidence_wall')
    if e:
        e['holds'] = ['rt_a_ring', 'rt_a_watch', 'rt_locket']
    back_sign(F, B, 0, 'sign.mess', 18, plate=None, color=(0.15, 0.3, 0.55), y=3.3)
    # A4 Everything Mart: what the looters dropped; the banners
    B = b['a4']
    for i, j in ((1, 2), (7, 4)):
        F.item('chips', free(B, i, j))
    back_sign(F, B, 1, 'sign.must_go', 26, color=K.RED, plate=K.YELLOW_PLATE)
    back_sign(F, B, 7, 'sign.it_did', 18, color=(0.1, 0.1, 0.1), plate=None, y=2.2)
    # A5 Coolant Sticks & Tagger Guns: the vape counter's sticks, the Klein bottle in its lit cabinet
    B = b['a5']
    for i, j in ((4, 1), (2, 1), (4, 3)):
        F.item('rt_coolant', free(B, i, j))
    own(B, 'rt_shop_case', 0, 4, 'right', blocks=True, tag='klein_case', holds=['rt_a_klein'])
    # A6 Distressed Chassis Boutique: designer dents, the Vintage Bullet Hole
    B = b['a6']
    own(B, 'rt_shop_case', 2, 4, 'front', blocks=True, tag='bullet_hole_case', holds=['rt_a_bullet_hole'])
    own(B, 'rt_shop_case', 4, 4, 'front', blocks=True, tag='dent_case', holds=['rt_a_dent', 'rt_a_rust'])
    # A7 Cash 4 Cores: the core reader at the back, the memory cores among the smashed cases, a sidearm under the counter
    B = b['a7']
    clear(F, B.cell(2, 5), B.cell(1, 5))
    F.put('terminal_wall', B.cell(2, 5), B.back, tag='core_reader', use=T.core_reader())
    for c, (i, j) in zip(T.CORES, ((2, 1), (1, 2), (3, 2), (2, 4))):
        F.item('rt_a_core_' + c, free(B, i, j))
    F.item('rt_stunner', B.cell(3, 0), offset=B.off(0.4, 0.4))
    back_sign(F, B, 1, 'sign.memories', 16, color=(1.0, 0.85, 0.3), plate=[0.05, 0.25, 0.12])
    # A8 Chassis Couture: designer pieces, and in a wardrobe the Evening Plate
    B = b['a8']
    e = first(F, 'rt_shop_wardrobe', 'a8')
    if e:
        e['use'] = cache('wardrobe', 'evening_plate', ['rt_a_evening_plate'])
        e['tag'] = 'evening_wardrobe'
    for i, j in ((3, 2), (6, 3)):
        F.item('rt_a_designer', free(B, i, j))


def east(F, b):
    # A9 Kill the Humanoid: the cabinet that starts the hunt; the arena's floor, where Fred stands
    B = b['a9']
    clear(F, B.cell(4, 1))
    own(B, 'aw_intertain', 4, 1, 'front', blocks=True, tag='arena_cabinet', use=T.arena_cabinet())
    F.tag('arena', B.cell(4, 3))
    back_sign(F, B, 1, 'sign.arcade', 20, color=K.PINK)
    F.item('rt_a_tickets', free(B, 2, 1))
    F.item('rt_a_plush', free(B, 6, 2))
    # A10 The Echo Chamber: data cartridges by the booths; the line on its wall
    B = b['a10']
    for i, j in ((1, 1), (2, 3)):
        F.item('rt_a_data', free(B, i, j))
    back_sign(F, B, 2, 'sign.echo', 14, color=(0.85, 0.9, 1.0), plate=[0.2, 0.22, 0.26])
    # A11 While-U-Wait Fabrication: printed parts
    B = b['a11']
    F.item('rt_a_printed', free(B, 1, 3))
    # A12 Extended Warranty: the cash drawer, headsets, the calls board
    B = b['a12']
    e = first(F, 'rt_shop_checkout_one', 'a12')
    if e:
        e['use'] = cache('drawer', 'warranty_drawer', ['chips', 'rt_chit'])
        e['tag'] = 'warranty_drawer'
    F.item('rt_a_headset', free(B, 1, 2))
    F.item('rt_a_headset', free(B, 5, 4))
    F.T.sign(w('sign.calls'), list(B.cell(2, B.depth - 1)), B.front, 18, 3.4, list(K.CYAN), tag='calls_sign')
    F.tag('a12_door', *B.doors)
    # A14 Bunker Down: the DAYS UNTIL COLLAPSE board, the fascia's line
    B = b['a14']
    back_sign(F, B, 1, 'sign.collapse', 18, color=K.RED, plate=K.YELLOW_PLATE)
    back_sign(F, B, 4, 'sign.finance', 14)
    for i in (0, 5):
        own(B, 'rt_mannequin_yellow', i, 2, 'front', tag='hazmat_form')
    # A15 Meat Drag: the Meat Suit on its rack, wigs and faces, the till, the stock list
    B = b['a15']
    own(B, 'rt_shop_rail', 0, 4, 'right', tag='meat_suit_rack', use=cache('rack', 'meat_suit', ['rt_a_meat_suit']))
    for i, j in ((2, 1), (3, 3)):
        F.item('rt_a_wig', free(B, i, j))
    clear(F, B.cell(4, 5))
    B.on_wall('cu_plaque', 4, 5, 'back', tag='stock_list', use=reading('stock_list', 'stock_list', 'story.stock_list'))
    back_sign(F, B, 1, 'sign.meat', 14, color=(1.0, 0.75, 0.7), plate=[0.35, 0.12, 0.1])
    for n, i in enumerate((1, 3)):
        own(B, ('rt_mannequin_pink', 'rt_mannequin_stylish')[n], i, 2, 'front', tag='human_mannequin')
    # A16 The Department Store: the Tier 2 weapon in the gadget corner's case
    B = b['a16']
    clear(F, B.cell(4, 4))
    own(B, 'rt_shop_case', 4, 4, 'front', blocks=True, tag='gadget_case', holds=['varja'])
