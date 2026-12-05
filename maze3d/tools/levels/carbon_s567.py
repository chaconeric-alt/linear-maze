"""carbon_s567.py - the Carbon House's deep sectors: 5 (Officers and Records, the Snorg den), 6 (Operations and the Slorn
Garden on storey -1) and 7 (Command and Control, and the Secure Vault): what is in them (the spec's sections "Sector 5"
to "Sector 7"). Called by carbon_house.py with the House being built.
"""
from carbon_kit import msg, flag, fx, opt, panel, read, KICK, STENCIL, RED, AMBER, BASE, LOCK

OCHRE = (0.95, 0.75, 0.35)


def officers(C):
    """Sector 5: the corridor of charges, the den and its pack, the Commander's rooms, Records and its Reader."""
    C.sign('SECTOR 5 · OFFICERS AND RECORDS', (9, 8), 'e', size=26, plain=True, color=OCHRE)
    for (y, side) in ((1, 'e'), (3, 'w'), (4, 'e'), (5, 'w'), (6, 'e'), (8, 'w')):    # (side: the way it faces)
        C.trap('charge', (9, y), face=side, needs={'def_5': 'active'}, ignore=[BASE], tag='officer_charge')
    for y in (3, 6):
        C.trap('shock', (9, y), damage=15, needs={'def_5': 'active'}, ignore=[BASE], pulse=True, tag='officer_shock')
    # the den: twelve Snorgs, their leader at the back, the heap of what they dragged home
    pack = [(2, 1), (4, 1), (6, 1), (1, 2), (3, 2), (5, 3), (7, 2), (2, 4), (4, 4), (6, 4), (7, 3)]
    for i, at in enumerate(pack):
        C.actor('ch_snorg', at, tag='pack')
    C.actor('ch_snorg_leader', (1, 4), tag='pack_leader')
    C.put('ex_bar', (1, 1), 'n')
    C.cache('lt_shelf_ex', (3, 1), 'n', 'Search the bar shelf', "The Commander's reserve, three bottles, unbroken.",
            ['ch_bottle', 'ch_bottle', 'ch_bottle'])
    for (x, y) in ((5, 2), (6, 3)):
        C.put('ex_chair', (x, y), None)
    C.cache('af_junk', (2, 3), None, 'Dig through the heap', 'What the pack dragged home: bones, boots, three '
            "scavengers' kit, and a ring of keys.", ['ch_keyring', 'varja', 'cells', 'health'], tag='trophy_heap')
    C.put('ex_table', (2, 7), None)
    C.cache('lt_box_ex', (1, 8), 's', 'Search the sideboard', 'Silver service, scattered. A trophy cup and a cigar case.',
            ['ch_trophy_cup', 'ch_cigar_case'])
    C.put('nest', (3, 6), None, tag='hole_officers', restock=dict(every=[1, 3], max=3, makes=['ch_cricket']), hp=30)
    for at in ((1, 6), (2, 8)):
        C.actor('ch_cricket', at)
    # the Map Room: its table shows the whole base, the passage behind the books included
    C.put('map_table', (6, 7), None, use=panel('Study the map table', 'GARRISON 7 · GENERAL PLAN',
          'The whole base, lit from under the glass. Every sector, every corridor. And one line no door leads to: from '
          "the Commander's meeting room, behind the wall, to the Signals Room.",
          [opt('Trace the hidden line', [flag('ch_passage_known')], once=True,
               result="Behind the books in the Commander's meeting room. Of course.")], kicker=KICK))
    C.locked('lt_shelf_ex', (11, 1), 'n', "Open the Commander's safe", "THE COMMANDER'S SAFE", 'A wall safe behind a '
             'slashed portrait. A keyhole that wants one of a ring of keys.', 'ch_keyring',
             ['ch_scrip', 'ch_scrip', 'ch_scrip', 'ch_vault_key'], 'Gold scrip, and a heavy key with a vault tag.',
             tag='commander_safe')
    C.put('ex_desk', (12, 2), None)
    C.put('ex_table', (15, 2), None)
    C.put('pin_board', (16, 3), 'e', use=read('Look at the bookcase', 'THE BOOKCASE', 'One bookcase stands a hand\'s '
          'width proud of the wall. Field manuals, all the same spine.', KICK))
    _records(C)


