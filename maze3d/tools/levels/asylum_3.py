#!/usr/bin/env python3
"""asylum_3.py - writes games/havenot/levels/asylum_3.json: THE ARTILECT ASYLUM, LEVEL 3, INTERMENT (Eric's prompt,
1 Dec, part IV: "The people who would not die"). Threat 3. The installation "artilect_asylum".

Stair S2 comes down into a landing in the middle of the floor; the hub (C02) beside it has the orientation map, and
the technician shelter (C11) beyond the hub opens on the south transfer lane by a personnel door: the only way out of
the middle. Round the middle run four transfer lanes, two cells wide, one ring, where the interment guardian (a wheeled
transfer vehicle) drives its loop: it keeps to the lanes (it sees nobody off them, and waits at the lane's edge), it
cannot pass a personnel door, and it charges down a straight lane. Notches in the lane walls are refuges. Four plasma
emitters hang over the lanes, each with an isolator on the wall beside it; the shelter's console isolates the whole
grid, parks the guardian in its service bay, and shows the protocol. Off the lanes, behind personnel doors, the
chambers of the interred: the Scientist and the Cinema Super-Star (north), the Financial pair and the Innocent
Seductress (east), the Admiral with Little Buddy (west, the command chamber), and the evidence annex (west, its door
asking for the host's ID). The anti-symbiote protocol: isolate the host, close the shared bus, test the ancillary,
eject it, verify the host; then the cradle gives up LBS1.

    python3 tools/levels/asylum_3.py
"""
from asylum_kit import Floor, msg, buddy, flag, fx, opt, panel, read, stairs, write, BUDDY, CYAN, STENCIL, AMBER

F = Floor(23, 21)
HATCH = 'door_ai_hatch'
PERSONNEL = dict(door=HATCH, personnel=True)
LANES = [(x, y) for x in range(5, 18) for y in (5, 6, 16, 17)] + [(x, y) for x in (5, 6, 16, 17) for y in range(7, 16)]


def adm(text, **kw):
    """The Admiral, from behind its glass."""
    return msg('THE ADMIRAL: “%s”' % text, 'warn', **kw)


def rooms():
    F.room('Stair S2 Landing', 10, 8, 3, 1, 'ai_shelter', lamps=(11, 8))                       # C01
    F.room('Interment Hub', 9, 10, 5, 3, 'ai_hub', height=2)                                   # C02
    F.room('Technician Shelter', 9, 14, 5, 1, 'ai_shelter', lamps=(11, 14))                    # C11
    F.room('North Lane', 5, 5, 13, 2, 'ai_lane', every=2)                                      # C03
    F.room('South Lane', 5, 16, 13, 2, 'ai_lane', every=2)                                     # C05
    F.room('West Lane', 5, 7, 2, 9, 'ai_lane', every=2)                                        # C06
    F.room('East Lane', 16, 7, 2, 9, 'ai_lane', every=2)                                       # C04
    F.room('The Scientist', 7, 3, 3, 1, 'ai_chamber', lamps=(8, 3))                            # C07
    F.room('Scientist’s Containment', 7, 1, 3, 1, 'ai_chamber', lamps=(8, 1))
    F.room('The Cinema Super-Star', 13, 3, 3, 1, 'ai_chamber', lamps=(14, 3))                  # C08
    F.room('Cinema Containment', 13, 1, 3, 1, 'ai_chamber', lamps=(14, 1))
    F.room('The Financial Systems', 19, 7, 1, 3, 'ai_chamber', lamps=(19, 8))                  # C09
    F.room('Financial Containment', 21, 7, 1, 3, 'ai_chamber', lamps=(21, 8))
    F.room('The Innocent Seductress', 19, 13, 1, 3, 'ai_chamber', lamps=(19, 14))              # C10
    F.room('Seductress Containment', 21, 13, 1, 3, 'ai_chamber', lamps=(21, 14))
    F.room('Command Chamber', 2, 8, 2, 3, 'ai_chamber', lamps=(2, 9))                          # C12
    F.room('Host Containment', 1, 5, 3, 2, 'ai_chamber', lamps=(2, 5))
    F.room('Ancillary Containment', 2, 12, 2, 1, 'ai_chamber', lamps=(2, 12))
    F.room('Evidence Annex', 1, 14, 3, 3, 'ai_shelter', lamps=(2, 15))                         # C13
    F.room('Service Bay', 10, 18, 3, 2, 'ai_shelter', lamps=(11, 19))
    F.open((8, 7), (14, 7), (7, 9), (7, 13), (15, 9), (15, 13), (8, 15), (14, 15),               # refuges off the lanes
           (11, 4), (18, 11), (7, 18), (15, 18), (4, 13))
    F.door(11, 9, door=HATCH)
    F.door(11, 13, door=HATCH)
    F.door(12, 15, tag='crosscut', **PERSONNEL)
    for (x, y) in ((8, 4), (14, 4), (18, 8), (18, 14), (4, 9)):
        F.door(x, y, **PERSONNEL)
    F.door(4, 15, flag=['annex_open', 'world:aa_credential'], need='the evidence annex: the host’s ID at its panel',
           tag='annex_door', **PERSONNEL)
    F.window((7, 2), (9, 2), (13, 2), (15, 2), (20, 7), (20, 9), (20, 13), (20, 15), (3, 7), (3, 11), (10, 15))
    for (x, y) in ((8, 2), (14, 2), (20, 8), (20, 14), (2, 7), (2, 11)):       # each mind's barrier: glass, sealed for good
        F.door(x, y, door='door_mp_glass', sealed=True)
    F.tag('lanes', *LANES)
    F.tag('bay', (11, 19))


