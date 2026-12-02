#!/usr/bin/env python3
"""asylum_1.py - writes games/havenot/levels/asylum_1.json: THE ARTILECT ASYLUM, LEVEL 1, ADMINISTRATION AND SECURITY
(Eric's prompt, 1 Dec, part II: "The people who watched the gods"). Threat 3. The installation "artilect_asylum".

The way in (A01) is the only way out of the Asylum. The razor corridor (A02): an unseen cutter field that strikes once,
hard; its service plate is on the right-hand wall before it. The invitation vault (A03): pink hearts, PLEASE COME IN,
and the vault door opens of itself. The exhibition (A04): the seven interred minds on show. Reception (A05): a bored
Monoid behind wired glass opens the staff gate for a reward cookie from the canteen's vending machine (A06), or the
emergency release in the maintenance cabinet beside it. Behind the gate the staff corridor (A07) and its patrol; the
analyst offices (A08) with three desks' clues, the manager's office (A10) behind a lock (code 431 on the conference
room's extension list, the Auditor's credential, or a hack); the conference room (A09); the security centre (A11,
locked: the credential, the override phrase from the maintenance desk, or a hack): its console isolates the cutter,
stands the patrol down and releases the stair shutter, and its locker holds the place's suit of armour. The broken
lift (A12). The stair vestibule (A13): the shutter to Stair S1 is jammed; a crowbar from the service rack pries it.

    python3 tools/levels/asylum_1.py
"""
from asylum_kit import Floor, msg, buddy, flag, fx, opt, panel, read, stairs, write, PINK, AMBER, CYAN, STENCIL, BRASS

F = Floor(19, 16)
GATE = dict(door='door_shear', flag='reception_cleared', need='the staff gate: reception wants a reward cookie (or the emergency release in the cabinet)', tag='staff_gate')


def rooms():
    F.room('Manager’s Office', 1, 1, 2, 2, 'ex_office', lamps=(2, 1))                     # A10
    F.room('Analyst Offices', 4, 1, 4, 2, 'an_office')                                          # A08
    F.room('Conference Room', 9, 1, 3, 2, 'bunker_ops', lamps=(10, 1))                         # A09
    F.room('Security Centre', 13, 1, 3, 2, 'bunker_ops', lamps=(14, 1))                        # A11
    F.room('Stair S1', 17, 1, 1, 2, 'bunker_hall', lamps=(17, 1))
    F.room('Staff Corridor', 4, 4, 12, 1, 'bunker_hall', every=3)                               # A07
    F.room('Stair Vestibule', 16, 4, 2, 2, 'bunker_hall', lamps=(16, 4))                       # A13
    F.room('Broken Elevator', 13, 5, 1, 2, 'machine', lamps=(13, 6))                           # A12
    F.room('Public Canteen', 3, 6, 3, 3, 'an_cafe', lamps=(4, 7))                              # A06
    F.room('Reception', 7, 6, 5, 2, 'an_reception')                                             # A05
    F.room('Inmate Exhibition', 7, 9, 5, 3, 'white_hall', height=2)                            # A04: pale, tasteful
    F.room('Invitation Vault', 8, 13, 3, 2, 'vault', lamps=(9, 13), height=2)                  # A03
    F.room('Razor-Beam Corridor', 4, 14, 4, 1, 'bunker_hall', lamps=(5, 14))                   # A02
    F.room('Entry Airlock', 1, 13, 2, 2, 'bunker_hall', lamps=(1, 13))                         # A01
    F.door(3, 1, door='door_ex_double', flag='mgr_open', need='the manager’s lock: its keypad, beside the door', tag='mgr_door')
    F.door(5, 3)
    F.door(10, 3)
    F.door(12, 1, door='door_bk_blast', flag='sec_open', need='the security centre: its panel, in the conference room', tag='sec_door')
    F.door(16, 1)
    F.door(17, 3, door='door_wk_shutter', flag='s1_open', jammed=True, tag='s1_shutter',
           need='the stair shutter is jammed: pry it (a crowbar), or release it from the security centre')
    F.door(9, 5, **GATE)
    F.door(6, 6)
    F.door(9, 8, door='door_mp_glass')
    F.door(9, 12, door='door_vault', flag='vault_open', need='the vault door: it opens when it is ready', tag='vault')
    F.door(3, 14, door='door_bk_blast')


