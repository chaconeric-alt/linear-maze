extends SelfTestPart
## The Ground Floor's Phase 2 (its program spec, E10 to E17), played by script after the ways through (called by
## robotorium_ground_test.gd, which is near its budget):
##   The ring (E13): stepping into the Balance Engine's well costs 30 and throws the player out past the rail.
##   The roar (E14): a noise made in the Gyro Hall carries a quarter as far.
##   The crate (E15): it rides the belt, stops when BELT is thrown off at the clerk's switch (the floor remembers),
##     rides on when it is thrown on again, and its loop keeps out of the caved-in drop-off (Eric, 7 Dec).
##   The footfall (E16): the screen's number climbs while it is watched, and not otherwise.
##   The live water (E17): no plates drawn, and with SECURITY on it hurts.
##   The master valve: hauled shut, the steam stops and its wheel turns (Eric, 7 Dec: the lever it was never moved),
##     and the coolant status screen changes.
##   The signs: statuses on screens that follow the systems (Lift 1's), words made to last on plates or paint.
##   The kiosks (Eric, 7 Dec): the COD till in its brand; Volt Cola dark without LIGHTS, and selling for points.
##   The Wet Floor sign (E10): set down (G), the Scrubbers' routes keep out of its cell; taken up again with E.
##   The cookies (E11): thrown into a room of roaches, they go to them and feed, leaving the player alone, until eaten.
##   The rat (E12): something dropped near a rat is taken home to its nest; killed carrying another, it drops it.


func run() -> void:
	Game.calm = true                                 # the checks are of the things, not of fights with the player
	await _ring()
	_roar()
	await _crate()
	await _footfall()
	await _water()
	await _valve()
	await _signs()
	_approach()
	await _kiosks()
	await _wet_floor()
	await _cookies()
	await _rat()
	await _worm()
	Game.calm = false


func _tough() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp


# ---------------------------------------------------------------- the ring
func _ring() -> void:
	var ring := thing("ring")
	var mid: Vector3 = ring.global_position
	_tough()
	pl.armor = 0.0
	var hp0 := pl.hp
	pl.global_position = mid + Vector3(1.6, 0.05, 0.4)
	pl.velocity = Vector3.ZERO
	var one: float = float(ring.e.get("damage", 30.0)) * Game.take_scale() * Threat.here("damage", pl.global_position) * (1.0 - pl.natural_armor)
	await frames(45)
	var out := Vector2(pl.global_position.x - mid.x, pl.global_position.z - mid.z).length()
	say(absf(hp0 - pl.hp - one) < 1.0 and out > 2.2,
		"the Balance Engine's ring hits whoever steps into the well, once (%.0f of a hit of %.0f at this threat) and throws them out past the rail (%.1f m from its middle)" % [hp0 - pl.hp, one, out])
	_tough()


# ---------------------------------------------------------------- the roar
func _roar() -> void:
	var hall: Vector3 = level.center(Vector2i(19, 21), 0.5)
	var ring: Vector3 = level.center(Vector2i(15, 27), 0.5)
	say(is_equal_approx(level.ld.noise_damp(hall), 0.25) and is_equal_approx(level.ld.noise_damp(ring), 1.0),
		"a noise made in the Gyro Hall carries a quarter as far (%.2f; in the ring %.2f)" % [level.ld.noise_damp(hall), level.ld.noise_damp(ring)])


# ---------------------------------------------------------------- the crate on the belt
func _crate() -> void:
	var crate := thing("belt_crate")
	var a := crate.global_position
	await frames(60)
	var moved := crate.global_position.distance_to(a)
	await pick(thing("belt_switch"), w("belt.toggle"))
	Game.hud.begin_play()
	await frames(5)
	var b := crate.global_position
	await frames(60)
	var still := crate.global_position.distance_to(b)
	var off := str(level.systems.remember().get("gf_conveyor", ""))
	var belts_off: bool = level.belts.values().all(func(bt: Belt) -> bool: return not bt.running)
	await pick(thing("belt_switch"), w("belt.toggle"))
	Game.hud.begin_play()
	await frames(5)
	var c := crate.global_position
	await frames(60)
	var again := crate.global_position.distance_to(c)
	say(moved > 1.0 and moved < 2.6 and still < 0.01 and off == "off" and belts_off and again > 1.0,
		"the crate rides the belt (%.1f m in a second), stops with it at the clerk's switch (%.2f m since; BELT %s, every belt still), and rides on when it is thrown again (%.1f m)"
		% [moved, still, off, again])
	var rubble: Node3D = level.get_children().filter(func(n: Node) -> bool: return n is Prop and n.e.get("prop", "") == "rt_collapse")[0]
	var loop: Array = level.tags.get("belt_loop", [])
	var near := loop.filter(func(cl: Vector2i) -> bool: return absf(level.center(cl).x - rubble.global_position.x) < 3.0)
	say(loop.size() > 8 and near.is_empty() and level.belts.has(Vector3i(level.cell_of(rubble.global_position).x, 30, 0)),
		"the crate's loop (%d cells) keeps out of the caved-in drop-off (%d of them in it), and a feed belt comes out from under it" % [loop.size(), near.size()])


