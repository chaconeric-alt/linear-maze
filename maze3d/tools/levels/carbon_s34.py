"""carbon_s34.py - the Carbon House's Sector 4 (Central Command: Medical and Security Control) and Sector 3 (the Armory):
what is in them (the spec's sections "Sector 4" and "Sector 3"). Called by carbon_house.py with the House being built.
"""
from carbon_kit import msg, flag, fx, opt, panel, read, sector_off, KICK, STENCIL, RED, BASE, LOCK, CREST

SECTORS = [(1, 'GARRISON'), (2, 'ALPHA QUARTERS'), (3, 'ARMORY'), (4, 'CENTRAL COMMAND'), (5, 'OFFICERS AND RECORDS'),
           (6, 'OPERATIONS'), (7, 'COMMAND AND CONTROL')]
TAKEN = 'ch_security_taken'                       # the level's "cleared" flag: Threat 2 opens


def command(C):
    """Sector 4: the Ward and its two droids, the Theatre and the Surgeon, the Morgue, the Pharmacy, the Egress lever."""
    C.sign('SECTOR 4 · CENTRAL COMMAND', (18, 16), 'n', size=28, plain=True)
    for (x, y) in ((18, 18), (21, 18), (18, 21), (21, 21)):
        C.put('md_bed', (x, y), 'n' if y == 18 else 's')
    C.base('ch_alpha_brawler', (18, 19), tag='ward_sleeper')
    C.base('ch_alpha', (21, 20), tag='ward_sleeper')
    for (x, y) in ((18, 21), (21, 18)):            # on their beds (the Fallen Alpha Soldier; the mattress is 0.9 m up)
        C.lay_on('aw_fallen_alpha', (x, y), 'md_bed', 'n' if y == 18 else 's', 0.91,
                 use=dict(type='cache', prompt='Pull its fuel cell',
                          text='An Alpha Soldier strapped to its bed, the straps burned through, still dead.',
                          loot=[dict(item='ch_alpha_cell')]))
    C.put('md_regen', (20, 18), 'n')
    C.put('md_regen', (19, 21), 's')
    for (x, y) in ((19, 19), (20, 20)):
        C.base('md_injector', (x, y), patrol=dict(route=[[18, 19], [21, 19], [21, 20], [18, 20]], pause=3.0), tag='injector',
               off_duty=True, provoke=True)
    # the Theatre: the Surgeon and his key card; the implant wired into a soldier who is not quite dead
    C.put('md_surgery', (26, 19), None)
    C.put('md_mri', (28, 18), 'n')
    C.put('surgical_lamp', (25, 18), 'n')
    C.put('dead_scavenger', (27, 20), None, use=dict(type='cache', prompt='Search the Surgeon',
          text='The Surgeon, under the lamp that fell on him, his gown burned to his back. A key card on a lanyard.',
          loot=[dict(item='ch_keycard_officer'), dict(item='ch_serum')]))
    C.cache('restraint_chair', (25, 21), 's', 'Take the implant from the half-made soldier',
            'A soldier half built on a steel table, wires everywhere, and in its open skull a gleaming implant.',
            ['ch_implant'], tag='conversion')
    C.tag('conversion_table', (25, 20))
    C.trigger(dict(type='event', name='item.taken', item='ch_implant'),
              [fx('spawn', tag='conversion_table', actor='ch_alpha_crawler', count=1),
               msg('The thing on the table jerks. Its hand finds your sleeve.', 'warn')], once=True)
    # the Morgue: two drawers hold Crawlers
    for (x, y) in ((30, 12), (32, 12)):
        C.put('morgue_drawers', (x, y), 'n')
    C.base('ch_alpha_crawler', (30, 13), tag='drawer')
    C.base('ch_alpha_crawler', (32, 14), tag='drawer')
    C.cache('footlocker', (31, 14), None, 'Search the drawer', 'Drawer 6. Somebody\'s things, in a bag with a tag.',
            ['ch_watch', 'chips'])
    C.cache('md_dispenser', (30, 18), 'n', 'Open the dispenser', 'Medical packs, and vials of amber preservative.',
            ['health', 'health', 'ch_serum', 'ch_serum'])
    C.cache('md_dispenser', (32, 21), 's', 'Open the dispenser', 'More of the same.', ['health', 'health', 'ch_serum'])
    # the Staff Egress: its lever on the wall, on this side; the door down at the bottom opens only from here (a
    # lever, not the floor plate it was: Eric's playtesters, 5 Dec, read the words and looked for one on the wall)
    C.put('aw_lever', (23, 26), 'e', tag='egress_lever', use=panel('Pull the release', 'STAFF EGRESS RELEASE',
          'A red lever on the wall under a dead lamp: EMERGENCY EGRESS. Pulling it opens the double doors at the '
          'bottom of the stairs, into the Garrison.', [opt('Pull it', [flag('ch_egress_open'), msg('The lever '
                                             'clanks down. Far below, double doors clank open.', 'good')],
                                             once=True, call='open_up')], kicker=KICK))
    C.sign('NO ENTRY\nSTAFF EGRESS ONLY', (22, 30), 's', size=30, plain=True, color=RED)
    _security(C)


