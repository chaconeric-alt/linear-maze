"""staffonly_aftermath.py - Staff Only's Aftermath: a place's later life (the game's overlays, defs/overlays.json; the
grandeur design's step 6), one room to each history off a hall of its own, every piece of the Aftermath kit
(kits/aftermath) among them:

  - flooded: water over most of the floor, debris and a drum left standing in it;
  - burned: scorch on the floor, soot up the wall, rubble and a charred husk, a dead scavenger;
  - overgrown: vines up the wall, weeds through the floor, a sapling;
  - cult: a sigil painted on the floor, banners on the wall, offerings;
  - camp: a tent against the wall, bedrolls, a fire in a drum, a heap of junk;
  - renovation: scaffolding, a barrier, plastic sheeting over the wall, crates;
  - glorphed: Glorph Spore posters on the wall, rubble (its Glorphs are with the other monsters, step 7).

Each room is lit as the history lights the rooms it lies over (its "look" "lights", read from the game's overlays, so
the two never differ). Laid out after the monsters, in the band that was spare, so nothing already on the floor
moves. staffonly.py calls lay() with its own helpers (`so`: carve, room, door, prop, sign, corridor, split, wing_x,
band_y, g0, RW)."""

import json
import os

OVERLAYS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'games', 'havenot', 'defs', 'overlays.json')

# each history's room: what stands where, as (model, dx, dy, the wall it is against or None); dx, dy from the room's
# north-west cell (rows 0 to 4; columns 0 to 3, the last two rooms 0 to 2: they are three wide). Water: the cells under it, as
# (dx, dy), or "all": the room's first four rows but where something stands.
ROOMS = [
    ('flooded', [('debris', 1, 1, None), ('barrel', 0, 4, 'w')], 'all'),
    ('burned', [('af_scorch', 1, 2, None), ('af_soot', 2, 0, 'n'), ('af_rubble', 0, 0, None), ('af_charred', 3, 2, None),
                ('dead_scavenger', 1, 3, None)], []),
    ('overgrown', [('af_vines', 1, 0, 'n'), ('af_vines', 3, 0, 'n'), ('af_weeds', 1, 2, None), ('af_weeds', 3, 3, None),
                   ('af_sapling', 2, 2, None)], []),
    ('cult', [('af_sigil', 2, 2, None), ('af_banner', 1, 0, 'n'), ('af_banner', 3, 0, 'n'), ('af_offering', 2, 1, None),
              ('af_offering', 0, 2, None)], []),
    ('camp', [('af_tent', 0, 1, 'w'), ('af_bedroll', 2, 1, None), ('af_bedroll', 2, 3, None), ('af_fire_barrel', 1, 2, None),
              ('af_junk', 3, 0, None)], []),
    ('renovation', [('af_scaffold', 1, 0, 'n'), ('af_barrier', 2, 3, None), ('af_sheeting', 2, 2, 'e'), ('crate', 0, 4, None)], []),
    ('glorphed', [('cu_poster_glorph', 0, 0, 'n'), ('cu_poster_glorph', 2, 0, 'n'), ('af_rubble', 1, 2, None)], []),
]


def lay(so, b, side):
    x0, y0 = so.wing_x(side), so.band_y(b)
    so.corridor(b, side, 'corridor', 'Aftermath')
    overlays = json.load(open(OVERLAYS))['overlays']
    x = x0
    for (oid, things, water), w in zip(ROOMS, so.split(len(ROOMS))):
        ov = overlays[oid]
        so.carve(so.g0, x, y0 + 1, w, 5)
        so.room("Aftermath · %s" % ov['name'], x, y0 + 1, w, 5, 'lab', height=1, lights=ov.get('look', {}).get('lights', {}))
        if water == 'all':
            water = [(dx, dy) for dy in range(0, 4) for dx in range(0, w) if not any(t[1:3] == (dx, dy) for t in things)]
        for dx, dy in water:
            so.g0[y0 + 1 + dy][x + dx] = '~'
        for model, dx, dy, wall in things:
            so.prop(model, x + dx, y0 + 1 + dy, wall)
        so.door(x + w // 2, y0 + 6)
        so.sign(ov['name'].upper(), x + w // 2, y0 + 5, 'n', size=28, yy=3.0, color=(0.9, 0.85, 0.5))
        x += w + 1
