"""robotorium_a_court.py - what stands in Concourse A's open halls (the area spec's sections 3 and 4, "The Court"): the
two arcades' few places to hide (kiosks, planters, the footfall pillars), the Recycle Your Lazy Buddy and Ready-Made
Opinions kiosks, the ways in and out (the A shutter back to Landing Zone 1, the fire shutter to Landing Zone 2), and the
court: the Insult Factory's Composer and its charging ring, Heavy Fuel's counter and tables, the Troll Farm on its deck,
Area X's sealed gate and its intercom, the Overlook's terrace; below it the Undercroft and the Sump.

The Composer is the Balance Engine (two storeys of turning brass) until its own model is made; the Troll Farm's call
booths are evaluation booths; the telescopes are pedestals. What each does is robotorium_a_talk.py's.
"""
from robotorium_kit import W, KICK
import robotorium_kit as K
import robotorium_a_talk as T

A = 'a'


def w(key):
    return W(key, A)


def sign(F, key, at, face, size=24, y=3.0, color=K.ENAMEL, plate=K.NAVY_PLATE, **kw):
    """Words meant to last: enamel on a plate (or, plate None, paint or chalk on the wall)."""
    if plate:
        kw['plate'] = plate
    return F.T.sign(w(key), at, face, size, y, list(color), **kw)


def place(F):
    starts(F)
    arcades(F)
    composer(F)
    heavy_fuel(F)
    troll_farm(F)
    north_end(F)
    overlook(F)
    undercroft(F)


def starts(F):
    """The way in from Landing Zone 1 (its A shutter: the west end), and back; the fire shutter at the east end."""
    F.T.add({"start": True, "at": [2, 15], "face": "e"})
    F.T.add({"start": "lz1", "at": [2, 16], "face": "e"})
    F.put('shutter_roller', (1, 15), 'w', along=2.0, tag='a_shutter', use=T.back_to_lz1())
    sign(F, 'sign.welcome', (1, 14), 'e', 20, 3.1)
    F.put('shutter_blast', (69, 15), 'e', along=2.0, tag='fire_shutter', use=T.fire_shutter())
    F.T.sign(w('sign.fire_shutter'), [69, 17], 'w', 20, 2.6, list(K.RED), tag='fire_sign')    # a monitor: it changes
    F.T.add({"start": "lz2", "at": [68, 16], "face": "w"})


# ---------------------------------------------------------------- the arcades
KIOSKS = ((6, 14, 's', False), (12, 17, 'n', True), (20, 14, 's', False), (26, 17, 'n', True),     # West
          (47, 17, 'n', False), (53, 14, 's', False), (65, 17, 'n', True))                           # East
PILLARS = ((8, 14, 's'), (19, 14, 's'), (13, 17, 'n'), (19, 17, 'n'),
           (52, 14, 's'), (62, 14, 's'), (50, 17, 'n'), (63, 17, 'n'))


def totem(end):
    """A directory totem's lit faces: Landing Zone 1's YOU ARE HERE head, the plan with this totem marked, and the two
    arcades' shops (tools/pictures/robotorium_a_pictures.py)."""
    return {"head": "pictures/rt_totem_head.png", "a": "pictures/rt_a_totem_plan_%s.png" % end,
            "b": "pictures/rt_a_totem_west.png", "c": "pictures/rt_a_totem_east.png"}


def arcades(F):
    for x, y, face, fallen in KIOSKS:
        e = F.put('rt_mall_kiosk', (x, y), None, face=face, blocks=True, tag='kiosk')
        if fallen:
            e.update(tip=[0, 88], solid=False)
    for x, y in ((10, 15), (24, 16)):                                      # two dry planters
        F.put('ag_planter', (x, y), None, blocks=True, tag='planter', broken=True)
    for x, y, face in PILLARS:                                             # the footfall counters, racing
        wall = {'s': 'n', 'n': 's'}[face]
        F.put('pillar', (x, y), wall, out=-0.3, tag='footfall_pillar')
        F.T.sign(w('sign.footfall'), [x, y], face, 18, 2.2, list(K.RED), tag='footfall_counter',
                 count={"from": 41227918, "per_sec": 3})
    F.put('mp_vendor', (67, 15), None, face='w', blocks=True, broken=True, tip=[0, 80], solid=False)   # burnt-out cart
    F.put('rt_wreck_boards', (57, 16), None, face='n', tag='fallen_fascia')                           # a fallen fascia
    # the directories
    F.put('rt_totem', (3, 16), None, face='e', blocks=True, tag='directory', use=T.directory('w'), pictures=totem('w'))
    F.put('rt_totem', (44, 16), None, face='w', blocks=True, tag='directory', use=T.directory('e'), pictures=totem('e'))
    # Recycle Your Lazy Buddy, outside A5; Ready-Made Opinions in the East Arcade
    F.put('cu_reward', (7, 17), 's', tag='recycler', use=T.recycler())
    F.tag('recycler_spot', (7, 16))
    F.put('mp_kiosk', (61, 14), None, face='s', blocks=True, tag='ready_made', use=T.ready_made())
    # the two dead payment kiosks the Receipt Worms nest in
    for at in ((16, 16), (56, 15)):
        F.put('ag_kiosk', at, None, face='n', blocks=True, broken=True, tag='pay_kiosk')
    # the speakers the cicadas live in
    for at, face in (((14, 14), 's'), ((57, 17), 'n')):
        F.put('cu_speaker', at, {'s': 'n', 'n': 's'}[face], tag='arcade_speaker')


# ---------------------------------------------------------------- the court
RING = ((35, 14, 'n'), (36, 14, 'n'), (34, 15, 'w'), (34, 16, 'w'), (37, 15, 'e'), (37, 16, 'e'), (36, 17, 's'),
        (34, 17, 's'))