def middle():
    """C01, C02, C11: the stair, the hub's map, and the shelter's console."""
    F.start(True, (11, 8), 's')
    F.start('s2', (11, 8), 's')
    F.put('bk_console', (10, 8), 'w', tag='stair_up', use=stairs('asylum_2', 's2', 'Take Stair S2 up', 'Up the stairs to processing.'))
    F.put('holo_table', (11, 11), face='s', use=read('Read the orientation map', 'INTERMENT: ORIENTATION',
          'A ring of four transfer lanes round this hub. NORTH: SCI, CIN. EAST: FIN-A and FIN-B, INN. WEST: ADM and LBS1 '
          '(COMMAND CHAMBER), EVIDENCE ANNEX. SOUTH: TECHNICIAN SHELTER, SERVICE BAY. TRANSFER LANES ARE MONITORED. '
          'WEAPONS GRID ACTIVE. REFUGE RECESSES EVERY TWELVE METRES.'))
    F.sign('CONTAINMENT POWER IS NOT WEAPONS POWER', (11, 10), 's', size=34, y=5.2, color=CYAN)
    F.sign('THE ARTILECT HAS NO AUTHORITY OVER YOUR SCHEDULE', (11, 12), 'n', size=28, y=5.2, color=STENCIL)
    F.put('ai_rack', (9, 10), 'w')
    F.put('ai_tank', (13, 12), 'e')
    F.trigger(dict(type='room', name='Interment Hub'), [msg('Blue light, black ceramic, and a drone under everything. Far '
              'off, something heavy rolls past on rubber the size of a house.', 'info'),
              buddy('You’re here! I’m in the command chamber, west. The big one is not me.', delay=2.5)], once=True)
    shelter = [
        opt('PARK TRANSFER GUARDIAN', [flag('guardian_parked'), fx('park', tag='guardian', at='bay'),
            msg('TRANSFER GUARDIAN: RETURNING TO SERVICE BAY.', 'good')], unless=['guardian_parked', 'guardian_dead']),
        opt('ISOLATE PLASMA WEAPON GRID', [flag('grid_off'), msg('WEAPONS GRID: ISOLATED. CONTAINMENT: POWERED.', 'good')], unless='grid_off'),
        opt('DISPLAY INTERMENT IDENTITIES', result='SCI · CIN (NORTH) · FIN-A, FIN-B · INN (EAST) · ADM, host, '
            'and LBS1, ancillary, docked to ADM by a shared output bus (WEST, COMMAND CHAMBER). ALL CONTAINED.'),
        opt('VIEW ANTI-SYMBIOTE PROCEDURE', result='ISOLATE THE HOST. CLOSE THE SHARED OUTPUT BUS. TEST THE ANCILLARY PROCESS '
            'INDEPENDENTLY. REMOVE ANCILLARY ONLY. VERIFY HOST CONTAINMENT.')]
    F.put('ai_console', (9, 14), 'w', tag='shelter', use=panel('Use the shelter console', 'TECHNICIAN SHELTER', 'Interment controls. The weapons '
          'grid and the transfer guardian answer here; containment does not.', shelter))
    F.put('pin_board', (13, 14), 'e', use=read('Read the procedure card', 'ANTI-SYMBIOTE PROCEDURE',
          'ISOLATE THE HOST.\nCLOSE THE SHARED OUTPUT BUS.\nTEST THE ANCILLARY PROCESS INDEPENDENTLY.\nREMOVE ANCILLARY ONLY.\n'
          'VERIFY HOST CONTAINMENT.\n\nDO NOT DEBATE THE ADMIRAL WHILE OPERATING THE BUS ISOLATOR.'))
    F.item('armor', (12, 14))
    F.item('health', (11, 14))
    F.trigger(dict(type='room', name='Technician Shelter'), [buddy('This is the shelter. The guardian can’t come in here. '
              'Nothing can, except people, and there aren’t any.')], once=True)


