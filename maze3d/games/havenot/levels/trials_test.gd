extends SelfTestPart
## The Trials' own test (it runs instead of the standard parts): the Carbon House's hazards and hardy monsters. A room's
## threat: a roach in the Hot Room (Threat 3) is tougher than one in the Hall, and a hit there hurts the player more.
## Rubble that only an explosion breaks: a bullet does nothing, the drum against it blown open clears the way. A drum
## that goes off on its own when you stand by it. A wall charge a roach walks up to goes off and hurts it; one shot goes
## at once. A rigged door opened from its clean side does nothing; from its wired side it goes up. A gas mask takes no
## poison from a cloud. The take effect takes a fuel cell from the pack and its worth from the credits. The world's code,
## the same each time, in a terminal's words. A Snorg mends after 3 s unhurt and not for 10 s after a blast; an Alpha
## Soldier killed by a bullet gets up again with half its health, and dies for good to a blast.


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	pl.armor = 0.0
	await frames(20)
	await _threat()
	await _rubble()
	await _fizzer()
	await _charges()
	await _rigged()
	await _mask_and_take()
	await _code()
	await _mending()


func _kill(a: Node) -> void:
	if is_instance_valid(a) and a is Actor and not a.dead:
		a.hurt(a.hp * 10.0 + 10000.0, {"type": "explosive"})


func _threat() -> void:
	var a := level.spawn_thing({"actor": "roach", "at": [3, 2], "still": true}, Vector2i(3, 2)) as Actor
	var b := level.spawn_thing({"actor": "roach", "at": [13, 2], "still": true}, Vector2i(13, 2)) as Actor
	await frames(2)
	say(is_equal_approx(a.max_hp, 24.0) and is_equal_approx(b.max_hp, 24.0 * 1.8),
		"a room's threat: a roach in the Hall (Threat 1) has %d health, in the Hot Room (Threat 3) %d" % [roundi(a.max_hp), roundi(b.max_hp)])
	_kill(a)
	_kill(b)
	go(Vector2i(3, 2))
	await frames(5)
	var h0 := pl.hp
	pl.hurt(10.0, {"type": "physical"})
	var in_hall := h0 - pl.hp
	go(Vector2i(13, 2))
	await frames(5)
	h0 = pl.hp
	pl.hurt(10.0, {"type": "physical"})
	var in_hot := h0 - pl.hp
	say(in_hall > 0.0 and absf(in_hot / in_hall - 1.35) < 0.01, "  a hit of 10 takes %.1f in the Hall and %.1f in the Hot Room (x1.35)" % [in_hall, in_hot])


func _rubble() -> void:
	var r: Prop = thing("rubble") as Prop
	var gap := Vector2i(12, 5)
	var hp0 := r.hp
	r.hurt(500.0, {"type": "bullet", "by": pl})
	say(is_instance_valid(r) and is_equal_approx(r.hp, hp0) and level.is_blocked(gap),
		"rubble that only an explosion breaks: a bullet of 500 does nothing, and its cell stays blocked")
	var drum: Prop = thing("drum_by_rubble") as Prop
	drum.hurt(100.0, {"type": "bullet", "by": pl})
	await frames(10)
	say(not is_instance_valid(r) and not level.is_blocked(gap), "  the drum against it shot: the blast breaks it and the way to the Hot Room is open")


func _fizzer() -> void:
	var f: Prop = thing("fizzer") as Prop
	go(Vector2i(3, 6))
	var n := 0
	while is_instance_valid(f) and f.hp > 0.0 and n < 300:
		await frames(5)
		n += 5
	say(not is_instance_valid(f) or f.hp <= 0.0, "a drum that fizzes goes off on its own while you stand by it (after %.1f s)" % (n / 60.0))
	go(Vector2i(1, 6))
	await frames(10)


func _charges() -> void:
	var near: Trap = thing("charge_near") as Trap
	var roach := level.spawn_thing({"actor": "roach", "at": [9, 6], "still": true, "offset": [-3.0, 0, 0]}, Vector2i(9, 6)) as Actor
	var r0 := roach.hp
	var n := 0
	while near.job.there() and n < 240:
		await frames(5)
		n += 5
	say(not near.job.there() and (roach.dead or roach.hp < r0), "a wall charge: a roach that comes near sets it off %.1f s later, and it is hurt" % (n / 60.0))
	_kill(roach)
	var shot: Trap = thing("charge_shot") as Trap
	var plate: Node = null
	for c in shot.get_children():
		if c is StaticBody3D:
			plate = c
	plate.hurt(10.0, {"type": "bullet", "by": pl})
	await frames(2)
	say(not shot.job.there(), "  another, shot, goes up at once")


