extends SelfTestPart
## The Switchboard's own test (it runs instead of the standard parts): several systems of one kind, the purge and the
## stand down (SPEC 5.25, 4.6). Two sectors' defenses are two systems of the kind "defenses", each with its own name,
## states from the kind and lights of its own room; laid out, Sector B's laser is armed and has not gone off. Arming
## Sector A at the console fires its laser once at once: a roach in it is hurt, a robot of the base beside it is spared;
## switching Sector B off and on fires its laser once more. Standing the base down powers the guard down where it stands
## (awake or not, hurt or alerted after, it stays down) and the station's robot in its station. Then the level is left
## and entered again: the systems as they were, the lasers armed but not fired again, the guard and the robot still down.
## The breaker (SPEC 5.25, "Breakers") will not come on with both feeds shut, comes on with either open, stays on while
## one is, and trips back off as the last is shut. The clock (an "every" trigger, SPEC 4.10) says nothing until its
## flag is set, then a picked line every two or three seconds, never the same twice running.

const NECK_A := Vector2i(7, 4)


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await frames(20)
	await _kinds()
	await _purge()
	await _stand_down()
	await _remembered()
	_breaker()
	await _clock()


func _kinds() -> void:
	var sy: LevelSystems = level.systems
	say(sy.has("def_a") and sy.has("def_b") and sy.states("def_a") == ["active", "off"] and sy.states("def_b") == ["active", "off"],
		"two systems of one kind (defenses), each with the kind's states (%s)" % str(sy.states("def_a")))
	say(sy.display("def_a") == "Sector A defenses" and sy.display("lockdown") == "Lockdown",
		"  each with its own name (\"%s\"), or its kind's (\"%s\")" % [sy.display("def_a"), sy.display("lockdown")])
	var a: Trap = thing("laser_a") as Trap
	var b: Trap = thing("laser_b") as Trap
	say(sy.state.get("def_a") == "off" and not a.enabled and sy.state.get("def_b") == "active" and b.enabled,
		"  Sector A starts off and its laser is dark; Sector B starts armed and its laser runs")
	say(b.pulses == 0, "  laid out armed, Sector B's laser has not gone off (pulses %d)" % b.pulses)


func _purge() -> void:
	var a: Trap = thing("laser_a") as Trap
	var roach := level.spawn_thing({"actor": "roach", "at": [NECK_A.x, NECK_A.y], "still": true, "offset": [-0.9, 0, 0]}, NECK_A) as Actor
	var bot := level.spawn_thing({"actor": "custodian", "at": [NECK_A.x, NECK_A.y], "still": true, "faction": "base",
		"offset": [0.9, 0, 0]}, NECK_A) as Actor
	await frames(3)
	var r0 := roach.hp
	var b0 := bot.hp
	var picked := await pick(thing("console"), "Arm Sector A")
	await frames(2)
	var lit: Array = level.lights_by_room.get("Sector A", [])
	var amber: bool = not lit.is_empty() and (lit[0] as Light3D).light_color.r > 0.8 and (lit[0] as Light3D).light_color.b < 0.4
	say(picked and level.systems.state.get("def_a") == "active" and a.enabled and a.pulses == 1 and amber,
		"arming Sector A at the console: its laser runs, fires once at once (pulses %d), and the sector's lights go amber" % a.pulses)
	say(roach.dead or r0 - roach.hp >= 15.0, "  the purge hurts a roach standing in it (%d to %d)" % [roundi(r0), roundi(maxf(roach.hp, 0.0))])
	say(not bot.dead and is_equal_approx(bot.hp, b0), "  and spares a robot of the base beside it (its faction is in the laser's \"ignore\")")
	for x in [roach, bot]:
		if is_instance_valid(x) and not x.dead:
			x.hurt(x.hp * 10.0 + 10000.0, {"type": "physical"})
	var b: Trap = thing("laser_b") as Trap
	await pick(thing("console"), "Switch Sector B")
	await frames(2)
	var off := not b.enabled
	await pick(thing("console"), "Switch Sector B")
	await frames(2)
	say(off and b.enabled and b.pulses == 1, "  Sector B switched off and on again: its laser fires once on arming (pulses %d)" % b.pulses)
	await frames(20)