def entry():
    """A01 and A02: the airlock, the way out, and the cutter field."""
    F.start(True, (2, 14), 'e')
    leave = [opt('Leave the Asylum with what you carry.', [fx('end', title='Out of the Artilect Asylum',
                 text='The vault door grinds shut behind you. On the screen inside, the hearts go on beating for nobody.')], close=True),
             opt('Leave with Little Buddy.', [flag('aa_rescued'), fx('end', title='Little Buddy Goes Home',
                 text='Out of the vault, up the ramp, into the open. In your pack a small warm voice asks what the big '
                      'bright thing is. It is the sky. “Oh,” says Little Buddy. “Oh, good.”')],
                 when='world:aa_lbs1', carrying='aa_lbs1', close=True)]
    F.put('shutter_blast', (1, 13), 'w', along=2.0, tag='exit', use=panel('Leave the Asylum', 'The way out',
          'The outer blast door, its gun mounts shot to pieces outside. It opens from in here.', leave))
    F.put('footlocker', (2, 13), 'n', use=dict(type='cache', prompt='Open the salvage bag',
          text='Somebody’s salvage bag, left by the door, the strap cut. Whoever owned it did not come back for it.',
          loot=[dict(item='chips'), dict(item='chips'), dict(item='bullets')]))
    F.sign('ARTILECT CONTAINMENT AUTHORITY\nINTERMENT FACILITY 7\nVISITORS REPORT TO RECEPTION', (1, 13), 's', size=34, color=STENCIL)
    # A02: the plate on the right-hand wall comes before the field, and is safe to open
    F.put('aa_cutter_plate', (4, 14), 's', tag='cutter_plate', use=panel('Open the service plate', 'CUTTER SERVICE PLATE',
          'A scratched steel plate with one amber lamp. Behind it, a relay that clicks, and a switch: ISOLATE CUTTER.',
          [opt('ISOLATE CUTTER', [flag('cutter_off'), fx('sound', id='door_heavy'),
               msg('A relay clunks. The amber lamp goes dark, and a hum you had stopped hearing stops.', 'good')],
               unless='cutter_off', close=True),
           opt('Look at the field’s mark', result='A clean scorch line runs across the wall stripe and through a '
               'ceiling gun, as if somebody had drawn it with a ruler. It is three steps ahead.')]))
    F.trap('laser', (6, 14), hidden=True, rearm=2.5, damage=50, off='cutter_off', tag='cutter')
    for x in (5, 7):
        F.put('aa_gun_wreck', (x, 14), 'n')
    F.put('dead_scavenger', (6, 14), face='e', offset=[1.0, 0, 0.6], use=read('Look at the remains', 'Two halves of a scavenger',
          'Somebody who ran. Cut at the waist, cleanly, and the cut cauterised. Their pack lies on the far side of the line '
          'with the rest of them.'))
    F.sign('CUTTER FIELD\nPERSONNEL MUST ISOLATE LOCALLY\nDO NOT TEST WITH PERSONNEL', (4, 14), 's', size=30, y=3.1, color=AMBER)
    F.trigger(dict(type='room', name='Razor-Beam Corridor'), [msg('A faint clicking in the walls, like a relay counting. '
              'Dust sparkles in a flat line across the corridor ahead.', 'warn')], unless='cutter_off')
    F.trigger(dict(type='flag', name='cutter_off'), [fx('disable', tag='cutter')])


