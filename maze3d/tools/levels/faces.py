#!/usr/bin/env python3
"""faces.py - writes games/havenot/levels/faces.json: THE FACES, the test level for walls at any angle (SPEC 4.2,
"faces"; the Robotorium's 60-degree sides).

Two rooms joined by a corridor. The West Room is cut along its west side by a face at 60 degrees; the East Room along
its north side by one at 30 degrees. The cells beyond each face are rock (levelkit.face makes them so). Its own test
(faces_test.gd) checks the cut cells, walks the player into the line, sends a robot along it, looks through it, and
reads the map.

    python3 tools/levels/faces.py
"""
import math
import levelkit as lk

W, H = 30, 13
g = lk.grid(W, H)
lk.carve(g, 1, 1, 12, 11)                          # the West Room
lk.carve(g, 13, 8, 3, 2)                           # the corridor
lk.carve(g, 16, 1, 13, 11)                         # the East Room

L = {"id": "faces", "name": "The Faces (walls at any angle)", "kit": "omni", "style": "corridor",
     "intro": "Nothing here is square.", "ambient_energy": 0.8,
     "legend": {"+": {"door": "door_split"}},
     "rooms": [{"name": "The West Room", "rect": [1, 1, 12, 11], "style": "lab"},
               {"name": "The East Room", "rect": [16, 1, 13, 11], "style": "storage"}],
     "objectives": [{"text": "Walk along the walls."}], "triggers": []}
# 60 degrees from the floor's east-west line: the West Room open to the east of it
lk.face(L, g, (1.0, 12.0), (1.0 + 12.0 / math.tan(math.radians(60)), 0.0), open='right')
# 30 degrees: the East Room open to the south of it
lk.face(L, g, (16.0, 6.0), (16.0 + 6.0 / math.tan(math.radians(30)), 0.0), open='right')

T = [{"start": True, "face": "e", "at": [9, 9]},
     {"sign": "THE FACES\nwalls at any angle", "face": "w", "color": [0.4, 0.9, 1.0], "size": 48, "y": 2.6, "at": [12, 5]},
     {"actor": "eggbot", "at": [10, 2], "still": True, "tag": "walker", "faction": "neutral"},
     {"item": "health", "at": [20, 10]}]
L["map"] = lk.rows(g)
L["things"] = T
L["factions"] = {"neutral": {"name": "Neutral", "hostile": []}}
lk.write(L)
print('\n'.join(lk.rows(g)))
