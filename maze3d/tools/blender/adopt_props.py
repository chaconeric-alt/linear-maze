"""Every outside furniture model, in one table: run this to (re)make them all and write their entries into each kit's
kit.json ("models"). Sources live in kits/<kit>/source/ (kept out of the project zip).
    python3 adopt_props.py [id ...]
Add a line per new model: (kit, id, source file, name shown by Identify, options for adopt_prop.adopt)."""
import sys, os, json
import adopt_prop

ROOT = adopt_prop.ROOT
PROPS = [
    # the Kaveros chairs (Tripo, Nov 12): all four ride a floor rail and face the engine's front as delivered
    ('hightech', 'ht_chair_ops',     'chair_ops.glb',     "Operator's Chair", dict(height=1.45)),
    ('hightech', 'ht_chair_command', 'chair_command.glb', 'Command Chair',    dict(height=1.6)),
    ('hightech', 'ht_chair_cockpit', 'chair_cockpit.glb', 'Cockpit Chair',    dict(height=1.5)),
    ('hightech', 'ht_chair_throne',  'chair_throne.glb',  'Throne Chair',     dict(height=1.75)),
    # the wall terminals (Tripo, Nov 22; Eric's replacements for the made one): hung on a wall by their backs, the
    # screen text set where each model's screen is. Delivered at 1.9 million triangles and 4K textures each; the
    # sources kept here are thinned to 200k with 2K textures, and the game's copies to 12k with 1K.
    ('hightech', 'terminal_wall',   'terminal_scifi.glb', 'Wall Terminal',    dict(height=1.9, yaw=90, tris=12000, tex=1024, wall=True,
        meta={'screen': {'at': [0, 1.36, 0.8], 'size': [0.55, 0.42], 'tilt': 20}})),
    ('hightech', 'terminal_wall_b', 'terminal_tall.glb',  'Tall Wall Terminal', dict(height=2.1, yaw=-90, tris=12000, tex=1024, wall=True,
        meta={'screen': {'at': [0.02, 1.53, 0.6], 'size': [0.3, 0.28], 'tilt': 10}})),
    # a dead Alpha Soldier on its back (Tripo, 5 Dec; Eric's replacement for the sitting dead scavenger in the Carbon
    # House's alcoves, where its fuel cell is pulled): 1.9 m long like a standing one, its feet to the front (-Y);
    # delivered at 19,400 triangles and 2K maps, kept to 6,000 and 1K: five lie in one room
    ('warbunker', 'aw_fallen_alpha', 'Fallen_Alpha_Soldier.glb', 'Fallen Alpha Soldier', dict(fit=(1.4, 1.9, 0.6), tris=6000, tex=1024)),
    # the Nest (Tripo, 5 Dec; Eric's replacement for the code-built one: the Carbon House's cricket nests, Deepworks'
    # and the Anomalous Structure's, a danger zone's alarm): a round mound of egg sacs in veined flesh ringed with hooked
    # spines, made standing up, so laid on its back (pitch). 1.5 m across, 0.45 tall: under the 1.4 m of solid that
    # would shut its cell to walking. Its green glow kept. Tripo's 4,944 triangles kept, its map 1K.
    ('hightech', 'nest', 'Nest.glb', 'Nest', dict(fit=(1.5, 1.5, 1.0), pitch=-90, tris=6000, tex=1024,
        meta={'light': {'color': [0.3, 0.9, 0.15], 'energy': 0.7, 'range': 4, 'at': [0, 0.6, 0]}})),
    # SVELTE's accessories wall (Hunyuan 3D, 9 Dec; Eric: "a shelving unit with some items that could stand on the side
    # walls ... a still asset"): shelves of boxed goods either side of a lit panel with a screen, made lying 1.11 x 0.45
    # x 0.08, its front to -Y. Delivered at 500,000 triangles and a 4K map; the source kept here is thinned to 120k
    # (its 4K map kept), the game's copy to 16k with a 2K map (its pictures hold up: compared flat-lit against the
    # original; baking the colour onto UVs of its own blurred them). 2.7 m tall, so 6.5 m along the wall; it stands
    # with its back to it. Its map a third darker: its teal glared under SVELTE's warm lamps.
    ('robotorium', 'rt_shelf_wall', 'svelte_shelves.glb', 'Accessories Wall', dict(height=2.7, tris=16000, tex=2048, wall=True, shade=0.65)),
    # its partner for the opposite wall (Tripo, 9 Dec, delivered as FBX and written as GLB by Blender to keep here):
    # gadgets, lava lamps and lotions either side of a dark panel with a readout screen, made lying 1.0 x 0.40 x 0.13.
    # 9,195 triangles, kept; its 4K map 2K and as much darker as its partner's. 2.7 m tall like it, so 6.8 m long.
    ('robotorium', 'rt_shelf_wall_b', 'svelte_shelves_b.glb', 'Lifestyle Wall', dict(height=2.7, tris=12000, tex=2048, wall=True, shade=0.65)),
]

if __name__ == '__main__':
    only = sys.argv[1:]
    for kit, pid, src, name, opt in PROPS:
        if only and pid not in only:
            continue
        args = {k: v for k, v in opt.items() if k != 'meta'}
        entry = adopt_prop.adopt(os.path.join(ROOT, 'kits', kit, 'source', src), kit, pid, **args)
        entry['name'] = name
        entry.update(opt.get('meta', {}))
        p = os.path.join(ROOT, 'kits', kit, 'kit.json')
        k = json.load(open(p))
        k.setdefault('models', {})[pid] = entry
        json.dump(k, open(p, 'w'), indent=1)
