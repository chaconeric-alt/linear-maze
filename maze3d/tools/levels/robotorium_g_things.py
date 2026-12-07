"""robotorium_g_things.py - what stands, waits and lies on the Robotorium's Ground Floor (robotorium_ground.py lays out
the rooms; this puts things in them), wing by wing: the dock and Receiving; the Depot, the lockers and Dispatch; the
core (Maintenance Control, the Server Hall, the Gyro Hall, the Cooling Plant, Security Control, Holding and the Guard
Lockers); the Returns Cage and the lobbies. Every line of text is a key into words/robotorium.json (W).
"""
from robotorium_kit import W, msg, flag, fx, opt, panel, KICK, CYAN, RED, PINK, STENCIL, DARK
from robotorium_kit import NAVY_PLATE, RED_PLATE, YELLOW_PLATE
LOGO = {"file": "pictures/rt_rewards_logo.png", "height": 100}          # Rewards' letterhead (tools/pictures/robotorium_pictures.py)
CARD = {"file": "pictures/rt_reward_card.png", "at": "side", "width": 200}      # the card, as a new member is shown it

MONSTERS = 'monsters'          # the bugs' side here: the Scrubbers go to war with it when pest control resumes
LP = {"gf_security": "on"}
POST = {"gf_guard": "on_duty"}


def place(F):
    dock(F)
    depot_and_north(F)
    core(F)
    security(F)
    lobbies(F)


# ---------------------------------------------------------------- the Loading Dock and Receiving
def dock(F):
    F.T.add({"start": True, "face": "n", "at": [18, 35]})
    F.put('rt_door_broken', (18, 35), 's', solid=False, tag='way_out',               # the bunker door, bent half open
          use=dict(type='effects', prompt=W('prompt.leave'), effects=[fx('end', title=W('leave.title'), text=W('leave.text'))]))
    F.sign('sign.bunker_door', (19, 35), 'n', size=30, y=3.3, plate=NAVY_PLATE)
    F.sign('sign.deliveries', (14, 34), 'e', size=40, color=STENCIL, painted=True)
    F.sign('sign.overdue', (23, 34), 'w', size=30, color=RED, count={"from": 41206, "per_day": 1, "per_sec": 0})  # its days
    F.put('bk_crates', (15, 33), 'n')
    F.put('bk_crates', (21, 35), 's')
    F.put('crate', (16, 35), None, offset=[0.6, 0, 0.4], turn=20)
    F.item('fuel_cell', (20, 34))
    F.item('fuel_cell', (15, 35))
    F.actor('rt_cicadas', (17, 33), tag='cicadas', still=True)            # in the ceiling speaker
    F.put('cu_speaker', (16, 33), 'n')                                     # (on the wall beside the open front, not across it)
    # Receiving: the conveyor loop round the middle row, through the scanner arch, its west end under the caved-in
    # drop-off where the deliveries came down (Eric's testers, 7 Dec)
    for x in range(15, 22):
        F.T.add({"belt": "E", "at": [x, 31], "tag": "belt", "off": "rt_belt_off"})
        F.T.add({"belt": "W", "at": [x + 1, 29], "tag": "belt", "off": "rt_belt_off"})
    F.T.add({"belt": "N", "at": [22, 31], "tag": "belt", "off": "rt_belt_off"})
    F.T.add({"belt": "N", "at": [22, 30], "tag": "belt", "off": "rt_belt_off"})
    F.T.add({"belt": "S", "at": [15, 29], "tag": "belt", "off": "rt_belt_off"})
    F.T.add({"belt": "S", "at": [15, 30], "tag": "belt", "off": "rt_belt_off"})
    F.put('arch_toll', (19, 31), None, face='e', tag='arch',
          walk={"cost": 0, "cooldown": 1.0, "sound": "rt_unpaid", "color": [1.0, 0.25, 0.15],
                "effects": [fx('hurt', amount=5, kind='shock'), msg(W('arch.unpaid'), 'warn')]})
    F.sign('sign.scanned', (20, 29), 's', size=26, color=CYAN, y=2.8)
    loop = [(x, 31) for x in range(17, 22)] + [(22, 31), (22, 30)] + [(x, 29) for x in range(22, 14, -1)] + [(15, 30), (15, 31), (16, 31)]
    F.tag('belt_loop', *loop)                                             # the belt's loop, the way it runs (E15)
    F.put('crate', (17, 31), None, tag='belt_crate', glide={"route": "belt_loop", "speed": 1.8, "off": "rt_belt_off"},
          use=dict(type='read', prompt=W('prompt.crate'), kicker=KICK, title=W('title.crate'), text=W('story.crate')))
    F.cache('dead_scavenger', (20, 30), None, 'courier', 'courier', ['rt_reward_card', 'rt_float', 'rt_scanner'], face='w', tag='courier')
    F.put('rt_collapse', (15, 29), None, blocks=True)                     # the old drop-off, caved in: the belts run under it
    F.put('lt_shelf_bk', (14, 35), 'w', holds=['ch_watch'])
    F.put('lt_shelf_bk', (23, 33), 'e', holds=['fuel_cell', 'rt_bolts'])
    F.put('typewriter_desk', (23, 29), 'e', tag='belt_switch', use=panel(
        W('prompt.belt'), W('belt.title'), W('belt.text').replace('{sys:gf_conveyor}', 'RUNNING'), [
            opt(W('belt.stop'), [flag('rt_belt_off'), fx('disable', tag='belt')], W('belt.stop_r'), once=True)],
        kicker=W('belt.kicker')))
    F.put('cu_kiosk_shop', (23, 31), 'e', hp=60, tag='cod',
          use=dict(type='cache', prompt=W('prompt.cod'), text=W('text.cod'), loot=[dict(item='rt_cod')]),
          restock={"every": 1, "max": 3, "makes": ["rt_worm"]})
    F.sign('sign.cod', (23, 30), 'w', size=24, color=PINK)
    for at in ((22, 30), (21, 30), (22, 31)):
        F.actor('rt_worm', at, lounge='none')
    for at in ((16, 29), (21, 29)):
        F.actor('roach', at, perch='ceiling', faction=MONSTERS)
    F.actor('rt_rat', (17, 30), faction=MONSTERS)