def _records(C):
    """Records, its Red-Bellied Slorn, and the Data Vault behind its two charges."""
    for (x, y) in ((11, 7), (11, 8), (12, 8), (13, 8)):
        C.put('an_filing', (x, y), 'w' if x == 11 else 's')
    C.actor('ch_slorn_red', (12, 7), off_duty=True, provoke=True, tag='reader')
    for (at, face) in (((14, 5), 's'), ((14, 7), 'w')):      # their own circuit: armed whatever the console says
        C.trap('charge', at, face=face, ignore=[BASE], tag='vault_charge')
    C.put('terminal_desk', (12, 5), 'n', use=panel("Use the clerk's terminal", 'DATA VAULT · ACCESS',
          'TWO CHARGES ON THE VAULT DOOR. STATUS: ARMED.', [opt('Disarm the vault charges',
          [fx('disable', tag='vault_charge'), msg('Two lamps on the vault door go out.', 'good')], skill={'mechanics': 2},
          once=True)], kicker=KICK))
    C.cache('lt_shelf_ht', (16, 7), 'e', 'Take from the crystal rack', 'Data crystals on a lit rack, and a dossier '
            'stamped in red.', ['crystal'] * 6 + ['ch_dossier'])


def operations(C):
    """Sector 6 above: the toxic store, the Robotics Bay, the shop, the Power Hall's turbine, breakers, air and valve."""
    C.sign('SECTOR 6 · OPERATIONS', (35, 9), 'w', size=26, plain=True, color=AMBER)
    for (x, y) in ((37, 1), (39, 2), (40, 1)):
        C.put('barrel', (x, y), None)
        C.trap('spores', (x, y), radius=3.0, cloud=3.0, time=10.0, damage=6, cooldown=8.0, color=[0.5, 0.85, 0.3],
               ignore=[], tag='toxic_store')
    C.cache('locker', (40, 3), 'e', 'Open the hazmat locker', 'A spare mask and two medical packs.',
            ['gas_mask', 'health', 'health'])
    C.actor('ch_cricket', (38, 3))
    C.actor('ch_cricket', (40, 3))
    C.actor('ch_slorn', (39, 2), tag='slorn_upper')
    # Robotics: two Heavy Arachnos in their cradles, rebuilt every two to four days until the coupling is pulled
    for (x, y) in ((37, 5), (41, 5)):
        C.cradle('rb_station_plodder', 'ch_arachno_heavy', (x, y), 's', tag='robotics',
                 restock=dict(every=[2, 4], off='ch_bay_off'))
    C.base('custodian', (39, 7), patrol=dict(route=[[38, 6], [40, 6], [40, 7], [38, 7]], pause=2.0), tag='robotics_custodian')
    C.put('fabricator', (39, 8), 's', use=panel('Look at the Repair Bay', 'REPAIR BAY',
          'A frame of arms over an empty cradle, waiting for parts. Its drive coupling glows in a housing at the back.',
          [opt('Pull the drive coupling', [flag('ch_bay_off'), fx('drop', items=['ch_coupling'])], skill={'mechanics': 2},
               once=True, result='The coupling comes out hot. The arms sag.'),
           opt('Hack it to a stop', [flag('ch_bay_off')], hack=True, hard=0.2, once=True, result='REPAIR BAY: OFFLINE.')],
          kicker=KICK))
    C.put('dr_bench', (48, 1), 'n')
    C.put('lt_shelf_wk', (50, 2), 'e', holds=['hauler', 'circuit', 'fuel_cell'])
    C.actor('ch_slorn', (44, 7), tag='slorn_upper')
    _power(C)


