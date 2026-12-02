extends "res://games/havenot/levels/asylum_floor.gd"
## The Artilect Asylum, Level 2: Core Processing (tools/levels/asylum_2.py; Eric's prompt, 1 Dec). It runs instead of
## the standard parts, then the ones that fit (asylum_floor.gd). Played by script: the loading room's bulkhead is
## sealed; the intake belt carries the player east, and the scanner names them. J1 routes one way at a time. Each
## machine hurts while armed and is disarmed by its own control: the shell evaluator's beams by the test lever (and
## then it passes SHELL without a scratch), the claw by the local stop, the X-ray beams by the bypass, the port
## analyst's arms by OBSERVE ONLY at J2 (and then it passes PORTS without a scratch), the pacifier's foam slows the
## player to 0.4 and its cutoff stops it. J3 will not accept without both; a missing one can be tested there, slowly,
## without a roll. REJECT opens the incinerator, whose jets burn and whose lever, on the deck, opens the bypass chute.
## Receiving's release opens the bulkhead; dispatch opens Stair S2; the coffee machine gives one can; tracking stops
## every belt. Then every door opens (the routed shutters as their consoles open them).

const ROUTED := ["j1_shell", "j1_extract", "j2_xray", "j2_ports", "j2_pacify", "j3_accept", "j3_reject", "b11_bypass"]


func run() -> void:
	Game.calm = true
	await _arrival()
	await _shell()
	await _ports()
	await _j3()
	await _incinerator()
	await _crew()
	Game.run_effects(ROUTED.map(func(t: String) -> Dictionary: return {"type": "open", "tag": t}))
	await doors_open([])
	await standard()


## B01, B02: the sealed bulkhead, the intake belt, the scanner.
func _arrival() -> void:
	say(level.cell_of(pl.global_position) == Vector2i(2, 4) and shut(door(2, 7)), "Stair S1 comes down into the loading room; its bulkhead is sealed")
	go(Vector2i(4, 4))
	var x0 := pl.global_position.x
	await frames(30)
	say(pl.global_position.x - x0 > 0.6, "the intake belt carries the player east (%.2f m in half a second)" % (pl.global_position.x - x0))
	go(Vector2i(5, 4))
	await frames(10)
	say(Game.has_flag("intake_seen"), "  and the intake scanner names them")


## J1 and the two ways to SHELL.
func _shell() -> void:
	var j1 := thing("j1")
	say(shut(door(6, 3)) and shut(door(6, 5)), "J1's shutters are shut until it routes")
	await pick(j1, "Route SOUTH")
	await frames(60)
	var south := not shut(door(6, 5)) and shut(door(6, 3))
	await pick(j1, "Route NORTH")
	await frames(60)
	say(south and not shut(door(6, 3)) and shut(door(6, 5)), "  it routes one way at a time, and back again")
	say(await stand_in(Vector2i(8, 2), 200) > 0.0, "the shell evaluator's beams hurt while armed")
	say(await pick(thing("test_lever"), "Hold") and traps("scan_beams").all(func(t: Trap) -> bool: return not t.enabled), "  the test lever stands them down")
	pl.hp = pl.max_hp
	for x in [6, 7, 8, 9, 10]:
		go(Vector2i(x, 2))
		await frames(20)
	say(Game.has_flag("shell_pass") and pl.hp == pl.max_hp, "  and the scan passes SHELL without a scratch")
	say(await stand_in(Vector2i(8, 6), 300) > 0.0, "the core extractor's claw hurts while armed")
	say(await pick(thing("extractor_stop"), "Press") and traps("claw").all(func(t: Trap) -> bool: return not t.enabled), "  its local stop holds it up")