# ---------------------------------------------------------------- the Custodial Depot, the Staff Lockers, Dispatch
def depot_and_north(F):
    F.cache('locker', (5, 19), 'n', 'tool_cage', 'tool_cage', ['rt_bus_jumper', 'rt_toolbox', 'rt_sanitizer'], tag='tool_cage')
    F.put_on_face('lt_shelf_wk', (4, 20))                                 # along the pyramid's face
    F.sign('sign.tool_cage', (6, 19), 's', size=24, y=2.6, plate=NAVY_PLATE)
    F.put('nest', (5, 21), None)
    F.put('aw_fallen_alpha', (4, 21), None, turn=70, solid=False)                    # MOP-3, split open
    for at, perch in (((5, 22), 'floor'), ((6, 21), 'floor'), ((4, 22), 'wall'), ((6, 22), 'wall')):
        F.actor('roach', at, perch=perch, faction=MONSTERS, tag='nest_roach')
    F.cache('bk_crates', (7, 19), 'n', 'signs', 'signs', ['rt_wet_floor_sign', 'rt_wet_floor_sign'], tag='sign_stack')
    F.sign('sign.picket', (5, 25), 'n', size=34, color=STENCIL, painted=True)
    talk = {"kicker": W('scrubbers.kicker'), "open": [W('scrubbers.open')], "greet": W('scrubbers.greet'),
            "options": [opt(W('scrubbers.why'), result=W('scrubbers.why_r')),
                        opt(W('scrubbers.anyway'), result=W('scrubbers.anyway_r')),
                        opt(W('scrubbers.dead'), result=W('scrubbers.dead_r')),
                        opt(W('scrubbers.bye'), result=W('scrubbers.bye_r'), close=True)],
            "after": [{"when": "rt_pest_resumed", "open": [W('scrubbers.after')]}]}
    for at, name in (((6, 24), 'mop7'), ((7, 24), 'mop9')):
        F.actor('rt_scrubber', at, faction='cleaners', tag='scrubbers', lounge='none', talk=talk)
    # the Staff Lockers
    F.cache('locker', (13, 9), 'n', 'locker', 'locker', ['rt_hard_hat'], tag='hat_locker')
    F.cache('locker', (14, 9), 'n', 'locker', 'locker', ['cookies'], tag='cookie_locker')
    F.cache('locker', (15, 9), 'n', 'locker', 'locker', ['rt_coolant'])
    F.cache('locker', (13, 12), 's', 'locker', 'locker', ['rt_chit'])
    F.put('locker', (14, 12), 's')
    F.put('locker', (15, 12), 's')
    F.put('mp_bench', (14, 11), None, face='s')
    F.cache('pin_board', (16, 10), 'e', 'notice', 'notice', ['rt_plaque'])
    F.sign('sign.month', (16, 9), 'w', size=22, y=2.6)
    F.sign('sign.clean', (13, 11), 'e', size=22, color=STENCIL, plate=NAVY_PLATE)
    # Dispatch
    F.put('signals_desk', (23, 9), 'n')
    F.put('server_rack', (25, 9), 'n')
    F.put('server_rack', (25, 10), 'e')
    F.cache('bk_crates', (25, 12), 's', 'bins', 'bins', ['rt_capsule_req', 'rt_capsule_bulletin', 'rt_capsule_mop3',
                                                        'circuit', 'rt_capsule_float'])
    F.cache('crate', (22, 12), None, 'nest', 'nest', ['rt_locket'], tag='rat_nest')
    F.sign('sign.dispatch', (22, 10), 'e', size=26, color=CYAN, plate=NAVY_PLATE)
    F.sign('sign.lift3', (18, 9), 'e', size=26)


