"""staffonly_aftermath.py - Staff Only's Aftermath: a place's later life (the game's overlays, defs/overlays.json; the
grandeur design's step 6), one room to each history off a hall of its own, every piece of the Aftermath kit
(kits/aftermath) among them:

  - flooded: water over most of the floor, a tide line over it all, silt, algae and mould, a leak down the wall, a
    desk, a shelf and a cabinet in it, a chair knocked over, debris and a drum;
  - burned: soot and char over everything, a scorch where the fire started, soot up two walls, a desk, a cabinet,
    a shelf and a terminal burned where they stand, two chairs knocked over, rubble, a dead scavenger;
  - overgrown: moss and lichen over everything, a leak feeding it, vines up the wall, weeds through the floor, a
    sapling, a desk, a sofa, a shelf and a planter;
  - cult: a sigil painted across the floor and the table on it, banners on the wall, offerings, an older sigil;
  - camp: a tent against the wall, bedrolls, a fire in a drum, a heap of junk, a scorch, soot, a charred husk;
  - renovation: scaffolding, a barrier, plastic sheeting over the wall, crates;
  - glorphed: Glorph Spore posters on the wall, rubble (its Glorphs are with the other monsters, step 7).

Each room is lit as the history lights the rooms it lies over (its "look" "lights", read from the game's overlays, so
the two never differ). Laid out after the monsters, in the band that was spare, so nothing already on the floor
moves. staffonly.py calls lay() with its own helpers (`so`: carve, room, door, prop, sign, corridor, split, wing_x,
band_y, g0, RW)."""

import json
import os

OVERLAYS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'games', 'havenot', 'defs', 'overlays.json')

# each history's room: what stands where, as (model, dx, dy, the wall it is against or None, more keys); dx, dy from the
# room's north-west cell (rows 0 to 4; columns 0 to 3, the last two rooms 0 to 2: they are three wide). Water: the cells
# under it, as (dx, dy), or "all": the room's first four rows but where something stands. Wear: what its later life
# left on every surface in it (the level's "wear", SPEC 4.14), spilling a cell out through its door. Marks: (mark, dx,
# dy, more keys), shaped marks on whatever is there. The flooded, burned, overgrown and cult rooms keep their own
# furniture, worn and some of it knocked over (the prototype of wearing a place, 1 Dec); the old black pieces, scorch,
# soot, the charred husk and the sigil, stand in the camp and the cult's corner until the generator stops using them.
TIPPED = {'solid': False}
LIT = {'burned': {'dead': 0.4, 'flicker': 0.3, 'energy': 0.85},     # the prototype: lit enough that its surfaces can be judged,
       'flooded': {'dead': 0.3, 'flicker': 0.4, 'energy': 0.8, 'tint': [0.45, 0.8, 0.85]}}
