"""kits_clinic.py - THE AGE OF WAR CLINIC (kit `clinic`, tag md): Marco's medical sets (Dec 2026) as walls, floors,
ceilings and machines, an alternative to the Hospital's look (game.json "looks": the title screen turns it on); its
robots are in actors_clinic.py. The design notes are in clinic_parts.py; the pieces in kits_clinic_tiles.py,
kits_clinic_props.py and kits_clinic_props2.py; the screens and plates they share are painted by clinic_art.py into
kits/clinic/art/md_graphics.png.

    MZ_KITS=clinic python3 build_all.py          (the robots: MZ_ACTORS=md_injector,md_nurse_bot)"""
from clinic_parts import MATS, ATLAS
from kits_clinic_tiles import TILES, META
from kits_clinic_props import PROPS
from kits_clinic_props2 import PROPS2

KITS = {'clinic': dict(mats=MATS, tiles=TILES, props=dict(PROPS, **PROPS2), meta=META, atlas=ATLAS)}
