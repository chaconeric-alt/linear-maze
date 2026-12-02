#!/usr/bin/env python3
"""asylum_2.py - writes games/havenot/levels/asylum_2.json: THE ARTILECT ASYLUM, LEVEL 2, CORE PROCESSING (Eric's
prompt, 1 Dec, part III: "You are the package"). Threat 3. The installation "artilect_asylum".

Stair S1 comes down into the loading room (B01), whose transfer bulkhead to receiving (B12) is sealed from this side.
The only way on is the processing line, which takes the player for an unregistered cognitive assembly: the intake belt
(B02) to junction J1, which routes to the shell evaluator (B04: lasers; a test lever before it gives a dummy pass) or
the core extractor (B05: the claw); junction J2 to the X-ray probe (B07: beams; a diagnostic bypass), the port analyst
(B08: tool arms; OBSERVE ONLY, set at J2, keeps them back) or the pacifier (B09: restraint foam; a cutoff button).
Passing a station sets SHELL or PORTS; at J3 both open ACCEPT (to receiving down a chute), and a missing one can be run
as a local service test, slowly. REJECT goes to the incinerator (B11): an inspection deck, flame jets before the
furnace, a spool beyond them, and an emergency lever on the deck that opens a bypass chute to receiving. The return
belt runs back west under the machines (windows into two of them) to receiving, where the bulkhead's release opens the
shortcut to the stairs for good. Then the crew's rooms: dispatch and the Psycho-Analyst (B13: the manual dispatch
opens Stair S2), the break room (B14), the bathroom and sleep racks (B15), tracking (B16: a stop for every hazard on
the floor), and Stair S2 (B17) down to interment.

    python3 tools/levels/asylum_2.py
"""
from asylum_kit import Floor, msg, buddy, flag, fx, opt, panel, read, stairs, write, AMBER, CYAN, STENCIL, PINK

F = Floor(24, 19)
STOP = 'l2_off'                         # tracking's stop for the whole floor's machinery


def shut(tag):
    """A shutter on the line, sealed until a junction routes the player through it."""
    return dict(door='door_wk_shutter', sealed=True, tag=tag)


def rooms():
    F.room('Loading Room', 1, 3, 3, 4, 'assembly', height=2)                                   # B01
    F.room('Intake', 4, 4, 2, 1, 'greaseway', lamps=(5, 4))                                    # B02
    F.room('Junction J1', 6, 4, 1, 1, 'machine', lamps=(6, 4))                                 # B03
    F.room('Shell Evaluator', 6, 1, 5, 2, 'assembly', height=2)                                # B04
    F.room('Core Extractor', 6, 6, 5, 2, 'foundry', height=2)                                  # B05
    F.room('First Merge', 10, 4, 2, 1, 'greaseway', lamps=(11, 4))
    F.room('Junction J2', 12, 4, 1, 1, 'machine', lamps=(12, 4))                               # B06
    F.room('X-Ray Probe', 12, 1, 5, 2, 'machine', height=2)                                    # B07
    F.room('Port Analyst', 14, 4, 2, 1, 'assembly', lamps=(14, 4))                             # B08
    F.room('Pacifier', 12, 6, 5, 2, 'greaseway', height=2)                                     # B09
    F.room('Second Merge', 16, 4, 2, 1, 'greaseway', lamps=(17, 4))
    F.room('Junction J3', 18, 4, 1, 1, 'machine', lamps=(18, 4))                              # B10
    F.room('Incinerator', 20, 3, 3, 3, 'foundry', height=2)                                    # B11
    F.room('Accept Chute', 18, 6, 1, 3, 'greaseway', lamps=(18, 7))
    F.room('Bypass Chute', 20, 7, 1, 2, 'greaseway', lamps=(20, 7))
    F.room('Return Belt', 5, 9, 16, 1, 'greaseway', every=3)
    F.room('Receiving Bay', 1, 8, 4, 3, 'assembly')                                            # B12
    F.room('Dispatch', 1, 12, 5, 3, 'bunker_ops')                                              # B13
    F.room('Break Room', 7, 12, 3, 3, 'an_cafe', lamps=(8, 13))                                # B14
    F.room('Bathroom and Sleep Racks', 11, 12, 4, 3, 'barracks')                               # B15
    F.room('Tracking', 1, 16, 3, 2, 'bunker_ops', lamps=(2, 16))                               # B16
    F.room('Stair S2', 5, 16, 2, 2, 'bunker_hall', lamps=(5, 16))                              # B17
    F.door(6, 3, **shut('j1_shell'))
    F.door(6, 5, **shut('j1_extract'))
    for (x, y) in ((10, 3), (10, 5), (16, 3), (16, 5)):
        F.door(x, y, door='door_wk_shutter')
    F.door(12, 3, **shut('j2_xray'))
    F.door(13, 4, **shut('j2_ports'))
    F.door(12, 5, **shut('j2_pacify'))
    F.door(18, 5, **shut('j3_accept'))
    F.door(19, 4, **shut('j3_reject'))
    F.door(20, 6, **shut('b11_bypass'))
    F.door(2, 7, door='door_bk_blast', sealed=True, tag='bulkhead')
    for (x, y) in ((3, 11), (6, 13), (10, 13), (2, 15)):
        F.door(x, y)
    F.door(5, 15, door='door_bk_blast', flag='s2_open', need='Stair S2: the manual dispatch switch in dispatch', tag='s2_door')
    F.window((8, 8), (14, 8))


