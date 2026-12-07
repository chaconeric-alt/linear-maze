extends CanvasLayer
## TravelShow - what plays while the next level is made (Eric, 6 Dec: "movement between maps should show some kind of
## animation with loading behind it ... a moving window would work"). The game's "transitions" are named shows:
##   {"lift_ride": {"car": "rt_lift_car_inclined", "kit": "robotorium", "eye": [0, 1.6, 0.6], "look": [0, 1.4, -2],
##                  "window": {"strip": "pictures/rt_edge_strip.png", "speed": [0.0, -0.08], "at": [0, 1.5, -1.2],
##                             "size": [2.4, 1.6], "glimpse": {"from": 0.45, "to": 0.6, "picture": "pictures/x.png"}},
##                  "voice": "rt_lift_voice", "lines": [[0.5, "Welcome aboard Lift 1."]], "min": 6, "first": 12},
##    "default": {"picture": "", "min": 2}}
## With a "car" it is a small scene of its own (a SubViewport): the car's model, a camera at eye height in it, and a
## window quad whose picture strip scrolls past (window_strip.gdshader), the glimpse mixed over the stretch it names. With
## none, a picture of the place drifts across the screen under the place's name (the default; "dim" 0.75 of its
## brightness, so the words read over it). Its lines come up as
## subtitles at their times; it fades in and out. It runs at least "min" seconds ("first" on the world's first time,
## kept in the world's "shown") and
## until the level is built; once built, any key ends it. Main.travel and the bunker's lift (its "lift_show") play
## one, the level is built in stages behind it (Level.build_staged), and the world waits, paused, until it is over.
## Debug.quick_shows (the self-test) ends it as soon as the level is built. SPEC.md 5.30.
class_name TravelShow

signal finished

var spec: Dictionary = {}
var title := ""
var t := 0.0                       # seconds it has run
var built := false                 # the level behind it is ready
var least := 0.0                   # it runs at least this long
var _window: ShaderMaterial
var _picture: TextureRect
var _subtitle: Label
var _black: ColorRect
var _said := 0
var _ending := false


## Start the show named `id` (the game's "transitions"; "default" if there is no such show) over `main`, on the way to
## `to` (a level id: its place's name is shown).
static func play(main: Node, id: String, to: String) -> TravelShow:
	var all: Dictionary = LM.game.get("transitions", {})
	var ts := TravelShow.new()
	ts.spec = all.get(id, all.get("default", {}))
	var inst := Installations.of_level(to.get_slice("@", 0))
	ts.title = Installations.name_of(inst) if inst != "" else str(LM.levels.get(to.get_slice("@", 0), {}).get("name", ""))
	var shown: Dictionary = State.world().get_or_add("shown", {})      # the shows this world has seen
	var key := id if all.has(id) else "default"
	ts.least = float(ts.spec.get("first", ts.spec.get("min", 2.0)) if not shown.has(key) else ts.spec.get("min", 2.0))
	shown[key] = true
	ts.layer = 60
	ts.process_mode = Node.PROCESS_MODE_ALWAYS
	main.add_child(ts)
	ts.build()
	Events.emit("travel.show", {"show": id if all.has(id) else "default", "to": to})
	return ts


## Carry the expedition to `target` behind the show `show` (Main): the show up, the old level gone, the next one built
## in stages behind it (Level.build_staged), the world paused and the HUD hidden until the show is over. False, and
## no show left up, if no level could be made.
static func carry(main: Node, target: String, show: String) -> bool:
	var ts := TravelShow.play(main, show, target)
	main.get_tree().paused = true
	var hud_was: bool = main.hud.visible
	main.hud.visible = false                         # nothing of the HUD over the show, nor drawn from the level going
	await main.get_tree().process_frame             # the show's first frame is up before the old level goes
	var data: Dictionary = main.begin_load(target, {})
	if data.is_empty():
		ts.queue_free()
		main.hud.visible = hud_was
		return false
	await main.level.build_staged(data, {} if data.get("home", false) else State.memory())
	main.end_load(data, {})
	ts.ready_to_end()
	await ts.finished
	main.hud.visible = hud_was
	return true


