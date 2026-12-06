extends SelfTestPart
## The bunker's own test (it runs instead of the standard parts): every piece of furniture that does something does it,
## what is brought home is banked and put on show, the robot is repaired only with the parts, furnishings can be bought,
## put down, taken back, and are there after a reload, the vault door opens, the lift has somewhere to go, and the rack
## is the loadout: the lift takes what the character chose, as far as two hands hold it, and a sling from the outfitter
## makes three; a new scavenger is made at the ledger (an origin, the mutations rolled and rolled again, skill points)
## and is that character from then on; healing costs time at the bed or money at the medical station, and coming home
## hurt the bunker asks which (home_healing.gd). (Profile is memory-only in a self-test; the carrying limits, lifted for the rest
## of the self-test, are on for the armoury.)


const Healing := preload("res://games/havenot/levels/home_healing.gd")     # healing for time or money


func replaces_standard() -> bool:
	return true


func run() -> void:
	await _rooms()
	await _furniture()
	await _coming_home()
	await Healing.new(self).run()
	var saved: Array = await _furnishing()
	await _vault_and_lift()
	await _making()
	await _still_there(saved)


## All eight rooms, nothing that fights, and every piece of furniture can be reached.
func _rooms() -> void:
	var names: Dictionary = {}
	for rm in level.rooms:
		names[rm.get("name", "")] = true
	var want := ["Bedroom", "Bathroom", "Den", "Living Room", "Communications", "Armoury", "Robot Room", "Security"]
	var missing: Array = want.filter(func(r): return not names.has(r))
	say(missing.is_empty(), "the bunker has all eight rooms %s" % [missing])
	say(level.actors.is_empty() and pl.weapons.is_empty(), "nothing in it fights, and you carry nothing")
	var unreachable := 0
	var start := level.center(level.start_cell, 0.0)
	for dp in level.doors:
		level.block(dp, false)
	for n in level.get_children():
		if n is Prop:
			var c := level.cell_of(n.global_position)
			var ok := false
			for d in [Vector2i.ZERO, Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if level.is_open(c.x + d.x, c.y + d.y) and level.reach(start, level.center(c + d, 0.0)):
					ok = true
					break
			if not ok:
				unreachable += 1
				print("INFO  unreachable: ", n.e.get("prop"), " at ", c)
	say(unreachable == 0, "every piece of furniture can be reached (%d cannot)" % unreachable)


## Every usable thing does something (the sofa says so; the rest, the bed among them, open a panel).
func _furniture() -> void:
	var used := 0
	var bad := 0
	for n in get_tree().get_nodes_in_group("usable"):
		if not (n is Prop) or n.e.get("use", {}).get("type", "") != "home":
			continue
		used += 1
		look_at(n.global_position + Vector3(0, 1.2, 0))
		n.use(pl)
		await frames(2)
		var what: String = n.e["use"].get("what", "")
		var panel: bool = Game.hud.in_panel()
		if what == "sofa":
			if panel:
				bad += 1
				print("INFO  ", what, " opened a panel")
		elif not panel:
			bad += 1
			print("INFO  ", what, " did nothing")
		Game.hud.close_panel()
		await frames(2)
	say(used >= 11 and bad == 0, "every working piece of furniture works (%d of them, %d wrong)" % [used, bad])


## Coming home: what was carried is put on show, and the robot is repaired with the parts and talks.
func _coming_home() -> void:
	var hm: Home = level.home
	say(hm.shown_count() == 0, "an empty bunker shows nothing on the rack, the stand or in the case")
	say(not hm.can_repair() and not hm.repair(), "the robot cannot be repaired without the parts")
	say(not (hm.robot is Actor) and hm.robot != null, "  and is a wreck in the cradle")
	Profile.bank(500, ["handgun", "scattergun", "plasma"], 50.0, {"circuit": 3, "fuel_cell": 2, "crystal": 2, "statuette": 1, "chips": 4})
	hm.show_off()
	await frames(2)
	say(hm.shown_count() == 3 + 1 + 3, "what is brought home goes on show: 3 weapons, a vest, 3 trophies (%d things)" % hm.shown_count())
	say(hm.can_repair() and hm.repair(), "with 3 circuit boards and 2 fuel cells the robot is repaired")
	await frames(5)
	say(hm.robot is Actor and (hm.robot as Actor).off_duty and Profile.count("circuit") == 0, "  it is up, it is off duty, and the parts are used")
	if hm.robot is Actor:
		stand_near(hm.robot.global_position + Vector3(0, 1.0, 0), 3.0)
		look_at(hm.robot.global_position + Vector3(0, 1.0, 0))
		hm.robot.use(pl)
		await frames(2)
		say(Game.hud.in_panel(), "  and it talks")
		Game.hud.close_panel()


## Furnishing: three things bought, put down (one on a wall), one taken back. Returns the furnishings left down.
func _furnishing() -> Array:
	var hm: Home = level.home
	Profile.d["credits"] = 30
	say(not hm.buy(0), "the catalogue wants paying (30 cr does not buy a %d cr fern)" % int(hm.catalogue()[0][1]))
	Profile.d["credits"] = 500
	var bought := 0
	for i in hm.catalogue().size():
		if hm.catalogue()[i][0] in ["hm_plant", "hm_painting", "hm_lamp"] and hm.buy(i):
			bought += 1
	say(bought == 3 and int(Profile.d["credits"]) == 500 - 40 - 45 - 60 and hm.available().size() == 3, "three things bought, paid for, and waiting (%d cr left)" % int(Profile.d["credits"]))
	pl.global_position = level.center(Vector2i(7, 4), 0.05)
	pl.rotation.y = -PI / 2                             # looking east along the hall
	pl.pitch = -0.5
	hm.toggle()
	var lights0 := level.get_children().filter(func(n): return n is OmniLight3D).size()
	var put := 0
	for k in 3:
		var av := hm.available()
		if av.is_empty():
			break
		hm.select(0)
		if av[0][0] == "hm_painting":                # a wall thing: look at the wall
			pl.rotation.y = 0.0
			pl.pitch = 0.1
		else:
			pl.rotation.y = -PI / 2
			pl.pitch = -0.5 - 0.1 * k
		await frames(4)
		if hm.place():
			put += 1
		await frames(2)
	say(put == 3 and hm.available().is_empty() and Profile.d["decor"].size() == 3, "all three put down (%d), one of them on a wall" % put)
	var lights1 := level.get_children().filter(func(n): return n is OmniLight3D).size()
	say(lights1 == lights0 + 1, "the standing lamp lights (%d -> %d lights)" % [lights0, lights1])
	var onwall := false
	for dec in Profile.d["decor"]:
		if dec["m"] == "hm_painting":
			var c := level.cell_of(Vector3(dec["x"], 0, dec["z"]))
			var fx: float = dec["x"] / level.C - c.x
			var fz: float = dec["z"] / level.C - c.y
			onwall = minf(minf(fx, 1.0 - fx), minf(fz, 1.0 - fz)) < 0.02
	say(onwall, "the painting hangs on a wall")
	pl.rotation.y = -PI / 2
	await frames(2)
	var n0: int = Profile.d["decor"].size()
	var took := hm.take_back()
	await frames(3)
	say(took and Profile.d["decor"].size() == n0 - 1 and hm.available().size() == 1, "one taken back, and it is waiting again")
	hm.toggle()
	var saved: Array = Profile.d["decor"].duplicate(true)
	return saved


## The vault door rolls open; the lift has somewhere to go and takes what was brought home, as far as two hands hold it.
func _vault_and_lift() -> void:
	var hm: Home = level.home
	var vault := Vector2i(-1, -1)
	for dp in level.doors:
		if str(level.doors[dp].meta.get("model", "")).contains("vault"):
			vault = dp
	if vault.x >= 0:
		pl.global_position = level.center(vault, 0.05) + Vector3(-2.7, 0, 0)
		await frames(260)
		say(level.doors[vault].t > 0.9, "the vault door rolls open")
	else:
		say(false, "there is a vault door")
	var dest := hm.destinations()
	say(dest["built"].size() >= 3 and dest["wild"].size() >= 3, "the lift has somewhere to go (%d on record, %d unsurveyed)" % [dest["built"].size(), dest["wild"].size()])
	_lift_threat(hm)
	await _lift_targets(hm)
	Debug.carry_anything = false                     # the game's own limits, for the armoury
	var cfg := _outfit()
	say(cfg["weapons"] == ["handgun", "scattergun"] and cfg["armor"] == 50.0 and cfg["ammo"]["shells"] > 0,
		"leaving by the lift takes what was brought home, as far as two hands hold it: %s, armour %d, %s" % [cfg["weapons"], cfg["armor"], cfg["ammo"]])
	await _loadout()
	Debug.carry_anything = true


## Every place on record takes the lift to a level that is there, by its way in (the first, where it asks which): the
## lift's start is caught here instead of made. An installation with its own level's id went round for ever (4 Dec).
func _lift_targets(hm: Home) -> void:
	var sig: Signal = Game.hud.start_requested
	var was := sig.get_connections()
	for c in was:
		sig.disconnect(c["callable"])
	var got: Array = []
	var catch := func(t: String) -> void: got.append(t)
	sig.connect(catch)
	var sortie := Profile.sortie
	var built: Array = hm.destinations()["built"]
	for p in built:
		hm.lift.go(str(p[1]))
		if Game.hud.in_panel():                      # more than one way in: it asks which
			await Game.interaction.choose(0)
		await frames(1)
	sig.disconnect(catch)
	for c in was:
		sig.connect(c["callable"], c["flags"])
	Profile.sortie = sortie
	var there: bool = got.all(func(t: String) -> bool: return LM.levels.has(Installations.split(t)[0]))
	say(got.size() == built.size() and there and got.has("carbon_house"),
		"  every place on record takes the lift to a level that is there (%d of %d; the Carbon House among them)" % [got.size(), built.size()])


## The lift's unsurveyed places at a threat level (Threat): the highest the world has opened, or one chosen below it;
## a level not opened is not offered. The world's level is put back afterwards.
func _lift_threat(hm: Home) -> void:
	var was: Variant = State.world().get("threat")
	State.world()["threat"] = 3
	var lv_of := func() -> Array:
		return hm.destinations()["wild"].filter(func(p: Array) -> bool: return str(p[1]).begins_with("gen:installation")).map(
			func(p: Array) -> String: return str(p[1]).get_slice(":", 3))
	var at_top: Array = lv_of.call()
	hm.lift.threat = 2
	var at_two: Array = lv_of.call()
	hm.lift.threat = 5
	var at_five: Array = lv_of.call()
	hm.lift.threat = 0
	if was == null:
		State.world().erase("threat")
	else:
		State.world()["threat"] = was
	say(not at_top.is_empty() and at_top.all(func(x: String) -> bool: return x == "3") and at_two.all(func(x: String) -> bool: return x == "2")
		and at_five.all(func(x: String) -> bool: return x == "3"),
		"  its written installations at the highest threat level opened (3), or at one chosen below it (2); one not opened (5) is not offered (%d places)" % at_top.size())


## The rack is the loadout: choose within two hands; a sling bought from the outfitter makes three; come home with that
## load and it is the load next time.
func _loadout() -> void:
	var hm: Home = level.home
	Profile.leave("scattergun")
	say(Profile.carry("plasma") and not Profile.carry("scattergun"), "at the rack: the scattergun left, the plasma musket taken; a third gun does not fit two hands")
	var cfg := _outfit()
	say(cfg["weapons"] == ["handgun", "plasma"] and cfg["ammo"]["cells"] > 0 and cfg["ammo"]["shells"] == 0, "  and the lift takes that: %s, %s" % [cfg["weapons"], cfg["ammo"]])
	hm.use_prop(null, "rack")
	await frames(2)
	say(Game.hud.in_panel(), "  the rack shows it, with a line to change each")
	Game.hud.close_panel()
	var sling := -1
	for i in hm.armoury.goods().size():
		if hm.armoury.goods()[i][0] == "sling":
			sling = i
	Profile.d["credits"] = 1000
	say(sling >= 0 and hm.armoury.buy(sling) and not hm.armoury.buy(sling) and Profile.d["gear"].has("sling"), "the outfitter sells a sling, once (%d cr left)" % int(Profile.d["credits"]))
	Profile.wear("sling")
	say(Profile.carry("scattergun"), "  worn, it holds a third gun")
	cfg = _outfit()
	say(cfg["weapons"].size() == 3 and cfg["gear"] == ["sling"], "  and the lift takes all three and the sling: %s" % [cfg["weapons"]])
	Profile.bank(0, cfg["weapons"], 50.0, {}, cfg["gear"])
	var again := _outfit()
	say(again["weapons"] == cfg["weapons"] and again["gear"] == ["sling"], "coming home with that load, it is the load next time")
	Profile.take_off("sling")
	say(Profile.load_of()["weapons"] == ["handgun", "plasma"], "  without the sling, the gun chosen last stays behind")
	_armourer(hm)


## The outfitter as an armourer (the Carbon House, 4 Dec): its guns and suits come in with the threat levels the world
## opens; a gun bought goes on the rack, a suit into the store; anything it sells it buys back for half.
func _armourer(hm: Home) -> void:
	var was: Variant = State.world().get("threat")
	State.world()["threat"] = 1
	var ids := func() -> Array: return hm.armoury.goods().map(func(g: Array) -> String: return str(g[0]))
	var at_one: Array = ids.call()
	State.world()["threat"] = 2
	var at_two: Array = ids.call()
	say(at_one.has("mesh_armor") and not at_one.has("sharkha") and at_two.has("sharkha") and at_two.has("hard_jacket") and not at_two.has("gauss"),
		"the outfitter sells Tier 1 guns and suits at Threat 1, and Tier 2 once Threat 2 is open (%d, then %d for sale)" % [at_one.size(), at_two.size()])
	Profile.d["credits"] = 2000
	var sh: int = at_two.find("sharkha")
	var hj: int = at_two.find("hard_jacket")
	var bought := hm.armoury.buy(sh) and hm.armoury.buy(hj) and not hm.armoury.buy(sh)
	say(bought and Profile.d["weapons"].has("sharkha") and Profile.d["gear"].has("hard_jacket") and int(Profile.d["credits"]) == 500,
		"  a Sharkha (700 cr) goes on the rack and a Hard Jacket (800) into the store, once each (%d cr left)" % int(Profile.d["credits"]))
	Profile.wear("hard_jacket")
	var sold := hm.armoury.sell("hard_jacket") and hm.armoury.sell("sharkha") and not hm.armoury.sell("handgun")
	say(sold and int(Profile.d["credits"]) == 1250 and not Profile.d["gear"].has("hard_jacket") and not Profile.worn().has("hard_jacket")
		and not Profile.d["weapons"].has("sharkha"), "  sold back, each fetches half (%d cr), and is gone from the rack, the store and the load; the handgun is not for sale" % int(Profile.d["credits"]))
	if was == null:
		State.world().erase("threat")
	else:
		State.world()["threat"] = was


## What the lift would set out with now.
func _outfit() -> Dictionary:
	var cfg := {"weapons": ["handgun"], "ammo": {"shells": 0, "cells": 0}}
	Profile.outfit(cfg)
	return cfg


## Making a new scavenger at the ledger: a Random Mutant's mutations are rolled and rolled again once; a Mutant Hyena
## has none; three skill points go on Hacking and Medicine and no further; "This is me" makes them that character.
func _making() -> void:
	var hm: Home = level.home
	var mk: HomeCreation = hm.creation
	say(mk.wanted(), "a new scavenger is not made yet: the ledger asks who they are")
	mk.open()
	await frames(2)
	var name: String = mk.draft.get("name", "")
	mk.another_name()
	say(Game.hud.in_panel() and name != "" and mk.draft["name"] != name and mk.draft["origin"] == "human" and mk.points_left() == 3,
		"  the panel opens on a Human with a name from the list (%s, then %s) and 3 skill points" % [name, mk.draft["name"]])
	mk.choose_origin("mutant")
	var first: Array = mk.draft["mutations"].duplicate()
	var again := mk.reroll()
	var second: Array = mk.draft["mutations"].duplicate()
	var known := (first + second).all(func(m: Variant) -> bool: return LM.defs["mutations"].has(m))
	say(first.size() >= 1 and first.size() <= 3 and second.size() >= 1 and second.size() <= 3 and known and again and not mk.reroll()
		and CharacterSheet.roll_mutations("mutant", 42) == CharacterSheet.roll_mutations("mutant", 42),
		"  a Random Mutant rolls one to three mutations (%s), rolls again once (%s), and no more; the same seed rolls the same"
		% [", ".join(first), ", ".join(second)])
	mk.choose_origin("hyena")
	var early := mk.done()
	var spent := mk.add_skill("hacking") and mk.add_skill("hacking") and mk.add_skill("medicine")
	say(mk.draft["mutations"].is_empty() and not early and spent and not mk.add_skill("mechanics") and mk.points_left() == 0,
		"  a Mutant Hyena has none; it is not done with points to spend; the three go on Hacking 2 and Medicine 1, and no more")
	var made := mk.done()
	await frames(2)
	var c: Dictionary = State.character()
	say(made and c.get("origin") == "hyena" and c.get("mutations") == [] and int(c["skills"].get("hacking", 0)) == 2
		and int(c["skills"].get("medicine", 0)) == 1 and bool(c.get("made", false)) and not mk.wanted() and not Game.hud.in_panel()
		and pl.max_hp == 80.0 and is_equal_approx(pl.speed_mul, 1.18),
		"\"This is me\": %s the %s (%s; %s), %d health, and the ledger no longer asks"
		% [c.get("name", ""), CharacterSheet.origin_name(c), CharacterSheet.line(c), CharacterSheet.skills_line(c), pl.max_hp])


## And it is all still there next time.
func _still_there(saved: Array) -> void:
	Profile.set_wounds(0.25)                         # not healed: the wounds come in with them
	main.start_level(level.data.get("id", "home"))
	await frames(10)
	level = main.level
	pl = main.player
	say(is_equal_approx(pl.hp, pl.max_hp * 0.75) and not Game.hud.in_panel(),
		"wounds not healed go with the character: a quarter hurt, they come in at %d of %d (and, not home from a run, are not asked)" % [pl.hp, pl.max_hp])
	Profile.set_wounds(0.0)
	var hm: Home = level.home
	say(hm != null and hm.placed_count() == saved.size() and hm.robot is Actor and hm.shown_count() == 7 and Game.credits == int(Profile.d["credits"]),
		"after coming back in: the furnishings, the robot, the rack and the credits are as they were left")
	var c: Dictionary = State.character()
	say(c.get("origin") == "hyena" and bool(c.get("made", false)) and pl.max_hp == 80.0 and not hm.creation.wanted(),
		"  and the scavenger made at the ledger is still a %s, with %d health; the ledger no longer asks" % [CharacterSheet.origin_name(c), pl.max_hp])