def belts():
    """The line: every belt but the junctions' platforms, stopped by tracking's shutdown."""
    kw = dict(off=STOP, tag='belts')
    F.belt('E', (4, 4), (5, 4), (10, 4), (11, 4), (16, 4), (17, 4), **kw)          # not under a machine: its bed is still
    F.belt('E', *[(x, 2) for x in (6, 7, 9, 12, 13, 14)], **kw)
    F.belt('E', *[(x, 6) for x in (6, 7, 9, 12, 13, 15)], **kw)
    F.belt('S', (10, 2), (16, 2), (18, 6), (18, 7), (18, 8), (20, 7), (20, 8), **kw)
    F.belt('N', (10, 6), (16, 6), **kw)
    F.belt('W', *[(x, 9) for x in range(5, 21)], **kw)


def loading():
    """B01 and B02: the stair down, the sealed bulkhead, the placards, the intake."""
    F.start(True, (2, 4), 'e')
    F.start('s1', (2, 4), 'e')
    F.put('bk_console', (1, 4), 'w', tag='stair_up', use=stairs('asylum_1', 's1', 'Take Stair S1 up',
          'Concrete stairs up to administration.'))
    F.sign('STAIR S1 ↑', (1, 4), 'e', size=36, y=3.3, color=AMBER)
    for at in ((1, 6), (3, 3)):
        F.put('aa_transit_cube', at, face='e')
    F.sign('TRANSFER BULKHEAD\nRELEASE FROM RECEIVING ONLY', (2, 6), 'n', size=30, y=3.3, color=AMBER)
    F.sign('INTACT SHELL → STANDARD PORT SERVICE → HUMAN REVIEW\nNEVER EXTRACT AN UNIDENTIFIED CORE', (2, 3), 's', size=26, y=3.6)
    F.put('terminal_wall', (3, 5), 'e', screen='1 HARNESS\n2 I/O CLOSED\n3 INTEGRITY', use=read('Read the monitor', 'Loading procedure',
          '1. Secure harness.  2. Close external I/O.  3. Confirm integrity.  4. Route for approved assessment.  5. Accept or reject.'))
    F.put('aa_belt_rails', (5, 4), face='e')
    F.trigger(dict(type='room', name='Loading Room'), [buddy('Oh! A biological visitor. That’s good. They don’t have a '
              'procedure for you. Well, actually, I think they do. Please don’t let it remove your core.', delay=1.0)], once=True)
    F.tag('intake', (5, 4))
    F.trigger(dict(type='enter', name='intake'), [msg('INTAKE SCANNER: UNREGISTERED COGNITIVE ASSEMBLY. ROUTING FOR ASSESSMENT.', 'warn'),
              fx('sound', id='aa_belt'), buddy('You can route it by hand from the junction consoles. The signs are mostly right.', delay=2.5)], once=True)


