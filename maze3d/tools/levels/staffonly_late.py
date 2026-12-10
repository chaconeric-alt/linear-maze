"""staffonly_late.py - the kits Staff Only took in last: the Exalted Cup's cafe, the Clinic, the War Bunker (Dec 2026)
and the Robotorium (6 Dec). Each has a wing after everything before it, so adding one moved nothing already on the
floor: its rooms and furniture (staffonly.kit_wing), its monsters wandering its rooms, and, for a kit that brings its
monsters and things in a defs file of its own (the Robotorium's defs/robotorium.json), those things on the floor of its
rooms, three to a cell along the row under their north walls.

Given staffonly.py's helpers and lists (a namespace of its globals), as the other staffonly_ modules are.
"""

KITS = ('cafe', 'clinic', 'warbunker', 'robotorium')
# a late kit's wings after its first, after every other wing: the styles and the pieces each took in since its first
# was laid, so the first moved nothing: the Robotorium's shop fixtures and shop styles (9 Dec), then the shops' wreckage
# and the wrecked store (10 Dec); a wing holds about 39 pieces (staffonly.WING_HOLDS)
WRECK_IDS = ('rt_wreck_', 'rt_window_smashed')
WRECK_ENDS = ('_looted', '_fallen', '_smashed', '_wrecked')
MORE = {'robotorium': [(('rt_store', 'rt_store_soft'), lambda n: n.startswith('rt_shop_') and not n.endswith(WRECK_ENDS)),
                       (('rt_store_wreck',), lambda n: n.startswith(WRECK_IDS) or (n.startswith('rt_shop_') and
                                                                                   n.endswith(WRECK_ENDS)))]}


def more_wings(kits):
    """The names of the late kits' further wings, in the order they are laid: 'robotorium+', 'robotorium++'."""
    return [k + '+' * (i + 1) for k in MORE if k in kits for i in range(len(MORE[k]))]


def later_styles(k):
    return [st for (styles, _) in MORE.get(k, []) for st in styles]


def in_later_wing(k, n):
    return any(takes(n) for (_, takes) in MORE.get(k, []))
OWN_DEFS = {'robotorium': ('defs', 'robotorium.json')}       # kit -> its own defs file, under the game's folder


def own_defs(load, game_dir, kits):
    """The monsters and things the late kits bring in defs files of their own: (actors, items, kit of each id)."""
    actors, items, kit_of = {}, {}, {}
    for kid, path in OWN_DEFS.items():
        if kid not in kits:
            continue
        d = load(game_dir, *path)
        for aid, a in d.get('actors', {}).items():
            actors[aid] = a
            kit_of[aid] = kid
        for iid, it in d.get('items', {}).items():
            items[iid] = it
            kit_of[iid] = kid
    return actors, items, kit_of


def lay(S):
    """Each late kit's wing, its monsters, and its own things; then the second wings."""
    for k in S.LATE_KITS:
        later = later_styles(k)
        rooms_of = [st for st in S.KITS[k]['styles'] if st != S.HALLS[k] and st not in later] or [S.HALLS[k]]
        S.kit_wing(*S.later[k], k, styles=rooms_of if later else None,
                   pieces=[n for n in S.kit_furniture(k) if not in_later_wing(k, n)] if later else None)
        for i, aid in enumerate(a for a in S.LATE_ACTORS if S.KIT_OF.get(a, S.actors[a].get('kit')) == k):
            S.put(aid, S.wander_spots[rooms_of[i % len(rooms_of)]].pop(-1))
        _things(S, rooms_of, sorted((n for n in S.LATE_ITEMS if S.KIT_OF.get(n) == k), key=_brought))
    for k, wings in MORE.items():
        if k in S.LATE_KITS:
            for i, (styles, takes) in enumerate(wings):
                S.kit_wing(*S.later[k + '+' * (i + 1)], k, more=True, styles=list(styles),
                           pieces=[n for n in S.kit_furniture(k) if takes(n)])


LATER = ('rt_a_', 'rt_staff_badge')                         # Concourse A's things (10 Dec), after the ones before them


def _brought(n):
    """Things in name order, but those a later area brought after the rest, so adding them moved nothing."""
    return (n.startswith(LATER), n)


def _things(S, rooms_of, ids):
    """`ids` on the floor of the wing's rooms: the row under the north wall, inside the side walls, three to a cell
    (four, 0.9 m apart, once the Robotorium's wing had a room more and so narrower ones: SVELTE's, 7 Dec); what that
    row has no floor for goes on the row in front of it (Landing Zone 1's things, 7 Dec), and then the row in front of
    that (Concourse A's, 10 Dec)."""
    cells, more, third = [], [], []
    for st in rooms_of:
        x, y, w, h = S.home_of[st]
        cells += [(cx, y + 1) for cx in range(x + 1, x + w - 1)]
        more += [(cx, y + 2) for cx in range(x + 1, x + w - 1)] if h > 3 else []
        third += [(cx, y + 3) for cx in range(x + 1, x + w - 1)] if h > 4 else []
    per, gap = (3, 1.2) if len(ids) <= 3 * len(cells) else (4, 0.9)
    cells += more + third
    if len(ids) > per * len(cells):
        raise SystemExit("staffonly_late.py: more things than the wing's rooms have floor for")
    for j, n in enumerate(ids):
        cx, cy = cells[j // per]
        S.item(n, cx, cy, offset=[round((j % per - (per - 1) / 2) * gap, 2), 0, 0])
