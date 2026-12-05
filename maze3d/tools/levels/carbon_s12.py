"""carbon_s12.py - the Carbon House's Sector 1 (the Garrison) and Sector 2 (Alpha Quarters): what is in them (the spec's
sections "Sector 1" and "Sector 2"). Called by carbon_house.py with the House being built.
"""
from carbon_kit import msg, flag, fx, opt, panel, read, KICK, STENCIL, RED, BASE, LOCK, CREST, SEAL

CRICKET_HOLE = dict(restock=dict(every=[1, 3], max=4, makes=['ch_cricket']), hp=30)


def garrison(C):
    """Sector 1: the Gate, the Muster Hall, the barracks wing west and the offices east."""
    C.T.add(dict(start=True, at=[26, 37], face='n'))
    leave = [opt('Leave the Carbon House with what you carry.', [fx('end', title='Out of the Carbon House',
             text='Out past the blast door into the grey daylight. Behind you the House ticks as it cools, as it has '
                  'for three hundred years.')], close=True)]
    C.put('shutter_blast', (25, 38), 's', along=2.0, tag='exit', use=panel('Leave the Carbon House', 'The way out',
          'The outer blast door, hanging off one hinge. Daylight, and the long walk home.', leave, kicker=KICK, picture=CREST))
    C.sign('THE CARBON HOUSE\nGARRISON 7 · SECTOR 1', (27, 38), 'n', size=34, plain=True)
    # the Muster Hall: daylight, the looted dead, the placard that points at a wall of concrete
    C.sign('CENTRAL COMMAND →', (25, 29), 's', size=40, color=RED)
    for (x, y) in ((25, 29), (26, 29)):
        C.put('af_rubble', (x, y), None, blocks=True)
    for (x, y, i, face) in ((22, 31, 'chips', 'e'), (28, 33, None, 'n'), (24, 34, 'cells', 'w')):   # where they fell
        C.put('aw_fallen_alpha', (x, y), face=face, use=dict(type='cache', prompt='Search the dead soldier',
              text='An Alpha Soldier, long dead and long looted: a steel skull under burned skin, the chest torn open '
                   'and empty where its fuel cell was.', loot=[dict(item=i)] if i else []))
    for (x, y) in ((23, 32), (29, 31), (27, 34)):
        C.put('af_rubble', (x, y), None)
    for (x, y, b) in ((22, 34, [[22, 34], [29, 34], [29, 31]]), (16, 33, [[4, 33], [18, 33], [22, 31]])):
        C.actor('scrubber', (x, y), off_duty=True, provoke=True, roam=3, patrol=b,
                talk=dict(greet=['ALL ITEMS WILL BE HELD FOR THIRTY DAYS.', '*whirr*'], idle=['*it mops round the ash*'],
                          open=['A squat cleaning robot, still sweeping the ash into neat stripes after three hundred '
                                'years. Anything loose it finds goes in the Lost Property bin.'], reach=8))
    # the scouts' beat: up the Dark Hall, along the West Corridor, into the Muster Hall and back
    beat = dict(route=[[1, 24], [1, 32], [10, 33], [19, 33], [24, 32], [19, 33], [10, 33], [1, 32]], pause=2.0)
    C.actor('ch_snorg', (1, 24), patrol=beat, tag='scout')
    C.actor('ch_snorg', (24, 32), patrol=dict(route=beat['route'][4:] + beat['route'][:4], pause=2.0), tag='scout')
    _west(C)
    _east(C)


