"""staffonly_late.py - the kits Staff Only took in last: the Exalted Cup's cafe, the Clinic, the War Bunker (Dec 2026)
and the Robotorium (6 Dec). Each has a wing after everything before it, so adding one moved nothing already on the
floor: its rooms and furniture (staffonly.kit_wing), its monsters wandering its rooms, and, for a kit that brings its
monsters and things in a defs file of its own (the Robotorium's defs/robotorium.json), those things on the floor of its
rooms, three to a cell along the row under their north walls.

Given staffonly.py's helpers and lists (a namespace of its globals), as the other staffonly_ modules are.
"""

KITS = ('cafe', 'clinic', 'warbunker', 'robotorium')
# a late kit's second wing, after every other: the styles and the pieces (by the start of their ids) it took in since
# its first was laid, so the first moved nothing (the Robotorium's shop fixtures and shop styles, 9 Dec)
SECOND = {'robotorium': (('rt_store', 'rt_store_soft'), 'rt_shop_')}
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
        later_styles, prefix = SECOND.get(k, ((), None))
        rooms_of = [st for st in S.KITS[k]['styles'] if st != S.HALLS[k] and st not in later_styles] or [S.HALLS[k]]
        S.kit_wing(*S.later[k], k, styles=rooms_of if later_styles else None,
                   pieces=[n for n in S.kit_furniture(k) if not n.startswith(prefix)] if prefix else None)
        for i, aid in enumerate(a for a in S.LATE_ACTORS if S.KIT_OF.get(a, S.actors[a].get('kit')) == k):
            S.put(aid, S.wander_spots[rooms_of[i % len(rooms_of)]].pop(-1))
        _things(S, rooms_of, sorted(n for n in S.LATE_ITEMS if S.KIT_OF.get(n) == k))
    for k, (styles, prefix) in SECOND.items():
        if k in S.LATE_KITS:
            S.kit_wing(*S.later[k + '+'], k, more=True, styles=list(styles),
                       pieces=[n for n in S.kit_furniture(k) if n.startswith(prefix)])


def _things(S, rooms_of, ids):
    """`ids` on the floor of the wing's rooms: the row under the north wall, inside the side walls, three to a cell
    (four, 0.9 m apart, once the Robotorium's wing had a room more and so narrower ones: SVELTE's, 7 Dec); what that
    row has no floor for goes on the row in front of it (Landing Zone 1's things, 7 Dec)."""
    cells, more = [], []
    for st in rooms_of:
        x, y, w, h = S.home_of[st]
        cells += [(cx, y + 1) for cx in range(x + 1, x + w - 1)]
        more += [(cx, y + 2) for cx in range(x + 1, x + w - 1)] if h > 3 else []
    per, gap = (3, 1.2) if len(ids) <= 3 * len(cells) else (4, 0.9)
    cells += more
    if len(ids) > per * len(cells):
        raise SystemExit("staffonly_late.py: more things than the wing's rooms have floor for")
    for j, n in enumerate(ids):
        cx, cy = cells[j // per]
        S.item(n, cx, cy, offset=[round((j % per - (per - 1) / 2) * gap, 2), 0, 0])
