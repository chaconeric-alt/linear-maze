"""robotorium_a_back.py - Concourse A's back of house furnished (the area spec's sections 5, 6 and 14): the north wing's
rooms west to east, the south wing's, the four safe rooms and their bolts, the high road on storey 1 (the Catwalk, the
Eye in the Sky walks, the upper stock, the Customer Experience Lab, the Retention Suite, the Department Store's upper
floor), with what is worth taking in each and the texts that tell what the mall did. The monsters are
robotorium_a_who.py's; what the panels do, robotorium_a_talk.py's.

Not here yet (the spec's phase 2 and 3): the DO NOT WANT barrels' Wunk, the one-way fire doors, the Dent Shop's booths
and hammer, the staff lines on the floor, the Ledge.
"""
from robotorium_kit import W
import robotorium_kit as K
import robotorium_a_talk as T
from robotorium_a_talk import cache, reading

A = 'a'
CHALK = (0.95, 0.95, 0.9)


def w(key):
    return W(key, A)


def sign(F, key, at, face, size=18, y=2.8, color=K.STENCIL, plate=K.NAVY_PLATE, **kw):
    if plate:
        kw['plate'] = plate
    return F.T.sign(w(key), list(at), face, size, y, list(color), **kw)


def place(F):
    north_west(F)
    north_east(F)
    south_west(F)
    south_east(F)
    upstairs(F)
    placards(F)