def _west(C):
    """The barracks wing: the Mess and its kitchen, the gym, two barracks, the latrines' laser."""
    for (x, y) in ((4, 29), (7, 29), (4, 31), (7, 31)):
        C.put('bk_table', (x, y), None)
    C.put('barrel', (6, 30), None, hp=12, explode=dict(radius=4.5, damage=60), unstable=dict(near=3.0, chance=0.06, fuse=1.5))
    C.cache('lt_shelf_bk', (3, 28), 'n', 'Search the mess shelf', 'Tins burst by the heat, and one that was not.', ['cookies'])
    C.put('stove', (10, 28), 'n')
    C.put('prep_table', (12, 29), 'e')
    C.put('nest', (11, 30), None, tag='hole_kitchen', **CRICKET_HOLE)
    for (x, y) in ((10, 29), (12, 30), (11, 28)):
        C.actor('ch_cricket', (x, y))
    C.put('weight_bench', (15, 29), None)
    C.put('punching_bag', (17, 30), None)
    C.put('nest', (18, 28), None, tag='hole_gym', **CRICKET_HOLE)
    for (x, y) in ((16, 28), (17, 29), (14, 31)):
        C.actor('ch_cricket', (x, y))
    for bx in (3, 8):
        for (dx, dy) in ((0, 1), (3, 1), (0, 3), (3, 3)):
            C.put('bk_bunk', (bx + dx, 35 + dy - 1), 'w' if dx == 0 else 'e')
    C.cache('footlocker', (4, 37), None, 'Open the footlocker', 'A soldier\'s things, burned to a crust. Nearly all.',
            ['ch_watch'])
    C.cache('footlocker', (10, 36), None, 'Open the footlocker', 'Letters home, ash now. A pouch that survived.',
            ['chips', 'ch_pay_envelope'])
    C.base('ch_alpha_crawler', (10, 38), tag='crawler')
    C.trap('laser', (14, 34), damage=20, ignore=[BASE], pulse=True, needs={'def_1': 'active'}, tag='latrine_laser')
    C.put('toilet_stall', (13, 37), 's')
    C.put('toilet_stall', (15, 37), 's')
    # the Dark Hall: three grids, each 2 s on and 1.5 off, out of step; a scavenger cut in two; crickets overhead
    for (y, ph) in ((25, 0.0), (28, 1.2), (31, 2.4)):
        C.trap('laser', (1, y), damage=18, cycle=[2.0, 1.5], phase=ph, ignore=[BASE], needs={'def_1': 'active'},
               tag='dark_laser')
    C.put('dead_scavenger', (1, 30), None, use=dict(type='cache', prompt='Search the scavenger',
          text='Somebody who timed it wrong. Half of them, anyway.', loot=[dict(item='health'), dict(item='chips'),
                                                                           dict(item='chips')]))
    C.tag('dark_drop', (1, 27))
    C.trigger(dict(type='enter', tag='dark_drop'), [fx('spawn', tag='dark_drop', actor='ch_cricket', count=3),
              msg('Something drops from the ceiling.', 'warn')], once=True)