func _stand_down() -> void:
	var guard: Actor = thing("guard") as Actor
	guard.alert()
	await frames(90)
	var was_awake := guard.awake
	await pick(thing("console"), "Stand the base down")
	await frames(10)
	say(was_awake and level.systems.state.get("lockdown") == "stood_down" and guard.powered_down and guard.state_name() == "dormant",
		"standing the base down powers an awake guard down where it stands (%s)" % guard.state_name())
	guard.alert()
	guard.hurt(5.0, {"type": "physical", "by": pl, "from_player": true})
	await frames(90)
	say(guard.powered_down and guard.state_name() == "dormant", "  alerted and shot after, it stays down")
	var st := _station()
	st.release()
	await frames(120)
	say(st.bot != null and st.bot.powered_down and st.bot.dock == st, "  the station's robot powers down in its station and is not let out when it is woken")


func _station() -> Station:
	for n in level.things_by_tag.get("station", []):
		if n is Station:
			return n
	return null


func _remembered() -> void:
	var before: Dictionary = level.systems.remember()
	go(Vector2i(2, 5))
	main.start_level(main.level_id())
	await frames(5)
	level = main.level
	pl = main.player
	var a: Trap = thing("laser_a") as Trap
	var guard: Actor = thing("guard") as Actor
	var st := _station()
	say(JSON.stringify(level.systems.remember()) == JSON.stringify(before) and a.enabled and a.pulses == 0,
		"left and entered again, the systems are as they were (%s): Sector A armed, its laser not fired again" % JSON.stringify(before))
	say(guard != null and guard.powered_down and st != null and st.bot != null and st.bot.powered_down,
		"  the guard and the station's robot are still powered down")


func _breaker() -> void:
	var sy: LevelSystems = level.systems
	var tripped: Array = []
	var heard := func(p: Dictionary) -> void: tripped.append(p.get("system", ""))
	Events.on("system.tripped", heard)
	level.run_effect({"type": "system", "system": "breaker", "to": "on"}, {})
	var refused: bool = sy.state["breaker"] == "off" and tripped == ["breaker"]
	level.run_effect({"type": "system", "system": "feed_2", "to": "open"}, {})
	level.run_effect({"type": "system", "system": "breaker", "to": "on"}, {})
	var on_with_2: bool = sy.state["breaker"] == "on"
	level.run_effect({"type": "system", "system": "feed_1", "to": "open"}, {})
	level.run_effect({"type": "system", "system": "feed_2", "to": "shut"}, {})
	var kept: bool = sy.state["breaker"] == "on"
	level.run_effect({"type": "system", "system": "feed_1", "to": "shut"}, {})
	say(refused and on_with_2 and kept and sy.state["breaker"] == "off" and tripped.size() == 2,
		"a breaker comes on only with a feed open, holds while one is, and trips off as the last shuts (%s)" % str(tripped))
	Events.off("system.tripped", heard)


func _clock() -> void:
	var said: Array = []
	var heard := func(text: String, _kind: String) -> void:
		if text.begins_with("TICK") or text.begins_with("TOCK"):
			said.append(text)
	Game.toast.connect(heard)
	await frames(300)
	var quiet := said.is_empty()
	Game.set_flag("clock_on")
	await frames(480)
	var twice := false
	for i in range(1, said.size()):
		twice = twice or said[i] == said[i - 1]
	say(quiet and said.size() >= 2 and said.size() <= 4 and not twice,
		"a clock says nothing before its flag, then a line every 2 to 3 s, never the same twice (%d in 8 s)" % said.size())
	Game.toast.disconnect(heard)
