#!/usr/bin/env python3
"""robotorium_ground.py - writes games/havenot/levels/robotorium_ground.json: THE ROBOTORIUM, GROUND FLOOR, the concrete
bunker wrapped round the pyramid's point (the "1 Ground Floor" tab of the Robotorium design, and its program spec;
Eric, 6 Dec). Its one job is to get the player onto Lift 1 with the lift powered and the guard post asleep, or at least
not shooting. Threat 1, for a Level 1 character.

The floor: the Loading Dock and Receiving to the south, a one-cell ring corridor round a core of control rooms
(Maintenance Control, the Server Hall, the two-storey Gyro Hall, the Cooling Plant, Security Control with Holding and
the Guard Lockers), wings west (the Custodial Depot) and east (the Returns Cage), the North Spoke with the Staff
Lockers and Dispatch, and a lobby at each corner of the triangle (Lift 1 working; Lifts 2 and 3 shuttered). The two
outer faces are true 60-degree walls (SPEC 4.2 "faces"), cutting the Depot's north-west corner, the Returns Cage's
north-east corner and the outer top corners of Lobbies 1 and 2. The map is laid out a cell of wall between rooms
(the engine's walls are cells), so it is larger than the design's 28 by 26.

The systems (SPEC 5.25): LIGHTS (power), LIFTS (a bus that needs SECURITY, or the Bus Jumper fitted with LIGHTS on),
SECURITY, the jumper socket, PEST CONTROL and the GUARD POST. Loss Prevention (the mallwatch side) detains rather than
kills (SPEC 5.20 "Detention"). Its things are robotorium_g_things.py; its words are games/havenot/words/robotorium.json.

    python3 tools/levels/robotorium_ground.py
"""
import robotorium_kit as K
from robotorium_kit import W, msg, flag, fx
import robotorium_g_things as things

F = K.Floor(38, 37)
CX, BASE_Y, HALF = 19.0, 32.0, 21.5            # the pyramid's base along y = 32, its sides at 60 degrees

# ---------------------------------------------------------------- rooms (name, x, y, w, h, style)
F.room('Lobby 3', 17, 3, 4, 4, 'rt_lobby', lamps=2)
F.room('The North Spoke', 18, 8, 2, 6, 'rt_ring')
F.room('The Staff Lockers', 13, 9, 4, 4, 'rt_service')
F.room('Dispatch', 22, 9, 4, 4, 'rt_core')
F.room('The Ring', 9, 14, 21, 1, 'rt_ring')                   # north leg
F.room('The West Leg', 9, 15, 1, 12, 'rt_ring')
F.room('The East Leg', 29, 15, 1, 12, 'rt_ring')
F.room('The South Leg', 4, 27, 29, 1, 'rt_ring')
F.room('Maintenance Control', 11, 16, 10, 3, 'rt_core')
F.room('The Server Hall', 22, 16, 6, 6, 'rt_core')
F.room('Holding', 11, 20, 2, 2, 'rt_ops')
F.room('The Guard Lockers', 14, 20, 2, 2, 'rt_core')
F.room('The Gyro Hall', 17, 20, 4, 6, 'rt_machine', height=2, lamps=2, noise={"damp": 0.25})      # the roar (E14)
F.room('Security Control', 11, 23, 5, 3, 'rt_core')
F.room('The Cooling Plant', 22, 23, 6, 3, 'rt_cooling')
F.room('The Custodial Depot', 4, 19, 4, 7, 'rt_service')
F.room('The Returns Cage', 31, 18, 3, 3, 'rt_service')
F.room('Lobby 1', 0, 27, 4, 4, 'rt_lobby', lamps=2)
F.room('Lobby 2', 34, 27, 4, 4, 'rt_lobby', lamps=2)
F.room('Receiving', 15, 29, 9, 3, 'rt_dock')                  # (its west end caved in: the old drop-off, rock now)
F.room('The Loading Dock', 14, 33, 10, 3, 'rt_dock')

# ---------------------------------------------------------------- doors and openings
SHUT = dict(door='door_wk_shutter', need=W('sign.closed'))
F.door(18, 7, flag='world:rt_lift3', **SHUT)                   # the Lobby 3 shutters, until Lift 3 is powered (LZ3)
F.door(19, 7, flag='world:rt_lift3', **SHUT)
F.door(33, 27, flag='world:rt_lift2', **SHUT)                  # Lobby 2's, until Lift 2 is powered (LZ2)
F.door(17, 11)                                                 # the Staff Lockers
F.door(21, 11)                                                 # Dispatch
F.door(13, 15)                                                 # Maintenance Control: north
F.door(10, 17)                                                 # ... west
F.door(21, 17)                                                 # ... to the Server Hall
F.door(18, 19, door='door_bk_blast')                           # ... to the Gyro Hall: heavy
F.door(28, 18)                                                 # the Server Hall to the east leg
F.door(21, 24, door='door_bk_blast')                           # the Gyro Hall to the Cooling Plant: heavy
F.door(28, 24)                                                 # the Cooling Plant to the east leg
F.door(8, 22)                                                  # the Custodial Depot
F.door(30, 19, door='door_shear', flag='rt_cage_open', need=W('cage.need'), tag='cage_door')
F.door(13, 26)                                                 # Security Control, left ajar
F.door(12, 22, door='door_bk_blast', sealed=True, tag='holding_door')     # Holding's cell door
F.door(14, 22, door='door_bk_blast', flag='rt_post_done', needs={'gf_security': 'on'}, need=W('text.evidence_need'))      # the Guard Lockers: the evidence
F.window((10, 23), (10, 24), (10, 25))                         # Security Control's windows on the west leg
F.door(18, 28, door='door_ex_double')                          # Receiving's doors
F.door(19, 28, door='door_ex_double')
F.door(15, 32, door='door_wk_shutter')                         # the dock bays: roller doors, up
F.door(22, 32, door='door_wk_shutter')
F.open((17, 32), (18, 32), (19, 32), (20, 32))                 # the dock opens wide into Receiving between them
F.fluid(*[(x, 21) for x in range(22, 28)])                     # the Server Hall's flooded aisle