# ---------------------------------------------------------------- north, west of the court
def north_west(F):
    # Receiving: the dead freight lift, crates, the staff door to Landing Zone 1
    F.put('shutter_blast', (2, 1), 'n', tag='freight_lift', use=reading('lift', 'lift', 'lift.text'))
    sign(F, 'sign.freight', (2, 1), 's', 18, 3.6, plate=K.RED_PLATE)
    F.put('shutter_roller', (2, 5), 's', tag='staff_door_lz1', use=T.staff_door_lz1())
    F.T.add({"start": "receiving", "at": [2, 4], "face": "n"})
    sign(F, 'sign.staff_lz1', (2, 5), 'n', 16, 3.6)
    F.put('bk_crates', (1, 3), 'w', tag='receiving')
    F.put('crate', (3, 2), None, face='w', tag='cookie_crate', use=cache('crate', 'cookie_crate', ['cookies', 'cookies', 'fuel_cell']))
    F.put('pin_board', (3, 3), 'e', tag='manifest', use=reading('manifest', 'manifest', 'story.manifest'))
    # the custodial stockroom: the DO NOT WANT barrels, the supervisor dead among them
    for at in ((5, 1), (8, 1), (8, 3), (5, 3)):
        F.put('barrel', at, None, tag='do_not_want')
    F.put('dead_scavenger', (7, 2), None, face='w', tag='supervisor',
          use=cache('supervisor', 'supervisor', ['rt_staff_badge', 'rt_a_clipboard', 'rt_sanitizer', 'rt_sanitizer']))
    sign(F, 'sign.do_not_want', (5, 1), 's', 14, 2.0, color=K.RED, plate=K.YELLOW_PLATE)
    # the Staff Wellness Room (safe room 1)
    F.put('ag_sofa', (12, 1), 'n', tag='wellness')
    F.put('mp_vendor', (10, 1), 'n', tag='wellness_vendor', use=T.wellness_vendor())
    F.put('pin_board', (11, 1), 'n', tag='noticeboard', use=reading('notices', 'notices', 'story.notices'))
    F.put('locker', (10, 3), 'w', tag='first_aid', use=cache('first_aid', 'first_aid', ['health']))
    F.put('an_tv', (13, 3), 'e', tag='wellness_monitor', use=reading('monitor', 'monitor', 'monitor.corridor'))
    F.put('aw_lever', (12, 3), 's', tag='bolt_panel', use=T.bolt('bolt_wellness', 'wellness'))
    sign(F, 'sign.take_five', (13, 1), 's', 18, 2.9)
    # the Compactor Room: the press (live), the bins, the rats' nest under it
    F.trap('crusher', (17, 2), needs={"a_compactor": "on"}, period=4.0, damage=80, warn=1.0,
           pulse={"damage": 80, "type": "crush"}, tag='compactor')
    F.put('aw_lever', (15, 4), 'w', tag='compactor_button', use=T.compactor())
    F.put('nest', (18, 1), None, tag='rat_nest', use=cache('nest', 'rat_nest', ['rt_bolts', 'chips', 'rt_coolant']))
    for at in ((15, 1), (18, 4)):
        F.put('wk_drums', at, None, tag='bins')
    sign(F, 'sign.compactor', (16, 1), 's', 16, 3.2, color=K.RED, plate=K.YELLOW_PLATE)
    # the West Vent: the grille, chitin, egg cases
    F.put('nest', (21, 2), None, tag='vent_1')
    F.item('shells', (20, 1))
    # the Everything Mart stock hall: tall empty racks, the forklift, two Monoids on a smoke break
    for at in ((24, 1), (25, 1), (27, 1), (28, 1)):
        F.put('lt_shelf_hs', at, 'n', tag='em_racks')
    F.put('rt_wreck_trolley', (27, 4), None, face='w', tag='forklift',
          use=cache('forklift', 'forklift', ['fuel_cell_big']))
    F.put('locker', (28, 5), 'e', tag='staff_locker', use=cache('locker', 'staff_locker', ['cells', 'rt_coolant']))
    F.put('crate', (25, 4), None, tag='pallet')
    # the Heavy Fuel kitchen: fryers, the dish line, the cold store
    for at in ((30, 1), (31, 1)):
        F.put('stove', at, 'n', tag='fryer')
    F.put('prep_table', (33, 1), 'n', tag='dish_line')
    F.put('nest', (31, 3), None, tag='fryer_nest')
    F.put('locker', (34, 3), 'e', tag='cold_store', use=cache('cold', 'cold_store', ['rt_a_heavy_fuel', 'rt_a_heavy_fuel',
                                                                              'rt_coolant', 'rt_coolant']))
    # the Footfall Office: every counter in A reports here
    F.put('rt_cctv_bank', (39, 1), 'n', tag='footfall_wall', use=reading('counters', 'counters', 'counters.text'))
    sign(F, 'sign.footfall_qtd', (39, 1), 's', 20, 3.5, color=K.ENAMEL)
    F.put('ex_desk', (39, 3), None, face='s', tag='footfall_desk', use=reading('memo', 'memo', 'story.memo'))
    F.put('lt_box_ex', (41, 1), 'n', tag='footfall_box', use=cache('strongbox', 'footfall_box', ['rt_drawer', 'rt_chit']))
    F.put('cu_speaker', (37, 1), 'n', tag='office_speaker')


