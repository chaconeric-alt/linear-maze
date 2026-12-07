#!/usr/bin/env python3
"""robotorium_lz1.py - writes games/havenot/levels/robotorium_lz1.json: the Robotorium's Landing Zone 1, a stub until
it is built (Eric, 6 Dec: "Build a stub"). Lift 1's arrival hall at the top of the pyramid's south-west edge: the
car's landing, a row of chained turnstiles before glass and a CLOSED FOR REFIT placard, a dead greeter, a Chroma Gloss
kiosk still lit (robotorium_g_kiosks.py has the rest), and the lift back down.
The ride up from the Ground Floor plays the "lift_ride" show; the ride down, "lift_down".

    python3 tools/levels/robotorium_lz1.py
"""
import robotorium_kit as K
from robotorium_kit import W, KICK, ENAMEL, PINK

F = K.Floor(10, 9)
F.room('Landing Zone 1', 2, 2, 6, 5, 'rt_lobby', lamps=2)
L = {"id": "robotorium_lz1", "name": "The Robotorium: Landing Zone 1 (closed for refit)", "kit": "robotorium",
     "style": "rt_lobby", "intro": W('intro', 'lz1'), "ambient_energy": 0.45, "threat": 1,
     "objectives": [{"text": W('objective', 'lz1')}]}
F.T.add({"start": True, "at": [3, 4], "face": "e"})
F.T.add({"start": "lift", "at": [3, 4], "face": "e"})
F.T.add({"lift": [0], "at": [2, 4], "color": [1.0, 0.75, 0.35],
         "travel": {"level": "robotorium_ground", "arrive": "lift", "way": "down", "show": "lift_down", "text": W('d1', 'lift')}})
for y in (3, 4, 5):                                       # the turnstiles, chained shut
    F.put('arch_security', (6, y), None, face='e', walk={"cooldown": 2.0, "effects": [], "when": "rt_lz1_never"},
          blocks=True, tag='turnstile')
F.T.sign(W('sign', 'lz1'), [7, 4], 'w', 40, 3.0, list(ENAMEL), plate=K.NAVY_PLATE)      # a placard, made to last
F.put('ag_kiosk', (5, 2), 'n', tag='placard', use=dict(type='read', prompt=W('prompt.lift_panel'), kicker=KICK, title=W('sign', 'lz1'),
      text=W('turnstile', 'lz1')))
F.put('dead_scavenger', (5, 6), None, face='n')
F.put('mp_bench', (4, 2), 'n')
F.T.sign(W('sign.ad'), [4, 6], 'n', 30, 3.0, list(PINK))
F.put('rt_mall_kiosk', (3, 6), 's', pictures={                  # still lit for customers who stopped coming
    "top": "pictures/rt_brand_chroma_top.png", "base": "pictures/rt_brand_chroma_base.png",
    "screen": "pictures/rt_brand_chroma_screen.png"})
L["legend"] = dict(F.legend)
L["map"] = K.lk.rows(F.g)
L["rooms"] = F.rooms
L["tags"] = F.tags
L["things"] = F.T
L["triggers"] = []
# behind the turnstiles, glass (a wall at each end): the refit area seen and not reached
L["walls"] = [{"at": [6, y], "side": "e", "kind": "window" if 3 <= y <= 5 else "wall"} for y in range(2, 7)]
F.check(L)                                     # nothing hanging in the air
K.lk.write(L, ensure_ascii=False)
print('\n'.join(L["map"]))
