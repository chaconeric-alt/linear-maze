"""retail_layouts.py - the eight ways to lay out a shop bay (Eric, 9 Dec, from artisticdisplayny.com's "retail store
layouts": grid, loop, free-flow, herringbone, diagonal, boutique, angular, mixed), each a recipe that fills a Bay
(retail_bays.py) with the Robotorium's shop fixtures, in the bay's own terms (i across from its left, j deep from its
front row), so it lays out the same on either side of a concourse. Seeded by the bay: the same shop every time.

Each takes the bay, its categories (the headers' pictures, rt_hdr_<category>.png) and a few choices; each puts its
doorways in the shopfront and its checkouts where that layout puts them. Robotorium A (draft) has one of each
(robotorium_a_draft.py); a real shop starts from one and is then made its own.
"""
import math

LOOT = ('rt_drive', 'rt_coins', 'rt_locket', 'rt_volt_cola', 'rt_coolant', 'rt_multitool', 'rt_scanner')


def _walls(B, header, back=True, sides=True, j0=1, model='rt_shop_wall_bay'):
    """Shelving round the walls: the back row, and the side walls from row j0 to the one before the back."""
    if back:
        B.wall_run('back', [(i, B.depth - 1) for i in range(B.w)], header, model=model)
    if sides:
        B.wall_run('left', [(0, j) for j in range(j0, B.depth - 1)], header, model=model)
        B.wall_run('right', [(B.w - 1, j) for j in range(j0, B.depth - 1)], header, model=model)


def grid(B, cats, tall=True, door=3):
    """GRID: parallel runs front to back, aisles between them a cell wide, a cross aisle at the front and one at the
    back, shelving round the walls, the checkouts by the door. The supermarket's: the most on the floor, and the
    shopper walks every aisle."""
    B.shopfront([door])
    _walls(B, cats[0])
    for n, i in enumerate(range(1, B.w - 1, 2)):
        B.run_deep(i, 2, B.depth - 2, cats[n % len(cats):] + cats[:n % len(cats)], tall=tall)
    for n, i in enumerate(range(0, B.w, 2)):                          # the aisles' numbers, at their front ends
        B.put('rt_shop_marker', i, 1, 'front', across=1.5 if i < B.w // 2 else -1.5, deep=-1.0,
              pictures={'top': B.aisle(n + 1), 'top_b': B.aisle(n + 1)})
    for i in (1, B.w - 2):
        B.checkout_kiosk(i, 0, 'back', blocks=True)
    for i in (door - 1, door + 1):
        B.put('rt_shop_bin', i, 0, deep=1.0, pictures={'top': B.promo('sale'), 'top_b': B.promo('sale')})


def loop(B, cats, doors=(3, 5)):
    """LOOP (racetrack): one aisle round the store, shelving along its outside, an island of departments inside it
    (two runs, and a row of feature pieces between them that only the shopper squeezes into), two checkout islands at
    the front. Every department is seen from the loop."""
    B.shopfront(list(doors))
    _walls(B, cats[0], back=False)
    B.wall_run('back', [(i, B.depth - 1) for i in range(B.w)], cats[0], model='rt_shop_wall_bay_picked')   # (not restocked)
    B.run_across(2, 1, B.w - 2, cats[1:3], tall=False)
    B.run_across(B.depth - 2, 1, B.w - 2, cats[3:5] or cats[1:3], tall=False)
    feats = ('rt_shop_tower', 'rt_shop_table', 'rt_shop_case', 'rt_shop_plinths', 'rt_shop_case', 'rt_shop_table',
             'rt_shop_tower')
    for k, i in enumerate(range(1, B.w - 1)):
        m = feats[k % len(feats)]
        e = B.put(m, i, 3, 'front', blocks=True, turn=90 if m == 'rt_shop_table' else 0)
        if m in ('rt_shop_case', 'rt_shop_plinths'):
            e['holds'] = [LOOT[(k + n) % len(LOOT)] for n in range(3)]
    for i in (1, B.w - 2):
        B.checkout_island(i, 0, queue=False)


