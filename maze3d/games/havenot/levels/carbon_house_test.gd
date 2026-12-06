extends SelfTestPart
## The Carbon House's own test (it runs instead of the standard parts): the five visits played by script, the player
## made unkillable so the House's monsters cannot end it early. The place: its bands of threat room by room (1 at the
## Gate, 4 in the core), its seven sectors' defenses as the spec starts them, the storey below. Visit 1, the Garrison:
## the drum blown against the Bolt-Hole's rubble opens it, the Duty Officer's safe takes his key, the rigged door is armed
## until disarmed, the Q-Store opens to its key. Visit 2: the Staff Egress opens from Sector 4's lever only; taking
## Security Control's console sets the place's cleared flag, stands Sector 4 and its gas down and opens the Inner Ring.
## Visit 3: the Armory's terminal wants the officer's card and Sector 3 off, and its rack holds a find of its room's band;
## arming Sector 5 purges its corridor and the klaxon brings the pack out of its den into it. Visit 4: a fuel cell fed to
## the turbine powers Sector 6 and the signal breaker holds; the steam valve scalds the Garden. Visit 5: the radio gives
## the code, the code stands the base down (its robots power down; the wildlife does not), the Vault Key opens the Vault,
## and its master record taken makes the House safe.

const TAKEN := "ch_security_taken"


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	pl.armor = 0.0
	await frames(20)
	_place()
	_regrow()
	await _garrison()
	await _egress_and_console()
	await _armory()
	await _purge()
	await _operations()
	await _stand_down()
	await _vault()
	await _camera()
	await _board()


## While it is left (Regrow, the installation's "regrow"; Eric's playtesters, 5 Dec): on a made-up memory with every
## Snorg and an Alpha Soldier killed, ten days bring some of the Snorgs back (a tenth a day each), one day few; the
## Alpha Soldier stays dead; the crickets breed beside one another, up to half as many again; the same days come out
## the same; a safe House stirs no more.
func _regrow() -> void:
	var plan: Array = level.spawner.plan()
	var keys := func(kind: String) -> Array: return plan.filter(func(st: Dictionary) -> bool: return st.get("e", {}).get("actor", "") == kind).map(func(st: Dictionary) -> String: return st["key"])
	var snorgs: Array = keys.call("ch_snorg")
	var alpha: String = keys.call("ch_alpha")[0]
	var made := func() -> Dictionary:
		var m := WorldState.blank_memory()
		m["gone"] = snorgs + [alpha]
		return m
	var m1: Dictionary = made.call()
	var back1 := Regrow.catch_up(level, m1, 0, 1)
	var m10: Dictionary = made.call()
	var back10 := Regrow.catch_up(level, m10, 0, 10)
	var again := Regrow.catch_up(level, made.call(), 0, 10)
	var returned: Array = back10.filter(func(k: String) -> bool: return snorgs.has(k))
	var bred: Array = back10.filter(func(k: String) -> bool: return k.begins_with("extra:"))
	var crickets: int = keys.call("ch_cricket").size()
	var young: Dictionary = m10["extra"].get(bred[0], {}) if not bred.is_empty() else {}
	say(returned.size() > 0 and returned.size() < snorgs.size() and back1.filter(func(k: String) -> bool: return snorgs.has(k)).size() <= 4
		and m10["gone"].has(alpha) and back10 == again,
		"left 10 days, %d of its %d dead Snorgs come back (after a day, %d); the dead Alpha Soldier does not; the same days, the same" % [
		returned.size(), snorgs.size(), back1.filter(func(k: String) -> bool: return snorgs.has(k)).size()])
	say(bred.size() > 0 and crickets + bred.size() <= int(ceil(crickets * 1.5)) and young.get("e", {}).get("actor", "") == "ch_cricket"
		and not young.get("e", {}).has("tag"), "  and its %d crickets breed %d more (at most half as many again)" % [crickets, bred.size()])
	var safe: Dictionary = made.call()
	safe["safe"] = true
	say(Regrow.catch_up(level, safe, 0, 10).is_empty(), "  made safe, nothing comes back")


## Pickups of this item lying in the level now.
func _lying(id: String) -> int:
	var n := 0
	for c in level.get_children():
		if c is Pickup and is_instance_valid(c) and str((c as Pickup).d.get("item", "")) == id:
			n += 1
	return n