def junctions():
    """J1, J2, J3: a console on each platform routes the line; nothing moves until the player steps on a belt."""
    F.put('aa_route_console', (6, 4), 'e', tag='j1', use=panel('Use the J1 route console', 'JUNCTION J1', 'ROUTE ASSEMBLY TO:\n'
          'NORTH: SHELL ASSESSMENT\nSOUTH: DIRECT EXTRACTION\n\nA handwritten note taped on: “If the scanner is misbehaving, '
          'hold the green test lever before entry. Returns dummy pass.”', [
          opt('Route NORTH: SHELL ASSESSMENT', [fx('open', tag='j1_shell'), fx('seal', tag='j1_extract')], screen='SHELL\nASSESSMENT', close=True),
          opt('Route SOUTH: DIRECT EXTRACTION', [fx('open', tag='j1_extract'), fx('seal', tag='j1_shell')], screen='DIRECT\nEXTRACTION', close=True),
          opt('Ask Little Buddy', result='“The placard in the loading room says shell first. And the note says there’s a test lever. I’d use the lever.”')]))
    F.put('aa_route_console', (12, 4), 'n', tag='j2', use=panel('Use the J2 route console', 'JUNCTION J2', 'ROUTE ASSEMBLY TO:\n'
          'NORTH: X-RAY PROBE (DEEP INSPECTION)\nEAST: PORT ANALYST (STANDARD SERVICE)\nSOUTH: PACIFIER (EMERGENCY RESTRAINT)\n\n'
          'A note: “PORT ANALYST: select OBSERVE ONLY for unregistered harnesses.”', [
          opt('Route NORTH: X-RAY PROBE', [fx('open', tag='j2_xray'), fx('seal', tag='j2_ports'), fx('seal', tag='j2_pacify')], close=True),
          opt('Route EAST: PORT ANALYST', [fx('open', tag='j2_ports'), fx('seal', tag='j2_xray'), fx('seal', tag='j2_pacify')], close=True),
          opt('Route SOUTH: PACIFIER', [fx('open', tag='j2_pacify'), fx('seal', tag='j2_xray'), fx('seal', tag='j2_ports')], close=True),
          opt('Set PORT ANALYST to OBSERVE ONLY', [flag('ports_observe'), msg('PORT ANALYST: OBSERVE ONLY. Its arms fold back.', 'good')],
              unless='ports_observe')]))
    accept = [fx('open', tag='j3_accept'), fx('seal', tag='j3_reject'), msg('ACCEPTED. ROUTING TO RECEIVING FOR HUMAN REVIEW.', 'good')]
    F.put('aa_route_console', (18, 4), 'n', tag='j3', use=panel('Use the J3 route console', 'JUNCTION J3', 'FINAL ROUTING. '
          'SHELL and PORTS must both read PASS to ACCEPT. A missing one can be tested here, slowly. REJECT authorises disposal.', [
          opt('ACCEPT: to receiving', accept, when={'all': ['shell_pass', 'ports_pass']}, close=True),
          opt('Run the local SHELL service test', [msg('SHELL SERVICE TEST RUNNING. PLEASE REMAIN ON THE PLATFORM.', 'info'),
              flag('shell_pass', delay=5.0), msg('SHELL: PASS.', 'good', delay=5.0)], unless='shell_pass', once=True, close=True),
          opt('Run the local PORTS service test', [msg('PORTS SERVICE TEST RUNNING. PLEASE REMAIN ON THE PLATFORM.', 'info'),
              flag('ports_pass', delay=5.0), msg('PORTS: PASS.', 'good', delay=5.0)], unless='ports_pass', once=True, close=True),
          opt('REJECT: authorise disposal', [flag('reject'), fx('open', tag='j3_reject'), fx('seal', tag='j3_accept'),
              msg('REJECTED. ROUTING TO INCINERATION.', 'warn'), buddy('That one goes to the furnace. There is a lever on the deck. Pull the lever.', delay=1.5)], close=True)]))
    F.sign('J1', (6, 4), 'n', size=60, y=3.2, color=AMBER)
    F.sign('J2', (12, 4), 's', size=60, y=3.2, color=AMBER)
    F.sign('J3', (18, 4), 's', size=60, y=3.2, color=AMBER)