def _security(C):
    """The Gas Hall and Security Control: the vents, the node, the guards, the turret and the two consoles."""
    for y in (13, 15):
        C.trap('vent', (19, y), damage=8, period=5.0, on=12.0, color=[0.5, 0.85, 0.3], needs={'air': 'on'},
               off=TAKEN, tag='gas_vent')
    C.base('aw_node', (19, 12), tag='gas_node')
    C.put('barrel', (19, 15), None, hp=12, explode=dict(radius=4.5, damage=60), unstable=dict(near=3.0, chance=0.08, fuse=1.5))
    C.sign('DANGER\nACTIVE DEFENSES', (19, 15), 'w', size=26, plain=True, color=RED)
    for (x, y) in ((22, 12), (25, 14), (27, 12)):
        C.base('ch_alpha', (x, y), tag='console_guard')
    C.base('turret', (24, 13), tag='console_turret')
    rows = [dict(label='SECTOR %d · %s' % (n, name), name=str(n), sub=name, system='def_%d' % n, on='active',
                 hub='hub_%d' % n, actions=[
                     dict(opt('Sector %d: switch the defenses' % n, [fx('system', system='def_%d' % n, next=True)]),
                          id='def_%d.switch' % n, button='Switch'),
                     dict(opt('Sector %d: sound the klaxon' % n, [fx('alarm', tag='hub_%d' % n, radius=60)],
                              result='Somewhere in Sector %d a klaxon starts and stops.' % n),
                          id='def_%d.klaxon' % n, button='Klaxon', cooldown=5, ring=True)]) for n, name in SECTORS]
    layers = [dict(show='traps', symbol='device', label='security device'),
              dict(show='actors', faction=BASE, symbol='robot', label='robot or soldier'),
              dict(show='actors', not_faction=BASE, sensed=True, symbol='monster', label='monster (where the sensors see)')]
    take = [opt('Take control of the base', [flag(TAKEN), sector_off(4), msg('SECURITY CONTROL: OPERATOR LOGGED IN.', 'good')],
                once=True, unless=TAKEN, result='The board comes alive under your hands. Somewhere above, a door '
                'to the Inner Ring unlocks.')]
    # the sector map (a panel module, map_board): the House drawn whole, a row per sector; the world goes on behind it
    C.put('terminal_desk', (23, 12), 'n', screen='SECTORS', tag='console_a', use=panel('Use the sector console',
          'SECTOR DEFENSES', '', take, kicker=KICK, panel='map_board', world='runs', size='wide',
          map=dict(storey=0, layers=layers), rows=rows, status='AIR: {sys:air}      ALERT: {sys:security}'))
    code = [opt('Enter the Stand Down code', [fx('system', system='lockdown', to='stood_down'), flag('ch_stood_down')],
                when='ch_code_heard', once=True, result='You read it back from memory: {code:standdown}. '
                'STAND DOWN ACKNOWLEDGED. THANK YOU FOR YOUR SERVICE.'),
            opt('Hack the stand down', [fx('system', system='lockdown', to='stood_down'), flag('ch_stood_down')],
                hack=True, hard=0.3, once=True, unless='ch_code_heard', fail=[fx('system', system='security', to='alert'),
                fx('alarm')], fail_result='AUTHENTICATION FAILURE. INTRUDER PROTOCOL.'),
            opt('Camera 14: the Ordnance Store', result='CAM 14 · ORDNANCE STORE. Where the Armory\'s side door was, '
                'rubble from floor to ceiling. Whatever brought it down could bring it down again.',
                picture=dict(file='pictures/cam_ordnance.jpg', at='bottom', height=300))]
    C.put('aw_security', (26, 12), 'n', screen='STATUS', tag='console_b', use=panel('Use the status console', 'BASE STATUS',
          'LOCKDOWN: {sys:lockdown}\n\nARACHNO 1, 2: STANDBY, SECTOR 3\nARACHNO 3, 4: STANDBY, SECTOR 6\n'
          'ARACHNO 5: STANDBY, SECTOR 7\nHEAVY SECURITY DRONE: STANDBY, SECTOR 7\nALPHA COMPLEMENT: 7 OF 412 RESPONDING',
          code, kicker=KICK, picture=CREST))
    C.sign('SECURITY CONTROL', (24, 14), 'n', size=30, plain=True)