## J2 and the three machines of PORTS (PORTS itself is passed at J3 below).
func _ports() -> void:
	var j2 := thing("j2")
	say(await stand_in(Vector2i(14, 4), 200) > 0.0, "the port analyst's arms hurt while armed")
	say(await pick(j2, "Set PORT ANALYST") and traps("arms").all(func(t: Trap) -> bool: return not t.enabled), "  OBSERVE ONLY folds them back")
	await pick(j2, "Route EAST")
	await frames(60)
	say(not shut(door(13, 4)) and shut(door(12, 3)) and shut(door(12, 5)), "J2 routes east to the port analyst")
	say(await stand_in(Vector2i(15, 2), 200) > 0.0, "the X-ray beams hurt while armed")
	say(await pick(thing("xray_bypass"), "Engage") and traps("xray_beams").all(func(t: Trap) -> bool: return not t.enabled), "  the bypass stands them down")
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(14, 6))
	var slowed := false
	for i in 30:
		await frames(10)
		go(Vector2i(14, 6))
		if pl.afflictions != null and pl.afflictions.speed_factor() < 0.5:
			slowed = true
			break
	say(slowed, "the pacifier's foam slows the player (to %.1f of their speed)" % (pl.afflictions.speed_factor() if pl.afflictions != null else 1.0))
	say(await pick(thing("foam_cutoff"), "Neutralise") and traps("foam").all(func(t: Trap) -> bool: return not t.enabled), "  its cutoff stops it")


## J3: no ACCEPT without both; the service test, slowly; ACCEPT.
func _j3() -> void:
	var j3 := thing("j3")
	say(not Game.has_flag("ports_pass") and not await pick(j3, "ACCEPT"), "J3 will not accept without PORTS")
	say(await pick(j3, "Run the local PORTS"), "  the local service test runs")
	await frames(120)
	var early := Game.has_flag("ports_pass")
	await frames(240)
	say(not early and Game.has_flag("ports_pass"), "  and passes PORTS after a while, without a roll")
	say(await pick(j3, "ACCEPT"), "  then it accepts")
	await frames(60)
	say(not shut(door(18, 5)) and shut(door(19, 4)), "  and the accept chute is open, the incinerator not")
	go(Vector2i(18, 7))
	await frames(10)
	var y0 := pl.global_position.z
	await frames(30)
	say(pl.global_position.z > y0 + 0.6, "the chute's belt carries the player down towards receiving")


## B11: REJECT, the jets, the lever, the bypass.
func _incinerator() -> void:
	await pick(thing("j3"), "REJECT")
	await frames(60)
	say(Game.has_flag("reject") and not shut(door(19, 4)) and shut(door(18, 5)) and shut(door(20, 6)), "REJECT opens the incinerator, and the bypass is shut")
	say(await stand_in(Vector2i(21, 4), 300) > 0.0, "the furnace's jets burn")
	say(await pick(thing("furnace_lever"), "Pull") and Game.has_flag("reject_cancel"), "the emergency lever on the deck")
	await frames(60)
	say(not shut(door(20, 6)), "  opens the bypass chute to receiving")


## B12 to B17: the bulkhead, dispatch, the coffee, the stop.
func _crew() -> void:
	var bulk := door(2, 7)
	say(await pick(thing("bulkhead_lever"), "OPEN") and Game.has_flag("l2_shortcut"), "receiving's release")
	await frames(90)
	say(not shut(bulk) and bulk.is_passable(), "  opens the bulkhead to the loading room")
	var s2 := door(5, 15)
	say(shut(s2) and await pick(thing("dispatch"), "Dispatch") and Game.has_flag("s2_open"), "the manual dispatch")
	await frames(90)
	say(not shut(s2), "  opens Stair S2")
	await pick(thing("coffee"), "AWAKE PLUS")
	var cans := loose("aa_coffee")
	say(cans == 1 and not await offers(thing("coffee"), "AWAKE PLUS"), "the coffee machine gives one can of AWAKE PLUS!, once")
	say(await pick(thing("tracking"), "EMERGENCY") and Game.has_flag("l2_off"), "tracking stops the processing")
	go(Vector2i(10, 9))
	var x0 := pl.global_position.x
	await frames(30)
	say(absf(pl.global_position.x - x0) < 0.1, "  and the belts stand still")
	say(level.arrival("s2").get("cell") == Vector2i(5, 16), "the way back up from Level 3 arrives at Stair S2")