# ---------------------------------------------------------------- north, east of the court
def north_east(F):
    # Arena backstage: Fred's dressing room and the prize store
    F.put('rt_shop_mirror', (46, 1), None, face='s', tag='dressing_mirror')
    F.put('rt_shop_rail', (43, 1), 'w', tag='human_suits')
    F.put('lt_shelf_hs', (47, 3), 'e', tag='prize_store', holds=['rt_a_plush', 'rt_spine', 'rt_a_tickets'])
    F.put('rt_shop_checkout_one', (46, 3), None, face='w', tag='backstage_till', use=cache('till', 'till', ['chips', 'rt_chit']))
    sign(F, 'sign.smile', (45, 1), 's', 20, 3.0, color=K.PINK, plate=None)
    # the East Vent
    F.put('nest', (50, 2), None, tag='vent_2')
    # the Agreement Engine: racks humming in agreement
    for at in ((53, 1), (54, 1), (56, 1)):
        F.put('server_rack', at, 'n', tag='agreement_racks')
    F.put('server_rack', (55, 1), 'n', tag='agreement_engine', use=T.engine_rack())
    F.put('lt_box_ex', (53, 3), 'w', tag='engine_core', use=cache('rack', 'engine_core', ['rt_a_engine_core']))
    sign(F, 'sign.consensus', (56, 3), 'w', 16, 2.6, color=K.CYAN)
    # the print farm: printers still printing, arms that swing across the aisle
    for at in ((58, 1), (59, 1), (60, 1), (61, 1)):
        F.put('fabricator', at, 'n', tag='printer')
    F.trap('sweep', (59, 2), needs={"a_farm": "on"}, period=4.0, height=0.9, damage=12, tag='printer_arm')
    F.put('terminal_wall', (58, 3), 's', tag='farm_console', use=T.print_console())
    F.put('lt_box_ex', (61, 3), 'e', tag='output_tray', use=cache('tray', 'output_tray', ['rt_a_printed', 'rt_a_printed', 'cells']))
    # the Switchboard: the call-routing console, cable looms, the supervisor's desk
    F.put('rt_cctv_bank', (66, 1), 'n', tag='switchboard', use=T.switchboard())
    F.tag('switchboard', (66, 2))
    F.put('rt_wreck_cables', (64, 3), None, tag='looms')
    F.put('ex_desk', (69, 3), None, face='w', tag='switch_desk')
    F.put('lt_box_ex', (70, 1), 'e', tag='switch_box', use=cache('strongbox', 'switch_box', ['cells', 'cells', 'rt_drawer']))
    F.item('rt_a_card_1', (55, 5))                                      # the first comment card, in the east corridor


# ---------------------------------------------------------------- south, west of the court
def south_west(F):
    # the Hotbox: a coolant-vapour lounge in a cold fog
    F.trap('vent', (4, 27), period=3.0, on=2.4, damage=0, color=[0.75, 0.9, 1.0], afflict={'slow': 2}, tag='coolant_fog')
    for at, wall in (((1, 27), 'w'), ((5, 28), 's')):
        F.put('ag_sofa', at, wall, tag='hotbox_sofa')
    F.tag('hotbox_sofa', (2, 27))
    F.put('lt_box_ex', (1, 26), 'n', tag='stash_tin',
          use=cache('tin', 'stash_tin', ['rt_coolant', 'rt_coolant', 'rt_coolant', 'rt_coolant', 'shells']))
    # the Dent Shop: rust-spray booths and the big hammer arm (their workings are for later)
    for at in ((7, 26), (8, 26)):
        F.put('toilet_stall', at, 'n', tag='rust_booth')
    F.put('wk_press', (11, 27), 'e', tag='hammer_arm', blocks=True)
    F.put('lt_shelf_hs', (7, 28), 'w', tag='booth_shelf', holds=['rt_a_dent', 'rt_a_dent', 'rt_a_rust'])
    # the Counting Room (safe room 2): the safe, a counting machine, a cot
    F.put('lt_box_ex', (17, 26), 'e', tag='counting_safe', use=T.counting_safe())
    F.put('cu_machine_block', (14, 26), None, face='s', tag='counting_machine')
    F.put('bk_bunk', (17, 28), 'e', tag='cot')
    F.put('aw_lever', (13, 27), 'w', tag='bolt_panel', use=T.bolt('bolt_counting', 'counting'))
    # the staff toilets
    for at in ((19, 26), (20, 26)):
        F.put('toilet_stall', at, 'n', tag='toilets')
    sign(F, 'sign.graffiti', (19, 28), 'e', 14, 2.0, color=(0.2, 0.2, 0.25), plate=None)
    # the Couture stockroom: garment racks on a running track
    F.tag('garment_track', (24, 26), (27, 26), (27, 28), (24, 28))
    for at in ((24, 26), (27, 28)):
        F.put('rt_shop_rail_round', at, None, tag='garment_rack', solid=False,
              glide={"route": "garment_track", "speed": 0.9, "needs": {"a_track": "on"}})
    F.put('rt_shop_wardrobe', (28, 27), 'e', tag='couture_stock', use=cache('rail', 'couture', ['rt_a_designer', 'rt_a_designer']))
    sign(F, 'sign.hands', (26, 26), 's', 16, 2.9)
    # the west rim, and the Glimpse where its floor fell through
    F.put('cu_plaque', (17, 30), 's', tag='glimpse', use=T.glimpse())
    F.put('cu_plaque', (21, 30), 's', tag='glimpse', use=T.glimpse())
    sign(F, 'sign.chalk_1', (8, 30), 'n', 16, 1.4, color=CHALK, plate=None)