def _east(C):
    """The motor pool and the Bolt-Hole, the offices, the Orderly Room's twenty, the rigged Ready Room, the Q-Store."""
    C.put('vehicle', (34, 29), None)
    C.put('vehicle_lift', (35, 30), None)
    C.put('shutter_roller', (32, 28), 'n', along=2.0)
    for (x, y) in ((33, 31), (36, 31), (32, 30)):
        C.put('barrel', (x, y), None, hp=12, explode=dict(radius=4.5, damage=60), unstable=dict(near=3.0, chance=0.06, fuse=1.5))
    C.put('barrel', (37, 29), None, hp=12, explode=dict(radius=5.0, damage=60), offset=[1.2, 0, 0], tag='drum_by_bolthole')
    C.put('af_rubble_heap', (38, 29), None, face='e', hp=25, blocks=True, breaks='explosive', tag='bolthole_rubble')
    C.cache('lt_box_bk', (37, 31), 'e', 'Open the tool chest', 'Spanners fused into one lump. Under them, salvage.',
            ['circuit', 'fuel_cell'])
    C.put('nest', (32, 31), None, tag='hole_motor', **CRICKET_HOLE)
    for (x, y) in ((33, 28), (35, 31), (36, 28)):
        C.actor('ch_cricket', (x, y))
    C.put('dead_scavenger', (39, 30), None, use=dict(type='cache', prompt='Search the Duty Officer',
          text='The Duty Officer, in his chair, his uniform burned to his back. He sealed himself in and waited.',
          loot=[dict(item='ch_safe_key')]))
    C.put('lectern', (39, 29), None, use=read('Read the officer\'s last note', 'DUTY LOG, LAST ENTRY',
          'They are in the walls. I can hear them eating. Sealed myself in. The safe key stays with me. If you are '
          'reading this you are not the relief.', KICK))
    C.put('typewriter_desk', (42, 28), 'n')
    safe = [opt("Open it with the Duty Officer's key", [fx('drop', items=['ch_scrip', 'ch_scrip', 'ch_garrison_pass', 'chips']),
                msg('The safe swings open.', 'good')], carrying='ch_safe_key', once=True,
                result='Scrip in wrappers, a Garrison Pass, a few chips. The Duty Officer\'s life savings.')]
    C.put('locker', (43, 31), 'e', tag='do_safe', use=panel('Look at the safe', "THE DUTY OFFICER'S SAFE",
          'A squat steel safe, scorched but whole. A keyhole, no dial.', safe))
    # the Orderly Room: twenty desks and twenty Desktop Defenders; the payroll chest at the back
    for i, (x, y) in enumerate([(45 + i % 4, 28 + i // 4) for i in range(16)]):
        C.actor('defender', (x, y), faction='pests', still=True, offset=[(-0.8 if i % 2 else 0.8), 0, 0.6], tag='typing_pool')
    for (x, y) in ((46, 29), (47, 30), (45, 30), (48, 28)):
        C.actor('defender', (x, y), faction='pests', still=True, offset=[0, 0, -0.9], tag='typing_pool')
    for (x, y) in ((45, 28), (46, 28), (47, 28), (45, 29), (46, 29), (47, 29), (48, 29), (45, 30)):
        C.put('typewriter_desk', (x, y), None)
    C.cache('lt_box_bk', (48, 31), 's', 'Open the payroll chest', 'GARRISON PAYROLL. Eight envelopes, never handed out.',
            ['ch_pay_envelope'] * 8)
    # the Ready Room, its door rigged from the corridor side; the masks on the wall inside
    C.trap('charge', (33, 34), face='e', door='n', damage=60, blast=5.5, delay=0.3, tag='ready_rig', off='ready_disarmed')
    C.put('aw_port', (34, 33), 's', use=panel('Look at the wiring', 'THE READY ROOM DOOR',
          'Wires taped down the door frame to a blinking box at the hinge. Whoever left this meant it for whoever '
          'came next.', [opt('Disarm it', [flag('ready_disarmed')], skill={'mechanics': 1},
                             result='Two wires cut, in the right order. The light stops blinking.', once=True)]))
    C.cache('lt_shelf_bk', (33, 37), 's', 'Take the masks', 'Two gas masks on their hooks, and a medical pack.',
            ['gas_mask', 'gas_mask', 'health', 'shells'])
    C.put('lectern', (37, 36), None)
    C.put('projection_screen', (36, 35), 'n')
    C.cache('lt_box_bk', (41, 35), 'n', 'Look in the Lost Property bin', 'LOST PROPERTY. CLAIM WITHIN 30 DAYS.',
            ['chips', 'circuit', 'ch_cigar_case', 'ch_watch'])
    C.cache('lt_shelf_bk', (44, 37), 's', 'Search the Q-Store', 'Rations, a field radio, and a pack nobody signed out.',
            ['backpack', 'health', 'health', 'shells', 'cells', 'ch_radio_kit'])
    C.sign('QUARTERMASTER\nKEY HOLDER ONLY', (43, 33), 'n', size=30, plain=True)


def quarters(C):
    """Sector 2: the barracks halls and their sleepers, the mess, the range, the Loyalty Evaluation, the cage."""
    C.sign('SECTOR 2 · ALPHA QUARTERS', (5, 21), 'n', size=30, plain=True)
    for hall, (x0, y0, h) in (('h1', (1, 12, 4)), ('h2', (1, 17, 3))):
        for i in range(6):
            x, y = x0 + i, y0
            C.put('cryo_pod_broken' if i in (2, 5) else 'cryo_pod', (x, y), 'n')
    sleepers = [('ch_alpha', (3, 13)), ('ch_alpha', (5, 18)), ('ch_alpha_brawler', (1, 14))]
    for kind, at in sleepers:
        C.base(kind, at, tag='sleeper')
    # the dead in front of their alcoves (Eric's Fallen Alpha Soldier, 5 Dec): on their backs, feet the way they face,
    # turned this way and that so the five do not look stamped out
    for (x, y), face in (((1, 12), 's'), ((4, 12), 'e'), ((2, 17), 's'), ((6, 17), 'w'), ((6, 12), 's')):
        C.put('aw_fallen_alpha', (x, y + 1), face=face, tag='cell_body', use=dict(type='cache', prompt='Pull its fuel cell',
              text='An Alpha Soldier, dead in its alcove. The cell in its chest still glows. It comes out with a wet '
                   'click, loud in the dark.', loot=[dict(item='ch_alpha_cell')]))
    C.trigger(dict(type='event', name='item.taken', item='ch_alpha_cell'),
              [fx('chance', p=0.5, do=[fx('alarm', radius=8)])])
    C.put('aw_drones', (11, 12), 'n')
    C.put('md_tank', (13, 12), 'n')
    C.put('nest', (12, 14), None, tag='hole_mess', **CRICKET_HOLE)
    C.actor('ch_cricket', (10, 13))
    C.actor('ch_cricket', (13, 14))
    C.base('ch_alpha_brawler', (16, 12), tag='quartermaster')
    C.put('locker', (15, 12), 'n', tag='key_hook', use=dict(type='cache', prompt='Take the key off its hook',
          text='A heavy key on a wire tag: QUARTERMASTER.', loot=[dict(item='ch_key_qstore')]))
    C.put('barrel', (16, 14), None, hp=12, explode=dict(radius=4.5, damage=60))
    # the range: twelve hits in a training cycle open the range officer's locker; the noise wakes Hall 2
    for x in (10, 11, 12, 13):
        C.put('range_target', (x, 18), 'n')
        C.put('firing_booth', (x, 20), 's')
    C.cache('locker', (13, 19), 'e', "Open the range officer's locker", 'Shells, and a ribbon for a marksman.',
            ['shells', 'ch_ribbon'], hidden=True, tag='range_prize')
    C.put('aw_security', (10, 19), 'w', use=panel('Use the range panel', 'TRAINING CYCLE',
          'RANGE READY. QUALIFY: TWELVE HITS IN THIRTY SECONDS.', [opt('Run a training cycle',
          [fx('show', tag='range_prize'), fx('alarm', radius=24)], once=True,
          result='The targets snap up and down; you shoot until the buzzer. QUALIFIED. A locker clicks open. Down the '
                 'hall, in the barracks, something stirs.')]))
    loyalty = [opt('"Who feeds you?"  The Citadel feeds me.', [flag('ch_loyal_1')], once=True,
                   result='CORRECT. NEXT QUESTION.'),
               opt('"Who keeps you?"  The Citadel keeps me.', [flag('ch_loyal_2')], once=True, result='CORRECT.'),
               opt('"Whom do you serve?"  The Citadel, always.', [fx('drop', items=['ch_certificate', 'ch_lighter'])],
                   once=True, when='ch_loyal_2', result='LOYALTY CONFIRMED. A certificate slides out of the tray, '
                   'with a lighter someone left in it.'),
               opt('"Whom do you serve?"  Myself.', [fx('hurt', amount=15), fx('alarm', radius=20)], once=True,
                   result='DISLOYALTY DETECTED. CORRECTIVE MEASURE APPLIED. The chair bites.')]
    C.put('restraint_chair', (15, 19), 'n', use=panel('Sit in the evaluation chair', 'LOYALTY EVALUATION',
          'A screen comes on in front of the chair: three questions. The answers are on every wall of this sector.',
          loyalty, kicker=KICK, picture=SEAL))
    C.put('aw_message', (16, 18), 'n')
    C.sign('THE CITADEL FEEDS YOU · THE CITADEL KEEPS YOU', (8, 15), 'e', size=26, plain=True, color=STENCIL)
    C.trap('laser', (17, 16), damage=20, ignore=[BASE], pulse=True, needs={'def_2': 'active'}, tag='quarters_laser')
