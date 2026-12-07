extends "res://games/havenot/levels/asylum_floor.gd"
## The Artilect Asylum, Level 3: Interment (tools/levels/asylum_3.py; Eric's prompt, 1 Dec). It runs instead of the
## standard parts. Played by script, in a world that has opened threat 3: the guardian keeps to its lanes, hunts a
## player on them, loses one who steps into a refuge, never leaves the lanes and plans no way through a personnel
## door; the shelter parks it in its bay, where its governor can be drawn. An emitter strikes its strip once a
## discharge (24 at threat 3); its isolator darkens it, the shelter the whole grid. The Financial pair's promise pays
## nothing, the verification opens their drawer; the Cinema Super-Star hands over its archive. The annex wants the
## host's ID and holds the place's weapon, threat 3 or better. The protocol's interlocks hold out of order; in order it
## frees LBS1, once. Then home: up Stair S2 and Stair S1 with Little Buddy and out through the vault, which banks him in
## the trophy case and opens threat 4. Last, the floor entered again: every door opens but the minds' glass, sealed for
## good, and the standard parts that fit.

const GLASS := [Vector2i(8, 2), Vector2i(14, 2), Vector2i(20, 8), Vector2i(20, 14), Vector2i(2, 7), Vector2i(2, 11)]


func run() -> void:
	State.world()["threat"] = 3
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await _guardian()
	Game.calm = true
	await _grid()
	await _chambers()
	await _annex()
	await _protocol()
	await _home()
	main.start_level("asylum_3@s2")
	await frames(10)
	again()
	await doors_open(GLASS)
	await standard()


func _lanes() -> Array:
	return level.tags.get("lanes", [])


## The guardian on its loop: it hunts a player on the lanes, loses one in a refuge, and stays on its lanes.
func _guardian() -> void:
	var g: Actor = thing("guardian")
	say(g != null and str(g.e.get("keep_to", "")) == "lanes" and g.patrol != null, "the transfer guardian drives its loop and keeps to the lanes")
	var lanes := _lanes()
	var way := level.path(level.center(Vector2i(16, 16), 0.5), level.center(Vector2i(6, 6), 0.5))
	var off := 0
	for p in way:
		off += 0 if lanes.has(level.cell_of(p)) else 1
	say(way.size() > 1 and off == 0, "its way round goes by the lanes only: no personnel door is a way for it (%d points off them)" % off)
	var hunting := false
	for i in 40:                                     # stood on the lane ahead of it, wherever its loop has taken it
		var ahead := level.cell_of(g.global_position + g.global_transform.basis.z * 8.0)
		if lanes.has(ahead):
			go(ahead)
		await frames(10)
		if g.aware.state_name() == "hunting":
			hunting = true
			break
	say(hunting, "a player on its lane is hunted")
	go(Vector2i(11, 4))                              # the refuge off the north lane
	var hp := pl.hp
	var strayed := 0
	var lost := false
	for i in 90:
		await frames(10)
		go(Vector2i(11, 4))
		strayed += 0 if lanes.has(level.cell_of(g.global_position)) else 1
		lost = lost or not g.senses.see
	say(lost and g.aware.state_name() != "hunting", "a player in a refuge off the lanes is lost to it (now %s)" % g.aware.state_name())
	say(strayed == 0 and pl.hp == hp, "  it never leaves its lanes, and never reaches into the refuge")
	say(await pick(thing("shelter"), "PARK") and Game.has_flag("guardian_parked") and g.off_duty, "the shelter parks it")
	var bay := level.center(Vector2i(11, 19), g.global_position.y)
	for i in 40:
		await frames(60)
		if Vector2(g.global_position.x - bay.x, g.global_position.z - bay.z).length() < 2.5:
			break
	say(Vector2(g.global_position.x - bay.x, g.global_position.z - bay.z).length() < 2.5, "  and it drives to its service bay")
	await pick(thing("bay_panel"), "Draw")
	say(await collect("aa_guardian_governor") and int(Game.haul.get("aa_guardian_governor", 0)) == 1 and not await offers(thing("bay_panel"), "Draw"),
		"  where its governor can be drawn, once")


## The plasma grid.
func _grid() -> void:
	var em: Trap = traps("grid_n")[0]
	var hit := await stand_in(Vector2i(11, 6), 330)
	var want := 24.0 * Threat.here("damage")
	say(absf(hit - want) < 1.0, "an emitter strikes its strip of lane once a discharge (%.1f; 24 at threat 3 is %.1f)" % [hit, want])
	say(await pick(thing("iso_n"), "ISOLATE") and not em.enabled, "its isolator darkens it")
	say(await stand_in(Vector2i(11, 6), 330) == 0.0, "  and then its strip is safe")
	await pick(thing("shelter"), "ISOLATE PLASMA")
	var lit := 0
	for t in ["grid_e", "grid_s", "grid_w"]:
		lit += 1 if traps(t)[0].enabled else 0
	say(Game.has_flag("grid_off") and lit == 0, "the shelter isolates the whole grid")