func _sys(name: String) -> String:
	return str(level.systems.state.get(name, ""))


func _place() -> void:
	var bands := [Threat.at(level, Vector2i(25, 32)), Threat.at(level, Vector2i(24, 13)), Threat.at(level, Vector2i(38, 19)),
		Threat.at(level, Vector2i(12, 7)), Threat.at(level, Vector2i(39, 6)), Threat.at(level, Vector2i(24, 5))]
	say(bands == [1, 2, 2, 3, 3, 4] and Threat.of(level.data) == 1 and str(level.data["threat"]["cleared"]) == TAKEN,
		"the House is Threat 1 at the Gate and its rooms deeper: Muster Hall, Security Control, Armory, Records, Robotics, Compute Hall %s" % [bands])
	var starts := []
	for n in range(1, 8):
		starts.append(_sys("def_%d" % n))
	say(starts == ["active", "active", "active", "off", "off", "off", "active"] and _sys("lockdown") == "engaged"
		and _sys("power") == "off" and _sys("steam") == "shut",
		"  its seven sectors' defenses start as the spec has them (%s), the base locked down, Sector 6 unpowered" % [starts])
	say(level.bad_doors == 0 and level.open_s(40, 4, -1) and level.open_s(48, 4, -1) and not level.open_s(20, 4, -1),
		"  every door closes its gap, and the Lower Plant and the Garden lie under Sector 6 only")
	var models: Dictionary = LM.kits["carbon"]["models"]
	var burned: bool = models.get("aw_crates", {}).get("_kit", "") == "carbon" and models.get("bk_bunk", {}).get("_kit", "") == "carbon"
	var kept: bool = models.get("barrel", {}).get("_kit", "") == "hightech"
	var mats: Dictionary = LM.kits["carbon"]["materials"]
	var own: Dictionary = LM.kits["warbunker"]["materials"]
	var darker := 0
	var both := 0
	for k in own:
		if own[k] is Dictionary and mats.get(k) is Dictionary and own[k].has("color") and mats[k].has("color"):
			both += 1
			darker += 1 if LM.col(mats[k]["color"]).v < LM.col(own[k]["color"]).v else 0
	say(burned and kept and both > 0 and darker * 2 >= both,
		"  its kit re-skins the War Bunker's and the Bunker's models in its burned materials (%d of %d darker) and leaves the rest their own" % [darker, both])
	var pack: Array = level.things_by_tag.get("pack", []) + level.things_by_tag.get("pack_leader", [])
	say(pack.size() == 12 and kinds("ch_snorg").size() == 13 and kinds("ch_larva", -1).size() == 8,
		"  twelve Snorgs in the den (with the leader) and two scouts; eight larvae in the Garden below")


func _garrison() -> void:
	var gap := Vector2i(38, 29)
	var blocked := level.is_blocked(gap)
	(thing("drum_by_bolthole") as Prop).hurt(100.0, {"type": "bullet", "by": pl})
	await frames(10)
	say(blocked and not level.is_blocked(gap) and not is_instance_valid(thing("bolthole_rubble")),
		"visit 1: the drum in the Motor Pool shot, the rubble into the Bolt-Hole comes down")
	Game.haul["ch_safe_key"] = 1
	var before := _lying("ch_garrison_pass")
	var opened := await pick(thing("do_safe"), "Open it with")
	say(opened and _lying("ch_garrison_pass") == before + 1, "  the Duty Officer's key opens his safe: a Garrison Pass and scrip")
	var rig: Trap = thing("ready_rig") as Trap
	var armed := rig.enabled and rig.job.there()
	Game.set_flag("ready_disarmed")
	await frames(2)
	say(armed and not rig.enabled, "  the Ready Room's door is rigged until it is disarmed")
	var q := door(44, 34)
	var locked := shut(q)
	Game.set_flag("ch_qkey")
	say(locked and not shut(q), "  the Q-Store is shut to all but its key")