# ---------------------------------------------------------------- the footfall screen
func _footfall() -> void:
	var counts := level.find_children("*", "SignCount", true, false).filter(func(c: SignCount) -> bool: return float(c.cfg.get("per_sec", 0)) > 0.0)
	if counts.is_empty():                            # (the one that counts while watched: the overdue delivery counts days)
		say(false, "the footfall screen counts")
		return
	var sc: SignCount = counts[0]
	go(Vector2i(13, 25))
	look_at(sc.label.global_position)
	var v0 := sc.value()
	await frames(185)
	var v1 := sc.value()
	look_at(level.center(Vector2i(13, 30), 1.0))
	await frames(125)
	var v2 := sc.value()
	say(v1 - v0 >= 6 and v1 - v0 <= 12 and v2 == v1 and sc.label.text.contains(SignCount.grouped(v1)),
		"the footfall screen climbs while it is watched (%d to %d), not otherwise (%d), thousands marked (%s)" % [v0, v1, v2, sc.label.text.replace("\n", " ")])


# ---------------------------------------------------------------- the live water
func _water() -> void:
	var traps: Array = level.get_children().filter(func(n: Node) -> bool: return n is Trap and n.kind == "shock" and n.e.get("bare", false))
	var bare := traps.size() == 6 and traps.all(func(t: Trap) -> bool:
		return t.get_children().all(func(c: Node) -> bool: return c is Light3D))
	_tough()
	pl.armor = 0.0
	var hp0 := pl.hp
	go(Vector2i(24, 21))
	await frames(70)
	say(bare and level.systems.state["gf_security"] == "on" and hp0 - pl.hp >= 10.0,
		"the Server Hall's live water draws no plates (%d bare) and, with SECURITY on, hurts (%d)" % [traps.size(), hp0 - pl.hp])
	go(Vector2i(24, 18))
	_tough()


# ---------------------------------------------------------------- the master valve
func _valve() -> void:
	var valve := thing("valve")
	var wheel: Node3D = valve.find_child("wheel", true, false) if valve else null
	var rest: Quaternion = wheel.quaternion if wheel else Quaternion()
	go(Vector2i(26, 25))
	await frames(3)
	valve.use(pl)
	await frames(2)
	for it in Game.interaction.offered():
		if str(it[1]).begins_with(w("valve.shut")):
			await Game.interaction.choose(it[0])
	if Game.hud.in_panel():
		Game.hud.close_panel()
	await frames(200)                                # (it takes three seconds)
	var turned := rad_to_deg(rest.angle_to(wheel.quaternion)) if wheel else 0.0
	say(Game.has_flag("rt_steam_off") and turned > 90.0,
		"the Cooling Plant's master valve, hauled shut, stops the steam and its wheel turns (%.0f degrees on from where it stood)" % turned)
	var screen: Array = level.things_by_tag.get("coolant_sign", [])
	var now: String = (screen[0] as SignBoard).label.text if not screen.is_empty() else ""
	say(now.contains("NOMINAL"), "  and the coolant status screen says so (%s)" % now.replace("\n", " / "))


