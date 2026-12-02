extends CanvasLayer
## PerfReadout - how fast the game is running, at the left edge of the screen: F4 shows and hides it. Frames a second and
## the time a frame takes (with the worst of the last second, since a stutter matters more than the average), what the
## graphics card was given to draw (draw calls, triangles, objects), how long the processor and the graphics card spent
## on the frame and how long the game's own scripts took, video memory and RAM, and which renderer and card are in
## use. The benchmark (Bench) writes its progress above the numbers and its summary in the middle of the screen.
class_name PerfReadout

const REFRESH := 0.25             # seconds between updates of the text: often enough to follow, slow enough to read

var note := ""                    # a line above the numbers (the benchmark's scene and the time left)
var _box: PanelContainer
var _text: Label
var _summary: PanelContainer
var _summary_text: Label
var _times: PackedFloat32Array = []   # the last second's frame times, in ms
var _wait := 0.0
var _measuring := false
var _probe: PerfProbe             # the game's scripts' time in a frame


func _init() -> void:
	name = "PerfReadout"
	layer = 120                   # over the HUD and its screens
	process_mode = Node.PROCESS_MODE_ALWAYS
	_box = _panel(Control.PRESET_CENTER_LEFT)     # clear of the objective (top left), the map (top right) and the bars
	_text = _label(_box, 14)
	_box.visible = false
	_summary = _panel(Control.PRESET_CENTER)
	_summary_text = _label(_summary, 16)
	_summary.visible = false
	_probe = PerfProbe.new()
	add_child(_probe)


func _panel(where: int) -> PanelContainer:
	var p := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.02, 0.03, 0.04, 0.82)
	sb.set_content_margin_all(10)
	p.add_theme_stylebox_override("panel", sb)
	p.set_anchors_and_offsets_preset(where, Control.PRESET_MODE_MINSIZE, 12)
	p.grow_horizontal = Control.GROW_DIRECTION_END if where == Control.PRESET_CENTER_LEFT else Control.GROW_DIRECTION_BOTH
	p.grow_vertical = Control.GROW_DIRECTION_BOTH
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(p)
	return p


func _label(p: PanelContainer, size: int) -> Label:
	var l := Label.new()
	var f := SystemFont.new()
	f.font_names = PackedStringArray(["IBM Plex Mono", "Consolas", "DejaVu Sans Mono", "monospace"])
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", Color(0.85, 0.95, 0.9))
	p.add_child(l)
	return l


func shown() -> bool:
	return _box.visible


## Show or hide the numbers (F4; the benchmark shows them while it runs).
func show_numbers(on: bool) -> void:
	_box.visible = on
	if on and not _measuring:     # the processor and graphics card times are only measured once asked for
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
		_measuring = true
	_probe.running(on)
	_times.clear()


## Text in the middle of the screen (the benchmark's results), or none ("").
func show_summary(text: String) -> void:
	_summary_text.text = text
	_summary.visible = text != ""


func _unhandled_key_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and ev.keycode == KEY_F4:
		show_numbers(not _box.visible)
		get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	if not _box.visible:
		return
	_times.append(dt * 1000.0)
	var total := 0.0
	for t in _times:
		total += t
	while _times.size() > 1 and total - _times[0] >= 1000.0:      # keep one second of frames
		total -= _times[0]
		_times.remove_at(0)
	_wait -= dt
	if _wait > 0.0:
		return
	_wait = REFRESH
	_text.text = _lines(total)


func _lines(total: float) -> String:
	var worst := 0.0
	for t in _times:
		worst = maxf(worst, t)
	var avg := total / maxf(1.0, _times.size())
	var s := sample()
	var out := PackedStringArray()
	if note != "":
		out.append(note)
	out.append("%3d fps · %.1f ms a frame (worst %.1f ms)" % [roundi(1000.0 / maxf(avg, 0.001)), avg, worst])
	out.append("draws %d · triangles %s · objects %d" % [s["draws"], millions(s["triangles"]), s["objects"]])
	out.append("drawing: graphics card %.1f ms, processor %.1f ms · game scripts %.1f ms" % [s["gpu_ms"], s["cpu_ms"], s["logic_ms"]])
	out.append("video memory %s (textures %s) · RAM %s" % [megabytes(s["video"]), megabytes(s["textures"]), megabytes(s["ram"])])
	out.append("%s · %s" % [PerfFacts.renderer(), RenderingServer.get_video_adapter_name()])
	return "\n".join(out)


## What the last frame cost, by the engine's own counters: draw calls, triangles and objects drawn; the processor's
## and the graphics card's time on drawing it (zero until measuring is on, and the card's where the driver cannot
## time it), the game's own scripts (PerfProbe), and the memory in use now, in bytes.
func sample() -> Dictionary:
	var rid := get_viewport().get_viewport_rid()
	return {
		"draws": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		"triangles": int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
		"objects": int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)),
		"cpu_ms": RenderingServer.viewport_get_measured_render_time_cpu(rid) + RenderingServer.get_frame_setup_time_cpu(),
		"gpu_ms": RenderingServer.viewport_get_measured_render_time_gpu(rid),
		"logic_ms": _probe.last_ms,
		"video": int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)),
		"textures": int(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)),
		"ram": int(Performance.get_monitor(Performance.MEMORY_STATIC)),
	}


static func millions(n: float) -> String:
	return "%.2f M" % (n / 1000000.0) if n >= 100000.0 else "%d" % int(n)


static func megabytes(b: float) -> String:
	return "%d MB" % roundi(b / 1048576.0)
