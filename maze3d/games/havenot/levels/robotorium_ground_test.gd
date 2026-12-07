extends SelfTestPart
## The Robotorium's Ground Floor, played by script (it runs instead of the standard parts; the program spec's "The
## level's test", Eric 6 Dec). The player is made to last; one visit, the ways played one after another.
##   The shape: both 60-degree faces cut the cells they cross, and nothing is seen through them.
##   The quiet way: LIGHTS on; LIFTS trips with SECURITY off and no jumper; pest control resumed, the Scrubbers go to war
##     on the bugs and clear the Depot's nest; the Bus Jumper from the tool cage, fitted; LIFTS on with the guard post
##     still asleep; the ride up to the stub behind its show, and back down.
##   Detention: SECURITY on, Loss Prevention talks before it fights; two wrong answers and the player wakes in Holding,
##     their treasure in the evidence box, out of the haul and the credits; joining Rewards at the kiosk pays 25 points,
##     exactly the price of release.
##   The polite way: Loss Prevention, sent home by the detention, talks again; the Reward Card shown, the Arachnos are
##     walked off to Lobby 1 and the drones stand down; the console stands the post by, the
##     evidence room opens, and what was taken is there to take back.
##   Brace: with the hard hat from the Staff Lockers, the Safety Officer talks and does not fight.
##   The spam: subscribed at the sign-up kiosk, a Rewards broadcast comes, and its noise wakes a sleeper 10 m off.
##   Phase 2 (robotorium_ground_more.gd): the ring, the roar, the crate, the footfall, the live water, the Wet Floor
##     sign, the cookies and the rat.
## Then the standard movement part.


func replaces_standard() -> bool:
	return true


func run() -> void:
	_tough()
	await frames(20)
	_shape()
	await _brace()
	await _quiet_way()
	await _detention()
	await _polite_way()
	await _spam()
	await load("res://games/havenot/levels/robotorium_ground_more.gd").new(runner).run()      # Phase 2: E10 to E17
	await part_movement()


func _tough() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp


func part_movement() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	go(Vector2i(15, 14))
	await frames(5)
	await runner.part("movement").run()


## The words of a key in the words file, as the game shows them.
func w(key: String) -> String:
	return Words.text("@rt.ground." + key)


func _actors(tag: String) -> Array:
	return level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return n is Actor and is_instance_valid(n))


## Choose the open panel's option whose label starts with `label`.
func _choose(label: String) -> bool:
	if not Game.hud.in_panel():
		return false
	for it in Game.interaction.offered():
		if str(it[1]).begins_with(label):
			await Game.interaction.choose(it[0])
			await frames(2)
			return true
	return false


# ---------------------------------------------------------------- the shape
func _shape() -> void:
	var west := 0
	var east := 0
	for y in level.h:
		for x in level.w:
			var c: Dictionary = level.ld.cell(x, y, 0)
			if c.has("slant"):
				var n: Vector2 = c["slant"]["n"]
				if n.x > 0.0:
					west += 1
				else:
					east += 1
	say(west >= 2 and east >= 2, "both 60-degree faces cut the rooms they cross (%d cells west, %d east)" % [west, east])
	say(level.systems.has("gf_lifts") and level.systems.state["gf_lights"] == "off" and level.systems.state["gf_jumper"] == "empty",
		"the floor starts dark, LIFTS off, the socket empty")
	say(not (level.data.get("detention", {}) as Dictionary).is_empty() and Factions.hostile("mallwatch", Factions.PLAYER)
		and not Factions.hostile("cleaners", "monsters"), "Loss Prevention detains; the Scrubbers are at war with nobody")


# ---------------------------------------------------------------- the quiet way
func _quiet_way() -> void:
	var board := thing("breakers")
	var sy: LevelSystems = level.systems
	await pick(board, w("breakers.lights"))
	say(sy.state["gf_lights"] == "on", "LIGHTS on at the breaker board")
	var tripped: Array = []
	var heard := func(p: Dictionary) -> void: tripped.append(p.get("system", ""))
	Events.on("system.tripped", heard)
	await pick(board, w("breakers.lifts"))
	say(sy.state["gf_lifts"] == "off" and tripped.has("gf_lifts"), "LIFTS trips straight back with SECURITY off and no jumper")
	Events.off("system.tripped", heard)
	await pick(thing("terminal"), w("terminal.resume"))
	say(sy.state["gf_pest"] == "resumed" and Factions.hostile("cleaners", "monsters"), "pest control resumed: the Scrubbers go to war on the bugs")
	go(Vector2i(23, 10))                             # out of the way, in Dispatch, while they work
	var nest := _actors("nest_roach")
	var t := 0
	while t < 2400 and nest.any(func(a: Actor) -> bool: return is_instance_valid(a) and not a.dead):
		await frames(30)
		t += 30
		pl.global_position = level.center(Vector2i(23, 10), 0.05)
	var left := nest.filter(func(a: Actor) -> bool: return is_instance_valid(a) and not a.dead).size()
	say(left == 0, "the Scrubbers clear the Depot's nest (%d of %d left after %d frames)" % [left, nest.size(), t])
	var cage := thing("tool_cage")
	pl.global_position = cage.global_position + cage.global_transform.basis.z * 1.4
	cage.use(pl)
	await frames(30)
	await take("rt_bus_jumper")
	say(Carrying.carries(pl, "rt_bus_jumper"), "the Bus Jumper from the tool cage")
	await pick(board, w("breakers.fit"))
	await pick(board, w("breakers.lifts"))
	say(sy.state["gf_jumper"] == "fitted" and sy.state["gf_lifts"] == "on" and sy.state["gf_security"] == "off",
		"fitted, LIFTS comes on with the guard post still asleep")
	await _ride()