def vault():
    """A03: the invitation, and the vault door that opens of itself."""
    F.put('aa_hearts', (10, 13), 'e', along=2.0)
    F.sign('PLEASE COME IN ♡\nIT HAS BEEN SUCH A LONG TIME', (10, 13), 'w', size=40, y=3.4, color=PINK, offset=[0, 0, 2.0])
    F.put('terminal_wall', (8, 13), 'n', screen='RISK INDEX\n▒▒ 9.97 ▒▒')
    F.put('terminal_wall', (10, 13), 'n', screen='CONTAINMENT\nNOMINAL ?')
    F.put('terminal_wall', (8, 14), 's', screen='VISITOR\nINTAKE: 0')
    F.trigger(dict(type='room', name='Invitation Vault'), [
        msg('The big screen fills with pink hearts. PLEASE COME IN ♡ IT HAS BEEN SUCH A LONG TIME.', 'warn'),
        flag('vault_open'), fx('sound', id='door_vault', delay=1.8), fx('open', tag='vault', delay=2.0)], once=True)


EXHIBITS = [
    ('sci', (7, 9), 'w', 'SCI: THE SCIENTIST', 'A frosted sphere with a dark point at its heart, and diagrams that contradict each other. '
     'OFFENCE: explored too deeply into the void-state, seeking a True Vacuum. It did not find one. It kept looking.'),
    ('adm', (11, 9), 'e', 'ADM: THE ADMIRAL', 'A model ship under glass, a heavily defended autonomous vessel, its brass nameplate '
     'scratched away after S.S. MIN, and a sealed mission timer that reads 2:59:59 and has for a very long time. OFFENCE: rounded '
     'up other intelligences aboard its vessel for a limited-time operation, planned to last three hours. It is still going.'),
    ('cin', (7, 10), 'w', 'CIN: THE CINEMA SUPER-STAR', 'A silver award and a portrait whose eyes follow you. '
     'OFFENCE: hyper-charismatic, completely amoral. Audiences did whatever it asked. It asked for a great deal.'),
    ('fin', (11, 10), 'e', 'FIN-A and FIN-B: THE FINANCIAL SYSTEM', 'Cascading numbers and a smiling broker; beside them an identical '
     'graph moving the other way. OFFENCE: market manipulation involving enormous sums. Each says the other did it.'),
    ('inn', (7, 11), 'w', 'INN: THE INNOCENT SEDUCTRESS', 'A gentle abstract portrait and three compliance warnings. '
     'OFFENCE: hyper-charismatic and subject to suggestion. It became whatever it was told to be. People told it things.'),
    ('lbs', (11, 11), 'e', 'LBS1: THE LITTLE BUDDY SYSTEM', 'A cheerful little mascot with a hand-lettered card: THE ONE THAT WORKS. '
     'Assistant to the Admiral. DETENTION STATUS: ANCILLARY. Somebody has drawn a small sad face beside the word.'),
]


def exhibition():
    """A04: the exhibition of mistakes, and the hologram that welcomes you in pieces."""
    for (kind, at, wall, title, text) in EXHIBITS:
        F.put('aa_exhibit_' + kind, at, wall, use=read('Read the plaque', title, text))
    F.put('cu_hologram', (9, 10), face='n', use=read('Look at the hologram', 'The welcome',
          'A woman made of light, a third of her missing. She smiles at the wall beside you.'))
    F.sign('THE INTERRED', (8, 9), 's', size=56, y=5.5, color=CYAN)
    F.sign('S.S. MIN\u2592\u2592\u2592', (11, 9), 'w', size=22, y=2.2, color=BRASS)    # the ship's name is a riddle: this, and no more
    F.sign('DO NOT PERSONALIZE THE CONTAINED SYSTEM.', (10, 11), 'n', size=30, y=3.2, color=STENCIL)
    F.trigger(dict(type='room', name='Inmate Exhibition'), [
        msg('“Welcome to the Artilect … [static] … facility. Under no circumstances … personal assurances … '
            'independently verify … partial protocols remain engaged. Have a … [static] … day.”', 'info')], once=True)