# ---------------------------------------------------------------- south, east of the court
def south_east(F):
    # the Feed closet: the breaker and its racks
    F.put('rt_breakers', (44, 26), 'n', tag='feed_breaker', use=T.feed_breaker())
    for at in ((43, 28), (44, 28)):
        F.put('server_rack', at, 's', tag='feed_racks')
    # the Receipt Archive: every receipt, in drifts
    for at in ((48, 26), (50, 27)):
        F.put('rt_wreck_trash_b', at, None, tag='receipt_drift')
    F.put('lt_box_ex', (48, 28), 'w', tag='receipts', use=cache('receipts', 'receipts', ['rt_a_receipt']))
    sign(F, 'sign.retain', (49, 26), 's', 16, 2.9)
    # the Display Shelter (safe room 3): its door outside in Bunker Down, the owner at his desk
    F.put('terminal_wall', (53, 24), 's', tag='shelter_door', use=T.shelter_door())
    for at in ((52, 27), (52, 28)):
        F.put('bk_bunk', at, 'w', tag='shelter_bunk')
    F.put('locker', (56, 26), 'e', tag='shelter_locker', use=cache('locker', 'shelter_a', ['rt_a_ration', 'rt_a_ration', 'gas_mask']))
    F.put('locker', (56, 27), 'e', tag='shelter_locker', use=cache('locker', 'shelter_b', ['rt_a_ration', 'rt_a_ration', 'health', 'health']))
    F.put('ex_desk', (54, 28), None, face='n', tag='owner_desk', use=reading('diary', 'diary', 'story.diary'))
    F.put('dead_scavenger', (55, 28), None, face='w', tag='owner')
    F.put('an_tv', (53, 26), 'n', tag='periscope', use=reading('periscope', 'periscope', 'periscope.text'))
    F.put('lt_shelf_hs', (56, 28), 'e', tag='shelter_shelf', holds=['rt_a_radio'])
    F.put('aw_lever', (55, 26), 'n', tag='bolt_panel', use=T.bolt('shelter_vault', 'shelter'))
    sign(F, 'sign.shelter', (52, 26), 's', 16, 3.2)
    # the Meat Drag workshop: dead sewing robots, a latex vat, skin-suit forms
    for at in ((58, 26), (59, 26)):
        F.put('cu_machine_block', at, None, face='s', tag='sewing_robot', broken=True)
    F.put('wk_vat', (62, 27), None, tag='latex_vat')
    F.put('rt_mannequin_pink', (61, 28), None, face='n', tag='skin_form')
    F.put('rt_shop_rail', (58, 28), 'w', tag='suit_rack', use=cache('rack', 'small_suit', ['rt_a_meat_suit_small']))
    # the Department Store stock hall: racks of boxed stock
    for x in (64, 66, 68, 70):
        F.put('lt_shelf_hs', (x, 26), 'n', tag='boxed_stock', holds=['rt_scanner', 'rt_multitool'] if x % 4 else ['cells', 'rt_drive'])
    F.put('lt_shelf_hs', (70, 28), 'e', tag='boxed', holds=['find:armor'])