func _rigged() -> void:
	var rig: Trap = thing("rigged") as Trap
	go(Vector2i(14, 9))
	await frames(5)
	go(Vector2i(14, 8))
	await frames(90)
	var opened := door(14, 7).is_passable()
	say(opened and rig.job.there(), "a rigged door opened from its clean side does nothing (door open: %s)" % opened)
	go(Vector2i(16, 9))
	await frames(150)
	go(Vector2i(3, 6))
	await frames(10)
	var h0 := pl.hp
	go(Vector2i(14, 6))
	var n := 0
	while rig.job.there() and n < 240:
		await frames(5)
		n += 5
	await frames(5)
	say(not rig.job.there() and pl.hp < h0, "  from its wired side it goes up as it opens (%.1f s), and hurts (%d)" % [n / 60.0, roundi(h0 - pl.hp)])


func _mask_and_take() -> void:
	go(Vector2i(6, 2))
	await frames(5)
	var at := pl.global_position
	var h0 := pl.hp
	Cloud.make(level, at, {"time": 1.0, "damage": 8.0, "radius": 2.0})
	await frames(70)
	var bare := h0 - pl.hp
	pl.gear.append("gas_mask")
	h0 = pl.hp
	Cloud.make(level, at, {"time": 1.0, "damage": 8.0, "radius": 2.0})
	await frames(70)
	var masked := h0 - pl.hp
	pl.gear.erase("gas_mask")
	say(bare > 0.0 and masked == 0.0, "a gas mask worn takes no poison from a cloud (%.1f bare, %.1f masked)" % [bare, masked])
	Game.haul["fuel_cell"] = 1
	var c0 := Game.credits
	Game.run_effects([{"type": "take", "item": ["ch_alpha_cell", "fuel_cell"]}], {})
	say(int(Game.haul.get("fuel_cell", 0)) == 0 and Game.credits == c0 - 20, "the take effect takes a fuel cell from the pack, and its 20 cr")


func _code() -> void:
	var c1 := WorldCodes.of("standdown")
	var c2 := WorldCodes.of("standdown")
	var re := RegEx.create_from_string("^[A-Z]+ [1-9]-[1-9]-[1-9]$")
	var radio: Node = thing("radio")
	go(Vector2i(3, 3))
	await frames(3)
	radio.use(pl)
	await frames(3)
	var text := str(Game.interaction.spec.get("text", ""))
	var labels: Array = Game.interaction.offered().map(func(x: Array) -> String: return str(x[1]))
	Game.hud.close_panel()
	say(c1 == c2 and re.search(c1) != null and text.contains(c1) and str(labels).contains(c1),
		"the world's Stand Down code (a word and three digits), the same each time, in the radio's words and its option")


func _mending() -> void:
	go(Vector2i(1, 6))
	var s := level.spawn_thing({"actor": "ch_snorg", "at": [6, 2], "still": true}, Vector2i(6, 2)) as Actor
	await frames(2)
	s.hurt(60.0, {"type": "bullet", "by": pl})
	var h1 := s.hp
	await frames(120)
	var h2 := s.hp
	await frames(120)
	var h3 := s.hp
	say(is_equal_approx(h1, h2) and h3 > h2 + 5.0, "a Snorg mends once 3 s unhurt (%d, %d at 2 s, %d at 4 s)" % [roundi(h1), roundi(h2), roundi(h3)])
	s.hurt(20.0, {"type": "explosive"})
	var h4 := s.hp
	await frames(300)
	say(is_equal_approx(s.hp, h4), "  and not for 10 s after a blast (%d, %d 5 s on)" % [roundi(h4), roundi(s.hp)])
	_kill(s)
	var al := level.spawn_thing({"actor": "ch_alpha", "at": [6, 3], "still": true}, Vector2i(6, 3)) as Actor
	await frames(2)
	al.hurt(10000.0, {"type": "bullet", "by": pl})
	await frames(30)
	var down := not al.dead and al.mending.down
	await frames(180)
	say(down and not al.dead and not al.mending.down and is_equal_approx(al.hp, al.max_hp * 0.5),
		"an Alpha Soldier shot dead goes down, and 3 s later gets up with half its health (%d of %d)" % [roundi(al.hp), roundi(al.max_hp)])
	al.hurt(10000.0, {"type": "bullet", "by": pl})
	await frames(5)
	say(al.dead, "  shot dead a second time, it stays dead")
	var al2 := level.spawn_thing({"actor": "ch_alpha", "at": [7, 3], "still": true}, Vector2i(7, 3)) as Actor
	await frames(2)
	al2.hurt(10000.0, {"type": "fire"})
	await frames(5)
	say(al2.dead, "  another, burned, dies at once")