## The inmates: the promise that pays nothing, the drawer the verification opens, the archive, the glass.
func _chambers() -> void:
	var fin := thing("fin_a")
	var credits := Game.credits
	say(await pick(fin, "ACCEPT PROMISE") and Game.credits == credits and loose("chips") == 0, "the Financial pair's promise pays nothing")
	say(not await pick(thing("fin_drawer"), "Take"), "  and their drawer stays shut")
	say(await pick(fin, "VERIFY") and Game.has_flag("fin_verified"), "verifying external settlement shows there is none")
	var drawer := thing("fin_drawer")
	var chips := int(Game.haul.get("chips", 0))
	var crystals := int(Game.haul.get("crystal", 0))
	await pick(drawer, "Take")
	var c1: int = await dropped("chips", chips, drawer.global_position)
	var c2: int = await dropped("crystal", crystals, drawer.global_position)
	say(c1 == 2 and c2 == 1, "  and opens the staff drawer (%d chips, %d crystal)" % [c1, c2])
	await pick(thing("cin"), "Take the publicity")
	say(await collect("aa_publicity_archive") and int(Game.haul.get("aa_publicity_archive", 0)) == 1, "the Cinema Super-Star hands over its archive")
	var glass := 0
	for dp in GLASS:
		glass += 1 if shut(door(dp.x, dp.y)) else 0
	say(glass == GLASS.size(), "every mind stays behind sealed glass (%d)" % glass)


## C13: the host's ID, the place's weapon, the archive.
func _annex() -> void:
	var ad := door(4, 15)
	await pick(thing("annex_panel"), "LBS1")
	say(shut(ad) and not Game.has_flag("annex_open"), "the annex refuses the wrong ID")
	say(await pick(thing("annex_panel"), "ADM") and Game.has_flag("annex_open"), "  and takes the host's")
	await frames(60)
	say(not shut(ad), "  and opens")
	var shelf := thing("weapon_shelf")
	var found := ""
	for it in level.get_children():
		if is_instance_valid(it) and it is Pickup and it.global_position.distance_to(shelf.global_position) < 3.0:
			var d: Dictionary = LM.defs["items"].get(str(it.d.get("item", "")), {})
			if d.get("kind") == "weapon":
				found = "%s (tier %d)" % [it.d.get("item"), int(d.get("tier", 0))]
				say(int(d.get("tier", 0)) >= 3, "the annex holds the place's weapon, threat 3 or better: " + found)
	if found == "":
		say(false, "the annex holds the place's weapon")
	say(await collect("aa_admiralty_archive") and int(Game.haul.get("aa_admiralty_archive", 0)) == 1, "and the operation's archive")


## C12: the anti-symbiote protocol.
func _protocol() -> void:
	var desk := thing("protocol")
	var cradle := thing("cradle")
	say(not await pick(cradle, "Lift"), "the cradle gives nothing before the protocol")
	say(not await pick(desk, "2 ") and not await pick(desk, "4 ") and not Game.has_flag("bus_closed"), "the interlocks hold the steps out of order")
	await pick(desk, "EJECT HOST")
	say(not Game.has_flag("adm_isolated"), "  ejecting the host is prohibited, and changes nothing")
	var done := 0
	for step in [["1 ", "adm_isolated"], ["2 ", "bus_closed"], ["3 ", "aux_tested"], ["4 ", "aux_ejected"]]:
		done += 1 if await pick(desk, step[0]) and Game.has_flag(step[1]) else 0
	say(done == 4 and not await pick(cradle, "Lift"), "isolate, close the bus, test, eject: and still the cradle waits for the host to be verified")
	say(await pick(desk, "5 ") and Game.has_flag("host_verified"), "  verified")
	say(await pick(cradle, "Lift") and await collect("aa_lbs1") and Game.has_flag("world:aa_lbs1") and int(Game.haul.get("aa_lbs1", 0)) == 1,
		"the cradle gives up Little Buddy, into the pack")
	say(not await offers(cradle, "Lift") and loose("aa_lbs1") == 0, "  once")


## Up two floors and out with LBS1: banked in the trophy case, and threat 4 open.
func _home() -> void:
	thing("stair_up").use(pl)
	await frames(10)
	await arrived()
	again()
	say(main.level_id() == "asylum_2" and level.cell_of(pl.global_position) == level.arrival("s2").get("cell"), "Stair S2 goes up to processing")
	thing("stair_up").use(pl)
	await frames(10)
	await arrived()
	again()
	say(main.level_id() == "asylum_1" and level.cell_of(pl.global_position) == level.arrival("s1").get("cell") and int(Game.haul.get("aa_lbs1", 0)) == 1,
		"Stair S1 up to administration, Little Buddy still in the pack")
	say(await pick(thing("exit"), "Leave with Little Buddy") and Game.over, "out through the vault with Little Buddy")
	await frames(5)
	say(Threat.opened() == 4, "  which opens threat 4 (now %d)" % Threat.opened())
	say(State.home().get("trophies", []).has("aa_lbs1"), "  and Little Buddy goes in the trophy case")
