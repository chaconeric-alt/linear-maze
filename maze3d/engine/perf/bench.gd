extends Node
## Bench - the benchmark: how fast the game runs on this computer, measured the same way every time. It plays the
## game's bench scenes in turn (game.json "bench": a level each, chosen to stand for the game's kinds of place: offices
## and corridors, a tall hall, machine halls, a crowded place, a fight), each for the same time: a few seconds to warm up
## (shaders are compiled as things are first drawn; that is counted apart), then a walk round every room (BenchTour), or
## for a fight the player standing still while every monster comes for them, turning slowly to watch. Every frame's
## time and counters go into a BenchStats; at the end a BenchReport is written, put on the clipboard and summed up on
## the screen. Vsync is off while it runs, so the numbers say how much the computer has to spare.
##
## It never touches the saved world: the run lives in memory only, as the self-test's does. From the title screen
## (Benchmark) the results stay up until a key is pressed, and the game then closes (the world in memory is not the
## saved one); from the command line (--bench) it quits as soon as the report is written; --bench=check is the test's
## short run, which hands what it measured to tests/bench_check.gd.
class_name Bench

const WARM := 3.0                # seconds of each scene not counted
const SECONDS := 30.0            # seconds counted in each, unless the game's bench says otherwise
const TURN := 10.0               # seconds for the player to turn once round, in a fight

var main: Node                   # Main: start_level, level, player, perf
var how := "title"               # "title", "check", or the command line
var scenes: Array = []           # the game's bench entries: {"level", "name", "fight"}
var done: Array = []             # BenchStats, one per scene played
var report := ""
var report_path := ""
var seconds := SECONDS
var warm := WARM
var _n := -1
var _stats: BenchStats
var _tour: BenchTour
var _t := 0.0
var _phase := ""                 # "warm", "run", "load" (between scenes), "done"
var _vsync := DisplayServer.VSYNC_ENABLED
var _max_fps := 0


## Start the benchmark (the title screen's button, --bench); null if the game has no bench scenes.
static func begin(m: Node, mode := "title") -> Bench:
	var bench: Dictionary = LM.game.get("bench", {})
	if bench.get("scenes", []).is_empty():
		push_warning("the game has no bench scenes (game.json \"bench\")")
		return null
	var b := Bench.new()
	b.name = "Bench"
	b.main = m
	b.how = mode
	b.scenes = bench["scenes"]
	b.seconds = float(bench.get("seconds", SECONDS))
	if mode == "check":
		b.seconds = 1.0
		b.warm = 0.2
	m.add_child(b)
	b._start()
	return b


func _start() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE        # Esc pauses the measuring with the game
	Debug.memory_profile = true
	Profile.keep_in_memory()                          # the saved world is never read or written by a benchmark
	_vsync = DisplayServer.window_get_vsync_mode()
	_max_fps = Engine.max_fps
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	main.perf.show_numbers(true)
	_next()


func _next() -> void:
	_n += 1
	if _n >= scenes.size():
		_finish()
		return
	var entry: Dictionary = scenes[_n]
	_stats = BenchStats.new(entry)
	_tour = null
	var t0 := Debug.now_msec()
	main.start_level(entry["level"])
	_stats.load_ms = Debug.now_msec() - t0
	if main.level == null or main.level_id() != entry["level"]:
		push_warning("bench: could not build %s" % entry["level"])
		call_deferred("_next")
		return
	var pl: Player = main.player
	pl.frozen = true                                 # the camera goes round; the player stays where they started, unhurt
	pl.max_hp = 99999.0
	pl.hp = 99999.0
	if entry.get("fight", false):
		for a in main.level.actors:
			if is_instance_valid(a) and not a.dead:
				a.alert("told", pl.global_position)
	else:
		_tour = BenchTour.new(main.level, pl.global_position, pl.cam.fov)
		for p in _tour.points:
			_stats.rooms += 1 if p[1] else 0
			_stats.cuts += 1 if p[2] else 0
	_t = 0.0
	_phase = "warm"


func _process(dt: float) -> void:
	if _phase != "warm" and _phase != "run":
		return
	if _phase == "warm":
		_stats.warm(dt)
	else:
		_stats.add(dt, main.perf.sample())
	_move(dt)
	_t += dt
	var left := (warm if _phase == "warm" else seconds) - _t
	main.perf.note = "BENCHMARK %d/%d · %s · %s %d s" % [_n + 1, scenes.size(), _stats.scene.get("name", ""), "warming up" if _phase == "warm" else "measuring", ceili(left)]
	if left > 0.0:
		return
	_t = 0.0
	if _phase == "warm":
		_phase = "run"
		return
	_phase = "load"
	_end_scene()
	call_deferred("_next")


## The camera's frame: the tour's walk, or in a fight the player turning slowly where they stand.
func _move(dt: float) -> void:
	var pl: Player = main.player
	if pl != null and is_instance_valid(pl):
		pl.hp = pl.max_hp
	if _tour != null:
		_tour.step(dt)
	elif pl != null and is_instance_valid(pl):
		pl.rotation.y += TAU * dt / TURN


func _end_scene() -> void:
	if _tour != null:
		_stats.travelled = _tour.travelled
		_stats.stops = _tour.stops
	for a in main.level.actors:
		if is_instance_valid(a) and not a.dead and a.aware.hunting():
			_stats.hunting += 1
	done.append(_stats)


func _finish() -> void:
	_phase = "done"
	DisplayServer.window_set_vsync_mode(_vsync)
	Engine.max_fps = _max_fps
	main.perf.note = ""
	var when: Array = BenchReport.stamps()
	var settings := PerfFacts.settings(get_viewport(), PerfFacts.environment_of(main.level))
	report = BenchReport.text(str(LM.game.get("title", "maze3d")), settings, done, when[0])
	report_path = BenchReport.save(report, BenchReport.csv(done), when[1])
	print(report)
	print("BENCH report written to %s (and the frames beside it, .csv)" % report_path)
	if how == "check":
		load("res://tests/bench_check.gd").new().run(self)
		return
	if how != "title":
		get_tree().quit()
		return
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	main.perf.show_summary(_summary())


## The results in a few lines, for the screen.
func _summary() -> String:
	var out := PackedStringArray(["BENCHMARK DONE", ""])
	for st in done:
		var s: Dictionary = (st as BenchStats).summary()
		out.append("%-44s %5.0f fps · 1%% low %4.0f · 99%% %5.1f ms" % [str(st.scene.get("name", "")).left(44), s["fps"], s["low1"], s["p99"]])
	out.append("")
	out.append("The full report is on the clipboard, and saved at")
	out.append(report_path if report_path != "" else "(it could not be saved)")
	out.append("")
	out.append("Press any key to close the game.")
	return "\n".join(out)


func _input(ev: InputEvent) -> void:
	if _phase == "done" and how == "title" and ev is InputEventKey and ev.pressed and not ev.echo:
		get_viewport().set_input_as_handled()
		get_tree().quit()
