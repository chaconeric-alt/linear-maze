extends SelfTestPart
## Panel modules (the "Rich panel UI" spec; PanelMapBoard, the sector map): a map board made here over the level's
## first storey, with a row whose actions set a flag and sound nothing, opens with the world running (not paused, the
## player held), draws the storey, takes its row's action through the option gates (the flag is set, the row's state
## reads again at once), greys a cooling action with its seconds and lets it go after, zooms its map without moving
## the rows' buttons, and closes with Esc. With "hurt": "stay" it stays up through a monster's hit (the level goes on
## around the test); without it, a hit closes it.

const FLAG := "selftest_board"


func run() -> void:
	var hud: Hud = Game.hud
	hud.begin_play()
	var spec := {"kicker": "Test", "title": "A map board", "panel": "map_board", "world": "runs", "size": "wide", "hurt": "stay",
		"map": {"storey": 0, "layers": [{"show": "traps", "symbol": "device", "label": "device"},
			{"show": "actors", "symbol": "monster", "label": "anything"}]},
		"rows": [{"label": "AREA 1", "name": "1", "system": "", "actions": [
			{"id": "a1.mark", "button": "Mark", "label": "Area 1: mark it", "effects": [{"type": "flag", "name": FLAG}],
				"result": "Marked.", "cooldown": 2}]}],
		"options": [{"label": "A plain option", "result": "Plain."}]}
	hud.repanel(null, spec)
	await frames(3)
	var m: PanelModule = hud.panel_module()
	var held: bool = Game.player.frozen
	say(m is PanelMapBoard and not get_tree().paused and held, "a map board opens with the world running behind it, the player held (%s)" % [
		"open" if m != null else "not open"])
	if m == null:
		hud.close_panel()
		return
	var fit_before := (m.find_child("a1_mark", true, false) as Control).get_global_rect()
	m.press("zoom_in")
	m.press("zoom_in")
	await frames(2)
	var fit_after := (m.find_child("a1_mark", true, false) as Control).get_global_rect()
	say(fit_before == fit_after and m.shows("message") == "", "zooming the map leaves the rows' buttons where they were")
	var pressed := m.press("a1.mark")
	await frames(2)
	var cooling := m.shows("a1.mark")
	var greyed := not m.press("a1.mark")
	say(pressed and Game.has_flag(FLAG) and m.shows("message") == "Marked." and cooling.begins_with("Mark  ") and greyed,
		"a row's action runs through the gates (its flag set, its answer shown) and then cools down (%s)" % cooling)
	await frames(int(2.2 * Engine.physics_ticks_per_second))
	say(hud.in_panel() and m.shows("a1.mark") == "Mark" and m.press("a1.mark"), "after its cooldown the action can be run again")
	await frames(2)
	say(hud.in_panel() and m.choose_label("A plain") and m.shows("message") == "Plain.", "the panel's plain options are buttons under the rows")
	await frames(2)
	hud.close_panel()
	var closing := spec.duplicate()
	closing.erase("hurt")
	hud.repanel(null, closing)
	await frames(2)
	Game.player.hurt(1.0)
	await frames(2)
	var shut: bool = not hud.in_panel() and not Game.player.frozen and not get_tree().paused
	Game.player.hp = Game.player.max_hp
	say(shut, "a hit on the player closes a panel the world runs behind, and lets the player go")
	hud.repanel(null, spec)
	await frames(2)
	await _press_esc()
	say(not hud.in_panel() and not Game.player.frozen, "Esc closes the map board")
	hud.begin_play()


func _press_esc() -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = KEY_ESCAPE
		ev.physical_keycode = KEY_ESCAPE
		ev.pressed = down
		Input.parse_input_event(ev)
		await frames(2)