func build() -> void:
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	var back := ColorRect.new()
	back.color = Color(0.02, 0.02, 0.03)
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(back)
	if spec.has("car"):
		root.add_child(_car_view())
	else:
		_picture = TextureRect.new()
		_picture.texture = _texture(str(spec.get("picture", "")))
		_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_picture.set_anchors_preset(Control.PRESET_FULL_RECT)
		_picture.modulate = Color.WHITE.darkened(1.0 - float(spec.get("dim", 0.75)))     # (under the words)
		root.add_child(_picture)
	var name_l := Label.new()
	name_l.text = Words.text(spec.get("title", title)).to_upper()
	name_l.add_theme_font_size_override("font_size", 40)
	name_l.set_anchors_preset(Control.PRESET_CENTER_TOP)
	name_l.position = Vector2(-400, 60)
	name_l.custom_minimum_size = Vector2(800, 0)
	name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	root.add_child(name_l)
	_subtitle = Label.new()
	_subtitle.add_theme_font_size_override("font_size", 24)
	_subtitle.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_subtitle.position = Vector2(-500, -110)
	_subtitle.custom_minimum_size = Vector2(1000, 0)
	_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_subtitle)
	_black = ColorRect.new()
	_black.color = Color.BLACK
	_black.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(_black)
	_black.create_tween().tween_property(_black, "color:a", 0.0, 0.5)
	LM.sound(str(spec.get("voice", "")))


## The car's scene: its model, the camera in it, the window going by.
func _car_view() -> Control:
	var box := SubViewportContainer.new()
	box.stretch = true
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.process_mode = Node.PROCESS_MODE_ALWAYS
	box.add_child(vp)
	var path := LM.model_path(str(spec.get("kit", "")), str(spec["car"]))
	if path != "":
		var car := LM.spawn_scene(path, str(spec.get("kit", "")))
		if car != null:
			vp.add_child(car)
	var w: Dictionary = spec.get("window", {})
	var quad := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = TravelShow._v2(w.get("size"), Vector2(2.0, 1.4))
	quad.mesh = qm
	_window = ShaderMaterial.new()
	_window.shader = load("res://engine/shaders/window_strip.gdshader")
	_window.set_shader_parameter("strip", _texture(str(w.get("strip", ""))))
	_window.set_shader_parameter("glimpse", _texture(str(w.get("glimpse", {}).get("picture", ""))))
	quad.material_override = _window
	quad.position = LM.vec(w.get("at"), Vector3(0, 1.5, -1.2))
	quad.rotation.y = deg_to_rad(float(w.get("yaw", 0.0)))
	vp.add_child(quad)
	var cam := Camera3D.new()
	cam.position = LM.vec(spec.get("eye"), Vector3(0, 1.6, 0.6))
	vp.add_child(cam)
	cam.look_at_from_position(cam.position, LM.vec(spec.get("look"), Vector3(0, 1.4, -2.0)))
	var sun := OmniLight3D.new()
	sun.position = cam.position + Vector3(0, 0.6, 0)
	sun.omni_range = 6.0
	sun.light_energy = 0.8
	vp.add_child(sun)
	return box


static func _v2(v: Variant, fallback: Vector2) -> Vector2:
	return Vector2(float(v[0]), float(v[1])) if v is Array and (v as Array).size() >= 2 else fallback


func _texture(path: String) -> Texture2D:
	if path == "":
		return null
	var full: String = path if path.begins_with("res://") else str(LM.game.get("root", "res://")) + path
	return load(full) as Texture2D if ResourceLoader.exists(full) else null


func _process(dt: float) -> void:
	t += dt
	var length := maxf(least, 0.001)
	if _window != null:
		var w: Dictionary = spec.get("window", {})
		_window.set_shader_parameter("offset", TravelShow._v2(w.get("speed"), Vector2(0, -0.08)) * t)
		var g: Dictionary = w.get("glimpse", {})
		var k := t / length
		var from := float(g.get("from", 2.0))
		var to := float(g.get("to", 2.0))
		_window.set_shader_parameter("glimpse_mix", sin(clampf((k - from) / maxf(to - from, 0.01), 0.0, 1.0) * PI) if not g.is_empty() else 0.0)
	if _picture != null:                             # the place drifts by
		_picture.scale = Vector2.ONE * (1.08 + 0.04 * t / length)
		_picture.position = Vector2(-30.0 * t / length, -12.0 * t / length)
	var lines: Array = spec.get("lines", [])
	while _said < lines.size() and t >= float(lines[_said][0]):
		_subtitle.text = Words.text(lines[_said][1])
		_said += 1
	if built and not _ending and (t >= least or Debug.quick_shows):
		end()


## The level behind it is ready: it may end (at once, past its least time; else when that has run).
func ready_to_end() -> void:
	built = true


func _unhandled_input(ev: InputEvent) -> void:
	if built and not _ending and (ev is InputEventKey or ev is InputEventMouseButton) and ev.is_pressed():
		end()


## Fade out and go; `finished` is emitted as the fade begins, so the world can start under it.
func end() -> void:
	if _ending:
		return
	_ending = true
	finished.emit()
	var tw := _black.create_tween()
	tw.tween_property(_black, "color:a", 1.0, 0.0 if Debug.quick_shows else 0.25)
	tw.tween_property(get_child(0), "modulate:a", 0.0, 0.0 if Debug.quick_shows else 0.4)
	tw.tween_callback(queue_free)