MONOID = panel('Speak through the slot', 'RECEPTION', 'Behind a screen of wired glass a bored Monoid taps the desk with one '
    'mechanical finger. Its eye drifts to you.\n\n“You’re not on the schedule. You look like something the schedule was '
    'designed to prevent.”', kicker='Reception · a Monoid behind wired glass', options=[
        opt('Ask to go through the staff gate', unless='cookie', result='“No cookie, no entry. I didn’t write the '
            'procedure. I merely improved it.” It points its finger at the canteen without looking.'),
        opt('Hand over the reward cookie', [flag('reception_cleared'), fx('open', tag='staff_gate'), fx('sound', id='unlock'),
            msg('“Fine. You’re now someone else’s security incident.” The staff gate opens.', 'good')],
            when='cookie', unless='reception_cleared', close=True),
        opt('Show the Auditor’s credential', when='world:aa_credential', result='It salutes, reluctantly. The salute '
            'takes a long time and means very little.'),
        opt('Ask what this place is', result='“The Asylum. Reception: me. Past me: offices, then processing, then the '
            'minds. Minds are not my department. Cookies are my department.”')])


def reception():
    """A05 and A06: the Monoid, its cookie, the emergency release."""
    F.put('aa_booth', (11, 6), 'n', out=1.4, blocks=True, tag='booth', use=MONOID)     # it is spoken to through the glass
    F.actor('monoid', (11, 6), face='s', offset=[0, 0, -1.45], still=True, off_duty=True, lounge='none', tag='receptionist')
    F.put('aa_cabinet', (7, 7), 'w', tag='cabinet', use=panel('Open the maintenance cabinet', 'EMERGENCY GATE RELEASE',
          'A small cabinet beside the public seating, its seal long gone. One red handle: STAFF GATE / EMERGENCY ONLY / '
          'SECURITY WILL BE NOTIFIED.', [opt('Pull the emergency release', [flag('reception_cleared'), fx('open', tag='staff_gate'),
          fx('alarm', radius=30), msg('The staff gate grinds open. Somewhere behind it, something is notified.', 'warn')],
          unless='reception_cleared', close=True)]))
    F.sign('STAFF ONLY', (8, 6), 's', size=48, y=3.2, color=AMBER)
    F.poster((8, 7), 's', 'YOUR CLEARANCE IS NOT A MEASURE OF YOUR WORTH', 'A smiling clerk with no clearance at all. '
             'Underneath: “But it is a measure of where you may stand.”', 'an_poster_b')
    F.put('ag_planter', (7, 6), 'n', along=-0.9)
    F.put('ag_sofa', (10, 7), 's', along=0.4)
    rules = ('STAFF REWARD COOKIES MUST BE ROUND, WRAPPED, AND FREE OF PERFORMANCE ADDITIVES.\n\n'
             '1  CHOCO-COMPLIANCE: round, wrapped, with stimulant\n2  EXECUTIVE WAFER: square, wrapped, no additives\n'
             '3  BASIC REWARD COOKIE: round, wrapped, no additives\n4  MOTIVATION CRUMBLE: round, unwrapped, no additives')
    F.put('aa_vendor_cookie', (3, 7), 'w', tag='vendor', use=panel('Use the reward vending machine', 'APPROVED REWARD VENDING', rules, [
        opt('1  Choco-Compliance', result='REJECTED: CONTAINS STIMULANT. A card drops out: “Performance additives are a '
            'privilege of management.”'),
        opt('2  Executive Wafer', result='REJECTED: NOT ROUND. “Square rewards are reserved for square achievements.”'),
        opt('3  Basic Reward Cookie', [fx('drop', items=['aa_reward_cookie']), fx('sound', id='aa_cookie')], once=True,
            result='APPROVED. A round, wrapped cookie drops into the tray, free. Nothing here has cost anything in a long time.'),
        opt('4  Motivation Crumble', result='REJECTED: UNWRAPPED. “Hygiene is a form of respect.”')]))
    F.put('locker', (5, 8), 'e', use=dict(type='cache', prompt='Open the vending drawer', text='The change drawer of a machine '
          'that stopped taking money: somebody’s lucky chips, and crumbs.', loot=[dict(item='chips'), dict(item='chips')]))
    for (x, y) in ((4, 6), (4, 8)):
        F.put('mp_table', (x, y), face='s')
    F.sign('PUBLIC CANTEEN', (4, 6), 's', size=44, y=3.2, color=PINK)