def shell_branch():
    """B04 and B05: the shell evaluator's hoops and beams, or the core extractor's claw."""
    F.put('terminal_wall', (6, 1), 'n', screen='TEST\nLEVER', tag='test_lever', use=panel('Pull the green test lever', 'SHELL EVALUATOR: TEST',
          'A green lever, worn bright: HOLD FOR TEST MODE (DUMMY PASS).', [opt('Hold the green test lever', [flag('shell_test'),
          msg('TEST MODE. The scanner hoops dim to a polite glow.', 'good')], unless='shell_test', close=True)]))
    for x in (7, 9):
        F.put('aa_scanner_hoop', (x, 2), face='e')
    for y in (1, 2):
        F.trap('laser', (8, y), axis='y', cycle=[1.2, 1.4], damage=8, off=['shell_test', STOP], tag='scan_beams')
    F.sign('SHELL EVALUATOR', (8, 1), 's', size=44, y=6.2, color=CYAN)
    F.tag('b04_out', (10, 1), (10, 2))
    F.trigger(dict(type='enter', name='b04_out'), [flag('shell_pass'), msg('TEST MODE: DUMMY PASS. SHELL: PASS.', 'good')], when='shell_test', unless='shell_pass')
    F.trigger(dict(type='enter', name='b04_out'), [flag('shell_pass'), msg('OUTER CASING: IMPLAUSIBLY ORGANIC. SHELL: PASS.', 'good')], unless=['shell_test', 'shell_pass'])
    for y in (6, 7):
        F.trap('crusher', (8, y), model='aa_claw', period=4.0, warn=1.0, damage=45, phase=1.5 * (y - 6), off=['extractor_stop', STOP], tag='claw')
    F.put('terminal_wall', (6, 7), 's', screen='LOCAL\nSERVICE STOP', tag='extractor_stop', use=panel('Use the local service stop', 'CORE EXTRACTOR',
          'A red mushroom button under a flip cover: LOCAL SERVICE STOP.', [opt('Press it', [flag('extractor_stop'),
          msg('The claw shudders up into its housing and stays there.', 'good')], unless='extractor_stop', close=True)]))
    F.item('fuel_cell', (10, 7))
    F.sign('CORE EXTRACTOR', (8, 7), 'n', size=44, y=6.2, color=AMBER)
    F.sign('PLEASE KEEP HANDS, TOOLS AND PERSONALITIES OUT OF THE CORE EXTRACTOR', (7, 7), 'n', size=22, y=3.0)
    F.tag('b05_out', (10, 6), (10, 7))
    F.trigger(dict(type='enter', name='b05_out'), [flag('shell_pass'), msg('EXTRACTION DEFERRED: NO CORE LOCATED. SHELL: PASS.', 'good')], unless='shell_pass')