## Lift 1 up to the stub behind its show, and back down.
func _ride() -> void:
	var shows: Array = []
	var seen := func(p: Dictionary) -> void: shows.append(p.get("show", ""))
	Events.on("travel.show", seen)
	go(Vector2i(2, 28))
	await frames(5)
	go(Vector2i(1, 29))
	var n := 0
	while (main.level_id() != "robotorium_lz1" or main.travelling()) and n < 900:
		await frames(1)
		n += 1
	await frames(3)
	level = main.level
	pl = main.player
	_tough()
	say(main.level_id() == "robotorium_lz1" and shows.has("lift_ride"), "Lift 1 rides up to Landing Zone 1 behind its show (%s)" % str(shows))
	go(Vector2i(14, 16))                             # Landing Zone 1's arrival hall, and its lift at (12, 16)
	await frames(10)
	go(Vector2i(12, 16))
	n = 0
	while (main.level_id() != "robotorium_ground" or main.travelling()) and n < 900:
		await frames(1)
		n += 1
	await frames(3)
	level = main.level
	pl = main.player
	_tough()
	say(main.level_id() == "robotorium_ground" and shows.has("lift_down") and level.systems.state["gf_lifts"] == "on",
		"and back down to Lobby 1, the floor as it was left (LIFTS %s)" % level.systems.state["gf_lifts"])
	Events.off("travel.show", seen)


# ---------------------------------------------------------------- Loss Prevention
func _security_on() -> void:
	await pick(thing("breakers"), w("breakers.security"))
	await frames(5)


## Loss Prevention let out of its cradles, and the player stood where it will find them; true once its panel is open.
func _hailed() -> bool:
	go(Vector2i(13, 27))
	for a in _actors("lp"):
		if a.dock != null:
			a.dock.release()
		else:                                        # (out already, and sent home: told where the player is)
			a.alert()
	var n := 0
	while not Game.hud.in_panel() and n < 1200:
		await frames(10)
		n += 10
		if not Game.hud.in_panel():
			pl.global_position = level.center(Vector2i(13, 27), 0.05)
	return Game.hud.in_panel()


func _polite_way() -> void:
	var courier := thing("courier")
	pl.global_position = courier.global_position + Vector3(0, 0, 1.4)
	courier.use(pl)
	await frames(30)
	await take("rt_reward_card")
	say(Carrying.carries(pl, "rt_reward_card") and Points.held() >= 50, "the Reward Card from the dead courier (%d points)" % Points.held())
	var spoke: bool = await _hailed()
	say(spoke and Game.interaction.spec.get("kicker", "") == w("lp.kicker"), "Loss Prevention, sent home, comes and talks again")
	await _choose(w("lp.card"))
	await frames(600)
	var lp := _actors("lp")
	var drones := _actors("lp_drone")
	say(lp.size() == 2 and lp.all(func(a: Actor) -> bool: return a.off_duty) and Game.has_flag("rt_post_done"),
		"the Reward Card shown: the Arachnos stand down and walk the player to the lift")
	say(drones.all(func(a: Actor) -> bool: return a.off_duty or a.dead), "  and the drones are recalled")
	var posts: Array = level.tags["lp_escort"].map(func(c: Variant) -> Vector2i: return Vector2i(c[0], c[1]))
	var going := lp.filter(func(a: Actor) -> bool: return a.od != null and a.od.parked and posts.has(level.cell_of(a.od.post)))
	var own: bool = going.size() == 2 and level.cell_of(going[0].od.post) != level.cell_of(going[1].od.post)
	var lift_in: Vector2i = level.arrival("lift").get("cell", Vector2i(-1, -1))
	say(going.size() == 2 and own and not posts.has(lift_in),
		"  and they are off to Lobby 1, to stand by the lift, each on a cell of its own and neither where the lift sets the player down (%d of 2)" % going.size())
	await pick(thing("console"), w("security.standby"))
	say(level.systems.state["gf_guard"] == "stand_by", "the console stands the guard post by")
	var ev := door(14, 22)
	say(ev != null and not shut(ev), "  and the evidence room opens")
	var back := await take("fuel_cell")
	say(back >= 3 and int(Game.haul.get("fuel_cell", 0)) >= 3, "  what Loss Prevention took is there to take back (%d)" % back)
	await _back_past_the_escort(going[0] if not going.is_empty() else null, lift_in)