# ---------------------------------------------------------------- Maintenance Control, the Server Hall, the Gyro Hall, the Cooling Plant
def core(F):
    bus = [
        opt(W('breakers.lights'), [fx('system', system='gf_lights', to='on')], unless='rt_lights_on', close=True),
        opt(W('breakers.lifts'), [fx('system', system='gf_lifts', to='on')], close=True),
        opt(W('breakers.security'), [fx('system', system='gf_security', to='on')], unless='rt_security_on', close=True),
        opt(W('breakers.fit'), [fx('system', system='gf_jumper', to='fitted'), flag('rt_jumper_fitted')], W('breakers.fit_done'),
            carrying='rt_bus_jumper', missing=W('breakers.no_jumper'), unless='rt_jumper_fitted'),
    ]
    F.put('rt_breakers', (16, 16), 'n', tag='breakers', use=panel(W('prompt.breakers'), W('breakers.title'),
          W('breakers.text'), bus, kicker=W('breakers.kicker')))
    F.sign('sign.breakers', (17, 16), 's', size=18, y=2.8, color=STENCIL, plate=RED_PLATE)
    term = [opt(W('terminal.resume'), [fx('system', system='gf_pest', to='resumed')], W('pest.resumed'), unless='rt_pest_resumed'),
            opt(W('terminal.status'), result=W('terminal.status_text')),
            opt(W('terminal.log'), result=W('terminal.log_text')),
            opt(W('terminal.lifts'), result=W('terminal.lifts_text'))]
    F.put('terminal_desk', (12, 16), 'n', tag='terminal', needs={"gf_lights": "on"}, screen=W('sign.status_dark'),
          use=panel(W('prompt.terminal'), W('terminal.title'), W('terminal.text'), term, kicker=W('terminal.kicker')))
    F.put('aw_security', (19, 16), 'n', needs={"gf_lights": "on"}, screen=W('sign.status'))
    F.cache('wk_bench', (20, 18), 'e', 'workbench', 'workbench', ['rt_multitool', 'fuel_cell', 'fuel_cell'])
    F.put('rt_hopper', (14, 17), None, tag='hopper',
          use=dict(type='read', prompt=W('prompt.hopper'), kicker=KICK, title=W('sign.hopper'), text=W('text.hopper')))
    # the Server Hall: racks in aisles, the Footfall Mirror, the flooded aisle live with SECURITY
    for x in (23, 25):
        for y in (17, 19):
            F.cache('server_rack', (x, y), None, 'racks', 'racks', ['rt_blade'], face='e')
    F.cache('server_rack', (27, 16), 'e', 'mirror', 'mirror', ['rt_drive'], lit=True)
    F.sign('sign.mirror', (27, 17), 'w', size=20, color=CYAN, y=2.8)
    for x in range(22, 28):
        F.trap('shock', (x, 21), damage=10, period=0.5, needs=LP, bare=True)        # live water, no plates (E17)
    for at in ((24, 18), (26, 20), (22, 19)):
        F.actor('roach', at, perch='ceiling' if at[0] == 24 else 'floor', faction=MONSTERS)
    F.T.add({"prop": "floor_grate", "at": [26, 16], "blocks": False, "solid": False,
             "restock": {"every": 3, "max": 6, "makes": ["roach"]}}) if 'floor_grate' in F.T.meta else None
    # the Gyro Hall: the Balance Engine under the point, Brace by the door
    F.put('rt_balance_engine', (18, 23), None, blocks=True, tag='engine')
    F.trap('ring', (18, 23), radius=2.2, height=1.2, damage=30, knock=12, tag='ring')          # inside the rail (E13)
    F.sign('sign.engine', (18, 25), 'n', size=22, y=2.2, plate=NAVY_PLATE)                   # on the hall's south wall, facing it
    F.sign('sign.hard_hat', (19, 20), 's', size=40, color=DARK, y=3.4, plate=YELLOW_PLATE)
    F.sign('sign.incidents', (20, 21), 'w', size=22, y=3.0, color=RED)
    F.put('pin_board', (20, 22), 'e', use=dict(type='read', prompt=W('prompt.incidents'), kicker=KICK,
          title=W('title.incidents'), text=W('story.incidents')))
    F.cache('lt_box_wk', (17, 21), 'w', 'toolbox', 'toolbox', ['rt_brace_toolbox'])
    F.item('rt_coins', (18, 23), offset=[1.4, 0, 0.5], tag='well_coins')             # glinting in the well, inside the ring
    hail = {"group": "brace", "reach": 6, "wait": 30,
            "talk": {"kicker": W('brace.kicker'), "open": [W('brace.open')], "sound": "rt_brace",
                     "options": [opt(W('brace.hat'), [fx('pacify', tag='brace')], W('brace.hat_r'), carrying='rt_hard_hat', final=True),
                                 opt(W('brace.none'), [fx('hail', group='brace', to='fight')], W('brace.none_r'), close=True),
                                 opt(W('brace.where'), result=W('brace.where_r'))]}}
    talk = {"kicker": W('brace.kicker'), "open": [W('brace.hat_r')], "greet": W('brace.greet'),
            "options": [opt(W('brace.machine'), result=W('brace.machine_r')), opt(W('brace.report'), result=W('brace.report_r'))]}
    F.T.add({"station": "rb_station_custodian", "actor": "rt_brace", "at": [17, 20], "face": "s", "tag": "brace",
             "keep_to": "gyro", "hail": hail, "talk": talk})
    # the Cooling Plant: three steam jets and the valve
    for y in (23, 24, 25):
        F.trap('flame', (24, y), period=5.0, on=2.0, damage=12, off='rt_steam_off', phase=(y - 23) * 0.4)
    shut = [flag('rt_steam_off'), fx('sign', tag='coolant_sign', text=W('sign.coolant_off'))]     # (the status screen too)
    F.put('rt_valve', (27, 25), 'e', tag='valve', use=panel(W('prompt.valve'), W('valve.title'), W('valve.text'),
          [opt(W('valve.shut'), shut, W('valve.shut_r'), once=True, call='open_up')],   # (its wheel turns)
          kicker=W('valve.kicker')))
    F.sign('sign.coolant', (27, 23), 'w', size=20, color=RED, tag='coolant_sign')      # (nominal once the valve is shut)
    F.put('dead_scavenger', (25, 24), None, face='w')
    F.put('lt_box_wk', (25, 25), 's', holds=['find:weapon', 'fuel_cell'])
    F.put('barrel', (22, 25), None)
    F.put('barrel', (23, 23), None)


