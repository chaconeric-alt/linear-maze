extends Node
## CommandLine - the switches for looking at things that act while the game runs, given on the command line (the
## rest are set once, in Main._debug_switches): --lights, --god, --at, --alert, --up, --yaw, --pitch, --nohud and
## --system (the level's systems switched as given) on the second frame, --use (a thing used on the fifth, to look at
## its panel), --screen (the pause, controls or inventory screen opened on the fifth) and --show (a travel show played
## over the level on the fifth, to look at it), --trace (what each actor is
## doing, as it changes), --shot (a screenshot, then quit; with --tour, one from each of several places in turn) and
## --frames (run that many frames, then quit). Main adds it only when there are switches and it is not the self-test.
class_name CommandLine

var main: Node                   # Main: its level, player and HUD
var args: Dictionary
var _frame := 0


func _init(m: Node, a: Dictionary) -> void:
	main = m
	args = a
	name = "CommandLine"
	if a.has("use") or a.has("screen"):
		process_mode = Node.PROCESS_MODE_ALWAYS      # a panel or a screen pauses the game; the screenshot is still to be taken


func _process(_dt: float) -> void:
	_frame += 1
	if _frame == 2:
		if args.has("lights"):                      # --lights: how many lights the level has, and the most the view could hold at once
			var ls: Array = []
			for n in main.level.get_children():
				if n is OmniLight3D:
					ls.append(n.global_position)
			var worst := 0
			for i in range(0, ls.size(), 7):
				var c := 0
				for q in ls:
					if q.distance_to(ls[i]) < 48.0:
						c += 1
				worst = maxi(worst, c)
			print("LIGHTS  %d omni lights in the level; up to %d within 48 m of one place (Forward+ holds %d in view)" % [ls.size(), worst, ProjectSettings.get_setting("rendering/limits/cluster_builder/max_clustered_elements")])
		if args.has("god"):
			main.player.max_hp = 99999
			main.player.hp = 99999
		if args.has("at"):
			var p: PackedStringArray = args["at"].split(",")
			main.player.position = main.level.center(Vector2i(int(p[0]), int(p[1])), 0.05) + Vector3(float(p[2]) if p.size() > 2 else 0.0, 0, float(p[3]) if p.size() > 3 else 0.0)
		if args.has("alert"):                       # --alert: everything knows where the player is from the start
			for a in main.level.actors:
				a.alert.call_deferred()
		if args.has("up"):                          # --up=1: start on that storey (for looking at balconies)
			main.player.position.y += float(args["up"]) * main.level.H
		if args.has("yaw"):
			main.player.rotation.y = deg_to_rad(float(args["yaw"]))
		if args.has("pitch"):
			main.player.pitch = deg_to_rad(float(args["pitch"]))
		if args.has("nohud"):
			main.hud.visible = false
		if args.has("system"):                      # --system=<name>:<state>,...: the level's systems so, as if switched
			for pair in str(args["system"]).split(","):
				var kv := pair.split(":")
				main.level.systems.set_state(kv[0], kv[1])
		if args.has("tour"):
			_stand(0)
	if args.has("trace") and args["trace"] != "events" and main.level:      # --trace: print whenever an actor changes what it is doing
		for a in main.level.actors:
			if is_instance_valid(a):
				var st: String = a.trace_text()
				if a.get_meta("trace", "") != st:
					a.set_meta("trace", st)
					print("[%.2fs] %s#%d %s at (%.1f %.1f %.1f) player hp=%d" % [Game.stats["time"], a.d.get("name", "?"), a.get_index(), st, a.position.x, a.position.y, a.position.z, main.player.hp])
				if args.get("trace", "") == a.d.get("name", "") and _frame % 300 == 0:      # --trace=Name: where that one is, every so often
					print("[%.1fs] %s at (%.1f %.1f %.1f)" % [Game.stats["time"], a.d.get("name", "?"), a.position.x, a.position.y, a.position.z])
	if _frame == 5 and args.has("use"):
		_use(str(args["use"]))
	if _frame == 5 and args.has("show"):            # --show=<transition>: that show over the level, as if travelling here
		TravelShow.play(main, str(args["show"]), main.level_id())
	if _frame == 5 and args.has("screen"):
		match str(args["screen"]):
			"pause": Game.hud.show_pause()
			"controls": Game.hud.show_controls()
			"inventory": Game.hud.show_inventory()
			"keyring": Game.hud.show_keyring()
	if args.has("tour") and args.has("shot") and _frame > 2 and _frame % int(args.get("frames", "40")) == 0:
		_tour_shot()
	elif args.has("shot") and not args.has("tour") and _frame == int(args.get("frames", "40")):
		var img := get_viewport().get_texture().get_image()
		img.save_png(args["shot"])
		print("shot saved ", args["shot"])
		get_tree().quit()
	elif not args.has("shot") and args.has("frames") and _frame >= int(args["frames"]):
		print("ran ", _frame, " frames; actors=", main.level.actors.size(), " hp=", main.player.hp)
		get_tree().quit()


