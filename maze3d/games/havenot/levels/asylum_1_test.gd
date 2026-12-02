extends "res://games/havenot/levels/asylum_floor.gd"
## The Artilect Asylum, Level 1: Administration and Security (tools/levels/asylum_1.py; Eric's prompt, 1 Dec). It runs
## instead of the standard parts, then runs them all. The installation in the game's data: three levels at threat 3,
## one way in, on the title menu once; Level 1's "cleared" flag is the rescue. Then the floor played by script: the
## cutter field strikes once, hard, and not again while it rearms; its plate, before it, isolates it. The vault door
## opens of itself once the vault is entered. The receptionist wants a cookie: the wrong buttons cost nothing and give
## nothing, the right one gives a cookie, and the cookie opens the staff gate; the emergency release hangs on the
## public side. The manager's lock takes 431 from the extension list; the desk gives the analyst's preauthorization.
## The Auditor's credential opens the security centre, whose console stands the patrol down, and whose shelf holds the
## place's suit of armour, threat 3 or better. The stair shutter is jammed: no crowbar, no use; the rack's crowbar
## pries it. Every door then opens, and the vault is the way out.


func run() -> void:
	_in_the_data()
	await _razor()
	Game.calm = true                                 # the scripted rounds are about the floor, not its patrol
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await _vault()
	await _reception()
	await _offices()
	await _security()
	await _stairs()
	await standard(SelfTest.STANDARD)


func _in_the_data() -> void:
	var ways := Installations.entrances("artilect_asylum")
	say(Installations.has("artilect_asylum") and ways.size() == 1 and Installations.start_of("artilect_asylum") == "asylum_1"
		and Installations.of_level("asylum_3") == "artilect_asylum", "the Artilect Asylum is an installation of three levels with one way in")
	var threes := 0
	for id in ["asylum_1", "asylum_2", "asylum_3"]:
		threes += 1 if Threat.of(LM.levels.get(id, {})) == 3 else 0
	say(threes == 3 and Threat.of(level.data) == 3, "all three levels are threat 3")
	say(str(level.data.get("threat", {}).get("cleared", "")) == "aa_rescued", "Level 1 is cleared by bringing Little Buddy out")
	var listed := 0
	for id in LM.game.get("menu", []):
		listed += 1 if id == "artilect_asylum" else 0
	say(listed == 1, "the game's menu lists it once")
	say(Threat.opened() < 3, "a new world has not opened it (threat %d)" % Threat.opened())


## A02: the cutter field. The plate comes first and is safe; the field strikes once and rearms dark.
func _razor() -> void:
	var cutter: Trap = traps("cutter")[0]
	pl.max_hp = 100.0
	pl.hp = 100.0
	pl.armor = 0.0
	go(Vector2i(5, 14))
	await frames(30)
	say(pl.hp == 100.0, "the service plate's side of the field is safe")
	go(Vector2i(6, 14))
	await frames(20)
	var hit := 100.0 - pl.hp
	var want := 50.0 * Threat.here("damage")
	say(absf(hit - want) < 1.0 and not pl.dead, "the cutter strikes once, hard (%.1f; 50 at threat 3 is %.1f), and it can be lived through" % [hit, want])
	await frames(90)
	say(pl.hp == 100.0 - hit, "  and not again while it rearms")
	say(await pick(thing("cutter_plate"), "ISOLATE") and Game.has_flag("cutter_off") and not cutter.enabled, "the plate isolates it")
	pl.hp = 100.0
	go(Vector2i(6, 14))
	await frames(120)
	say(pl.hp == 100.0, "  and then the corridor is safe")


## A03: the hearts, and the vault door that opens of itself.
func _vault() -> void:
	var vd := door(9, 12)
	say(shut(vd), "the vault door is shut")
	go(Vector2i(9, 13))
	await frames(200)
	say(Game.has_flag("vault_open") and not shut(vd) and vd.is_passable(), "  and opens of itself once the vault is entered")


