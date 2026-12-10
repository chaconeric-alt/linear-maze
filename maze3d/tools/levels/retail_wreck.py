"""retail_wreck.py - a shop bay after the apocalypse (Eric, 10 Dec: "Not all the retail areas will be pristine -- let's
create assets for looted shelves, damaged and completely smashed containers, trash and fallen debris on the floors, broken
panels and lighting fallen in or dangling from the ceiling, debris and decay, for the bays that have been saved a little,
partially, or completely by the apocalypse!"). Laid over a bay once its layout (retail_layouts.py) has furnished it, so
any layout comes in any state; the pieces are the Robotorium kit's wreckage (tools/blender/kits_robotorium_wreck.py,
kits_robotorium_debris.py).

How far gone a bay is, its LEVELS:
  spared      as it was: nothing done (the bay is left alone)
  touched     picked at: some shelves looted, a cabinet or two smashed, a few things knocked over; litter; a tile
              hanging, a light down; a little decay; one light in six out, some flickering
  ransacked   stripped: most shelving looted, glass smashed, a gondola pushed over, the small pieces knocked flat, the
              fabricators dead, a window or two put in; litter and spilled goods everywhere, shelving brought down, a
              trolley; holes in the ceiling, lights hanging, cables down; decay and a leak; nearly half the lights out
  ruined      everything looted or smashed, gondolas over, most windows in; rubble under holes in the ceiling, its
              tiles and lights and cables hanging; heavy decay, a fire's soot, an old flood's line, leaks; three
              lights in four out, the rest failing
What changes, by kind of piece: shelving is looted (LOOTED), or a low gondola pushed over (rt_shop_gondola_fallen); glass
and machines smashed (SMASHED); small free-standing pieces knocked over (the engine's `tip`); machines left dark and
still (`broken`); what a piece holds thinned (looters took most of it, but a scavenger still finds something). Debris is
strewn where it lies clear of what stands (never solid); ceiling damage hangs over open cells clear of the room's lamps
(their fittings would show through the dark of a hole), with rubble or fallen tiles under a hole and a failing light
under a hanging lamp, and only where the ceiling is the mall's grid it is made to hang from (GRID: not under a
boutique's coffers). Decay is the level's `wear` over the bay; leaks and a scorch its marks; the dead and flickering
lights the room's `lights`.

Drawn from the bay's own stream (its key and its level), so a bay wrecks the same way every time.
"""
import math
import random
import robotorium_kit as K
from retail_bays import TURN

LOOTED = {'rt_shop_gondola': 'rt_shop_gondola_looted', 'rt_shop_gondola_end': 'rt_shop_gondola_looted',
          'rt_shop_gondola_picked': 'rt_shop_gondola_looted', 'rt_shop_gondola_tall': 'rt_shop_gondola_tall_looted',
          'rt_shop_gondola_tall_end': 'rt_shop_gondola_tall_looted', 'rt_shop_wall_bay': 'rt_shop_wall_bay_looted',
          'rt_shop_wall_bay_picked': 'rt_shop_wall_bay_looted'}
FALLS = ('rt_shop_gondola', 'rt_shop_gondola_end', 'rt_shop_gondola_picked')          # low enough to push over
SMASHED = {'rt_shop_cabinet': 'rt_shop_cabinet_smashed', 'rt_shop_case': 'rt_shop_case_smashed',
           'rt_shop_checkout': 'rt_shop_checkout_wrecked', 'rt_shop_rail': 'rt_shop_rail_fallen'}
TIPS = ('rt_shop_table', 'rt_shop_tower', 'rt_shop_bin', 'rt_shop_rail_round', 'rt_shop_mirror', 'rt_shop_poster_stand',
        'rt_shop_dress_forms', 'rt_shop_waterfall', 'rt_shop_arch_rack', 'rt_shop_queue', 'rt_shop_endcap')
BREAKS = ('rt_shop_fabricator', 'rt_shop_print_bar', 'rt_shop_checkout_one', 'rt_shop_tower')
NOT_SOLID = ('rt_shop_rail_fallen',)
UNDER_HOLE = ('rt_wreck_rubble', 'rt_wreck_tiles')
GRID = ('rt_store', 'rt_store_soft', 'rt_store_wreck', 'rt_lobby')    # styles with the mall's ceiling grid (ceil_mp_grid),
#                                                                     which the ceiling's damage is made to hang from