# ---------------------------------------------------------------- signs: statuses on screens, the rest made to last
func _signs() -> void:
	var boards: Array = level.get_children().filter(func(n: Node) -> bool: return n is SignBoard)
	var made: Array = boards.filter(func(b: SignBoard) -> bool: return b.e.has("plate") or b.e.get("painted", false))
	var lit := made.all(func(b: SignBoard) -> bool: return b.label.shaded)
	var glowing := boards.filter(func(b: SignBoard) -> bool: return not made.has(b)).all(func(b: SignBoard) -> bool: return not b.label.shaded)
	say(made.size() >= 12 and lit and glowing,
		"words made to last are on plates or painted, lit by the room (%d); the status screens glow (%d)" % [made.size(), boards.size() - made.size()])
	var lift: Array = boards.filter(func(b: SignBoard) -> bool: return b.words.contains("{sys:gf_lifts}"))
	var on: String = (lift[0] as SignBoard).label.text if not lift.is_empty() else ""
	level.systems.set_state("gf_lifts", "off")
	await frames(2)
	var off: String = (lift[0] as SignBoard).label.text if not lift.is_empty() else ""
	level.systems.set_state("gf_lifts", "on")
	await frames(2)
	say(on.contains(w("lifts.in_service")) and off.contains(w("lifts.out_of_service")) and (lift[0] as SignBoard).label.text == on,
		"Lift 1's status screen follows LIFTS: \"%s\", then \"%s\" with it off, and back" % [on.replace("\n", " "), off.replace("\n", " ")])



## The bunker's lift plays the Robotorium's own show on the way there, and every other place's the bunker's ride.
func _approach() -> void:
	var ride := "bunker_ride"                                  # (the bunker's "lift_show")
	var show := Installations.show_of(Installations.of_level("robotorium_ground"), ride)
	var other := Installations.show_of(Installations.of_level("carbon_house"), ride)
	var spec: Dictionary = LM.game.get("transitions", {}).get(show, {})
	var pic := str(LM.game.get("root", "res://")) + str(spec.get("picture", ""))
	var tex := load(pic) as Texture2D if ResourceLoader.exists(pic) else null
	say(show == "rt_approach" and other == ride and tex != null and tex.get_width() >= 1600 and Words.text(spec.get("title", "")) != "",
		"the bunker's lift shows the approach to the Robotorium (%s, %s, %dx%d); other places keep its ride (%s)"
		% [show, pic, tex.get_width() if tex else 0, tex.get_height() if tex else 0, other])

# ---------------------------------------------------------------- the kiosks
func _kiosks() -> void:
	var till := thing("cod") as Prop
	var volt := thing("volt") as Prop
	var shown := ["top", "base", "screen"].all(func(sl: String) -> bool: return _picture(till, sl) != null)
	say(till.e.get("prop", "") == "rt_mall_kiosk" and shown, "the COD till is a mall kiosk in its brand: its top bar, its advert and its screen show their pictures")
	level.systems.set_state("gf_lights", "off")
	await frames(2)
	var dark := _picture(volt, "screen").get_active_material(0).resource_name != PropScreen.LIT and volt.prompt().contains("[")
	level.systems.set_state("gf_lights", "on")
	await frames(2)
	var lit := _picture(volt, "screen").get_active_material(0).resource_name == PropScreen.LIT
	say(dark and lit, "Volt Cola's kiosk is dark and will not serve without LIGHTS, and lit with them")
	var had := Points.held()
	Points.add(12 - had, true)
	var cans := _loose("rt_volt_cola")
	await pick(volt, w("volt.cola"))
	var bought := _loose("rt_volt_cola") - cans
	var left := Points.held()
	var boxes := _loose("cookies")
	await pick(volt, w("volt.cookies"))
	say(bought == 1 and left == 2 and _loose("cookies") == boxes and Points.held() == 2,
		"its console sells a Volt Cola for 10 points (%d in its tray, %d points left) and no cookies for 15 with 2" % [bought, left])
	Game.hud.begin_play()
	Points.add(had - Points.held(), true)


func _picture(p: Prop, slot: String) -> MeshInstance3D:
	return p.inst.get_node_or_null("Picture_" + slot) as MeshInstance3D


func _loose(kind: String) -> int:
	return level.get_children().filter(func(n: Node) -> bool: return n is Pickup and not n.is_queued_for_deletion() and n.d.get("item", "") == kind).size()