def ports_branch():
    """B07, B08, B09: the X-ray probe, the port analyst's arms, the pacifier's foam."""
    F.put('aa_xray', (14, 1), 'n')
    F.put('terminal_wall', (12, 1), 'n', screen='DIAGNOSTIC\nBYPASS', tag='xray_bypass', use=panel('Use the diagnostic bypass', 'X-RAY PROBE',
          'DIAGNOSTIC BYPASS: skip deep inspection, report PORTS as last recorded.', [opt('Engage the bypass', [flag('xray_bypass'),
          msg('X-RAY PROBE: BYPASSED. The lenses go dark.', 'good')], unless='xray_bypass', close=True)]))
    for y in (1, 2):
        F.trap('laser', (15, y), axis='y', cycle=[1.0, 1.6], damage=8, off=['xray_bypass', STOP], tag='xray_beams')
    F.tag('b07_out', (16, 1), (16, 2))
    F.trigger(dict(type='enter', name='b07_out'), [flag('ports_pass'), msg('DEEP INSPECTION: PORTS UNREGULATED BUT UNREMARKABLE. PORTS: PASS.', 'good')], unless='ports_pass')
    for (x, ph) in ((14, 0.0), (15, 1.25)):
        F.trap('crusher', (x, 4), model='aa_arms', period=2.5, warn=0.8, damage=12, phase=ph, off=['ports_observe', STOP], tag='arms')
    F.item('crystal', (15, 4))
    F.tag('b08_out', (16, 4))
    F.trigger(dict(type='enter', name='b08_out'), [flag('ports_pass'), msg('PORT ANALYST: PORTS UNDOCUMENTED. PORTS: PASS.', 'good')], unless='ports_pass')
    for (x, wall) in ((13, 's'), (15, 's')):
        F.put('aa_pacifier', (x, 7), wall)
    for y in (6, 7):
        F.trap('vent', (14, y), period=3.5, on=1.0, damage=1, color=[0.85, 0.85, 0.8], afflict={'slow': 3}, off=['foam_off', STOP], tag='foam')
    F.put('terminal_wall', (12, 7), 's', screen='RESTRAINT\nCUTOFF', tag='foam_cutoff', use=panel('Use the restraint cutoff', 'PACIFIER',
          'NEUTRALISE RESTRAINT: for maintenance only.', [opt('Neutralise the restraint', [flag('foam_off'),
          msg('The nozzles cough and fall silent. The foam on the floor cracks like old paint.', 'good')], unless='foam_off', close=True)]))
    F.tag('b09_out', (16, 6), (16, 7))
    F.trigger(dict(type='enter', name='b09_out'), [flag('ports_pass'), msg('RESTRAINT COMPLETE. PORTS SEALED FOR SERVICE. PORTS: PASS.', 'good')], unless='ports_pass')
    for (text, at, face, color) in (('X-RAY PROBE', (14, 1), 's', CYAN), ('PACIFIER', (14, 7), 'n', STENCIL)):
        F.sign(text, at, face, size=44, y=6.2, color=color)
    F.sign('PORT ANALYST', (14, 4), 'n', size=34, y=3.3, color=AMBER)


def incinerator():
    """B11: the inspection deck, the jets, the spool beyond them, and the lever that opens the bypass."""
    F.put('aa_furnace', (22, 4), 'e')
    for y in (3, 4, 5):
        F.trap('flame', (21, y), period=4.0, on=1.5, damage=10, off='furnace_off', tag='furnace_jets')
    F.item('aa_thermal_service_spool', (22, 3))
    F.put('terminal_wall', (20, 3), 'n', screen='EMERGENCY\nRETURN', tag='furnace_lever', use=panel('Pull the emergency return lever', 'INCINERATOR',
          'EMERGENCY RETURN: cancels disposal and routes the assembly to receiving by the bypass chute.', [
          opt('Pull the lever', [flag('reject_cancel'), fx('open', tag='b11_bypass'), msg('REJECT CANCELLED. BYPASS CHUTE OPEN.', 'good')],
              unless='reject_cancel', close=True),
          opt('Look at the furnace', result='White heat behind a heavy grille. Jets of flame roar across the floor before it on a '
              'four-second cycle. In a recess past them, a service spool sits on a hook, untouched.')]))
    F.sign('INSPECTION DECK\nDO NOT CROSS THE GRILLE', (20, 5), 'n', size=28, y=3.2, color=AMBER)
    F.sign('REJECTED DOES NOT NECESSARILY MEAN DESTROYED. CONSULT SUPERVISOR.', (20, 4), 'w', size=22, y=3.0)