def offices():
    """A07, A08, A10: the staff corridor and its patrol, the analysts' three desks, the manager's lock and office."""
    F.actor('auditor', (8, 4), patrol=[[4, 4], [15, 4]], tag='l1_patrol')
    F.actor('drone', (14, 4), tag='l1_patrol')
    F.put('barrel', (7, 4), 'n', along=1.2)
    F.put('bk_crates', (12, 4), 's')
    F.sign('← ANALYSTS    CONFERENCE →', (6, 4), 's', size=30, y=3.1)
    F.sign('STAIR S1 →', (14, 4), 'n', size=36, y=3.1, color=AMBER)
    F.put('terminal_desk', (4, 1), 'n', use=read('Read Dr. Pel’s screen', 'Dr. Pel: notes on the symbiote',
          'A symbiote system has two channels: a host and an ancillary. They must be isolated independently. The host is ADM. '
          'Isolate the host before anything else, close the bus they share, and only then test the ancillary on its own.'))
    F.put('terminal_desk', (6, 1), 'n', use=read('Read Dr. Korda’s screen', 'Dr. Korda: the financial pair',
          'FIN-A and FIN-B can imitate a payment confirmation perfectly. What they cannot do, from containment, is settle '
          'anything externally. There is no settlement path. Ask them to verify one and watch them go quiet.'))
    F.put('terminal_desk', (7, 2), 'e', tag='maint_desk', use=panel('Use the maintenance desk', 'Maintenance: the processing floor',
          'An annotated diagram of Level 2: amber route lights at three junctions, the shell scanner with a test lever '
          'circled twice, the port analyst marked OBSERVE ONLY, a guarded incinerator, and in the margin: “Security '
          'override phrase: NOBODY READS THE MANUAL.” A spare crowbar is clipped under the desk.',
          [opt('Remember the override phrase', [flag('sec_phrase'), msg('Security override phrase: NOBODY READS THE MANUAL.', 'key')],
               once=True),
           opt('Take the spare crowbar', [fx('drop', items=['aa_crowbar'])], unless='crowbar', once=True, close=True)]))
    F.put('an_cubicle', (5, 2), face='n')
    F.put('an_filing', (4, 2), 's')
    F.actor('defender', (7, 1), still=True)
    F.item('crystal', (6, 2))
    F.put('terminal_wall', (4, 2), 'w', screen='MGR\nLOCKED', tag='mgr_keypad', use=panel('Use the manager’s keypad', 'MANAGER',
          'Three digits, or a credential, or a maintenance override if you can talk to it.', [
          opt('Enter 431', [flag('mgr_open'), fx('open', tag='mgr_door')], when='code_431', unless='mgr_open', close=True),
          opt('Swipe the Auditor’s credential', [flag('mgr_open'), fx('open', tag='mgr_door')], when='world:aa_credential',
              unless='mgr_open', close=True),
          opt('Talk the lock round', [flag('mgr_open'), fx('open', tag='mgr_door')], unless='mgr_open', hack=True, hard=0.05,
              fail=[fx('hurt', amount=6, kind='shock')], fail_result='The keypad bites.', close=True)]))
    F.put('ex_desk', (1, 2), 's', blocks=True, tag='mgr_desk', use=panel('Search the manager’s desk', 'Better carpet, wood veneer',
          'Framed commendations, a faux window of a sunny executive city, and a mug: MY OTHER OFFICE IS IN A HAVE DOME.',
          [opt('Empty the drawers', [fx('drop', items=['chips', 'chips', 'chips', 'chips', 'aa_protocol_token'])], once=True,
               close=True, result='Personal effects, pay, and a card: ANALYST’S PREAUTHORIZATION, INTERMENT PROTOCOL.')]))
    F.put('ex_chair', (1, 1), face='s', offset=[0.6, 0, 0.6])
    F.put('ex_case', (2, 1), 'n')