# per level: shares of the bay's pieces changed; debris, as how many of each for a bay of 30 cells; the room's decay
LEVELS = {
    'touched': dict(loot=0.35, smash=0.3, fall=0.0, tip=0.15, broken=0.0, windows=0.0, keep=0.8,
                    floor={'rt_wreck_trash': 2, 'rt_wreck_trash_b': 1, 'rt_wreck_spill': 1, 'rt_wreck_tiles': 0.5},
                    ceiling={'rt_wreck_tiles_hanging': 0.7, 'rt_wreck_lamp_dangling': 0.7},
                    wear=dict(decay=0.25), lights=dict(dead=0.15, flicker=0.15), leaks=0, scorch=0),
    'ransacked': dict(loot=0.8, smash=0.75, fall=0.2, tip=0.5, broken=0.5, windows=0.35, keep=0.5,
                      floor={'rt_wreck_trash': 3, 'rt_wreck_trash_b': 2, 'rt_wreck_spill': 2, 'rt_wreck_tiles': 1,
                             'rt_wreck_boards': 1, 'rt_wreck_trolley': 1, 'rt_wreck_glass': 1, 'rt_wreck_lamp_fallen': 0.6},
                      ceiling={'rt_wreck_tiles_hanging': 1, 'rt_wreck_lamp_dangling': 1, 'rt_wreck_cables': 0.7,
                               'rt_wreck_ceiling_hole': 0.7},
                      wear=dict(decay=0.55, water=0.1, line=0.3), lights=dict(dead=0.45, flicker=0.35), leaks=1, scorch=0),
    'ruined': dict(loot=1.0, smash=1.0, fall=0.4, tip=0.9, broken=1.0, windows=0.75, keep=0.25,
                   floor={'rt_wreck_trash': 4, 'rt_wreck_trash_b': 3, 'rt_wreck_spill': 3, 'rt_wreck_tiles': 1.5,
                          'rt_wreck_boards': 2, 'rt_wreck_trolley': 1.5, 'rt_wreck_glass': 1.5, 'rt_wreck_lamp_fallen': 1.5},
                   ceiling={'rt_wreck_ceiling_hole': 1.6, 'rt_wreck_tiles_hanging': 1.5, 'rt_wreck_lamp_dangling': 1.5,
                            'rt_wreck_cables': 1.5},
                   wear=dict(decay=0.9, burn=0.15, water=0.15, line=0.4), lights=dict(dead=0.75, flicker=0.5),
                   leaks=2, scorch=1),
}
FAILING = {"color": [0.8, 0.92, 1.0], "energy": 0.55, "range": 5.0}                  # a hanging lamp still lit


def wreck(B, level):
    """Wreck bay B to `level` (LEVELS); its wear entry for the level's `wear`, or None for 'spared'."""
    if level == 'spared':
        return None
    W = LEVELS[level]
    rng = random.Random('%s %s' % (B.key, level))
    mine = [e for e in B.F.T if 'prop' in e and e.get('tag') == B.key]
    for e in mine:
        _change(e, W, rng)
    _windows(B, W, rng)
    B.room['lights'].update(W['lights'])
    _marks(B, W, rng)
    _strew(B, W, rng, mine)
    return dict(rect=[B.x0, B.y0, B.w, B.depth], spill=0, **W['wear'])


def _change(e, W, rng):
    """What became of one piece."""
    m = e['prop']
    if m in FALLS and e.get('blocks') and rng.random() < W['fall']:
        _swap(e, 'rt_shop_gondola_fallen')
    elif m in LOOTED and rng.random() < W['loot']:
        _swap(e, LOOTED[m])
    elif m in SMASHED and rng.random() < W['smash']:
        _swap(e, SMASHED[m])
        if e['prop'] in NOT_SOLID:
            e['solid'] = False
    elif m in BREAKS and rng.random() < W['broken']:
        e['broken'] = True
    elif m in TIPS and not e.get('holds') and rng.random() < W['tip']:
        e['tip'] = [rng.choice((90, -90)), 0] if rng.random() < 0.5 else [0, rng.choice((90, -90))]
        e['solid'] = False
    if e.get('holds'):                                       # what looters left
        slots = len(K.META[e['prop']].get('slots', []))
        e['holds'] = [h for h in e['holds'] if rng.random() < W['keep']][:slots] or e['holds'][:1]


def _swap(e, model):
    """Another model in its place; the picture places it no longer has left out."""
    e['prop'] = model
    have = K.META[model].get('pictures', {})
    if 'pictures' in e:
        e['pictures'] = {k: v for k, v in e['pictures'].items() if k in have}
        if not e['pictures']:
            del e['pictures']


