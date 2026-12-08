extends SelfTestPart
## The Robotorium's Landing Zone 1 (Eric, 7 Dec: "build out landing zone 1!"), played by script. It runs instead of
## the standard parts, which are made for whole levels (a part stood on its lift would be carried off mid-check).
##   SVELTE first, while its line still waits (robotorium_lz1_more.gd): the booth, the line, the remake, the
##     mannequins, the High Fashion Monoids. Then its windows (robotorium_lz1_windows.gd): the displays that look
##     deep, their cards lined up from the promenade, the east one's mannequin in its case.
##   Its people (robotorium_lz1_people.gd): the turnstiles shut; a wrong answer sounds HUMAN ON PREMISES and wakes
##     the Break Room only; walked in on, the card players stand and talk, and Lost & Found's coolant sticks deal the
##     player in; a hand won pays the pot and lets the Staff Badge slip; the kiosk answered the cold way opens the
##     gates; the Greeter's card and free sample; its jingle for a human lets the Knife Fighters out.
##   Its halls (robotorium_lz1_halls.gd): the directory's panels; the C gate open on the dark, the dead dragged in,
##     the thing in there keeping to it; Guest Services raising the A shutter on its bay; the Security Office's
##     monitors cycling, the plan of the plate.
##   The standard movement part, in the atrium; the lift back down to the Ground Floor.


func replaces_standard() -> bool:
	return true


func run() -> void:
	await frames(20)
	await load("res://games/havenot/levels/robotorium_lz1_more.gd").new(runner).run()      # SVELTE and its Monoids
	await load("res://games/havenot/levels/robotorium_lz1_windows.gd").new(runner).run()   # ... and its windows
	await load("res://games/havenot/levels/robotorium_lz1_people.gd").new(runner).run()
	await load("res://games/havenot/levels/robotorium_lz1_halls.gd").new(runner).run()
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(14, 8))
	look_at(level.center(Vector2i(14, 12)))
	await frames(5)
	await runner.part("movement").run()
	await _down()


func _down() -> void:
	var shows: Array = []
	var seen := func(p: Dictionary) -> void: shows.append(p.get("show", ""))
	Events.on("travel.show", seen)
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(12, 16))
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