# ---------------------------------------------------------------- Security Control, Holding, the Guard Lockers
def security(F):
    hail = {"group": "lp", "reach": 8, "wait": 8,           # (an Arachno takes a while round Security Control's furniture)
            "talk": {"kicker": W('lp.kicker'), "open": [W('lp.open')], "sound": "rt_pleasant",
                     "options": [
                         opt(W('lp.card'), [fx('park', tag='lp', at='lp_escort'), fx('pacify', tag='lp_drone'),
                                            flag('rt_post_done'), msg(W('lp.escort'), 'good')], W('lp.card_r'),
                             carrying='rt_reward_card', missing=W('no_card'), close=True),
                         opt(W('lp.browsing'), [flag('rt_lp_warned')], W('lp.browsing_r'), unless='rt_lp_warned'),
                         opt(W('lp.work'), [flag('rt_lp_warned')], W('lp.work_r'), unless='rt_lp_warned'),
                         opt(W('lp.browsing'), [fx('detain')], W('lp.again'), when='rt_lp_warned', close=True),
                         opt(W('lp.work'), [fx('detain')], W('lp.again'), when='rt_lp_warned', close=True),
                         opt(W('lp.human'), [fx('hail', group='lp', to='fight')], W('lp.human_r'), close=True)]},
            "ignored": [msg(W('lp.shoplifter'), 'warn')]}
    for at, face in (((11, 24), 'e'), ((11, 23), 'e')):
        F.T.add({"station": "rb_station_plodder", "actor": "rt_mallwatch", "at": list(at), "face": face, "tag": "lp",
                 "needs": LP, "robot_needs": POST, "hail": hail})
    for at in ((14, 23), (15, 23), (15, 24), (15, 25)):         # (the way to the door kept clear: an Arachno is wide)
        F.T.add({"station": "rb_station_knife", "actor": "rt_watch_drone", "at": list(at), "face": "w", "tag": "lp_drone",
                 "needs": LP, "robot_needs": POST, "restock": {"every": 3}})
    F.put('terminal_desk', (13, 24), None, face='s', tag='console', needs=LP, use=panel(
        W('prompt.security'), W('security.title'), W('security.text'), [
            opt(W('security.standby'), [fx('system', system='gf_guard', to='stand_by')], W('security.standby_r'),
                when='rt_post_done', missing=W('security.standby_no'), once=True),
            opt(W('security.holding'), [fx('open', tag='holding_door')], W('security.holding_r')),
            opt(W('security.cameras'), result=W('security.cameras_r'))], kicker=W('security.kicker')))
    F.sign('sign.footfall', (13, 23), 's', size=26, color=RED, y=3.0, count={"from": 41227918, "per_sec": 3})     # (E16)
    F.put('signals_desk', (11, 25), 's')
    F.cache('footlocker', (12, 25), 's', 'drawer', 'drawer', ['rt_drawer'])
    F.reading('pin_board', (14, 25), 's', 'clipboard', 'clipboard', W('story.shift'))
    F.sign('sign.smile', (9, 22), 'w', size=24, color=CYAN, y=2.4, plate=NAVY_PLATE)          # beside the windows, not across them
    # Holding: the release kiosk
    kiosk = [opt(W('holding.pay'), [fx('open', tag='holding_door')], W('holding.pay_r'), points=25,
                 missing=W('holding.poor'), close=True),
             opt(W('holding.join'), [fx('points', amount=25), flag('char:rt_subscribed')], W('signup.give_r'),
                 unless='char:rt_subscribed', picture=CARD),
             opt(W('holding.wait'), result=W('holding.wait_r')),
             opt(W('holding.wait_go'), [fx('pass_time', days=1), fx('open', tag='holding_door'), msg(W('holding.wait_done'))],
                 close=True),
             opt(W('holding.illegal'), result=W('holding.illegal_r'))]
    F.put('ag_kiosk', (11, 20), 'n', tag='release', use=panel(W('prompt.holding'), W('holding.title'), W('holding.text'),
          kiosk, kicker=W('holding.kicker'), picture=LOGO))
    F.put('mp_bench', (11, 21), 'w')                                     # along the west wall, clear of the cell door
    # the Guard Lockers: the evidence locker, and the free lockers
    F.put('lt_box_ht', (15, 20), 'n', tag='evidence_locker', holds=['mesh_armor'])
    F.cache('locker', (14, 20), 'n', 'locker', 'locker', ['health', 'health'])
    F.cache('locker', (15, 21), 'e', 'locker', 'locker', ['rt_stunner'])
    F.cache('pin_board', (14, 21), 'w', 'cap_rack', 'cap', ['rt_cap'])


