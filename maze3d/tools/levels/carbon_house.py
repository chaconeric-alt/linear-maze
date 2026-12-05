"""carbon_house.py - writes games/havenot/levels/carbon_house.json: the Carbon House, a burned garrison on the bunker's
lift from a new world's first day (the spec is the project doc claude/carbon-house-spec.md, 4 Dec).

Storey 0 holds all seven sectors (carbon_plan.py lays out the rooms and the gaps between them); storey -1, under
Sector 6, the flooded Lower Plant and the Slorn Garden. The level is Threat 1 at the Gate and its rooms carry their own
bands, up to 4 at the Vault. Reaching Security Control and taking its console sets "ch_security_taken", the place's
cleared flag: Threat 2 opens. What is in each sector is in carbon_s12.py, carbon_s34.py and carbon_s567.py.

  python3 tools/levels/carbon_house.py
"""
import levelkit as lk
import carbon_plan as P
from carbon_kit import House, KICK, BASE, META
import carbon_s12
import carbon_s34
import carbon_s567
import carbon_sectors

STARTS = {1: 'active', 2: 'active', 3: 'active', 4: 'off', 5: 'off', 6: 'off', 7: 'active'}
NAMES = {1: 'Sector 1 defenses', 2: 'Sector 2 defenses', 3: 'Sector 3 defenses', 4: 'Sector 4 defenses',
         5: 'Sector 5 defenses', 6: 'Sector 6 defenses', 7: 'Sector 7 defenses'}
HUBS = {1: (25, 32), 2: (8, 16), 3: (43, 16), 4: (26, 16), 5: (9, 5), 6: (40, 7), 7: (24, 5)}


def shape(C):
    """The gaps carbon_plan.py leaves solid that the House opens: the laser neck, the rubble, the doors and windows."""
    C.open((17, 16), (38, 29), (42, 19), (21, 3))
    C.door(23, 29, door='door_bk_blast', flag='ch_egress_open',
           need='NO ENTRY · STAFF EGRESS ONLY. It does not open from this side.')
    C.door(46, 32)
    C.door(33, 34)
    C.door(44, 34, door='door_bk_blast', flag='ch_qkey', need='QUARTERMASTER · KEY HOLDER ONLY.')
    C.door(24, 11, door='door_bk_blast', flag='ch_security_taken', need='INNER RING · OPENED FROM SECURITY CONTROL.')
    C.door(40, 17, door='door_bk_blast', flag='ch_armory_open', need='ARMORY · REQUISITION REQUIRED.')
    C.door(17, 1, flag='ch_passage_known', need='Just a bookcase. Field manuals, all the same spine.')
    C.door(15, 6)
    C.door(31, 4, door='door_vault', flag='ch_vault_open', need='The vault door. It does not move.')
    C.door(22, 1, flag='ch_welded', need='Welded shut: weld beads down the seam.')
    C.window((36, 17), (37, 17), (22, 11), (27, 11), (15, 8))
    for n, at in HUBS.items():
        C.tag('hub_%d' % n, at)


def below(C):
    """Storey -1: the Lower Plant and the Slorn Garden, under Sector 6, flooded in its low halls."""
    C.room_below('The Lower Plant', 36, 1, 9, 8, 'ch_plant')
    C.room_below('The Slorn Garden', 46, 1, 5, 8, 'ch_plant')
    C.g1[4][45] = '.'
    C.g1[5][45] = '.'
    for (x, y) in ((37, 5), (38, 5), (37, 6), (38, 6), (39, 6), (40, 3), (41, 3), (40, 2)):
        C.g1[y][x] = '~'


def systems(C):
    s = {'def_%d' % n: dict(kind='defenses', name=NAMES[n], start=STARTS[n], rooms=C.names(n)) for n in STARTS}
    s['lockdown'] = dict(start='engaged', rooms=[])
    s['power'] = dict(start='off', rooms=C.names(6))
    s['air'] = dict(start='on', rooms=[])
    s['security'] = dict(start='normal', rooms=[])
    s['steam'] = dict(kind='valve', name='Steam to the Garden', start='shut', rooms=[])
    return s


def level(C):
    return dict(
        id='carbon_house', name='The Carbon House', kit='carbon', style='ch_hall',
        intro='The blast door hangs off one hinge. Inside, ash, and shafts of grey daylight, and somewhere to the west '
              'a wet chuffing that stops when you stop.',
        threat=dict(level=1, cleared='ch_security_taken'),
        objectives=[dict(text='Get what you can from the Garrison and get out alive.'),
                    dict(text='Reach Security Control and take its console.', done='ch_security_taken'),
                    dict(text='Open the Secure Vault.', done='ch_vault_opened')],
        legend=dict(C.legend, **{'~': {'fluid': True}}),
        map=lk.rows(C.g), rooms=C.rooms,
        floors=[dict(level=-1, map=lk.rows(C.g1), rooms=C.rooms1)],
        fluid=dict(level=0.8, color=[0.08, 0.12, 0.1, 0.85], glow=0.05),
        systems=systems(C),
        factions={BASE: dict(name='The base', hostile=['player', 'monsters', 'pests']),
                  'monsters': dict(hostile=['player', BASE]),
                  'pests': dict(name='Office pests', hostile=['player'])},
        tags=C.tags, things=C.T, triggers=C.triggers, ambient_energy=0.35)


def build():
    C = House()
    shape(C)
    below(C)
    carbon_s12.garrison(C)
    carbon_s12.quarters(C)
    carbon_s34.command(C)
    carbon_s34.armory(C)
    carbon_s567.officers(C)
    carbon_s567.operations(C)
    carbon_s567.garden(C)
    carbon_s567.control(C)
    carbon_sectors.mark(C)                            # last: the boundary signs keep off walls already hung
    return C


if __name__ == '__main__':
    C = build()
    L = level(C)
    hung = lk.unhung(L, META)                         # a panel or a sign with no wall behind it hangs in the air
    for (what, cell, side) in hung:
        print('NO WALL behind %s at %s (its %s side)' % (what, cell, side))
    if hung:
        raise SystemExit('not written: put those against a wall')
    print(lk.write(L))
    print('\n'.join(lk.rows(C.g)))