func _egress_and_console() -> void:
	var eg := door(23, 29)
	go(Vector2i(23, 30))
	await frames(60)
	var stayed := not eg.is_passable()
	var pulled := await pick(thing("egress_lever"), "Pull it")
	go(Vector2i(23, 28))
	await frames(90)
	say(stayed and pulled and Game.has_flag("ch_egress_open") and eg.is_passable(),
		"visit 2: the Staff Egress stays shut from the Garrison and opens to the lever on Sector 4's side")
	var vent: Trap = thing("gas_vent") as Trap
	var gas := vent.enabled
	var took := await pick(thing("console_a"), "Take control")
	await frames(3)
	say(took and Game.has_flag(TAKEN) and _sys("def_4") == "off" and gas and not vent.enabled,
		"  taking Security Control's console sets the place's cleared flag (Threat 2 opens) and stands the Gas Hall down")
	go(Vector2i(24, 12))
	await frames(90)
	say(door(24, 11).is_passable(), "  and the door to the Inner Ring opens")


func _armory() -> void:
	Game.haul["ch_keycard_officer"] = 1
	await pick(thing("requisition"), "Requisition")
	var refused := not Game.has_flag("ch_armory_open")
	await pick(thing("console_a"), "Sector 3: switch")
	var off := _sys("def_3") == "off" and not (thing("razor") as Trap).enabled
	await pick(thing("requisition"), "Requisition")
	go(Vector2i(40, 16))
	await frames(90)
	say(refused and off and Game.has_flag("ch_armory_open") and door(40, 17).is_passable(),
		"visit 3: the Armory's terminal refuses while Sector 3 is armed; switched off at the console, the card opens it")
	var tier := 0
	for c in level.get_children():
		if c is Pickup and level.cell_of(c.global_position) == Vector2i(35, 18):
			var d: Dictionary = LM.defs["items"].get(str(c.d.get("item", "")), {})
			if d.get("kind") == "weapon" and str(c.d.get("item", "")) != "sharkha":
				tier = int(d.get("tier", 0))
	say(tier >= 2, "  the rack holds the place's weapon find at its room's band (tier %d)" % tier)


func _purge() -> void:
	var shock: Trap = thing("officer_shock") as Trap
	var dark := not shock.enabled
	await pick(thing("console_a"), "Sector 5: switch")
	await frames(3)
	say(dark and _sys("def_5") == "active" and shock.enabled and shock.pulses == 1,
		"  arming Sector 5 from the console: its corridor's traps wake and fire once at once (pulses %d)" % shock.pulses)
	var pack: Array = (level.things_by_tag.get("pack", []) + level.things_by_tag.get("pack_leader", [])).filter(
		func(a): return is_instance_valid(a))
	var hp0 := {}
	for a in pack:
		hp0[a] = a.hp
	await pick(thing("console_a"), "Sector 5: sound")
	await frames(3)
	var woke: int = pack.filter(func(a): return is_instance_valid(a) and a.awake).size()
	await frames(600)
	var hurt: int = pack.filter(func(a): return not is_instance_valid(a) or a.dead or a.hp < hp0[a]).size()
	var spent: int = level.things_by_tag.get("officer_charge", []).filter(func(t): return is_instance_valid(t) and not t.job.there()).size()
	say(woke >= 6 and spent >= 1 and hurt >= 1,
		"  the klaxon brings the pack out (%d of 12 roused) down the armed corridor: %d charges go up, %d Snorgs hurt" % [woke, spent, hurt])


func _operations() -> void:
	Game.haul["ch_alpha_cell"] = 1
	var dead := await pick(thing("breakers"), "Close the signal breaker")
	var held := Game.has_flag("ch_signal_on")
	await pick(thing("turbine"), "Feed it")
	await pick(thing("breakers"), "Close the signal breaker")
	say(not held and _sys("power") == "on" and int(Game.haul.get("ch_alpha_cell", 0)) == 0 and Game.has_flag("ch_signal_on"),
		"visit 4: the signal breaker will not hold until an Alpha fuel cell is fed to the turbine; then it does (%s)" % dead)
	await pick(thing("breakers"), "Open the steam valve")
	await frames(3)
	var steam: Trap = thing("steam") as Trap
	say(_sys("steam") == "open" and Game.has_flag("ch_garden_scalded") and steam.enabled,
		"  the steam valve opened: the Garden's jets run and it breeds no more")
	await pick(thing("breakers"), "Shut the steam valve")