def _windows(B, W, rng):
    """Some of its shop windows put in."""
    yf = B.y0 + B.depth if B.front == 's' else B.y0 - 1
    for i in range(B.w):
        x = B.cell(i, 0)[0]
        if (x, yf) not in B.doors and rng.random() < W['windows']:
            B.F.window((x, yf), model='rt_window_smashed')


def _marks(B, W, rng):
    for _ in range(W['leaks']):                                # rain coming through: down its back wall
        B.F.T.add({"mark": "leak", "at": list(B.cell(rng.randrange(B.w), B.depth - 1)), "wall": B.wall('back'),
                   "size": round(rng.uniform(1.5, 2.5), 1)})
    for _ in range(W['scorch']):                               # a fire someone made
        B.F.T.add({"mark": "scorch", "at": list(B.cell(rng.randrange(1, B.w - 1), rng.randrange(1, B.depth - 1))),
                   "size": 2.5, "strength": 0.8})


# ---------------------------------------------------------------------------------------------------- debris
def _centre(e):
    x, y = e['at']
    o = e.get('offset', [0, 0, 0])
    return (x * 4 + 2 + o[0], y * 4 + 2 + o[2])


def _box(e):
    """A piece's footprint as (x, z, half width, half depth, angle), from its model's size."""
    s = K.META[e['prop']].get('solid', [1, 1, 1])
    a = math.radians(90 * TURN.get(e.get('face', 'n'), 0) + e.get('turn', 0))
    x, z = _centre(e)
    return (x, z, s[0] / 2, s[2] / 2, a)


def _clear(p, r, boxes, placed):
    for (x, z, hw, hd, a) in boxes:                            # off every piece's footprint (by a margin)
        dx, dz = p[0] - x, p[1] - z
        u, v = dx * math.cos(a) + dz * math.sin(a), -dx * math.sin(a) + dz * math.cos(a)
        if abs(u) < hw + r * 0.45 and abs(v) < hd + r * 0.45:
            return False
    return all(math.hypot(p[0] - q[0], p[1] - q[1]) > (r + rq) * 0.65 for (q, rq) in placed)


def _count(rng, n, area):
    return int(n * area / 30.0 + rng.random())


def _strew(B, W, rng, mine):
    """Debris on the floor where it is clear, damage on the ceiling over open cells clear of the lamps."""
    blocked = {tuple(e['at']) for e in mine if e.get('blocks')}
    cells = [(i, j) for j in range(B.depth) for i in range(B.w) if B.cell(i, j) not in blocked]
    boxes = [_box(e) for e in B.F.T if 'prop' in e and e.get('tag', '').startswith(B.key)]
    placed = []
    area = B.w * B.depth
    li = B.room['lights']
    lamps = {c for c in (B.cell(i, j) for (i, j) in cells)
             if (c[0] + li['ox']) % li['every'] == 0 and (c[1] + li['oy']) % li['every'] == 0}
    up = [c for c in cells if B.cell(*c) not in lamps] if B.room['style'] in GRID else []
    rng.shuffle(up)
    for model, n in sorted(W['ceiling'].items()):
        for _ in range(_count(rng, n, area)):
            if not up:
                break
            i, j = up.pop()
            B.put(model, i, j, 'n', turn=90 * rng.randrange(4), solid=False, tag=B.key + '_wreck')
            if model == 'rt_wreck_ceiling_hole':
                under = rng.choice(UNDER_HOLE)
                B.put(under, i, j, 'n', turn=rng.randrange(360), solid=False, tag=B.key + '_wreck')
                placed.append((_cell_xz(B, i, j), _radius(under)))
            if model == 'rt_wreck_lamp_dangling':
                B.F.T.add({"light": dict(FAILING), "at": list(B.cell(i, j)), "y": 2.7, "flicker": 0.85,
                           "tag": B.key + '_wreck'})
    for model, n in sorted(W['floor'].items()):
        r = _radius(model)
        for _ in range(_count(rng, n, area)):
            for _try in range(40):
                i, j = rng.choice(cells)
                across, deep = rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)
                e = dict(at=list(B.cell(i, j)), offset=B.off(across, deep))
                p = _centre(e)
                if _clear(p, r, boxes, placed):
                    B.put(model, i, j, 'n', across=across, deep=deep, turn=rng.randrange(360), solid=False,
                          tag=B.key + '_wreck')
                    placed.append((p, r))
                    break


def _radius(model):
    s = K.META[model].get('solid', [1, 1, 1])
    return max(s[0], s[2]) / 2


def _cell_xz(B, i, j):
    x, y = B.cell(i, j)
    return (x * 4 + 2, y * 4 + 2)
