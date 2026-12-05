extends SelfTestPart
## Menus: the title, pause, inventory, controls and end screens and a panel with many options, shown on the shortest
## screen the game has. Then the Controls screen names every action's key, and M turns the sound off and on.
## Each must sit inside the window, and every button must be reachable: on screen as it is, or scrolled to (HudFit). A
## menu that runs off the bottom of the window with no way to scroll fails here.
##
## The HUD is drawn on a canvas at least 1600 x 900 that is scaled to the window (project settings: stretch mode
## canvas_items, aspect expand), so a 16:9 window gives the least room: 1600 x 900 whatever its size in pixels.

const SMALL := Vector2i(1280, 720)
const OPTIONS := 24          # a panel with more options than the small window can show at once


func run() -> void:
	var win: Window = get_tree().root
	var was := win.size
	win.size = SMALL
	await frames(2)
	var hud: Hud = Game.hud
	var many: Array = []
	for i in OPTIONS:
		many.append({"label": "Option %d" % (i + 1), "do": func(): pass})
	for what in ["title", "pause", "inventory", "controls", "end", "panel"]:
		match what:
			"title":
				hud.show_title()
			"pause":
				hud.show_pause()
			"inventory":
				hud.show_inventory()
			"controls":
				hud.show_controls()
			"end":
				hud.show_end({"title": "Out", "text": "How it went."})
			"panel":
				hud.begin_play()
				hud.repanel(null, {"kicker": "Test", "title": "Many options", "text": "A panel with more options than fit.", "options": many})
		await frames(3)
		await _check(hud.menu_fit(), what, win)
		if what == "panel":
			hud.close_panel()
	await _keys_and_sound(hud)
	hud.begin_play()
	win.size = was
	await frames(2)


## The Controls screen names the keys of every action the game defines (easy mode's only when it is on); M, pressed,
## turns the sound off in play and on again from the pause screen, whose Sound button says which.
func _keys_and_sound(hud: Hud) -> void:
	hud.show_controls()
	await frames(2)
	var text := " ".join(_texts(hud.menu_fit().scroll, []))
	var missing: Array = []
	for a in MainKeys.KEYS:
		for k in MainKeys.names(a):
			var word := RegEx.create_from_string("\\b%s\\b" % k)
			if (a != "image_prompt" or Game.easy) and word.search(text) == null and not missing.has(a):
				missing.append(a)
	say(missing.is_empty(), "the Controls screen names the keys of every action%s" % ("" if missing.is_empty() else ": not %s" % [missing]))
	var was := Game.muted
	hud.begin_play()
	await _press(KEY_M)
	var off := Game.muted != was and AudioServer.is_bus_mute(0) == Game.muted
	hud.show_pause()
	await _press(KEY_M)
	var says: Array = []
	_buttons(hud.menu_fit().scroll.get_child(0), says)
	says = says.filter(func(b: Button) -> bool: return b.text.begins_with("Sound:"))
	say(off and Game.muted == was and AudioServer.is_bus_mute(0) == was and says.size() == 1
		and says[0].text.begins_with("Sound: off" if was else "Sound: on"),
		"M turns the sound off in play and on again from the pause screen, and its Sound button says which")
	Game.set_muted(was)


func _press(key: Key) -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = key
		ev.physical_keycode = key
		ev.pressed = down
		Input.parse_input_event(ev)
		await frames(2)


func _texts(n: Node, into: Array) -> Array:
	if n is Label:
		into.append(n.text)
	for c in n.get_children():
		_texts(c, into)
	return into


## Is the frame inside the window, and can every button in it be brought into view?
func _check(fit: HudFit, what: String, win: Window) -> void:
	if fit == null:
		say(false, "the %s menu shows on a 16:9 window (nothing showing)" % what)
		return
	var view := fit.get_viewport_rect()
	var inside := view.grow(0.5).encloses(fit.scroll.get_global_rect())
	var buttons: Array = []
	_buttons(fit.scroll.get_child(0), buttons)
	var lost := 0
	for b in buttons:
		fit.scroll.ensure_control_visible(b)
		await frames(1)
		if not fit.scroll.get_global_rect().grow(1.0).encloses(b.get_global_rect()):
			lost += 1
	fit.to_top()
	say(inside and lost == 0 and not buttons.is_empty(), "the %s menu fits a 16:9 window (%dx%d; %d buttons, %s%s)" % [what, view.size.x, view.size.y, buttons.size(),
		"all on screen" if fit.fits() else "scrolls to every one", "" if lost == 0 else "; %d out of reach" % lost])


func _buttons(n: Node, into: Array) -> void:
	for c in n.get_children():
		if c is Button and c.is_visible_in_tree():
			into.append(c)
		_buttons(c, into)