def composer(F):
    """The Insult Factory: the Composer between (35, 15) and (36, 16), its ring of charging pedestals (four Knife
    Fighters docked), the TODAY'S IMPORTS board, the velvet rope; the three coolant valves on its gallery and the
    master switch at its foot."""
    F.put('rt_balance_engine', (35, 15), None, face='s', offset=[2.0, 0, 2.0], blocks=True, tag='composer',
          use=T.composer_master())
    for n, (x, y, face) in enumerate(RING):
        e = {"station": "rb_station_knife", "at": [x, y], "face": face, "blocks": True, "tag": "ring"}
        if n % 2 == 0:
            e.update(actor='drone', tag='knives', faction='robots')
        F.T.add(e)
    for n, (x, y, wall) in enumerate(((34, 14, 'n'), (37, 15, 'e'), (34, 17, 'w'))):      # on the gallery (storey 1)
        F.put('cu_pump', (x, y), None, face={'n': 's', 'e': 'w', 'w': 'e'}[wall], floor=1, tag='valve_%d' % (n + 1),
              use=T.valve(n + 1))
    F.put('mp_kiosk', (33, 18), None, face='s', blocks=True, tag='imports', use=T.imports())
    F.put('rt_shop_queue', (37, 19), None, face='n', tag='velvet_rope')
    F.put('rt_shop_plinths', (33, 15), None, face='e', tag='barb', holds=['rt_a_golden_barb'])
    F.put('rt_hopper', (38, 16), None, face='w', blocks=True, tag='tile_hopper',
          use=T.cache('hopper', 'hopper', ['rt_a_word_tiles', 'rt_a_insult_chips', 'rt_a_word_tiles']))


def heavy_fuel(F):
    """Heavy Fuel, the food court, down the court's west side (under the Troll Farm's west gallery): the counter and
    its auto-chef, the menu board, the cans, the charging-pod chairs and low tables across the floor."""
    F.put('mp_autochef', (30, 9), 'w', tag='autochef', use=T.autochef())
    F.put('mp_vendor', (30, 11), 'w', tag='heavy_fuel', broken=True)
    F.put('rt_shop_checkout_one', (31, 10), None, face='e', tag='heavy_fuel',
          use=T.cache('till', 'till', ['chips', 'chips']))
    F.put('wk_drums', (30, 12), 'w', tag='cans')
    for x, y in ((33, 10), (33, 12), (32, 21), (38, 21)):
        F.put('mp_table', (x, y), None, tag='heavy_fuel_table', chairs=2)
    for x, y, face in ((34, 11, 'w'), (32, 23, 'n'), (39, 23, 'n')):
        F.put('cu_recliner', (x, y), None, face=face, tag='pod_chair')
    F.T.sign(w('sign.organics'), [33, 7], 's', 30, 3.4, list(K.ENAMEL), plate=K.NAVY_PLATE)


def troll_farm(F):
    """The Troll Farm on its deck along the court's north wall (storey 1): call booths, RATIO meters, the
    leaderboard, the supervisor's desk, the blooper-reel screen; the Greatest Troll in its case."""
    for x in (31, 33, 37, 41):
        F.put('cu_eval_booth', (x, 7), 'n', floor=1, tag='call_booth')
    for x in (32, 38):
        F.put('terminal_wall', (x, 7), 'n', floor=1, tag='ratio_meter')
    F.put('ex_desk', (34, 8), None, face='s', floor=1, tag='troll_desk', use=T.cache('desk', 'troll_desk', ['rt_chit']))
    F.put('an_tv', (36, 7), 'n', floor=1, tag='blooper', use=T.blooper())
    F.put('rt_shop_case', (40, 8), None, face='s', floor=1, blocks=True, tag='troll_case', holds=['rt_a_troll_trophy'])
    F.T.sign(w('sign.leaderboard'), [39, 7], 's', 20, 2.9, list(K.CYAN), floor=1)


def north_end(F):
    """Area X's gate (sealed, brass, AUTHORIZED LEADERSHIP ONLY) and its intercom; the two Mall Watch drones that
    keep it."""
    F.put('shutter_blast', (35, 7), 'n', along=2.0, tag='area_x_gate', use=T.area_x_gate())
    F.put('terminal_wall', (38, 7), 'n', tag='intercom', use=T.leadership())
    F.tag('area_x', (35, 8), (36, 8))
    sign(F, 'sign.area_x', (36, 7), 's', 26, 3.5, plate=K.RED_PLATE)
    sign(F, 'sign.intercom', (38, 7), 's', 16, 2.4)


def overlook(F):
    """The Overlook: Heavy Fuel's terrace at the court's south end, its two coin telescopes."""
    for x in (33, 38):
        F.put('ag_pedestal', (x, 30), 's', tag='telescope', use=T.telescope())
    sign(F, 'sign.overlook', (35, 30), 'n', 22, 2.8)
    for x in (31, 40):
        F.put('mp_table', (x, 28), None, tag='terrace', chairs=2)


def undercroft(F):
    """Storey -1: the pipes, the chalker's body at the Sump's edge, the third vent."""
    for x in (29, 40, 42):
        F.put('cu_pump', (x, 29), 'n', floor=-1, tag='pipes', broken=True)
    F.put('dead_scavenger', (36, 27), None, face='w', floor=-1, tag='chalker',
          use=T.cache('body', 'sump_body', ['fuel_cell', 'health', 'shells', 'rt_bolts']))
    F.put('nest', (34, 26), None, floor=-1, tag='vent_3')
    sign(F, 'sign.chalk_sump', (37, 30), 'n', 18, 1.6, color=(0.95, 0.95, 0.9), plate=None, floor=-1)