# ---------------------------------------------------------------- the Wet Floor sign
func _wet_floor() -> void:
	var stack := thing("sign_stack")
	pl.global_position = stack.global_position + stack.global_transform.basis.z * 1.6
	stack.use(pl)
	await frames(30)
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	await take("rt_wet_floor_sign")
	var had := Carrying.carries(pl, "rt_wet_floor_sign")
	go(Vector2i(15, 14))                             # in the ring's north leg, looking east along it
	look_at(level.center(Vector2i(25, 14), 1.4))
	await frames(3)
	PlayerTools.use_last(pl)
	await frames(3)
	var placed: Array = level.things_by_tag.get("wet_floor", []).filter(func(n: Node) -> bool: return is_instance_valid(n) and not n.is_queued_for_deletion())
	var sign: Node3D = placed[0] if not placed.is_empty() else null
	var cell := level.cell_of(sign.global_position) if sign != null else Vector2i(-1, -1)
	say(had and sign != null and sign.d.get("placed", false) and (cell == Vector2i(15, 14) or cell == Vector2i(16, 14)),
		"a Wet Floor sign from the Depot's stack, set down (G) a metre in front of the player (%s)" % cell)
	if sign == null:
		say(false, "  the Scrubbers keep out of its cell (no sign)")
		return
	var a: Actor = level.spawn_thing({"actor": "rt_scrubber", "faction": "cleaners", "lounge": "none"}, Vector2i(19, 4))     # (one alive, wherever the others are)
	var from: Vector3 = level.center(Vector2i(11, 14), 0.1)
	var to: Vector3 = level.center(Vector2i(20, 14), 0.1)
	var plain := level.path(from, to)
	var theirs: PackedVector3Array = a.route(from, to)
	var through := func(p: PackedVector3Array) -> bool:
		return Array(p).any(func(q: Vector3) -> bool: return level.cell_of(q) == cell)
	say(through.call(plain) and not theirs.is_empty() and not through.call(theirs) and theirs.size() > plain.size(),
		"  the Scrubbers' routes keep out of its cell and go round the long way (%d steps, not %d)" % [theirs.size(), plain.size()])
	pl.global_position = sign.global_position + Vector3(0, 0, 1.3)
	look_at(sign.global_position + Vector3(0, 0.5, 0))
	await frames(3)
	var prompt: String = sign.prompt()
	sign.use(pl)
	await frames(3)
	say(prompt != "" and (not is_instance_valid(sign) or sign.is_queued_for_deletion()) and Carrying.carries(pl, "rt_wet_floor_sign"),
		"  taken up again with E (%s)" % prompt)


# ---------------------------------------------------------------- the cookies
func _cookies() -> void:
	var locker := thing("cookie_locker")
	pl.global_position = locker.global_position + locker.global_transform.basis.z * 1.6
	locker.use(pl)
	await frames(30)
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	await take("cookies")
	var had := Carrying.carries(pl, "cookies")
	var roaches: Array = []
	for c in [Vector2i(37, 28), Vector2i(37, 30)]:   # in Lobby 2, behind its shutter: nothing else comes
		roaches.append(level.spawn_thing({"actor": "roach", "faction": "monsters", "lounge": "none"}, c))
	await frames(10)
	_tough()
	var hp0 := pl.hp
	go(Vector2i(34, 29))
	look_at(level.center(Vector2i(37, 29), 0.3))
	var eaten := [false]
	var seen := func(_p: Dictionary) -> void: eaten[0] = true
	Events.on("bait.eaten", seen)
	PlayerTools.use(pl, "cookies")
	await frames(150)
	var bait: Array = get_tree().get_nodes_in_group("pickups").filter(func(n: Node) -> bool: return n.has_node("Bait"))
	var at: Vector3 = bait[0].global_position if not bait.is_empty() else Vector3.INF
	var feeding := roaches.filter(func(r: Node) -> bool: return is_instance_valid(r) and not r.dead and r.global_position.distance_to(at) < 1.8)
	say(had and not Carrying.carries(pl, "cookies") and feeding.size() == 2 and hp0 - pl.hp < 1.0,
		"cookies thrown into Lobby 2: both roaches go to them and feed, and leave the player alone (%d of 2 at them, %d taken)" % [feeding.size(), hp0 - pl.hp])
	var n := 0
	while not eaten[0] and n < 600:
		await frames(10)
		n += 10
	Events.off("bait.eaten", seen)
	say(eaten[0] and get_tree().get_nodes_in_group("pickups").filter(func(p: Node) -> bool: return p.has_node("Bait")).is_empty(),
		"  until they have eaten them (%.1f s more)" % (n / 60.0))
	for r in roaches:
		if is_instance_valid(r) and not r.dead:
			r.hurt(1.0e9, {"type": "test"})