# ---------------------------------------------------------------- the Returns Cage, the lobbies, the ring
def lobbies(F):
    F.put('aw_security', (29, 20), 'e', tag='cage_reader', use=panel(W('prompt.cage'), W('cage.title'), W('cage.text'),
          [opt(W('cage.reader'), [flag('rt_cage_open')], W('cage.reader_r'), carrying='rt_reward_card', missing=W('no_card'),
               once=True)], kicker=W('cage.kicker')))
    F.sign('sign.returns', (29, 18), 'w', size=24, plate=NAVY_PLATE)
    F.put_on_face('lt_shelf_bk', (33, 19), holds=['rt_boombox', 'rt_spine', 'health'])     # along the pyramid's face
    F.put('lt_shelf_bk', (32, 20), 's', use=dict(type='read', prompt=W('prompt.parcels'), kicker=KICK,
          title=W('cage.kicker'), text=W('cage.tags')))
    # Lobby 1: Lift 1, its call panel, the sign-up kiosk
    F.T.add({"lift": [0], "at": [1, 29], "needs": {"gf_lifts": "on"}, "color": [1.0, 0.75, 0.35],
             "travel": {"level": "robotorium_lz1", "arrive": "lift", "way": "up", "show": "lift_ride", "text": W('lift.text')}})
    F.T.add({"start": "lift", "at": [2, 28], "face": "e"})
    F.sign('sign.capacity', (0, 28), 'e', size=22, plate=NAVY_PLATE)
    F.sign('sign.ad', (3, 30), 'n', size=30, color=PINK)
    F.put('ag_kiosk', (0, 30), 's', needs={"gf_lifts": "on"}, screen=W('lift.ready'),
          use=dict(type='read', prompt=W('prompt.lift_panel'), kicker=KICK, title=W('title.lift_panel'), text=W('lift.ready')))
    F.put('mp_bench', (2, 30), 's')
    signup = {"kicker": W('signup.kicker'), "reach": 3, "open": [W('signup.open')], "greet": W('signup.greet'),
              "idle": W('signup.idle'), "picture": LOGO,
              "options": [opt(W('signup.give'), [fx('points', amount=25), flag('char:rt_subscribed')], W('signup.give_r'),
                              unless='char:rt_subscribed', final=True, picture=CARD),
                          opt(W('signup.fake'), result=W('signup.fake_r'), unless='char:rt_subscribed'),
                          opt(W('signup.no'), result=W('signup.no_r'), close=True)],
              "after": [{"when": "char:rt_subscribed", "open": [W('signup.member')]}]}
    F.actor('rt_signup', (3, 28), off_duty=True, still=True, tag='signup', face='w', talk=signup)
    F.sign('sign.lift1', (5, 27), 's', size=24)
    F.sign('sign.lift2', (31, 27), 's', size=24)
    F.sign('sign.lean', (19, 14), 'n', size=22, color=STENCIL, painted=True)
    # Lobby 2 and Lobby 3, behind their shutters (later visits)
    F.put('mp_vendor', (37, 28), 'e')
    F.put('lt_trophy_mp', (36, 30), 's', holds=['find:armor'])
    F.sign('sign.valet', (36, 30), 'n', size=22, y=2.6, plate=NAVY_PLATE)
    F.sign('sign.closed', (32, 27), 's', size=18, y=2.6)
    F.put('ex_desk', (18, 4), None, face='s')
    F.put('lt_box_mp', (20, 3), 'n', holds=['fuel_cell_big', 'ch_scrip'])
