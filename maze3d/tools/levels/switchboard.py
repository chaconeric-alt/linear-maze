#!/usr/bin/env python3
"""switchboard.py - writes games/havenot/levels/switchboard.json: THE SWITCHBOARD, the test level for the Carbon House's
security (the Carbon House spec, 4 Dec: its first build step; SPEC 5.25 and 4.6).

Several systems of one kind: two sectors' Active Defenses ("defenses": active or off), each with its own name and its
own room's lights, and the base's Lockdown (engaged, stood down). A console in the Console Room arms and disarms each
sector and stands the base down. Each sector's neck has a laser that needs its sector armed, fires once at once when it
is armed in play (its "pulse": the purge) and spares the base's own faction. A guard of the base stands in the Guard
Post and a robot waits in its station; both need the Lockdown engaged and power down for good when it is stood down.

A breaker (a "bus") comes on only while one of two feeds (valves) is open, and trips back when neither is (SPEC 5.25,
"Breakers"); a clock (an "every" trigger) says its picked lines while its flag is set (SPEC 4.10).

The level has no monsters of its own beyond those: its test (switchboard_test.gd) makes and watches each it needs.

    python3 tools/levels/switchboard.py
"""
import levelkit as lk

W, H = 16, 10
g0 = lk.grid(W, H)
lk.carve(g0, 1, 1, 4, 3)                           # the Console Room
lk.carve(g0, 6, 1, 4, 3)                           # Sector A
lk.carve(g0, 11, 1, 4, 3)                          # Sector B
lk.carve(g0, 1, 5, 14, 1)                          # the corridor
lk.carve(g0, 7, 4, 1, 1)                           # Sector A's neck: its laser
lk.carve(g0, 12, 4, 1, 1)                          # Sector B's neck: its laser
lk.carve(g0, 9, 6, 3, 2)                           # the Guard Post
lk.carve(g0, 13, 6, 2, 3)                          # the station bay
g0[4][2] = '+'                                     # the Console Room's door

LOCK = {"lockdown": "engaged"}
T = lk.Things()
T.add({"start": True, "face": "e", "at": [1, 5]})
T.add({"prop": "terminal_desk", "at": [2, 2], "face": "s", "blocks": False, "screen": "SECTORS", "tag": "console",
       "use": {"type": "terminal", "prompt": "Use the sector console", "kicker": "Switchboard", "title": "SECTOR DEFENSES",
               "text": "Sector A: {sys:def_a}\nSector B: {sys:def_b}\nLockdown: {sys:lockdown}",
               "options": [{"label": "Arm Sector A", "effects": [{"type": "system", "system": "def_a", "to": "active"}]},
                           {"label": "Disarm Sector A", "effects": [{"type": "system", "system": "def_a", "to": "off"}]},
                           {"label": "Switch Sector B", "effects": [{"type": "system", "system": "def_b", "next": True}]},
                           {"label": "Stand the base down",
                            "effects": [{"type": "system", "system": "lockdown", "to": "stood_down"}]}]}})
T.add({"trap": "laser", "at": [7, 4], "damage": 6, "heights": [3.4], "tag": "laser_a", "ignore": ["base"],
       "pulse": {"damage": 20, "type": "laser"}, "needs": {"def_a": "active"}})
T.add({"trap": "laser", "at": [12, 4], "damage": 6, "heights": [3.4], "tag": "laser_b", "ignore": ["base"],
       "pulse": True, "needs": {"def_b": "active"}})
T.add({"actor": "custodian", "at": [10, 7], "face": "w", "still": True, "faction": "base", "tag": "guard", "needs": LOCK})
T.add({"station": "rb_station_custodian", "actor": "custodian", "at": [14, 7], "face": "w", "tag": "station",
       "faction": "base", "robot_needs": LOCK})
L = {"id": "switchboard", "name": "The Switchboard (sector defenses and stand down)", "kit": "omni", "style": "corridor",
     "intro": "Seven sectors in the real thing. Two will do here.", "ambient_energy": 0.8,
     "legend": {"+": {"door": "door_split"}},
     "map": lk.rows(g0),
     "rooms": [{"name": "The Console Room", "rect": [1, 1, 4, 3], "style": "bunker_ops"},
               {"name": "Sector A", "rect": [6, 1, 4, 3], "style": "bunker_hall"},
               {"name": "Sector B", "rect": [11, 1, 4, 3], "style": "bunker_hall"},
               {"name": "The Guard Post", "rect": [9, 6, 3, 2], "style": "bunker_hall"}],
     "systems": {"def_a": {"kind": "defenses", "name": "Sector A defenses", "start": "off", "rooms": ["Sector A"]},
                 "def_b": {"kind": "defenses", "name": "Sector B defenses", "start": "active", "rooms": ["Sector B"]},
                 "lockdown": {"start": "engaged", "rooms": []},
                 "feed_1": {"kind": "valve", "name": "Feed 1", "start": "shut", "rooms": []},
                 "feed_2": {"kind": "valve", "name": "Feed 2", "start": "shut", "rooms": []},
                 "breaker": {"kind": "bus", "name": "The breaker", "start": "off", "rooms": [],
                             "requires": {"on": [{"feed_1": "open"}, {"feed_2": "open"}]},
                             "trip": "{name} trips: it needs a feed open."}},
     "factions": {"base": {"name": "The base", "hostile": ["player", "monsters"]},
                  "monsters": {"hostile": ["player", "base"]}},
     "things": T, "objectives": [{"text": "Arm a sector; stand the base down."}], "triggers": [
         {"on": {"type": "every", "secs": [2, 3]}, "when": "clock_on", "do": [{"type": "message", "pick": ["TICK.", "TOCK.", "TICK-TOCK."]}]}]}
lk.write(L)
print('\n'.join(lk.rows(g0)))