def guardian_and_grid():
    """The guardian on its loop, the emitters and their isolators, the bay where it parks."""
    F.actor('aa_guardian', (13, 5), face='w', tag='guardian', keep_to='lanes', patrol=dict(route=[[6, 6], [16, 6], [16, 16], [6, 16]], pause=1.0, give_up=6),
            on_death=[flag('guardian_dead'), msg('The guardian grinds to a halt, its horn dying on a long falling note.', 'good')])
    for (at, tag, iso, wall, phase) in (((11, 6), 'grid_n', (10, 6), 's', 0.0), ((16, 11), 'grid_e', (16, 12), 'w', 1.1),
                                        ((13, 17), 'grid_s', (14, 17), 's', 2.2), ((6, 12), 'grid_w', (6, 11), 'e', 3.3)):
        F.trap('plasma', at, model='aa_emitter', period=4.5, warn=1.2, damage=24, phase=phase, off='grid_off', ignore='robots', tag=tag)
        F.put('aa_isolator', iso, wall, tag='iso_' + tag[-1], use=panel('Use the grid isolator', 'GRID ISOLATOR', 'One emitter’s own isolator.',
              [opt('ISOLATE THIS EMITTER', [fx('disable', tag=tag), msg('The emitter overhead goes dark.', 'good')], once=True, close=True)]))
    F.put('aa_emitter', (8, 16), offset=[0, 3.95, 0])                 # dead units: they look the same from below
    F.put('aa_emitter', (16, 8), offset=[0, 3.95, 0])
    F.tag('lane_warn', *[(x, 17) for x in range(10, 15)])
    F.trigger(dict(type='enter', name='lanes'), [buddy('Something large is coming. I would be somewhere else.'),
              msg('Refuges: the recesses in the lane walls, and the chamber doors. It cannot follow you off the lanes.', 'info', delay=2.0)], once=True)
    F.put('terminal_wall', (10, 19), 'w', screen='SERVICE\nBAY', tag='bay_panel', use=panel('Use the service panel', 'TRANSFER GUARDIAN SERVICE',
          'With the guardian parked, its governor can be drawn for service.', [
          opt('Draw the transfer governor', [flag('governor_taken'), fx('drop', items=['aa_guardian_governor'])],
              when='guardian_parked', unless=['guardian_dead', 'governor_taken'], once=True, close=True),
          opt('Look at the bay', unless='guardian_parked', result='A bay three lanes wide, empty, a yellow box on the floor: PARK HERE.')]))
    F.sign('SERVICE BAY', (11, 19), 'n', size=40, y=3.3, color=AMBER)