def _power(C):
    """The Power Hall: the turbine to feed, the breaker wall, the air, the steam valve; the rotten floor; the lift down."""
    feed = [opt('Feed it a fuel cell', [fx('take', item=['ch_alpha_cell', 'fuel_cell_big']), fx('system', system='power',
                to='on')], carrying=['ch_alpha_cell', 'fuel_cell_big'], once=True,
                result='The cell goes in with a clunk. The turbine coughs, turns, and spins up to a howl.')]
    C.put('gr_machine_turbine', (45, 6), None, tag='turbine', use=panel('Look at the turbine', 'TURBINE 2',
          'Dead. An intake for a fuel cell gapes in its side.\nPOWER: {sys:power}', feed, kicker=KICK))
    breakers = [opt('Close the signal breaker', [flag('ch_signal_on'), msg('SIGNAL CIRCUIT: LIVE.', 'good')],
                    needs={'power': 'on'}, once=True, result='It holds. Somewhere north a speaker crackles.'),
                opt('Switch the air', [fx('system', system='air', next=True)]),
                opt('Open the steam valve', [fx('system', system='steam', to='open'), flag('ch_garden_scalded')],
                    result='The main bangs and shrieks. Below your feet, something in the Garden screams with it.'),
                opt('Shut the steam valve', [fx('system', system='steam', to='shut')])]
    C.put('bk_generator', (48, 5), 'e', tag='breakers', use=panel('Use the breaker wall', 'BREAKERS',
          'POWER: {sys:power}\nAIR: {sys:air}\nSTEAM TO THE GARDEN: {sys:steam}', breakers, kicker=KICK))
    C.trap('collapse', (47, 7), warn=0.8, damage=20, tag='rotten')
    C.T.add(dict(lift=[-1, 0], at=[43, 8], home=0, color=[1.0, 0.6, 0.2], tag='plant_lift'))


def garden(C):
    """Storey -1 under Sector 6: the flooded Lower Plant, the Slorn Garden, its larvae, its steam and its hoard."""
    for at in ((38, 3), (41, 6)):
        C.actor('ch_slorn', at, floor=-1, tag='slorn_lower')
    C.actor('ch_slorn', (48, 4), floor=-1, tag='slorn_garden')
    for (x, y) in ((47, 2), (49, 3), (47, 5), (50, 6), (48, 7), (46, 4), (49, 1), (50, 4)):
        C.actor('ch_larva', (x, y), floor=-1, tag='larvae')
    C.put('cryo_pod_broken', (50, 1), None, floor=-1, hp=40, tag='garden_pod',
          restock=dict(every=[2, 4], max=8, makes=['ch_larva'], off='ch_garden_scalded'))
    for (x, y) in ((46, 2), (50, 3), (46, 6), (49, 7)):
        C.trap('flame', (x, y), floor=-1, period=2.0, on=1.5, damage=12, needs={'steam': 'open'}, tag='steam')
    C.tag('garden_hub', (48, 4))
    C.cache('af_junk', (49, 5), None, 'Dig into the mound', 'A century of what the Slorn brought home, sorted by '
            'nothing: scrip, jewellery, a statuette, and a rocket launcher, clean as the day it was lost.',
            ['launcher', 'ch_jewel', 'ch_jewel', 'ch_scrip', 'statuette', 'chips', 'chips'], floor=-1, tag='hoard')
    C.trigger(dict(type='event', name='item.taken', item='launcher'), [fx('alarm', tag='garden_hub', level=-1, radius=60),
              msg('Something in the dark water turns toward you.', 'warn')], once=True)
    for (x, y) in ((37, 2), (43, 2), (39, 6)):
        C.put('dr_pump', (x, y), None, floor=-1)