## An Arachno standing on Lift 1's way in (where the escort sent them before 7 Dec, and an old save keeps them): ridden
## up and back, the player is set down on the floor all the same, the Arachno stepped aside. (Made inside it, the
## player was thrown out of the level and the Arachno with them: Eric's testers, 7 Dec.)
func _back_past_the_escort(a: Actor, lift_in: Vector2i) -> void:
	if a == null:
		return
	a.global_position = level.center(lift_in, 0.05)
	a.od.post = a.global_position                    # (the old escort's post)
	await _ride()
	var arachno: Array = _actors("lp").filter(func(x: Actor) -> bool: return Vector2(x.global_position.x - pl.global_position.x,
		x.global_position.z - pl.global_position.z).length() < float(x.d.get("radius", 0.5)) + 0.4)
	say(level.cell_of(pl.global_position) == lift_in and absf(pl.global_position.y) < 0.5 and arachno.is_empty(),
		"  with an Arachno standing on the lift's way in, the ride back sets the player down on the floor (y=%.2f) and it steps aside" % pl.global_position.y)


# ---------------------------------------------------------------- detention
func _detention() -> void:
	await take("fuel_cell")
	var carried := int(Game.haul.get("fuel_cell", 0))
	var credits := Game.credits
	var worth := 0                                   # every treasure carried goes into evidence, not only the cells
	for id in Game.haul:
		var d: Dictionary = LM.defs["items"].get(id, {})
		if str(d.get("kind", "treasure")) == "treasure":
			worth += int(d.get("value", 10)) * int(Game.haul[id])
	await _security_on()
	var spoke: bool = await _hailed()
	await _choose(w("lp.browsing"))
	await _choose(w("lp.browsing"))
	await frames(20)
	var cell := level.cell_of(pl.global_position)
	var box := thing("evidence_locker")
	var seized := 0
	for it in level.get_children():
		if it is Pickup and it.d.get("item", "") == "fuel_cell" and it.global_position.distance_to(box.global_position) < 4.0:
			seized += 1
	say(spoke and carried > 0 and level.tags["holding"].has(cell) and not Game.haul.has("fuel_cell") and Game.credits == credits - worth,
		"two wrong answers: the player wakes in Holding (%s), the %d fuel cells out of the haul and the credits (%d to %d)" % [cell, carried, credits, Game.credits])
	say(seized == carried and pl.hp == 30.0, "  and in the evidence box (%d of %d), the player with 30 health" % [seized, carried])
	_tough()                                         # (and made to last again: the drones are still about)
	var kiosk := thing("release")
	await pick(kiosk, w("holding.join"))
	say(Points.held() == 25 and Game.has_flag("char:rt_subscribed"), "joining Rewards at the kiosk pays 25 points (%d)" % Points.held())
	await pick(kiosk, w("holding.pay"))
	await frames(30)
	say(Points.held() == 0 and not door(12, 22).sealed, "  exactly the price of release: the cell door opens")


# ---------------------------------------------------------------- Brace
func _brace() -> void:
	var lock := thing("hat_locker")
	pl.global_position = lock.global_position + lock.global_transform.basis.z * 1.4
	lock.use(pl)
	await frames(30)
	await take("rt_hard_hat")
	var hp0 := pl.hp
	go(Vector2i(19, 21))
	var brace: Actor = _actors("brace")[0]
	if brace.dock != null:
		brace.dock.release()
	var n := 0
	while not Game.hud.in_panel() and n < 900:
		await frames(10)
		n += 10
	var spoke: bool = Game.hud.in_panel() and Game.interaction.spec.get("kicker", "") == w("brace.kicker")
	await _choose(w("brace.hat"))
	if Game.hud.in_panel():
		Game.hud.close_panel()
	await frames(120)
	say(spoke and brace.off_duty and pl.hp >= hp0 - 1.0, "Brace stops the player, sees the hard hat, and does not fight (%.0f taken)" % (hp0 - pl.hp))


# ---------------------------------------------------------------- the spam
func _spam() -> void:
	var kiosk: Actor = _actors("signup")[0]
	await pick(kiosk, w("signup.give"))
	say(Game.has_flag("char:rt_subscribed"), "subscribed at the sign-up kiosk")
	go(Vector2i(20, 27))
	var roach := level.spawn_thing({"actor": "roach", "perch": "floor"}, Vector2i(18, 27)) as Actor
	roach.global_position = pl.global_position + Vector3(-10.0, 0, 0)
	await frames(10)
	var asleep := not roach.awake
	var said: Array = []
	var heard := func(text: String, kind: String) -> void:
		if kind == "broadcast":
			said.append(text)
	Game.toast.connect(heard)
	Broadcasts.tick(level, 100000.0)
	Broadcasts.tick(level, 100000.0)
	await frames(10)
	Game.toast.disconnect(heard)
	say(not said.is_empty() and str(said[0]).begins_with(Words.text("@rt.rewards.kicker")), "a Rewards broadcast comes (%s)" % (said[0] if not said.is_empty() else "none"))
	say(asleep and roach.awake, "  and its noise wakes a roach asleep 10 m off")