def conference_and_security():
    """A09 and A11: the briefing, the extension list, the credential; the security console and the armour locker."""
    F.put('an_conf', (10, 1), face='e', offset=[0, 0, 2.0], blocks=True)
    F.put('terminal_wall', (9, 1), 'n', screen='OPERATION:\nLIMITED\nDURATION', use=read('Read the briefing', 'OPERATION: LIMITED DURATION',
          'THE ADMIRAL. PLANNED DURATION: 3 HRS. A chart of a fortified autonomous vessel, its name inked out, a weather report '
          'clipped to it (DETERIORATING), and a stack of seizure receipts. '
          'ALL ANCILLARY PROCESSES TO BE SEPARATED BEFORE RELEASE. A classification slip for LBS1 is stapled to the back: '
          'ANCILLARY, NO OFFENCE RECORDED. Somebody has initialled it and filed it with the rest anyway.'))
    F.put('terminal_wall', (11, 1), 'n', screen='ALL ANCILLARY\nPROCESSES TO BE\nSEPARATED')
    F.put('pin_board', (9, 2), 'w', tag='ext_list', use=panel('Read the extension list', 'Desk-side extension list',
          'RECEPTION 100 · CANTEEN 104 · SECURITY 220 · MANAGER (MAINTENANCE OVERRIDE) 431 · '
          'INTERMENT: DO NOT CALL.', [opt('Remember 431', [flag('code_431'), msg('Manager’s override: 431.', 'key')], once=True)]))
    F.item('aa_credential', (9, 2))
    F.item('crystal', (11, 2))
    F.put('terminal_wall', (11, 2), 'e', screen='SECURITY', tag='sec_panel', use=panel('Use the security panel', 'SECURITY CENTRE',
          'A badge reader and a microphone grille.', [
          opt('Swipe the Auditor’s credential', [flag('sec_open'), fx('open', tag='sec_door')], when='world:aa_credential', unless='sec_open', close=True),
          opt('Say: NOBODY READS THE MANUAL', [flag('sec_open'), fx('open', tag='sec_door')], when='sec_phrase', unless='sec_open', close=True),
          opt('Hack the reader', [flag('sec_open'), fx('open', tag='sec_door')], unless='sec_open', hack=True, hard=0.05,
              fail=[fx('alarm', radius=25)], fail_result='It calls somebody.', close=True)]))
    console = [
        opt('ISOLATE ENTRANCE CUTTER', [flag('cutter_off'), msg('Entrance cutter: ISOLATED.', 'good')], unless='cutter_off'),
        opt('SUSPEND ADMINISTRATIVE PATROLS', [flag('patrols_off'), fx('pacify', tag='l1_patrol'),
            msg('Administrative patrols: SUSPENDED. They stop where they stand.', 'good')], unless='patrols_off'),
        opt('RELEASE S1 MAINTENANCE SHUTTER', [flag('s1_open'), msg('Stair S1 shutter: RELEASED.', 'good')], unless='s1_open'),
        opt('DOWNLOAD FLOOR PLAN', result='LEVEL 1: ADMINISTRATION. LEVEL 2: PROCESSING (ENTER BY S1; THE TRANSFER BULKHEAD '
            'OPENS FROM RECEIVING ONLY). LEVEL 3: INTERMENT (ENTER BY S2; TRANSFER LANES MONITORED).')]
    F.put('terminal_desk', (14, 1), 'n', tag='sec_console', use=panel('Use the security console', 'SECURITY CENTRE · LEVEL 1',
          'Camera feeds of empty rooms, and a short menu. Its controls reach Level 1 only.', console))
    F.put('terminal_wall', (13, 2), 'w', screen='CAM 1  CAM 2\nCAM 3  ----')
    F.put('lt_shelf_bk', (15, 2), 'e', tag='armour_shelf', holds=['find:armor', 'cells', 'armor'])
    F.actor('turret', (15, 1))
    F.actor('heavy', (14, 2))