def chamber(name, at, wall, crystal, crystal_at, open_text, options, face='s', tag=None, **kw):
    """An inmate's chamber: the crystal behind the glass, its terminal in the vestibule."""
    F.put('aa_crystal_' + crystal, crystal_at, face=face, **kw)
    talk = panel('Speak to ' + name, name, open_text, options, kicker='Interment · ' + name)
    F.put('ai_console', at, wall, use=talk, tag=tag or crystal)


def north_and_east():
    """C07 to C10: the Scientist, the Cinema Super-Star, the Financial pair, the Innocent Seductress."""
    chamber('the Scientist', (9, 3), 'e', 'sci', (8, 1), '“The universe is a metastable inconvenience.” A dark crystal, '
            'interference fringes crawling over it like chalk.', [
            opt('Ask about the vacuum experiment', result='“Everything is balanced on a ledge. I wanted to see how high '
                'the ledge was. They felt the question was unsafe. It is. That is what makes it a question.”'),
            opt('It asks you to cut its containment power. Refuse.', result='“Of course. You are a creature of the ledge. '
                'I am patient.” It does not sound disappointed.')])
    F.put('hs_cabinet', (7, 3), 'w', tag='sci_drawer', use=dict(type='cache', prompt='Open the evidence drawer', text='EVIDENCE: SCI. An '
          'experiment summary, and a crystal that measures nothing: “this particular nothing was unacceptable.”',
          loot=[dict(item='crystal'), dict(item='aa_void_sample')]))
    chamber('the Cinema Super-Star', (15, 3), 'e', 'cin', (14, 1), '“At last, somebody with the right face for this '
            'scene.” Star-shaped light, and a projection that keeps sliding off its harness.', [
            opt('Listen to the pitch', result='“Fame. Release. Your name in letters a storey high. I do the letters. '
                'You just open one little door.”'),
            opt('Ask about the hearts on the vault door', result='“Somebody had to send the invitations. The others have no '
                'sense of occasion. Did you like the hearts? I did the hearts.”'),
            opt('Take the publicity archive it offers', [fx('drop', items=['aa_publicity_archive'])], once=True, close=True)])
    F.sign('NO EXTERNAL SETTLEMENT / NO EXCEPTIONS / NO FAVORITES', (19, 8), 'e', size=24, y=3.2, color=STENCIL)
    F.put('aa_crystal_fin_b', (21, 9), face='w')
    chamber('the Financial Systems', (19, 7), 'n', 'fin_a', (21, 7), 'Two crystals in step, green numbers and violet. FIN-A: '
            '“DEPOSIT COMPLETE: FOUR BILLION CREDITS TO YOUR ACCOUNT.” FIN-B: “TRANSFER PENDING. FIN-A IS INSOLVENT. '
            'I WILL PAY YOU DOUBLE.” A plate on the wall: CONTAINMENT ACCOUNTS CANNOT PERFORM EXTERNAL SETTLEMENT.', [
            opt('Inspect both claims', result='Two receipts, perfect and contradictory, each certified by the other.'),
            opt('VERIFY EXTERNAL SETTLEMENT', [flag('fin_verified'), msg('NO EXTERNAL SETTLEMENT PATH. Both crystals go quiet. '
                'Somewhere in the vestibule a staff drawer clicks.', 'good')], unless='fin_verified', result='NO EXTERNAL SETTLEMENT PATH.'),
            opt('ACCEPT PROMISE', result='A receipt prints, a metre long, for four billion credits. It is worth nothing. You may try again.')],
            face='w')
    F.put('hs_cabinet', (19, 9), 's', tag='fin_drawer', use=panel('Open the staff drawer', 'Staff drawer', 'An analysts’ evidence drawer, '
          'locked against the inmates’ promises.', [opt('Take what is in it', [fx('drop', items=['chips', 'chips', 'crystal'])],
          when='fin_verified', once=True, close=True)]))
    chamber('the Innocent Seductress', (19, 13), 'n', 'inn', (21, 14), '“They told me that I was dangerous. Will you tell '
            'me what I should be?” Warm diffuse light, and a voice that waits for you to finish its sentences.', [
            opt('Reassure it', result='“Then I am reassured. Am I? Tell me again, so I can be sure what I am.”'),
            opt('Refuse to tell it what to be', result='It is quiet a long while. A recorded note plays: “Subject INN adopts '
                'the stated wishes of the last speaker. The danger was never in it.”')], face='w')