L = {"id": "robotorium_ground", "name": "The Robotorium: Ground Floor", "kit": "robotorium", "style": "rt_ring",
     "intro": W('intro'), "ambient_energy": 0.25, "threat": 1,
     "objectives": [{"text": W('objective.lights'), "done": "rt_found_maintenance"},
                    {"text": W('objective.lift'), "done": "rt_lifts_on"},
                    {"text": W('objective.ride')}]}
cut = F.triangle(L, CX, BASE_Y, HALF)

# ---------------------------------------------------------------- tags
F.tag_rect('holding', 11, 20, 2, 2)
F.tag_rect('gyro', 17, 20, 4, 6)
F.tag('lp_escort', (3, 29), (3, 30))                 # by the lift, off its way in (2, 28): each Arachno to a cell
F.tag('dock', (18, 34))
F.tag('pa_south', (18, 27))
F.tag('vent', (26, 16))

ALL_ROOMS = [r['name'] for r in F.rooms if r['name'] not in ('Receiving', 'The Loading Dock')]
L["systems"] = {
    "gf_lights": {"kind": "power", "name": "LIGHTS", "start": "off", "rooms": ALL_ROOMS,
                  "do": {"on": [msg(W('lights.on'), 'good'), flag('rt_lights_on')]}},
    "gf_lifts": {"kind": "bus", "name": "LIFTS", "start": "off", "rooms": [],
                 "names": {"on": W('lifts.in_service'), "off": W('lifts.out_of_service')},      # (Lift 1's status screen)
                 "requires": {"on": [{"gf_security": "on"}, {"gf_jumper": "fitted", "gf_lights": "on"}]},
                 "trip": W('lifts.trip'), "trip_sound": "rt_trip",
                 "do": {"on": [msg(W('lifts.on'), 'good'), flag('rt_lifts_on')]}},
    "gf_security": {"kind": "bus", "name": "SECURITY", "start": "off", "rooms": [],
                    "do": {"on": [msg(W('security.on'), 'warn'), fx('sound', id='rt_cradle'), flag('rt_security_on')]}},
    "gf_jumper": {"kind": "socket", "name": "JUMPER SOCKET", "start": "empty", "rooms": []},
    "gf_pest": {"kind": "pest", "name": "PEST CONTROL", "start": "suspended", "rooms": [],
                "do": {"resumed": [flag('rt_pest_resumed'), fx('war', side='cleaners', on=['monsters']),
                                   msg(W('scrubbers.go'), 'good'),
                                   fx('message', text=W('pa.pest'), kind='warn', delay=4.0)]}},
    "gf_conveyor": {"kind": "bus", "name": "BELT", "start": "on", "rooms": [],       # Receiving's belt, on the dock's circuit
                    "names": {"on": W('belt.running'), "off": W('belt.stopped')}},
    "gf_guard": {"kind": "post", "name": "GUARD POST", "start": "on_duty", "rooms": [],
                 "do": {"stand_by": [msg(W('post.done'), 'good'), flag('rt_post_done')]}},
}
L["factions"] = {"mallwatch": {"name": "Mall Watch", "hostile": ["player"]},
                 "cleaners": {"name": "Cleaners", "hostile": []},
                 "neutral": {"name": "Neutral", "hostile": []}}
L["detention"] = {"by": ["mallwatch"], "cell": "holding", "evidence": "evidence_locker", "health": 30,
                  "text": W('detained'), "do": [fx('seal', tag='holding_door')]}

things.place(F)

F.trigger({"type": "room", "name": "Maintenance Control"}, [flag('rt_found_maintenance'), msg(W('hopper.knock')),
          fx('sound', id='rt_knock')], once=True)
F.trigger({"type": "every", "secs": [180, 240]}, [fx('message', pick=W('pa'), kind='info', sound='rt_chime')],
          when='rt_lights_on')
F.trigger({"type": "clear", "name": "lp"}, [flag('rt_post_done')], once=True)        # the guard post beaten
CICADAS = next(i for i, e in enumerate(F.T) if e.get('tag') == 'cicadas')       # (an actor's key is its place in the things)
F.trigger({"type": "event", "name": "actor.noticed", "key": "thing:%d" % CICADAS}, [fx('alarm', tag='dock', radius=50)], once=True)

L["legend"] = dict(F.legend)
L["map"] = K.lk.rows(F.g)
L["rooms"] = F.rooms
L["tags"] = F.tags
L["things"] = F.T
L["triggers"] = F.triggers
F.check(L)                                     # nothing hanging in the air, nothing standing across a face
K.lk.write(L, ensure_ascii=False)
print('\n'.join(L["map"]))
print('wrote robotorium_ground: %d things, %d cells cut by the faces' % (len(F.T), len(cut)))