# ---------------------------------------------------------------- storey 1
def upstairs(F):
    up = dict(floor=1)
    F.put('cu_speaker', (28, 5), 'n', tag='catwalk_speaker', **up)
    sign(F, 'sign.chalk_2', (20, 5), 's', 14, 1.4, color=CHALK, plate=None, floor=1)
    # the west Eye in the Sky: the monitors at its west end
    F.put('rt_cctv_bank', (1, 12), 'w', tag='eye_monitors', use=T.monitors(), **up)
    # the upper stock: overflow on a mezzanine of racks
    for at in ((20, 7), (22, 7), (26, 7), (28, 7)):
        F.put('lt_shelf_hs', at, 'n', tag='upper_stock', holds=['rt_coolant', 'cells'] if at[0] < 24 else ['rt_bolts', 'shells'], **up)
    F.put('crate', (21, 10), None, tag='upper_crate', use=cache('crate', 'upper', ['health', 'bullets']), **up)
    # the Customer Experience Lab: a mock shop of mannequins behind one-way glass
    for n, at in enumerate(((54, 8), (55, 9), (57, 8), (58, 9), (60, 8))):
        F.put(('rt_mannequin_blue', 'rt_mannequin_pink', 'rt_mannequin_stylish', 'rt_mannequin_yellow')[n % 4], at, None,
              face='s', tag='lab_mannequin', **up)
    for at in ((53, 10), (61, 10)):
        F.put('mp_seats', at, None, face='n', tag='observers', **up)
    F.put('pin_board', (56, 7), 'n', tag='comment_wall', use=reading('cards', 'cards', 'story.cards'), **up)
    # the Retention Suite (safe room 4)
    F.put('mp_vendor', (68, 7), 'n', tag='cooler', use=T.cooler(), **up)
    F.put('chair_plain', (65, 8), None, face='s', tag='bolted_chair', **up)
    F.put('aw_lever', (67, 10), 's', tag='bolt_panel', use=T.bolt('bolt_retention', 'retention'), **up)
    sign(F, 'sign.retained', (64, 7), 's', 16, 2.9, floor=1)
    # the east Eye in the Sky ends at the staff door into Landing Zone 2
    F.put('shutter_roller', (69, 12), 'e', tag='lz2_staff_door', use=T.lz2_staff_door(), **up)
    # the Department Store upstairs: homeware and the Cash Office
    for at in ((64, 19), (65, 19), (66, 19)):
        F.put('lt_shelf_hs', at, 'n', tag='homeware', holds=['rt_a_designer'] if at[0] == 65 else ['rt_drive'], **up)
    F.put('lt_box_ex', (69, 24), 'e', tag='cash_office', use=cache('strongbox', 'cash_office', ['rt_a_cash', 'chips', 'chips']), **up)
    F.put('rt_shop_case', (68, 24), None, face='n', blocks=True, tag='cash_case', holds=['find:weapon'], **up)
    F.put('ex_desk', (68, 23), None, face='w', tag='cash_desk', **up)


def placards(F):
    """The back of house's own signs: STAFF ONLY on its doors, the lying plans, the scenic exits, the closed
    corridor."""
    for at, face in (((5, 7), 's'), ((27, 7), 's'), ((55, 7), 's'), ((4, 24), 'n'), ((61, 24), 'n')):
        sign(F, 'sign.staff_only', at, face, 13, 3.3)
    F.put('pin_board', (8, 5), 'n', tag='plan_west', use=T.plan('west'))
    F.put('pin_board', (57, 5), 'n', tag='plan_east', use=T.plan('east'))
    sign(F, 'sign.closed', (10, 5), 'n', 16, 2.9, plate=K.RED_PLATE)
    for at, face in (((9, 5), 's'), ((61, 5), 's'), ((12, 30), 'n'), ((60, 30), 'n')):
        sign(F, 'sign.exit', at, face, 14, 3.4, color=(0.3, 1.0, 0.4))
    sign(F, 'sign.line', (5, 5), 's', 14, 1.0, color=K.ENAMEL, plate=None)