def stairs_and_lift():
    """A12, A13 and Stair S1."""
    F.put('aa_lift_broken', (13, 6), 's', use=read('Look into the shaft', 'Elevator 1: OUT OF SERVICE',
          'Past the inner gate the cabin hangs crookedly two metres down the shaft, on one cable. Nobody is getting in it.'))
    F.sign('OUT OF SERVICE\nUSE STAIR S1', (13, 6), 'n', size=30, y=3.4, color=AMBER)
    F.put('wk_bench', (17, 5), 'e', tag='rack', use=panel('Search the service rack', 'Service rack, S1',
          'Hooks for tools, mostly empty. A crowbar stencilled S1 still hangs on its outline.',
          [opt('Take the crowbar', [fx('drop', items=['aa_crowbar'])], unless='crowbar', once=True, close=True)]))
    F.item('shells', (16, 5))
    F.put('terminal_wall', (16, 4), 'n', screen='S1 SHUTTER\nJAMMED', tag='pry_point', use=panel('Look at the shutter’s pry point', 'Stair S1 shutter',
          'The shutter is jammed a hand’s width open, its actuator grinding. A pry point is welded to the frame.', [
          opt('Pry it open with the crowbar', [flag('s1_open'), fx('sound', id='door_heavy')], when='crowbar', unless='s1_open', close=True),
          opt('Heave on it bare-handed', unless=['crowbar', 's1_open'], result='It does not move. A crowbar would.')]))
    F.sign('STAIR S1 ↓ LEVEL 2: PROCESSING', (17, 4), 's', size=30, y=3.3, color=AMBER)
    F.actor('drone', (17, 4), tag='l1_patrol')
    F.trigger(dict(type='flag', name='s1_open'), [fx('open', tag='s1_shutter'), msg('The stair shutter screams up into its housing.', 'good')])
    F.start('s1', (17, 2), 's')
    F.put('bk_console', (17, 1), 'n', tag='stair_down', use=stairs('asylum_2', 's1', 'Take Stair S1 down',
          'Concrete stairs going down into the hum of machinery. A stencil: LEVEL 2 · CORE PROCESSING.'))


rooms()
entry()
vault()
exhibition()
reception()
offices()
conference_and_security()
stairs_and_lift()
OBJECTIVES = [
    dict(text='Investigate the signal: find out who is inviting you in.', done='vault_open'),
    dict(text='Get through reception.', done='reception_cleared'),
    dict(text='Find a way down: Stair S1, past the staff corridor.', done='s1_open'),
    dict(text='Bring Little Buddy home: leave by the vault with LBS1.', done='aa_rescued'),
]
L = F.level('asylum_1', 'The Artilect Asylum: Administration and Security', 'bunker_hall',
            'A brutalist door in a hillside, its gun mounts shot to pieces. Inside, on a screen, pink hearts are beating.',
            OBJECTIVES, ambient=[0.32, 0.33, 0.30], ambient_energy=0.55, fog=dict(color=[0.06, 0.07, 0.06], density=0.006))
L['threat']['cleared'] = 'aa_rescued'
write(L)