PLAIN = ('flooded', 'burned', 'overgrown', 'cult')                   # and on the hospital's plain ward walls, as in a medical centre
ROOMS = [
    ('flooded', [('ag_desk', 1, 1, None, {}), ('chair_plain', 2, 2, None, dict(TIPPED, tip=[0, 88])), ('lt_shelf_ag', 3, 0, 'n', {}),
                 ('hs_cabinet', 0, 1, 'w', {}), ('debris', 1, 3, None, {}), ('barrel', 0, 4, 'w', {})], 'all',
     {'water': 1.0, 'line': 1.25, 'decay': 0.45}, [('leak', 2, 0, {'wall': 'n', 'size': 1.6})]),
    ('burned', [('ag_desk', 1, 1, None, {}), ('ex_chair', 2, 2, None, dict(TIPPED, tip=[0, 85])), ('chair_plain', 1, 2, None, dict(TIPPED, tip=[95, 0])),
                ('hs_cabinet', 0, 2, 'w', {}), ('lt_shelf_ag', 3, 0, 'n', {}), ('terminal_wall', 1, 0, 'n', {}), ('af_rubble', 3, 4, None, {}),
                ('dead_scavenger', 2, 3, None, {})], [],
     {'burn': 1.0, 'decay': 0.5}, [('scorch', 2, 2, {'size': 3.2}), ('soot', 1, 0, {'wall': 'n', 'size': 2.4}), ('soot', 0, 3, {'wall': 'w', 'size': 1.8})]),
    ('overgrown', [('ag_desk', 1, 1, None, {}), ('ag_sofa', 3, 2, 'e', {}), ('ag_planter', 0, 0, None, {}), ('lt_shelf_ag', 0, 2, 'w', {}),
                   ('af_vines', 1, 0, 'n', {}), ('af_vines', 3, 0, 'n', {}), ('af_weeds', 2, 3, None, {}), ('af_sapling', 2, 2, None, {})], [],
     {'growth': 1.0, 'decay': 0.6}, [('leak', 2, 0, {'wall': 'n', 'size': 2.0})]),
    ('cult', [('hm_table', 2, 2, None, {}), ('af_banner', 1, 0, 'n', {}), ('af_banner', 3, 0, 'n', {}), ('af_offering', 2, 1, None, {}),
              ('af_offering', 1, 3, None, {}), ('af_sigil', 0, 4, None, {}), ('chair_plain', 3, 3, None, dict(TIPPED, tip=[0, 90]))], [],
     {'decay': 0.7}, [('sigil', 2, 2, {'size': 3.4})]),
    ('camp', [('af_tent', 0, 1, 'w', {}), ('af_bedroll', 2, 1, None, {}), ('af_bedroll', 2, 3, None, {}), ('af_fire_barrel', 1, 2, None, {}),
              ('af_junk', 3, 0, None, {}), ('af_scorch', 3, 3, None, {}), ('af_charred', 3, 4, None, {}), ('af_soot', 1, 0, 'n', {})], [], {}, []),
    ('renovation', [('af_scaffold', 1, 0, 'n', {}), ('af_barrier', 2, 3, None, {}), ('af_sheeting', 2, 2, 'e', {}), ('crate', 0, 4, None, {})], [], {}, []),
    ('glorphed', [('cu_poster_glorph', 0, 0, 'n', {}), ('cu_poster_glorph', 2, 0, 'n', {}), ('af_rubble', 1, 2, None, {})], [], {}, []),
]


def lay(so, b, side):
    """The band's rooms; returns the level's "wear" for them."""
    x0, y0 = so.wing_x(side), so.band_y(b)
    so.corridor(b, side, 'corridor', 'Aftermath')
    overlays = json.load(open(OVERLAYS))['overlays']
    x = x0
    wear = []
    for (oid, things, water, worn, marks), w in zip(ROOMS, so.split(len(ROOMS))):
        ov = overlays[oid]
        so.carve(so.g0, x, y0 + 1, w, 5)
        so.room("Aftermath · %s" % ov['name'], x, y0 + 1, w, 5, 'hs_ward' if oid in PLAIN else 'lab', height=1, lights=LIT.get(oid, ov.get('look', {}).get('lights', {})))
        if water == 'all':
            water = [(dx, dy) for dy in range(0, 4) for dx in range(0, w) if not any(t[1:3] == (dx, dy) for t in things)]
        for dx, dy in water:
            so.g0[y0 + 1 + dy][x + dx] = '~'
        for model, dx, dy, wall, more in things:
            so.prop(model, x + dx, y0 + 1 + dy, wall, **more)
        for mark, dx, dy, more in marks:
            so.T.append(dict({"mark": mark, "at": [x + dx, y0 + 1 + dy]}, **more))
        if worn:
            wear.append(dict({"rect": [x, y0 + 1, w, 5], "spill": 1}, **worn))
        so.door(x + w // 2, y0 + 6)
        so.sign(ov['name'].upper(), x + w // 2, y0 + 5, 'n', size=28, yy=3.0, color=(0.9, 0.85, 0.5))
        x += w + 1
    return wear