## A05 and A06: the cookie, and the gate.
func _reception() -> void:
	var gate := door(9, 5)
	var booth := thing("booth")
	var vendor := thing("vendor")
	say(shut(gate) and not await pick(booth, "Hand over"), "the staff gate is shut, and the receptionist wants a cookie")
	var credits := Game.credits
	for wrong in ["1 ", "2 ", "4 "]:
		await pick(vendor, wrong)
	say(loose("aa_reward_cookie") == 0 and Game.credits == credits, "the wrong cookies are refused, and cost nothing")
	await pick(vendor, "3 ")
	say(not await offers(vendor, "3 "), "  the right cookie is given once")
	say(await collect("aa_reward_cookie") and Game.has_flag("cookie"), "the Basic Reward Cookie is approved, and taken")
	say(await pick(booth, "Hand over") and Game.has_flag("reception_cleared"), "  handed over, it clears reception")
	await frames(90)
	say(not shut(gate) and gate.is_passable(), "  and the staff gate opens")
	var cab := thing("cabinet")
	say(cab != null and level.cell_of(cab.global_position) == Vector2i(7, 7), "the emergency release hangs on the public side")


## A08, A09, A10: the extension list, the manager's lock and desk, the credential.
func _offices() -> void:
	var md := door(3, 1)
	say(shut(md) and await pick(thing("ext_list"), "Remember 431") and Game.has_flag("code_431"), "the extension list gives the manager's code")
	say(await pick(thing("mgr_keypad"), "Enter 431") and Game.has_flag("mgr_open"), "  and 431 opens the manager's lock")
	await frames(60)
	say(not shut(md), "  the door is open")
	await pick(thing("mgr_desk"), "Empty")
	var chips := int(Game.haul.get("chips", 0))
	say(await collect("aa_protocol_token") and Game.has_flag("world:aa_token") and await collect("chips") and int(Game.haul.get("chips", 0)) >= chips + 4,
		"the manager's desk: pay, and the analyst's preauthorization")
	await collect("aa_credential")                   # it may have been walked over already, at the extension list beside it
	say(Game.has_flag("world:aa_credential") and loose("aa_credential") == 0, "the Auditor's credential, on the conference table")


## A11: the security centre's lock, console and shelf.
func _security() -> void:
	var sd := door(12, 1)
	say(shut(sd) and await pick(thing("sec_panel"), "Swipe") and Game.has_flag("sec_open"), "the credential opens the security centre")
	say(await pick(thing("sec_console"), "SUSPEND") and Game.has_flag("patrols_off"), "its console suspends the patrols")
	var down := 0
	var patrol: Array = level.things_by_tag.get("l1_patrol", [])
	for a in patrol:
		down += 1 if is_instance_valid(a) and a is Actor and a.off_duty else 0
	say(down == patrol.size() and down > 0, "  and they stand down (%d)" % down)
	var shelf := thing("armour_shelf")
	var suit := ""
	for it in level.get_children():
		if is_instance_valid(it) and it is Pickup and it.global_position.distance_to(shelf.global_position) < 3.0:
			var d: Dictionary = LM.defs["items"].get(str(it.d.get("item", "")), {})
			if d.get("armor") is Dictionary:
				suit = "%s (tier %d)" % [it.d.get("item"), int(d.get("tier", 0))]
				say(int(d.get("tier", 0)) >= 3, "the security shelf holds the place's suit of armour, threat 3 or better: " + suit)
	if suit == "":
		say(false, "the security shelf holds the place's suit of armour")


## A13: the jammed shutter, the crowbar, Stair S1.
func _stairs() -> void:
	var s1 := door(17, 3)
	var pry := thing("pry_point")
	say(shut(s1) and not await pick(pry, "Pry"), "the stair shutter is jammed, and nothing pries it without a crowbar")
	await pick(thing("rack"), "Take the crowbar")
	say(await collect("aa_crowbar") and Game.has_flag("crowbar"), "the service rack's crowbar")
	say(await pick(pry, "Pry") and Game.has_flag("s1_open"), "  pries the shutter")
	await frames(300)
	say(not shut(s1) and s1.is_passable(), "  and Stair S1 is open")
	say(level.arrival("s1").get("cell") == Vector2i(17, 2), "the way back up from Level 2 arrives at the stair")