# ---------------------------------------------------------------- the rat
func _rat() -> void:
	var nest := thing("rat_nest")
	var rat: Actor = level.spawn_thing({"actor": "rt_rat", "faction": "monsters", "lounge": "none"}, Vector2i(25, 9))
	await frames(10)
	var it: Node3D = level.spawn_thing({"item": "fuel_cell", "rest": true}, Vector2i(25, 10))
	go(Vector2i(19, 4))                              # out of the way, in Lobby 3
	var stolen := [false]
	var hoarded := [false]
	var how := ["", false]                           # the clip playing as it takes it; whether it rides on the head bone
	var took := func(p: Dictionary) -> void:
		stolen[0] = stolen[0] or str(p.get("item", "")) in ["fuel_cell", "rt_bolts"]
		if how[0] == "" and rat.anim != null:
			how[0] = str(rat.anim.current_animation)
			_in_jaws.call_deferred(rat, how)             # (it is put in its jaws just after the event)
	var left := func(p: Dictionary) -> void: hoarded[0] = hoarded[0] or str(p.get("item", "")) == "fuel_cell"
	Events.on("item.stolen", took)
	Events.on("item.hoarded", left)
	var n := 0
	while not hoarded[0] and n < 900:
		await frames(10)
		n += 10
	var by_nest := get_tree().get_nodes_in_group("pickups").filter(func(p: Node) -> bool:
		return is_instance_valid(p) and p.d.get("item", "") == "fuel_cell" and p.global_position.distance_to(nest.global_position) < 2.6)
	say(stolen[0] and hoarded[0] and not is_instance_valid(it) and not by_nest.is_empty(),
		"a fuel cell dropped near the Mall Rat: it takes it home to its nest in Dispatch and leaves it there (%.1f s)" % (n / 60.0))
	say(how[0] == "grab" and how[1] == true, "  it rears up on its hind legs to grab it (%s playing as it takes it) and carries it in its jaws (on its head: %s)" % [how[0], how[1]])
	var it2: Node3D = level.spawn_thing({"item": "rt_bolts", "rest": true}, Vector2i(23, 12))      # a cell from the nest
	stolen[0] = false
	n = 0
	while not stolen[0] and n < 300:
		await frames(1)
		n += 1
	var where := rat.global_position
	var held: bool = str(rat.steal.carrying.get("item", "")) == "rt_bolts"
	rat.hurt(1.0e9, {"type": "test"})
	await frames(5)
	var dropped := get_tree().get_nodes_in_group("pickups").filter(func(p: Node) -> bool:
		return is_instance_valid(p) and p.d.get("item", "") == "rt_bolts" and p.global_position.distance_to(where) < 1.5)
	Events.off("item.stolen", took)
	Events.off("item.hoarded", left)
	say(stolen[0] and held and not is_instance_valid(it2) and not dropped.is_empty(),
		"  killed carrying another, it drops it where it falls (took it: %s, carrying: %s, %d there)" % [stolen[0], held, dropped.size()])


## The Receipt Worm's clips, posed: rearing to strike lifts its head well up off the floor, and slithering swings it
## from side to side as the wave runs down its body.
func _worm() -> void:
	var worm: Actor = level.spawn_thing({"actor": "rt_worm", "faction": "monsters", "lounge": "none"}, Vector2i(23, 12))
	await frames(5)
	var sk := LM.find_type(worm.vis, "Skeleton3D") as Skeleton3D
	var at := func(clip: String, t: float) -> Vector3:     # where its head is, in its own frame (x: to its side, y: up)
		worm.anim.play(clip)
		worm.anim.seek(t, true)
		return worm.global_transform.affine_inverse() * (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("head")).origin)
	var low: float = at.call("walk", 0.0).y
	var high: float = at.call("attack", 0.35).y
	var sides: Array = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5].map(func(t: float) -> float: return at.call("walk", t).x)
	var swing: float = sides.max() - sides.min()
	worm.queue_free()
	say(high - low > 0.2, "the Receipt Worm rears up to strike (its head %.2f m up, %.2f m as it slithers)" % [high, low])
	say(swing > 0.04, "  and slithers like a snake, its head swinging %.2f m from side to side" % swing)


## Does what the rat carries ride on its head bone? (Set into how[1], after the steal has put it there.)
func _in_jaws(rat: Actor, how: Array) -> void:
	var sk := LM.find_type(rat.vis, "Skeleton3D") as Skeleton3D
	how[1] = sk != null and sk.get_children().any(func(c: Node) -> bool:
		return c is BoneAttachment3D and (c as BoneAttachment3D).bone_name == "head" and c.get_child_count() > 0)


## The words of a key in the words file, as the game shows them.
func w(key: String) -> String:
	return Words.text("@rt.ground." + key)