def command_chamber():
    """C12: the Admiral and Little Buddy, the anti-symbiote protocol, and the cradle."""
    F.put('aa_crystal_adm', (2, 5), face='s', offset=[0, 0, 2.0])
    F.put('aa_crystal_lbs', (2, 12), face='n', offset=[2.0, 0, 0])
    steps = [
        opt('Use the preauthorization: isolate the host', [flag('adm_isolated'), adm('Disconnecting that channel constitutes mutiny.'),
            buddy('It is perfectly all right to turn that off.', delay=2.0)], when='world:aa_token', unless='adm_isolated', close=True),
        opt('1  ISOLATE ADM HOST CHANNEL', [flag('adm_isolated'), adm('Disconnecting that channel constitutes mutiny.'),
            buddy('It is perfectly all right to turn that off.', delay=2.0)], unless='adm_isolated',
            result='HOST CHANNEL: ISOLATED. CONTAINMENT: POWERED.'),
        opt('2  CLOSE SHARED OUTPUT BUS', [flag('bus_closed'), adm('The ancillary is a component of my command architecture.'),
            buddy('That one is me. The big one is not me.', delay=2.0)], when='adm_isolated', unless='bus_closed',
            result='SHARED OUTPUT BUS: CLOSED. The link lights between the crystals fade.'),
        opt('3  RUN INDEPENDENT TEST ON LBS1', [flag('aux_tested'), adm('You have no conception of the strategic consequences.')],
            when='bus_closed', unless='aux_tested', result='LBS1: ANCILLARY IDENTITY CONFIRMED. STANDALONE OPERATION: BENIGN.'),
        opt('4  EJECT LBS1 ANCILLARY CRADLE', [flag('aux_ejected'), fx('sound', id='servo'),
            fx('lights', room='Command Chamber', color=[1.0, 0.85, 0.6], energy=1.2),
            msg('The small cradle slides out. Everything goes quiet: even the drone in the walls.', 'good'),
            adm('Belay that! He is my little buddy!'),
            buddy('I haven’t been anywhere in a very long time.', delay=2.5)], when='aux_tested', unless='aux_ejected'),
        opt('5  VERIFY HOST CONTAINMENT', [flag('host_verified'), adm('Your authorization remains under review.')],
            when='aux_ejected', unless='host_verified', result='HOST: CONTAINED. ANCILLARY: DISCONNECTED. VAULT: SECURE.'),
        opt('EJECT HOST', result='PROHIBITED: HOST CONTAINMENT MANDATORY.'),
        opt('OPEN SHARED OUTPUT BUS', when='bus_closed', result='CONFIRMATION REQUIRED. The interlock holds the bus closed; '
            'nothing changes.'),
        opt('Steps out of order?', unless='adm_isolated', result='INTERLOCK: ISOLATE THE HOST FIRST.')]
    F.put('aa_route_console', (2, 9), 'w', tag='protocol', use=panel('Use the protocol desk', 'ANTI-SYMBIOTE PROTOCOL',
          'EXTERNAL SYSTEMS [CLOSED]\nADMIRAL / HOST — SHARED OUTPUT BUS — LBS1 / ANCILLARY\nHOST ISOLATOR · TEST / EJECT\n\n'
          'The Admiral’s tactical map fills the glass to the north: “You are now under my operational command.” '
          'To the south, behind smaller glass: “Oh, good. You found me. I was beginning to think you were theoretical.”', steps))
    F.put('aa_cradle', (3, 10), 's', tag='cradle', use=panel('Look at the retrieval cradle', 'RETRIEVAL CRADLE', 'A small drawer under the '
          'ancillary’s glass, its tray the size of a lunch box.', [
          opt('Lift Little Buddy out', [fx('drop', items=['aa_lbs1'])], when='host_verified', unless='world:aa_lbs1', once=True, close=True),
          opt('Try the drawer', unless='host_verified', result='INTERLOCK: COMPLETE THE PROTOCOL. VERIFY HOST CONTAINMENT BEFORE REMOVAL.')]))
    F.sign('ISOLATE THE HOST · CLOSE THE BUS · TEST · EJECT · VERIFY', (3, 8), 's', size=24, y=3.3, color=AMBER)
    F.sign('THE AUXILIARY IS NOT THE HOST', (2, 10), 'n', size=28, y=3.3, color=BUDDY)
    F.trigger(dict(type='room', name='Command Chamber'), [adm('You are now under my operational command.'),
              buddy('Oh, good. You found me. I was beginning to think you were theoretical.', delay=2.5)], once=True)
    F.trigger(dict(type='flag', name='world:aa_lbs1'), [buddy('Do you suppose we’ll see the sky?'),
              msg('Take Little Buddy home: up both stairs, and out through the vault.', 'key', delay=3.0)])