def free_flow(B, cats, door=2, n=7, clothes=False):
    """FREE-FLOW: no aisles; pieces stand where they look best, at angles, and the shopper wanders. Rails along the
    side walls, shelving at the back, the rest scattered (off the cells' middles, so the way through stays clear).
    With `clothes`, a clothes shop's (free_flow_clothes)."""
    if clothes:
        return free_flow_clothes(B, cats, door)
    B.shopfront([door])
    _walls(B, cats[0], sides=False)
    for side, i in (('left', 0), ('right', B.w - 1)):
        for j in range(1, B.depth - 1):
            B.on_wall('rt_shop_rail', i, j, side, out=-0.1)
    pieces = ('rt_shop_rail_round', 'rt_shop_table', 'rt_shop_rail_round', 'rt_shop_plinths', 'rt_shop_rail',
              'rt_shop_table', 'rt_shop_rail_round', 'rt_shop_tower')
    cells = [(i, j) for j in range(1, B.depth - 1) for i in range(1, B.w - 1)]
    B.rng.shuffle(cells)
    for k, (i, j) in enumerate(sorted(cells[:n], key=lambda c: (c[1], c[0]))):
        a = B.rng.uniform(0, 2 * math.pi)
        e = B.put(pieces[k % len(pieces)], i, j, 'front', across=1.3 * math.cos(a), deep=1.3 * math.sin(a),
                  turn=round(B.rng.uniform(-50, 50)))
        if e['prop'] == 'rt_shop_plinths':
            e['holds'] = list(LOOT[:3])
    B.checkout_kiosk(B.w - 1, 0, 'left', deep=0.6)


