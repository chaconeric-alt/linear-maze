"""kits_warbunker.py - THE WAR BUNKER (kit `warbunker`, tag aw): Marco's Age of War bunker sheet (Dec 2026) as walls,
floors, ceilings and machines, an alternative to the Bunker's look (game.json "looks": the title screen turns it on);
its monster, the Security Scanning Node, is in actors_warbunker.py. The design notes are in warbunker_parts.py; the
pieces in kits_warbunker_tiles.py, kits_warbunker_props.py (the wall machines) and kits_warbunker_props2.py (the
standing ones); the stencils, screens and labels they share are painted by warbunker_art.py into
kits/warbunker/art/aw_graphics.png.

    MZ_KITS=warbunker python3 build_all.py          (the monster: MZ_ACTORS=aw_node)"""
from warbunker_parts import MATS, ATLAS
from kits_warbunker_tiles import TILES, META
from kits_warbunker_props import PROPS
from kits_warbunker_props2 import PROPS2

KITS = {'warbunker': dict(mats=MATS, tiles=TILES, props=dict(PROPS, **PROPS2), meta=META, atlas=ATLAS)}