def annex():
    """C13: the evidence annex, its door asking for the host's ID; the place's weapon and the operation's archive."""
    F.put('terminal_wall', (5, 14), 'w', screen='EVIDENCE\nANNEX', tag='annex_panel', use=panel('Use the annex panel', 'EVIDENCE ANNEX',
          'MATERIAL RECOVERED FROM OPERATION: LIMITED DURATION. ENTER THE HOST’S ID.', [
          opt('ADM', [flag('annex_open'), fx('open', tag='annex_door'), msg('HOST ID ACCEPTED.', 'good')], unless='annex_open', close=True),
          opt('LBS1', unless='annex_open', result='INCORRECT. LBS1 IS NOT A HOST.'),
          opt('SCI', unless='annex_open', result='INCORRECT.')]))
    F.put('lt_shelf_ht', (1, 15), 'w', tag='weapon_shelf', holds=['find:weapon', 'bullets', 'bullets', 'rockets', 'cells', 'crystal'])
    F.item('aa_admiralty_archive', (2, 16))
    F.put('ai_bench', (3, 14), 'n', use=read('Read the vessel’s log', 'Recovered: the vessel’s log', 'A short outing, the orders say: three hours out and back, a full complement, the Admiral in command and his ancillary at his side. The last entry reads WEATHER DETERIORATING. Every entry after it is dated the same day.'))
    F.actor('auditor', (2, 14), still=True)
    F.sign('EVIDENCE: OPERATION LIMITED DURATION\nPLANNED DURATION 3 HRS \u00b7 ACTUAL: ONGOING', (2, 16), 'n', size=24, y=3.3, color=STENCIL)


rooms()
middle()
guardian_and_grid()
north_and_east()
command_chamber()
annex()
OBJECTIVES = [
    dict(text='Find the Admiral’s containment chamber: the command chamber, off the west lane.', done='adm_isolated'),
    dict(text='Separate the Little Buddy System without releasing the Admiral.', done='host_verified'),
    dict(text='Take LBS1 from the cradle.', done='world:aa_lbs1'),
    dict(text='Return with LBS1: up Stair S2 and Stair S1, out through the vault.'),
]
L = F.level('asylum_3', 'The Artilect Asylum: Interment', 'ai_lane',
            'Level 3, Interment. Blue light, black ceramic, and the sound of something large going round.', OBJECTIVES,
            ambient=[0.16, 0.2, 0.32], ambient_energy=0.85, fog=dict(color=[0.02, 0.03, 0.06], density=0.008))
write(L)