def free_flow_clothes(B, cats, door=2):
    """FREE-FLOW for a clothes shop (Eric, 9 Dec: "display racks with hanging, high-end clothing";
    kits_robotorium_apparel.py): lit gallery rails and glass wardrobes round the walls, the accessories' shelving in
    the middle of the back wall, fitting rooms in the back corners, and on the floor a few pieces each with room round it, angled to the door: a pair of dress forms the hero
    in the middle, arch racks and waterfalls either side, a round rail, a mirror by the fitting rooms, the lookbook in
    the window. For a bay five cells wide or more, its door in the middle."""
    B.shopfront([door])
    for side, i in (('left', 0), ('right', B.w - 1)):
        for j in range(1, B.depth - 1):
            if j % 2:
                B.on_wall('rt_shop_gallery_rail', i, j, side, pictures={'top': B.hdr(cats[j // 2 % len(cats)])})
            else:
                for along in (-0.95, 0.95):
                    B.on_wall('rt_shop_wardrobe', i, j, side, along=along)
    for i in range(1, B.w - 1):                                      # the back wall: rails, the accessories in the middle
        if i == door:
            B.on_wall('rt_shop_wall_bay', i, B.depth - 1, 'back', pictures={'top': B.hdr('accessories')})
        else:
            B.on_wall('rt_shop_gallery_rail', i, B.depth - 1, 'back', pictures={'top': B.hdr(cats[i % len(cats)])})
    for i, s in ((0, -1), (B.w - 1, 1)):
        B.put('rt_shop_fitting_room', i, B.depth - 1, 'front', blocks=True, across=s * 0.9, deep=0.9,
              pictures={'top': B.promo('fitting')})
        B.put('rt_shop_mirror', i, B.depth - 2, 'right' if s < 0 else 'left', across=s * 0.4, deep=1.2)
    B.put('rt_shop_dress_forms', door, 2, 'front', turn=0)
    for i, s in ((door - 1, 1), (door + 1, -1)):
        B.put('rt_shop_arch_rack', i, 1, 'front', across=s * 0.3, deep=0.2, turn=s * 30)
        B.put('rt_shop_waterfall', i, 3, 'front', across=s * 0.5, turn=s * 20,
              pictures={'top': B.promo('new'), 'top_b': B.promo('new')})
    B.put('rt_shop_rail_round', door, 4, across=0.0, deep=-0.4)
    B.put('rt_shop_poster_stand', door - 1, 0, 'front', across=-0.6, deep=-0.9, pictures={'poster': B.look('evening')})
    B.checkout_kiosk(B.w - 1, 0, 'left', deep=0.6)


def herringbone(B, cats, door=1):
    """HERRINGBONE: one aisle straight down the middle, the fixtures either side set at an angle off it like a fish's
    bones, so each opens toward the shopper walking in. For a narrow bay. Here a print shop: fabricators and short runs
    off the spine, the print bar at the back."""
    B.shopfront([door])
    sp = door
    B.on_wall('rt_shop_print_bar', sp, B.depth - 1, 'back', pictures={'top': B.hdr('print')})
    for side, i, s in (('left', sp - 1, 1), ('right', sp + 1, -1)):
        B.put('rt_shop_fabricator', i, B.depth - 1, 'front', blocks=True, turn=s * 25)
        for j in range(1, B.depth - 1):
            if j % 2 == 0:
                B.put('rt_shop_fabricator', i, j, side == 'left' and 'right' or 'left', blocks=True, turn=s * -30)
            else:
                h = B.hdr(cats[(j // 2) % len(cats)])
                B.put('rt_shop_gondola', i, j, B.deep_face(), blocks=True, turn=s * 45, pictures={'top': h, 'top_b': h})
    B.checkout_kiosk(sp - 1, 0, 'right', blocks=True)
    B.put('rt_shop_bin', sp + 1, 0, deep=0.9, pictures={'top': B.promo('new'), 'top_b': B.promo('new')})


def diagonal(B, cats, door=2):
    """DIAGONAL: the runs set at 45 degrees to the walls, so from the checkout at the front every aisle is in sight
    (and the shopper is drawn in along the diagonals). Every other cell, as a chessboard: the runs' sections meet end
    to end along one diagonal, with a gap at each corner a shopper (or a monster) slips through."""
    B.shopfront([door])
    B.wall_run('back', [(i, B.depth - 1) for i in range(B.w)], cats[0])
    for j in range(1, B.depth - 1):
        for i in range(B.w):
            if (i + j) % 2 == 0:
                h = B.hdr(cats[(i + j) // 2 % len(cats)])
                m = 'rt_shop_gondola_picked' if (i, j) in ((1, 3), (4, 2)) else 'rt_shop_gondola'   # (raided)
                B.put(m, i, j, B.deep_face(), blocks=True, turn=45, pictures={'top': h, 'top_b': h})
            elif i in (0, B.w - 1):                    # wall shelving, only beside a free cell
                B.wall_run('left' if i == 0 else 'right', [(i, j)], cats[-1])
    B.checkout_island(B.w - 2, 0, queue=False)
    B.on_wall('rt_shop_cabinet', 0, 0, 'left', holds=['rt_coolant', 'rt_volt_cola'])
    B.put('rt_shop_case', door - 1, 0, 'back', deep=-0.9, holds=['rt_coolant', 'rt_lubricant', 'rt_coolant'])


def boutique(B, cats, door=2):
    """BOUTIQUE: the walls do the selling (rails and lit cabinets), the middle is left open but for a few heroes (goods
    on plinths, a pair of dress forms) and two towers by the door, a mirror, the lookbook in the window; the cash wrap
    a single kiosk by the window. Few things, much space."""
    B.shopfront([door], window='rt_shopfront')
    for side, i in (('left', 0), ('right', B.w - 1)):
        for j in range(1, B.depth - 1):
            if j % 2:
                B.on_wall('rt_shop_cabinet', i, j, side, holds=[LOOT[j % len(LOOT)]])
            else:
                B.on_wall('rt_shop_rail', i, j, side, out=-0.1)
    B.wall_run('back', [(i, B.depth - 1) for i in range(1, B.w - 1)], cats[0], model='rt_shop_wall_bay_short')
    for i in (0, B.w - 1):
        B.on_wall('rt_shop_cabinet', i, B.depth - 1, 'back')
    B.put('rt_shop_plinths', door, 2, 'front', turn=-20, holds=list(LOOT[2:5]))
    B.put('rt_shop_dress_forms', door, 4, 'front', turn=20)                # the second hero: the season's two looks
    for i in (door - 1, door + 1):
        B.put('rt_shop_tower', i, 0, deep=0.9)
        B.put('rt_shop_rail_round', i, 3, across=(i - door) * 1.2, deep=0.4)
    B.put('rt_shop_mirror', door + 1, 4, 'left', across=0.6, deep=0.6)
    B.put('rt_shop_poster_stand', door - 1, 0, 'front', across=-0.8, deep=-0.9, pictures={'poster': B.look('season')})
    B.checkout_kiosk(B.w - 1, 0, 'left', deep=0.5)


def angular(B, cats, door=2):
    """ANGULAR: display cases at angles (a chevron to the door, and back), towers at the corners, lit cabinets all
    round the walls: the high end's layout, a jeweller's or a pawnbroker's. Every case is in reach of the counter."""
    B.shopfront([door])
    for side, i in (('left', 0), ('right', B.w - 1)):
        for j in range(1, B.depth - 1):
            B.on_wall('rt_shop_cabinet', i, j, side, holds=[LOOT[(i + j) % len(LOOT)]])
    for i in range(B.w):
        B.on_wall('rt_shop_cabinet', i, B.depth - 1, 'back')
    for (i, j, t) in ((door - 1, 1, 30), (door + 1, 1, -30), (door, 3, 0), (door - 1, 4, -30), (door + 1, 4, 30)):
        B.put('rt_shop_case', i, j, 'front', blocks=True, turn=t, holds=['rt_drive', 'rt_drive', 'rt_coins'])
    for i in (0, B.w - 1):
        B.put('rt_shop_tower', i, 0, deep=0.8)
    B.checkout_kiosk(door + 1, 0, 'left', across=0.4)


def mixed(B, cats, doors=(3, 5)):
    """MIXED: a department store, its zones each laid out its own way: a grid of tall runs on the left, free-flow
    clothes in the middle, a print and gadget corner on the right; checkout islands at both doors and a department
    kiosk deep in the middle (a big store has more than one place to pay)."""
    B.shopfront(list(doors))
    B.wall_run('left', [(0, j) for j in range(1, B.depth - 1)], cats[0])
    B.wall_run('back', [(i, B.depth - 1) for i in range(0, 6)], cats[1])
    B.run_deep(1, 1, B.depth - 2, cats[:2], tall=True)
    for n, i in enumerate((0, 2)):
        B.put('rt_shop_marker', i, 1, 'front', across=1.5 if i == 0 else -1.5, deep=-1.2,
              pictures={'top': B.aisle(n + 1), 'top_b': B.aisle(n + 1)})
    for k, (m, i, j, a, d, t) in enumerate((('rt_shop_arch_rack', 3, 1, 0.6, 0.4, 20), ('rt_shop_table', 4, 2, 0.0, 1.1, 15),
                                            ('rt_shop_waterfall', 5, 1, -0.8, 0.6, -20), ('rt_shop_rail_round', 3, 3, 1.0, -0.6, 0),
                                            ('rt_shop_plinths', 5, 3, -1.0, -0.4, -20), ('rt_shop_table', 4, 4, 0.0, 1.2, -10))):
        e = B.put(m, i, j, 'front', across=a, deep=d, turn=t)
        if m == 'rt_shop_plinths':
            e['holds'] = list(LOOT[2:5])
        if m == 'rt_shop_waterfall':
            e['pictures'] = {'top': B.promo('new'), 'top_b': B.promo('new')}
    B.put('rt_shop_dress_forms', 4, 1, 'front', deep=-0.9)                # the clothes' own window
    B.checkout_kiosk(4, 3, 'front', blocks=True)                     # the department's own
    B.wall_run('right', [(B.w - 1, j) for j in (1, 2)], cats[2])
    B.on_wall('rt_shop_cabinet', B.w - 1, 3, 'right', holds=['rt_drive', 'rt_scanner'])
    B.on_wall('rt_shop_print_bar', 7, B.depth - 1, 'back', pictures={'top': B.hdr('print')})
    for i, t in ((6, 20), (8, -20)):
        B.put('rt_shop_fabricator', i, B.depth - 1, 'front', blocks=True, turn=t)
    B.put('rt_shop_case', 7, 2, 'front', blocks=True, holds=['rt_drive', 'rt_multitool', 'rt_scanner'])
    B.put('rt_shop_tower', 6, 3, across=-0.9, deep=0.3)
    for i in (1, B.w - 2):
        B.checkout_island(i, 0)
    B.put('rt_shop_endcap', 4, 0, 'front', deep=1.0, pictures={'top': B.promo('deal'), 'top_b': B.promo('deal')})


LAYOUTS = {'grid': grid, 'loop': loop, 'free_flow': free_flow, 'herringbone': herringbone, 'diagonal': diagonal,
           'boutique': boutique, 'angular': angular, 'mixed': mixed}
