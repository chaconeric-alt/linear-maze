#!/usr/bin/env python3
"""trials.py - writes games/havenot/levels/trials.json: THE TRIALS, the test level for the Carbon House's hazards and
hardy monsters (the Carbon House spec, 4 Dec: its second build step; SPEC 3.3, 4.5, 4.10, 5.26).

A Hall at the place's own threat (1) and the Hot Room beside it at Threat 3 (a room's "threat"). A corridor along the
south: rubble in the gap up to the Hot Room, that only an explosion breaks, with a fuel drum against it; a drum that
fizzes and goes off on its own when you stand by it; two wall charges, one that a body coming near sets off and one to
shoot; and a rigged door into the Ready Room, wired from the corridor side. A terminal in the Hall shows the world's
Stand Down code. Its test (trials_test.gd) makes the monsters it needs.

    python3 tools/levels/trials.py
"""
import levelkit as lk

W, H = 18, 12
g0 = lk.grid(W, H)
lk.carve(g0, 1, 1, 8, 4)                           # the Hall
lk.carve(g0, 10, 1, 7, 4)                          # the Hot Room
lk.carve(g0, 9, 2, 1, 1)                           # the doorway between them
lk.carve(g0, 1, 6, 16, 1)                          # the corridor
lk.carve(g0, 2, 5, 1, 1)                           # the Hall's way down to it
lk.carve(g0, 12, 5, 1, 1)                          # the gap up to the Hot Room: rubble fills it
lk.carve(g0, 13, 8, 4, 3)                          # the Ready Room
g0[7][14] = '+'                                    # its door: rigged from the corridor (north) side

T = lk.Things()
T.add({"start": True, "face": "e", "at": [1, 6]})
T.add({"prop": "af_rubble", "at": [12, 5], "hp": 25, "blocks": True, "breaks": "explosive",
       "tag": "rubble"})
T.add({"prop": "barrel", "at": [12, 6], "offset": [0, 0, -1.0], "hp": 12, "explode": {"radius": 5.0, "damage": 60},
       "tag": "drum_by_rubble"})
T.add({"prop": "barrel", "at": [4, 6], "hp": 12, "explode": {"radius": 4.5, "damage": 40},
       "unstable": {"near": 4.5, "chance": 1.0, "fuse": 1.5}, "tag": "fizzer"})
T.add({"trap": "charge", "at": [8, 6], "face": "s", "near": 2.5, "delay": 1.2, "blast": 3.5, "damage": 45, "tag": "charge_near"})
T.add({"trap": "charge", "at": [6, 6], "face": "s", "tag": "charge_shot"})
T.add({"trap": "charge", "at": [14, 7], "face": "e", "door": "n", "damage": 60, "blast": 5.5, "tag": "rigged"})
T.add({"prop": "terminal_desk", "at": [3, 2], "face": "s", "blocks": False, "screen": "RADIO", "tag": "radio",
       "use": {"type": "terminal", "prompt": "Listen to the radio", "title": "SIGNALS",
               "text": "...all units, stand down, stand down, authentication {code:standdown}, repeat...",
               "options": [{"label": "Enter {code:standdown}", "result": "{code:standdown} ACCEPTED."}]}})
L = {"id": "trials", "name": "The Trials (the Carbon House's hazards)", "kit": "omni", "style": "corridor",
     "intro": "Everything here is a trap, or a trick.", "ambient_energy": 0.8,
     "legend": {"+": {"door": "door_split"}},
     "map": lk.rows(g0),
     "rooms": [{"name": "The Hall", "rect": [1, 1, 8, 4], "style": "bunker_hall"},
               {"name": "The Hot Room", "rect": [10, 1, 7, 4], "style": "bunker_ops", "threat": 3},
               {"name": "The Ready Room", "rect": [13, 8, 4, 3], "style": "barracks"}],
     "things": T, "objectives": [{"text": "Survive the Trials."}], "triggers": []}
lk.write(L)
print('\n'.join(lk.rows(g0)))
