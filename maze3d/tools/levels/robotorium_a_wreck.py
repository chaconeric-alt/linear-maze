#!/usr/bin/env python3
"""robotorium_a_wreck.py - writes games/havenot/levels/robotorium_a_wreck.json: Concourse A's draft bays after the
apocalypse (Eric, 10 Dec: "Not all the retail areas will be pristine -- let's create assets for looted shelves, damaged
and completely smashed containers, trash and fallen debris on the floors, broken panels and lighting fallen in or dangling
from the ceiling, debris and decay, for the bays that have been saved a little, partially, or completely by the
apocalypse!"). The same concourse and eight shops as robotorium_a_draft.py, each laid out the same, then wrecked to a
state of its own by retail_wreck.py, so the four states can be walked side by side:

  A1 Custodial Supply Co.          ransacked    cleaning supplies: the first thing anyone came for
  A2 Everything Mart               ruined       the big box, stripped to its fixtures and burned out at the back
  A3 Chassis Couture               spared       nobody came for evening gowns
  A4 While-U-Wait Fabrication      touched      closed early, its shutter half down; picked at
  A5 Coolant Sticks & Tagger Guns  ruined       the Lazy Monoid's, gone to the roaches
  A6 Distressed Chassis Boutique   touched      already distressed; hard to tell
  A7 Cash 4 Cores                  ruined       a pawnbroker's: smashed for what was in the cases
  A8 The Department Store          ransacked    the anchor, stripped department by department

The concourse between them is littered, a trolley over, a hole in its ceiling with the rubble under it, tiles and
cables hanging, a light hanging lit and failing; a third of its lamps out; one mall kiosk dead. Each bay's marker says
its state and what it is for (the words file, rt.awreck.*). The Monoids still stand about, scavenging now.

    python3 tools/levels/robotorium_a_wreck.py
"""
import robotorium_kit as K
from robotorium_kit import W
from asylum_kit import read
import robotorium_a_draft as D
import retail_wreck as RW

STATE = {'a1': 'ransacked', 'a2': 'ruined', 'a3': 'spared', 'a4': 'touched', 'a5': 'ruined', 'a6': 'touched',
         'a7': 'ruined', 'a8': 'ransacked'}

F, L, bays, wear = D.build("robotorium_a_wreck", "The Robotorium: Concourse A (wrecked bays)",
                           wreck=lambda B: RW.wreck(B, STATE[B.key]), intro=('awreck', 'intro'))

for key, B in bays.items():                                    # each marker says its bay's state
    for e in F.T:
        if e.get('tag') == key + '_plaque':
            e['use'] = read(W('bay.prompt', D.A), W('bay.%s.title' % key, D.A), W(STATE[key], 'awreck'),
                            kicker=W('bay.kicker', D.A))

# ---------------------------------------------------------------- the concourse, after
for x, y in ((6, 8), (11, 10), (16, 8), (22, 10), (27, 10), (3, 10)):
    F.put('rt_wreck_trash' if x % 2 else 'rt_wreck_trash_b', (x, y), None, face='n', turn=37 * x % 360, solid=False,
          tag='concourse_wreck')
F.put('rt_wreck_trolley', (14, 10), None, face='w', turn=25, solid=False, tag='concourse_wreck')
F.put('rt_wreck_glass', (9, 8), None, face='n', solid=False, tag='concourse_wreck')
F.put('rt_wreck_ceiling_hole', (19, 9), None, face='n', solid=False, tag='concourse_wreck')
F.put('rt_wreck_rubble', (19, 9), None, face='n', turn=40, solid=False, tag='concourse_wreck')
F.put('rt_wreck_tiles_hanging', (11, 9), None, face='e', solid=False, tag='concourse_wreck')
F.put('rt_wreck_cables', (5, 9), None, face='n', solid=False, tag='concourse_wreck')
F.put('rt_wreck_lamp_dangling', (25, 9), None, face='s', solid=False, tag='concourse_wreck')
F.T.add({"light": dict(RW.FAILING), "at": [25, 9], "y": 2.7, "flicker": 0.85, "tag": "concourse_wreck"})
for e in F.T:
    if e.get('prop') == 'rt_mall_kiosk' and e['at'] == [18, 9]:
        e['broken'] = True                                       # the Palm Circuit kiosk, dead
concourse = F.rooms[0]
concourse['lights'].update(dead=0.3, flicker=0.3)
wear.append(dict(rect=concourse['rect'], decay=0.45, spill=0))

D.write(F, L, wear)