func _stand_down() -> void:
	var drone: Station = null
	for n in level.things_by_tag.get("drone", []):
		if n is Station:
			drone = n
	var sleeper: Actor = thing("ward_sleeper") as Actor
	var cricket: Actor = kinds("ch_cricket")[0] if kinds("ch_cricket").size() > 0 else null
	var heard := await pick(thing("radio"), "Listen to the loop")
	say(heard and Game.has_flag("ch_code_heard"), "visit 5: the radio, powered, reads out the Stand Down code")
	var stood := await pick(thing("console_b"), "Enter the Stand Down code")
	await frames(10)
	say(stood and _sys("lockdown") == "stood_down" and drone != null and drone.bot != null and drone.bot.powered_down
		and sleeper != null and sleeper.powered_down and cricket != null and not cricket.powered_down,
		"  entered at the status console, it stands the base down: the drone and the Alpha Soldiers power down, the crickets do not")


func _vault() -> void:
	var v := door(31, 4)
	var locked := shut(v)
	Game.haul["ch_vault_key"] = 1
	await pick(thing("vault_lock"), "Turn the Vault Key")
	go(Vector2i(31, 5))
	await frames(120)
	say(locked and Game.has_flag("ch_vault_open") and v.is_passable(), "  the Vault Key turns in the powered vault door, and it opens")
	go(Vector2i(32, 2))
	await frames(5)
	(thing("vault_shelf") as Prop).use(pl)
	await frames(40)
	var got := await take("ch_master_record")
	await frames(3)
	say(got == 1 and State.is_safe() and Game.has_flag("ch_vault_opened"),
		"  taking the Alpha Program's master record from its shelf makes the House safe: its nests and its bay stop for good")


## Security Control's status console wears Garrison 7's crest, and its camera option shows the Ordnance Store's still
## under its answer (a panel's pictures, SPEC 4.12).
func _camera() -> void:
	var c: Node3D = thing("console_b")
	var hud: Hud = Game.hud
	if hud.in_panel():
		hud.close_panel()
	pl.global_position = c.global_position + c.global_transform.basis.z * 1.6
	c.use(pl)
	await frames(2)
	var before: Array = hud.panel_pictures().map(func(r): return r.texture)      # read now: a redraw frees the controls
	var opts: Array = Game.interaction.spec.get("options", [])
	var i := -1
	for j in opts.size():
		if str(opts[j].get("label", "")).begins_with("Camera 14"):
			i = j
	if i >= 0:
		await Game.interaction.choose(i)
		await frames(2)
	var after: Array = hud.panel_pictures().map(func(r): return r.texture)
	var crest := PanelPicture.texture("pictures/carbon_house_crest.png")
	say(before == [crest] and after == [crest, PanelPicture.texture("pictures/cam_ordnance.jpg")],
		"Security Control's status console wears Garrison 7's crest, and its Camera 14 shows the Ordnance Store's rubble under it")
	if hud.in_panel():
		hud.close_panel()


## Security Control's sector console is the sector map (Eric, 5 Dec): the world runs behind it; a sector switched reads
## its new state at once, without stepping away (the playtest's stale console); a klaxon greys for its cooldown; and
## the monsters on the map are only those in sectors whose defenses are on.
func _board() -> void:
	var c: Node3D = thing("console_a")
	var hud: Hud = Game.hud
	if hud.in_panel():
		hud.close_panel()
	pl.global_position = c.global_position + c.global_transform.basis.z * 1.6
	c.use(pl)
	await frames(3)
	var m := hud.panel_module() as PanelMapBoard
	if m == null:
		say(false, "Security Control's sector console opens as the sector map")
		return
	var was := m.shows("def_2.state")
	m.press("def_2.switch")
	await frames(2)
	var now := m.shows("def_2.state")
	m.press("def_7.klaxon")
	await frames(2)
	var cool := m.shows("def_7.klaxon")
	var off: Array = []
	for n in 7:
		var sys := "def_%d" % (n + 1)
		if (Game.level as Level).systems.state.get(sys, "") == "active":
			off.append(sys)
			m.press(sys + ".switch")
			await frames(1)
	m.refresh()
	var none := m.count("monster")
	for sys in off:
		m.press(sys + ".switch")
		await frames(1)
	m.refresh()
	var some := m.count("monster")
	say(not get_tree().paused and was != now and cool.begins_with("Klaxon  ") and none == 0,
		"the sector console is the sector map: the world runs on, Sector 2 reads %s at once (was %s), a klaxon cools down (%s), no monsters show with every sector off (%d with them back on)" % [now, was, cool, some])
	if hud.in_panel():
		hud.close_panel()
