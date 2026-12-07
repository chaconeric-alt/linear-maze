extends SelfTestPart
## The Robotorium's Landing Zone 1, a stub until it is built (Eric, 6 Dec: "Build a stub"). It runs instead of the
## standard parts, which are made for whole levels (a part stood on its lift would be carried off mid-check).
##   The placard reads in the words file's words, not its keys.
##   The turnstiles are chained across the hall, glass behind them: walking at them gets nobody past.
##   SVELTE, its line, its booth, its mannequins and the High Fashion Monoids (robotorium_lz1_more.gd).
##   The standard movement part, in the hall.
##   The lift back down: to the Ground Floor's Lobby 1, behind the "lift_down" show, at the floor's way in "lift".


func replaces_standard() -> bool:
	return true


func run() -> void:
	await frames(20)
	await _placard()
	await _turnstiles()
	await load("res://games/havenot/levels/robotorium_lz1_more.gd").new(runner).run()      # SVELTE and its Monoids
	pl.global_position = level.center(Vector2i(4, 4), 0.05)
	look_at(level.center(Vector2i(4, 6)))
	await frames(5)
	await runner.part("movement").run()
	await _down()


func _placard() -> void:
	var k := thing("placard")
	pl.global_position = k.global_position + Vector3(0, 0, 1.6)
	k.use(pl)
	await frames(5)
	var spec: Dictionary = Game.interaction.spec
	var words := str(spec.get("title", "")) + " " + str(spec.get("text", ""))
	say(Game.hud.in_panel() and str(spec.get("text", "")) != "" and not words.contains("@rt."),
		"the placard reads in the words file's words (%s)" % str(spec.get("title", "")).replace("\n", " "))
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	await frames(5)


func _turnstiles() -> void:
	pl.global_position = level.center(Vector2i(5, 4), 0.05)
	look_at(level.center(Vector2i(9, 4)))
	await frames(3)
	Input.action_press("move_forward")
	await frames(120)
	Input.action_release("move_forward")
	var c := level.cell_of(pl.global_position)
	say(c.x <= 6, "the turnstiles are chained across the hall: walking at them gets nobody past (stopped at %s)" % c)


func _down() -> void:
	var shows: Array = []
	var seen := func(p: Dictionary) -> void: shows.append(p.get("show", ""))
	Events.on("travel.show", seen)
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(2, 4))
	var n := 0
	while (main.level_id() != "robotorium_ground" or main.travelling()) and n < 900:
		await frames(1)
		n += 1
	await frames(3)
	Events.off("travel.show", seen)
	level = main.level                               # the runner's parts after this one look at the Ground Floor
	pl = main.player
	var at: Vector2i = main.level.cell_of(main.player.global_position) if main.level != null else Vector2i(-1, -1)
	say(main.level_id() == "robotorium_ground" and shows.has("lift_down") and at == Vector2i(2, 28),
		"the lift rides back down to the Ground Floor's Lobby 1 behind its show (%s, at %s)" % [str(shows), at])