def armory(C):
    """Sector 3: the checkpoint's two talkers, the approach of beams and charges, the Armory, its back door."""
    C.sign('SECTOR 3 · ARMORY', (35, 16), 'n', size=28, plain=True, color=RED)
    talk = dict(open=['Two four-legged gun robots unfold from their cradles. "Identification, citizen?" says one. The '
                      'other: "It\'s a spy. Look at it."'], reach=6,
                options=[dict(label='"Inventory inspection." (show the officer\'s card)', carrying='ch_keycard_officer',
                              effects=[flag('ch_inspected'), fx('pacify', tag='checkpoint')],
                              result='"Of course, Inspector." They fold back into their cradles.'),
                         dict(label='"Just passing through."', effects=[fx('anger', tag='checkpoint')],
                              result='"That is what spies say."')])
    for (x, y) in ((35, 14), (38, 14)):
        C.cradle('rb_station_plodder', 'ch_arachno', (x, y), 's', tag='checkpoint')
    C.base('aw_node', (37, 16), tag='checkpoint_node')
    C.put('signals_desk', (36, 14), 'n', use=panel('Speak to the robots', 'CHECKPOINT', talk['open'][0], [
          opt(o['label'], o['effects'], o['result'], **({'carrying': o['carrying']} if 'carrying' in o else {}))
          for o in talk['options']], kicker=KICK))
    # the approach: two razor beams across it, three charges down each side; the requisition terminal at its end
    for x in (41, 45):
        C.trap('laser', (x, 16), damage=60, hidden=True, rearm=3.0, ignore=[BASE], needs={'def_3': 'active'},
               pulse={'damage': 60}, tag='razor')
    for x, side in ((39, 'n'), (40, 's'), (42, 'n'), (43, 's'), (45, 'n'), (46, 's')):    # (side: the way it faces)
        C.trap('charge', (x, 16), face=side, needs={'def_3': 'active'}, ignore=[BASE], tag='approach_charge')
    req = [opt('Requisition: open the Armory', [flag('ch_armory_open'), msg('The Armory door rolls up.', 'good')],
               carrying='ch_keycard_officer', needs={'def_3': 'off'}, once=True,
               result='REQUISITION APPROVED. PLEASE SIGN FOR ALL ITEMS.')]
    C.put('aw_requisition', (41, 16), 's', tag='requisition', use=panel('Use the requisition terminal', 'ARMORY REQUISITION',
          'INSERT OFFICER CARD. ACTIVE DEFENSES MUST BE OFF.\nSECTOR 3: {sys:def_3}', req, kicker=KICK))
    # the Armory: what the window shows
    C.put('lt_shelf_ht', (35, 18), 'n', holds=['find:weapon', 'sharkha', 'shells'], tag='armory_rack')
    C.cache('lt_box_ht', (41, 21), 's', 'Open the ammunition locker', 'A full load of each, sealed.',
            ['shells', 'cells', 'bullets', 'rockets', 'rockets'])
    C.cache('aw_crates', (35, 21), 'w', 'Open the rocket crates', 'Rockets, crated. No launcher.', ['rockets', 'rockets'])
    C.cache('aw_drones', (38, 21), 's', 'Open the drone magazine', 'Three drone cores in their slots.',
            ['ch_drone_core', 'ch_drone_core', 'ch_drone_core'])
    C.put('lt_shelf_bk', (41, 18), 'e', holds=['find:armor', 'cells'], tag='armory_suit')
    C.put('aw_light', (38, 19), None)
    # the back door: the split crate in the Ordnance Store against the Armory's cracked wall
    C.put('af_rubble_heap', (42, 19), None, face='e', hp=25, blocks=True, breaks='explosive', tag='armory_rubble')   # wall to wall: a
    # heap the player could walk round was a way into the Armory without the requisition (Eric's playtesters, 5 Dec)
    C.put('aw_crates', (43, 19), None, hp=10, explode=dict(radius=6.0, damage=90), tag='split_crate',
          use=read('Look at the split crate', 'ORDNANCE', 'A crate of old shells, split along one side and weeping '
                   'something oily. It is up against a cracked wall.', KICK))
    for (x, y) in ((45, 18), (46, 21), (44, 21)):
        C.put('aw_crates', (x, y), None)
    C.cache('prep_table', (48, 12), 'n', 'Search the bench', 'A scope, a stock, a rifle\'s action laid out in order.',
            ['circuit', 'circuit', 'chips'])
    C.put('nest', (49, 14), None, tag='hole_gunsmith', restock=dict(every=[1, 3], max=3, makes=['ch_cricket']), hp=30)
    for (x, y) in ((47, 13), (48, 14), (49, 12)):
        C.actor('ch_cricket', (x, y))
