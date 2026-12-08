#!/usr/bin/env python3
"""robotorium_lz1.py - writes games/havenot/levels/robotorium_lz1.json: the Robotorium's Landing Zone 1, the mall's
front door at the top of the pyramid's south-west edge (the "2. Landing Zone 1" part of the Robotorium design, and its
signage; Eric, 7 Dec: "build out landing zone 1!"). Threat 1, for a Level 1 character.

The plan: Lift 1's arrival hall at the south, its turnstiles (the reverse CAPTCHA: prove you are not human) into the
two-storey Welcome Atrium, the dry fountain and Management's gilt statue, mid-wink, at its middle, the Greeter by it,
the directory totem before it. A promenade runs out of the atrium either way: west to the Concourse C gate, standing
open on the dark (something long in there drags the dead away), east to the Concourse A shutter (half a concourse of
fallen kiosks behind it: Concourse A is not built yet, and Eric's call, 7 Dec, is a short stub). On the visitor side,
south of the promenades: Guest Services (its terminal raises the A shutter), Lost & Found behind it, SVELTE (Eric,
7 Dec: it stays, one of the few shops still trading) and the Security Office (its monitors cycle Concourse C, Area X,
the Platinum Lounge and the dark; the plan of the plate on its wall). Across the hall, the staff wing: the Break Room
(four Monoids at cards, who deal you in for coolant sticks), the Staff Lockers behind it, the Charging Bay (two Knife
Fighters docked, woken by the Greeter's jingle; Eric, 7 Dec) and the supervisor's office. Lost & Found has a pack of
coolant sticks until Concourse A is built (Eric, 7 Dec). Things and talk are robotorium_lz1_things.py and
robotorium_lz1_talk.py; every line of text is a key into games/havenot/words/robotorium.json.

The ride up from the Ground Floor plays the "lift_ride" show; the ride down, "lift_down".

    python3 tools/levels/robotorium_lz1.py
"""
import robotorium_kit as K
from robotorium_kit import W, msg, flag, fx
import robotorium_lz1_things as things

F = K.Floor(36, 21)
DARK = dict(every=50, ox=0, oy=0)                       # (no ceiling lamps: the engine lights none of its cells)

# ---------------------------------------------------------------- rooms (name, x, y, w, h, style)
F.room('Lift 1 Arrival Hall', 12, 14, 7, 4, 'rt_lobby', lamps=2)
F.room('The Welcome Atrium', 12, 6, 7, 7, 'rt_atrium', height=2, lamps=2)
F.room('The West Promenade', 5, 8, 6, 3, 'rt_lobby', lamps=2)
F.room('The East Promenade', 20, 8, 12, 3, 'rt_lobby', lamps=2)
F.room('The Concourse C Gate', 1, 8, 3, 3, 'rt_ring')['lights'] = DARK
F.room('The Concourse A Shutter', 33, 8, 2, 3, 'rt_ring', lamps=3)
F.room('Guest Services', 5, 12, 6, 4, 'rt_boutique', lamps=2)
F.room('Lost & Found', 5, 17, 3, 2, 'rt_lobby', lamps=2)
F.room('SVELTE', 20, 12, 6, 4, 'rt_boutique', lamps=2)
F.room('The Security Office', 27, 12, 5, 4, 'rt_core', lamps=2)
F.room('The Break Room', 5, 2, 6, 5, 'rt_core', lamps=2)
F.room('The Staff Lockers', 1, 2, 3, 5, 'rt_core', lamps=2)
F.room('The Charging Bay', 21, 4, 4, 3, 'rt_core', lamps=2)
F.room("The Supervisor's Office", 26, 2, 5, 5, 'rt_core', lamps=2)

