"""kits_cafe.py - THE EXALTED CUP (kit `cafe`, tag cf): an Age of War coffee chain's walls, floors, ceilings and
furniture, made from Marco's design guides and picture sheets (Dec 2026) as an alternative to the Anomalous
Structure's coffee shop (game.json "looks": the title screen turns it on). The design notes are in cafe_parts.py; the
pieces are in kits_cafe_tiles.py, kits_cafe_furniture.py, kits_cafe_machines.py and kits_cafe_machines2.py; the
printed and lit pictures they share are painted by cafe_art.py into kits/cafe/art/cf_graphics.png.

    MZ_KITS=cafe python3 build_all.py          (or: blender -b -P build_all.py with MZ_KITS=cafe)"""
from cafe_parts import MATS
from kits_cafe_tiles import TILES, META
from kits_cafe_furniture import FURNITURE
from kits_cafe_machines import cf_counter, cf_till, cf_stim, cf_barista
from kits_cafe_machines2 import MACHINES2

PROPS = dict(FURNITURE)
PROPS.update({'cf_counter': cf_counter, 'cf_till': cf_till, 'cf_stim': cf_stim, 'cf_barista': cf_barista})
PROPS.update(MACHINES2)
KITS = {'cafe': dict(mats=MATS, tiles=TILES, props=PROPS, meta=META)}
