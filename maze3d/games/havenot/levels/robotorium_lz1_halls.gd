extends SelfTestPart
## Landing Zone 1's halls, played by script (called by robotorium_lz1_test.gd):
##   The directory totem: its four panels lit with their pictures; its panel reads in the words file's words.
##   The Concourse C gate: held open; come near it, and the body on its threshold is dragged off into the dark, to
##     the far end, and stays there; the thing in the dark keeps to it and does not come out for the player.
##   Guest Services: OPEN CONCOURSE A FOR BUSINESS raises the A shutter, and the player walks into the bay behind it.
##   The Security Office: its monitors cycle (Concourse C's three frames every 2 s, the dark's every 0.4 s), the plan
##     of the plate on its wall; a camera chosen at the desk shows its still on the panel.


func run() -> void:
	await _totem()
	await _c_gate()
	await _a_shutter()
	await _security()


func w(key: String) -> String:
	return Words.text("@rt.lz1." + key)


func _choose(label: String) -> bool:
	if not Game.hud.in_panel():
		return false
	for it in Game.interaction.offered():
		if str(it[1]).begins_with(label):
			await Game.interaction.choose(it[0])
			await frames(2)
			return true
	return false


func _close() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	await frames(3)


func _totem() -> void:
	var t := thing("totem") as Prop
	var lit := ["head", "a", "b", "c"].filter(func(s: String) -> bool: return t.inst.get_node_or_null("Picture_" + s) != null)
	pl.global_position = t.global_position + t.global_transform.basis.z * 1.8
	t.use(pl)
	await frames(3)
	var read: bool = Game.hud.in_panel() and await _choose(w("totem.ask_b"))
	var spec := str(Game.interaction.spec)
	say(lit.size() == 4 and read and not spec.contains("@rt."),
		"the directory totem's four panels are lit with their pictures, and it reads in the words file's words")
	await _close()


func _c_gate() -> void:
	var gate := door(4, 9)
	var body := thing("dragged") as Prop
	var slorn := thing("c_thing") as Actor
	var from := body.global_position
	go(Vector2i(8, 9))
	look_at(level.center(Vector2i(4, 9)))
	await frames(5)
	go(Vector2i(7, 9))                               # come near: something reaches out
	await frames(600)
	var glide := body.get_node("Glide") as PropGlide
	var end := level.center(Vector2i(1, 9), body.global_position.y)
	say(gate != null and gate.held and Game.has_flag("rt_lz1_dragged") and glide.stopped
		and body.global_position.distance_to(end) < 0.6 and from.distance_to(end) > 14.0,
		"the C gate stands open: come near, and the body on its threshold is dragged off into the dark (%.1f m)" % from.distance_to(body.global_position))
	var c := level.cell_of(slorn.global_position)
	say(not slorn.dead and c.x <= 3 and not slorn.awake,
		"  the thing in the dark keeps to it, and does not come out for the player in the hall (at %s)" % c)


func _a_shutter() -> void:
	var sh := door(32, 9)
	var shut_before: bool = sh != null and sh.is_locked()
	await pick(thing("guest_terminal"), w("guest.open_a"))
	await frames(10)
	go(Vector2i(30, 9))
	look_at(level.center(Vector2i(35, 9)))
	await frames(3)
	Input.action_press("move_forward")
	await frames(150)
	Input.action_release("move_forward")
	var c := level.cell_of(pl.global_position)
	say(shut_before and Game.has_flag("rt_lz1_a_open") and not sh.is_locked() and c.x >= 33,
		"Guest Services' OPEN CONCOURSE A FOR BUSINESS raises the A shutter, and the player walks into its bay (%s)" % c)
	go(Vector2i(30, 9))
	await frames(3)


func _security() -> void:
	var m := thing("monitors") as Prop
	var cam1 := m.get_node_or_null("Cycle_cam1") as PropCycle
	var cam4 := m.get_node_or_null("Cycle_cam4") as PropCycle
	var a1 := cam1.shown if cam1 else -1
	var a4 := cam4.shown if cam4 else -1
	await frames(30)
	var b4 := cam4.shown if cam4 else -1
	await frames(120)
	say(cam1 != null and cam4 != null and cam1.textures.size() == 3 and cam4.textures.size() == 3 and cam1.shown != a1
		and b4 != a4 and m.inst.get_node_or_null("Picture_cam2") != null,
		"the Security Office's monitors cycle their cameras: Concourse C, and the dark, faster")
	var plan := thing("plan") as Prop
	say(plan.inst.get_node_or_null("Picture_map") != null, "  the plan of the plate hangs on its wall, lit")
	pl.global_position = m.global_position + m.global_transform.basis.z * 1.6
	m.use(pl)
	await frames(3)
	await _choose(w("security.cam_c"))
	await frames(3)
	say(Game.hud.in_panel() and Game.hud.panel_pictures().size() >= 1,
		"  a camera chosen at the desk shows its still on the panel")
	await _close()