## --tour=x,y,yaw[,pitch[,up[,dx,dz]]];...: with --shot=<file>.png, a screenshot from each place in turn
## (<file>_<n>.png, every --frames frames), then quit: one boot for many looks.
func _stand(i: int) -> void:
	var p: PackedStringArray = str(args["tour"]).split(";")[i].split(",")
	var off := Vector3(float(p[5]), 0, float(p[6])) if p.size() > 6 else Vector3.ZERO
	main.player.position = main.level.center(Vector2i(int(p[0]), int(p[1])), 0.05) + off
	main.player.position.y += (float(p[4]) if p.size() > 4 else 0.0) * main.level.H
	main.player.velocity = Vector3.ZERO
	main.player.rotation.y = deg_to_rad(float(p[2]))
	main.player.pitch = deg_to_rad(float(p[3])) if p.size() > 3 else 0.0


func _tour_shot() -> void:
	var steps: PackedStringArray = str(args["tour"]).split(";")
	var i: int = _frame / int(args.get("frames", "40")) - 1
	var file: String = str(args["shot"]).get_basename() + "_%d.png" % i
	get_viewport().get_texture().get_image().save_png(file)
	print("shot saved ", file)
	if i + 1 >= steps.size():
		get_tree().quit()
	else:
		_stand(i + 1)


## --use=<tag or model>[,<label>]: the player uses the first thing with that tag, or the nearest piece of furniture of
## that model (its panel opens), and chooses the option whose label starts so, if one is given.
func _use(what: String) -> void:
	var p := what.split(",", true, 1)
	var found: Array = main.level.things_by_tag.get(p[0], []).duplicate()
	if found.is_empty():
		var best := INF
		for c in main.level.get_children():
			if c is Prop and str((c as Prop).e.get("prop", "")) == p[0] and c.global_position.distance_to(main.player.global_position) < best:
				best = c.global_position.distance_to(main.player.global_position)
				found = [c]
	if found.is_empty() or not found[0].has_method("use"):
		print("nothing to use called ", p[0])
		return
	found[0].use(main.player)
	if p.size() < 2 or not Game.hud.in_panel():
		return
	if Game.hud.panel_module() != null:              # a module (the sector map): its buttons, by the actions' words
		Game.hud.panel_module().choose_label(p[1])
		return
	var opts: Array = Game.interaction.spec.get("options", [])
	for i in opts.size():
		if str(opts[i].get("label", "")).begins_with(p[1]):
			Game.interaction.choose(i)
			return


## Switches for testing and looking at things, from the command line (Main, as it starts; moved here 6 Dec). Game code asks Debug (engine/debug.gd), never
## the command line; the self-test sets its own.
static func switches(_args: Dictionary) -> void:
	# --repeatable[=seed]: the same run every time (see Debug.now_msec). The self-test is repeatable unless --realtime.
	if _args.has("repeatable") or (_args.has("selftest") and not _args.has("realtime")):
		var given: bool = _args.has("repeatable") and OS.get_cmdline_user_args().has("--repeatable=" + _args["repeatable"])
		CommandLine._repeatable(int(_args["repeatable"]) if given else 12345)
	else:
		Dice.base = randi()                          # a new run's own numbers, every time it starts
	if _args.has("selftest"):
		load("res://tests/selftest.gd").configure()
	Debug.hold_zoom = Debug.hold_zoom or _args.has("zoom")
	Debug.memory_profile = Debug.memory_profile or _args.has("noprofile")
	Debug.no_ao = _args.has("noao")
	Debug.ssil = _args.has("ssil")
	Debug.no_vfog = _args.has("novfog")
	Debug.think_always = _args.get("thinking", "") == "all"
	Debug.print_prompts = _args.has("prompts")
	Debug.trace_events = _args.get("trace", "") == "events"
	if Debug.memory_profile:
		Profile.keep_in_memory()


## Seeds the random numbers before anything draws one (the level is not loaded yet) and stops the clock reading real
## time. Physics still steps with real time unless Godot itself is started with --fixed-fps 60, and a script cannot
## see Godot's own arguments to check, so the log says it.
static func _repeatable(n: int) -> void:
	Debug.repeatable = true
	seed(n)
	Dice.base = n
	print("repeatable: seed %d, clock in physics frames (start Godot with --fixed-fps 60 for the same run every time)" % n)