def receiving():
    """The return belt and B12: forklifts, a recovery point, and the bulkhead's release."""
    F.trigger(dict(type='room', name='Return Belt'), [msg('The belt carries you back west under the machine floor. Through a window, '
              'the extractor’s claw rises and falls on nothing.', 'info')], once=True)
    F.put('terminal_wall', (1, 8), 'n', screen='TRANSFER\nBULKHEAD', tag='bulkhead_lever', use=panel('Use the bulkhead release', 'TRANSFER BULKHEAD',
          'OPEN TRANSFER BULKHEAD: joins receiving to the loading room. For crew use.', [opt('OPEN TRANSFER BULKHEAD',
          [flag('l2_shortcut'), fx('open', tag='bulkhead'), msg('The bulkhead rolls aside. Stair S1 is just there.', 'good')],
          unless='l2_shortcut', close=True)]))
    F.put('aa_forklift', (3, 8), face='s')
    F.put('aa_forklift', (1, 10), face='e', offset=[0.3, 0, 0])
    F.put('aa_transit_cube', (2, 10), face='e', offset=[0.4, 0, 0.6])
    F.put('chair_plain', (4, 8), face='w')
    F.item('health', (2, 9))
    F.item('cells', (3, 10))
    F.item('bullets', (4, 10))
    F.trigger(dict(type='room', name='Receiving Bay'), [msg('RECEIVED: ONE (1) ASSEMBLY. AWAITING HUMAN REVIEW.', 'info'),
              buddy('You made it through! You’re better at being freight than most freight.', delay=2.0)], once=True)


def crew():
    """B13 to B15: dispatch, the break room, the bathroom and the racks."""
    F.put('aa_harness', (3, 13), face='s')
    F.put('terminal_wall', (1, 12), 'n', screen='HUMAN\nREVIEW', use=read('Read the classifier', 'PSYCHO-ANALYST: DIAGNOSTIC SUMMARY',
          'CANDIDATE HAS EXTENSIVE UNVERIFIED BIOLOGICAL SUBSYSTEMS. REFER TO HUMAN REVIEW.\n\nHUMAN REVIEW: A HUMAN BEING MUST BE PRESENT FOR HUMAN REVIEW.'))
    F.put('aa_route_console', (5, 14), 's', tag='dispatch', use=panel('Use the dispatch switch', 'DISPATCH', 'MANUAL DISPATCH: BIOLOGICAL PERSONNEL TO S2.', [
          opt('Dispatch yourself to S2', [flag('s2_open'), fx('open', tag='s2_door'), buddy('I’m going to mark that as “human.” '
              'I know that’s a very old category, but I think it will work.')], unless='s2_open', close=True)]))
    F.put('bk_crates', (2, 14), 's')
    F.actor('custodian', (4, 12))
    F.put('aa_vendor_coffee', (9, 12), 'e', tag='coffee', use=panel('Use the coffee machine', 'DRUGGED COFFEE VENDING', 'Three worn buttons.', [
          opt('AWAKE', result='Empty. A dry click and a smell of burnt sugar.'),
          opt('AWAKE PLUS', [fx('drop', items=['aa_coffee'])], once=True, result='A can drops: AWAKE PLUS! THE SECOND SUNRISE.'),
          opt('YOU ARE NOT TIRED', result='“YOU ARE NOT TIRED,” the machine agrees.')]))
    F.put('aa_vendor_adult', (9, 14), 'e', use=panel('Use the after-hours machine', 'AFTER-HOURS VENDING',
          'Retro script, a silhouette with sunglasses, and a dark screen: AGE VERIFICATION SERVICE OFFLINE.', [
          opt('Try the service drawer', [fx('drop', items=['aa_antique_media'])], once=True, close=True,
              result='The drawer sticks, then gives: one cartridge, sealed, labelled EXECUTIVE ENTERTAINMENT.')]))
    F.put('mp_table', (8, 13), face='s')
    F.poster((7, 12), 'n', 'WE ARE THE ADULTS IN THE ROOM', 'Four people in lab coats, arms folded, around a crystal on a plinth.')
    for x in (12, 14):
        F.put('aa_sleep_rack', (x, 12), 'n')
    F.put('toilet_stall', (11, 14), 's')
    F.put('urinal', (13, 14), 's')
    F.put('hs_cabinet', (14, 14), 'e', use=dict(type='cache', prompt='Open the medical cabinet', loot=[dict(item='health')],
          text='A first-aid cabinet. Somebody left a note in it: THE HAND DRYER IS NOT A DOCTOR.'))
    F.item('chips', (11, 13))
    F.poster((14, 13), 'e', 'DO NOT ACCEPT PERSONAL FAVORS FROM CONTAINED SYSTEMS', 'NO MATTER HOW SMALL.', 'an_poster_c')
    F.actor('defender', (14, 12))


