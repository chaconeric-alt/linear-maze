#!/usr/bin/env python3
"""robotorium_lz1.py - writes games/havenot/levels/robotorium_lz1.json: the Robotorium's Landing Zone 1, a stub until
it is built (Eric, 6 Dec: "Build a stub"). Lift 1's arrival hall at the top of the pyramid's south-west edge: the
car's landing, a row of chained turnstiles before glass and a CLOSED FOR REFIT placard, a dead greeter, a Chroma Gloss
kiosk still lit (robotorium_g_kiosks.py has the rest), and the lift back down.
Off the hall, through an open archway between two shop windows, the one shop still trading: SVELTE, haute chassis
(Eric, 7 Dec: "a place in the mall where regular Monoids can upgrade to a High Fashion body"; it goes here for now).
High Fashion Monoids stand as mannequins in its windows and about the floor; regular Monoids wait in line for its body
booth, which takes them in one at a time and sends out High Fashion ones (the booth's "remake"), who go strutting
round the hall; two more are there already, one on the shop's catwalk, one about the hall. Too cool to fight, they
keep their distance (their def's "aloof").
The ride up from the Ground Floor plays the "lift_ride" show; the ride down, "lift_down".

    python3 tools/levels/robotorium_lz1.py
"""
import robotorium_kit as K
from robotorium_kit import W, KICK, ENAMEL, PINK
from asylum_kit import read

F = K.Floor(10, 13)
F.room('Landing Zone 1', 2, 2, 6, 5, 'rt_lobby', lamps=2)
F.room('SVELTE', 2, 8, 6, 4, 'rt_boutique', lamps=2)
F.open((4, 7))                                            # the archway into the shop,
F.window((3, 7), (5, 7))                                  # ... between its two windows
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
F.T.sign(W('sign.ad'), [6, 6], 'n', 30, 3.0, list(PINK))
F.put('rt_mall_kiosk', (2, 2), 'n', pictures={                  # still lit for customers who stopped coming
    "top": "pictures/rt_brand_chroma_top.png", "base": "pictures/rt_brand_chroma_base.png",
    "screen": "pictures/rt_brand_chroma_screen.png"})

# ---- SVELTE
F.T.sign(W('svelte.sign', 'lz1'), [2, 6], 'n', 34, 3.0, list(PINK))             # beside its window, on the hall side
F.tag('svelte_line', (3, 10), (2, 10), (2, 9))           # the line for the booth, front first
F.tag('catwalk', (5, 9), (6, 9), (6, 10), (5, 10))
F.tag('promenade', (4, 8), (4, 6), (5, 5), (4, 3), (3, 3), (3, 5), (4, 6), (4, 8), (6, 9), (6, 10))
F.put('rt_svelte_booth', (3, 11), 's', tag='svelte_booth', pictures={"top": "pictures/rt_brand_svelte_top.png"},
      use=read(W('svelte.prompt', 'lz1'), W('svelte.title', 'lz1'), W('svelte.text', 'lz1'), kicker=W('svelte.sign', 'lz1')),
      remake={"takes": ["monoid"], "makes": ["rt_hfm_stylish", "rt_hfm_pink", "rt_hfm_yellow", "rt_hfm_blue"],
              "queue": "svelte_line", "space": 1.6, "first": 8, "every": 20, "secs": 4, "sound": "machine_hum",
              "out": {"patrol": {"route": "promenade", "pause": 2.5}}})
QUEUE = {"greet": W('queue.greet', 'lz1'), "idle": W('queue.idle', 'lz1'), "open": W('queue.open', 'lz1'),
         "prompt": W('queue.prompt', 'lz1'),
         "options": [{"label": W('queue.ask_in', 'lz1'), "result": W('queue.ask_in_r', 'lz1')},
                     {"label": W('queue.ask_why', 'lz1'), "result": W('queue.ask_why_r', 'lz1')}]}
for at in ((3, 10), (2, 10), (2, 9)):                     # regular Monoids, waiting their turn
    F.actor('monoid', at, off_duty=True, lounge='none', talk=QUEUE, tag='svelte_queue')
for model, at, face in (('rt_mannequin_pink', (3, 8), 'n'), ('rt_mannequin_yellow', (5, 8), 'n'),
                        ('rt_mannequin_stylish', (7, 8), 'w'), ('rt_mannequin_blue', (7, 11), 'w')):
    F.put(model, at, None, face=face, tag='mannequin')     # in the windows, and about the floor
F.actor('rt_hfm_pink', (5, 9), patrol={"route": "catwalk", "pause": 3.0}, tag='hfm_catwalk')
F.actor('rt_hfm_yellow', (3, 3), tag='hfm_hall')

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