# ---------------------------------------------------------------- doors and openings
F.open((11, 8), (11, 9), (11, 10), (19, 8), (19, 9), (19, 10))          # the atrium opens on both promenades
F.door(4, 9, door='door_bk_blast', tag='c_gate')                       # the C gate: held open (a trigger, below)
F.door(32, 9, door='door_wk_shutter', flag='rt_lz1_a_open', need=W('a.need', 'lz1'), tag='a_shutter')
for x in (14, 15, 16):                                                 # the turnstiles' glass gates
    F.door(x, 13, door='door_mp_glass', flag='rt_lz1_verified', need=W('captcha.need', 'lz1'), tag='turnstile')
F.window((12, 13), (18, 13))                                           # the atrium seen from the arrival hall
F.door(6, 7)                                                           # the Break Room (STAFF ONLY)
F.door(4, 5)                                                           # ... and through it, the Staff Lockers
F.open((8, 11))                                                        # Guest Services: a shop front,
F.window((7, 11), (9, 11))                                             # ... glass either side
F.door(6, 16)                                                          # Lost & Found, behind it
F.open((22, 11))                                                       # SVELTE: the archway,
F.window((21, 11), (23, 11), model='rt_shopfront')                     # ... between its two windows, displays in them
F.door(29, 11)                                                         # the Security Office
F.door(22, 7)                                                          # the Charging Bay (STAFF ONLY)
F.door(28, 7)                                                          # the supervisor's office

L = {"id": "robotorium_lz1", "name": "The Robotorium: Landing Zone 1", "kit": "robotorium", "style": "rt_lobby",
     "intro": W('intro', 'lz1'), "ambient_energy": 0.45, "threat": 1,
     "objectives": [{"text": W('objective.turnstiles', 'lz1'), "done": "rt_lz1_verified"},
                    {"text": W('objective.look', 'lz1'), "done": "rt_lz1_a_open"},
                    {"text": W('objective.down', 'lz1')}]}
L["factions"] = {"neutral": {"name": "Neutral", "hostile": []}}

# ---------------------------------------------------------------- tags
F.tag_rect('c_dark', 1, 8, 3, 3)                                       # the C gate's dark: the thing in it keeps to it
F.tag('c_watch', (6, 8), (6, 9), (6, 10), (7, 9))                      # where the drag is seen from
F.tag('drag', (5, 9), (4, 9), (3, 9), (2, 9), (1, 9))                  # where the body goes
F.tag('jingle', (17, 10))                                              # the Greeter: its jingle calls from here
F.tag('break_door', (6, 8))                                            # HUMAN ON PREMISES: heard at the Break Room
F.tag('pa', (15, 9))
things.place(F)

# ---------------------------------------------------------------- triggers
F.trigger({"type": "every", "secs": 0.5}, [fx('open', tag='c_gate')], once=True)        # the C gate stands open
F.trigger({"type": "every", "secs": 2.0}, [fx('message', text=W('pa.welcome', 'lz1'), kind='broadcast', sound='rt_chime')],
          once=True)                                                                     # Management's welcome
F.trigger({"type": "every", "secs": [150, 210]}, [fx('message', pick=W('pa', 'lz1'), kind='info', sound='rt_chime')])
F.trigger({"type": "enter", "name": "c_watch"}, [flag('rt_lz1_dragged'), fx('sound', id='rt_rustle'),
          msg(W('c.drag', 'lz1'), 'warn')], once=True)
F.trigger({"type": "flag", "name": "rt_lz1_a_open"}, [fx('sound', id='rt_rumble'),
          fx('message', text=W('pa.a_open', 'lz1'), kind='broadcast', sound='rt_chime', delay=2.5)], once=True)

L["legend"] = dict(F.legend)
L["map"] = K.lk.rows(F.g)
L["rooms"] = F.rooms
L["tags"] = F.tags
L["things"] = F.T
L["triggers"] = F.triggers
F.check(L)                                     # nothing hanging in the air
K.lk.write(L, ensure_ascii=False)
print('\n'.join(L["map"]))
print('wrote robotorium_lz1: %d things' % len(F.T))