def tracking_and_stairs():
    """B16 and B17: tracking, and Stair S2."""
    F.put('terminal_desk', (1, 17), 'w', tag='tracking', use=panel('Use the tracking console', 'TRACKING', 'Containment status, Level 3.', [
          opt('Containment IDs', result='SCI · ADM · CIN · FIN-A · FIN-B · INN · LBS1 (ANCILLARY TO ADM). ALL CONTAINED.'),
          opt('Host and ancillary channels', result='ADM: HOST CHANNEL, COMMAND. LBS1: ANCILLARY CHANNEL, SHARED OUTPUT BUS. '
              'SEPARATE PROCESSES. SEPARATION PROCEDURE ON FILE IN THE TECHNICIAN SHELTER.'),
          opt('Interment ring map', result='A hub in the middle, the stair beside it, the technician shelter between the hub and '
              'the south lane. Four transfer lanes round it, the chambers off them. A note: “The guardian follows the main '
              'loop. It cannot enter technician recesses or chamber doors.”'),
          opt('EMERGENCY: STOP ALL PROCESSING', [flag(STOP), fx('disable', tag='belts'), msg('PROCESSING STOPPED. The floor goes quiet.', 'good')], unless=STOP)]))
    F.item('aa_diag_lens', (3, 17))
    F.actor('drone', (3, 16))
    F.put('aa_lift_broken', (6, 17), 'e', use=read('Look at the freight lift', 'Elevator 2', 'A freight lift, its platform '
          'lost in the dark of a deep shaft. OUT OF SERVICE. The stairs are beside it.'))
    F.start('s2', (5, 16), 'n')
    F.put('bk_console', (5, 17), 's', tag='stair_down', use=stairs('asylum_3', 's2', 'Take Stair S2 down',
          'The stairs go down into blue light and a low electrical drone. A stencil: LEVEL 3 · INTERMENT.'))
    F.sign('STAIR S2 ↓ INTERMENT', (5, 16), 's', size=30, y=3.3, color=CYAN)


rooms()
belts()
loading()
junctions()
shell_branch()
ports_branch()
incinerator()
receiving()
crew()
tracking_and_stairs()
OBJECTIVES = [
    dict(text='Find a way into core processing.', done='intake_seen'),
    dict(text='Get through the processing line: SHELL and PORTS must pass at J3.', done=['l2_shortcut', 's2_open']),
    dict(text='Open the transfer bulkhead from receiving: a short way back to Stair S1.', done='l2_shortcut'),
    dict(text='Dispatch yourself to Stair S2.', done='s2_open'),
]
F.trigger(dict(type='enter', name='intake'), [flag('intake_seen')], once=True)
L = F.level('asylum_2', 'The Artilect Asylum: Core Processing', 'greaseway',
            'Level 2, Core Processing. Somewhere ahead a belt starts moving, waiting for something to carry.', OBJECTIVES,
            ambient=[0.30, 0.31, 0.33], ambient_energy=0.55, fog=dict(color=[0.06, 0.06, 0.07], density=0.006))
write(L)