def control(C):
    """Sector 7: the checkpoint, the drone among the servers, the radio, the lockbox, the antechamber, the Vault."""
    C.sign('SECTOR 7 · AUTHORIZED PERSONNEL\nWILL BE PROTECTED', (26, 9), 'e', size=24, plain=True, color=(0.75, 0.55, 1.0))
    for y in (8, 9):
        C.trap('laser', (26, y), damage=20, ignore=[BASE], pulse=True, needs={'def_7': 'active'}, tag='inner_laser')
    C.base('aw_node', (26, 8), tag='inner_node')
    C.cradle('rb_station_plodder', 'ch_arachno_heavy', (29, 7), 'w', tag='inner_arachno')
    for x in (21, 22, 27, 28):
        for y in (5, 6):
            C.put('server_rack', (x, y), None, face='n', blocks=True)
    C.put('gr_screens_3', (26, 4), 'n')
    C.cradle('rb_station_plodder', 'ch_hsd', (24, 6), 's', tag='drone')
    for (x, y, loot) in ((23, 5, ['ch_lockbox_key']), (25, 7, ['gauss', 'shells']), (20, 7, ['health']), (29, 4, [])):
        C.put('dead_scavenger', (x, y), None, use=dict(type='cache', prompt='Search the intruder', text='Somebody who '
              'woke it. The wounds are wide and black.', loot=[dict(item=i) for i in loot]))
    C.put('af_rubble_heap', (21, 3), None, face='s', hp=25, blocks=True, breaks='explosive', tag='signals_rubble')
    radio = [opt('Listen to the loop', [flag('ch_code_heard')], when='ch_signal_on', unless='ch_stood_down',
                 result='"...all units, Carbon House, stand down, stand down. Authentication {code:standdown}. '
                        'Repeat..."'),
             opt('Listen', [], when='ch_stood_down', result='"Carbon House, report. Carbon House, report."'),
             opt('Try the handset', [], unless='ch_signal_on', result='Dead. Not a hiss. The signal circuit has no power.')]
    C.put('signals_desk', (20, 1), 'n', screen='ON AIR', tag='radio', use=panel('Use the radio', 'SIGNALS',
          'Reels, dials, a handset on a hook, a speaker grille, an ON AIR lamp.', radio, kicker=KICK))
    C.put('signals_desk', (24, 1), 'n')
    C.locked('lt_box_hs', (28, 1), 'n', "Open the Signals Officer's lockbox", 'LOCKBOX', 'A steel lockbox bolted to '
             'the desk. A small key would do it.', 'ch_lockbox_key', ['ch_cipher', 'ch_scrip', 'ch_scrip'],
             'A cipher wheel, and scrip in a band.')
    for x in (31, 32):
        C.trap('shock', (x, 6), damage=15, needs={'def_7': 'active'}, ignore=[BASE], pulse=True, tag='ante_shock')
    C.trap('laser', (31, 7), damage=20, needs={'def_7': 'active'}, ignore=[BASE], pulse=True, tag='ante_laser')
    C.put('aw_port', (32, 5), 'n', tag='vault_lock', use=panel('Use the vault door', 'SECURE VAULT', 'A round hatch of four leaves. A '
          'keyhole, and a lamp: {sys:lockdown}.', [opt('Turn the Vault Key', [flag('ch_vault_open'), msg('The four '
          'leaves retract with a long hiss.', 'good')], carrying='ch_vault_key', needs={'lockdown': 'stood_down'},
          once=True)], kicker=KICK))
    C.cache('lt_shelf_ht', (31, 1), 'n', 'Take from the vault shelf', 'The Alpha Program master record, in its case.',
            ['ch_master_record', 'ch_scrip', 'ch_scrip', 'fuel_cell_big', 'fuel_cell_big'], tag='vault_shelf')
    C.put('lt_shelf_bk', (33, 2), 'e', holds=['find:weapon', 'find:armor', 'fuel_cell_big', 'fuel_cell_big'], tag='vault_finds')
    C.trigger(dict(type='event', name='item.taken', item='ch_master_record'),
              [fx('make_safe'), flag('ch_vault_opened'), msg('CARBON HOUSE: STOOD DOWN. The place is yours.', 'good')],
              once=True)
