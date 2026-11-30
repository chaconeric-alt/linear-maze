extends RefCounted
## PropPower - how a piece of furniture that runs on the level's power looks without it (the grandeur design's step 5:
## a stained-glass window lit from behind, a wall of screens, a machine that hums). Its model's "dark" materials go
## dark, its light goes out, its "hum" stops and what spins stops. LevelSystems tells it, through Prop.set_enabled,
## when the thing's entry `needs` power (SPEC 5.25); a thing that needs nothing is always on.
class_name PropPower

var prop: Node3D
var light: Light3D                # the model's own light, if it has one
var hum: AudioStreamPlayer3D      # its "hum" ({"sound", "db"}), a loop; none headless
var on := true
var _names: Array = []            # the materials that go dark
var _worn: Array = []             # [MeshInstance3D, surface, the material it wore] while dark
var _dark: StandardMaterial3D
var _model: Node3D


func _init(p: Node3D, model: Node3D, meta: Dictionary, l: Light3D) -> void:
	prop = p
	light = l
	_names = meta.get("dark", [])
	_dark = StandardMaterial3D.new()
	_dark.albedo_color = Color(0.03, 0.03, 0.035)
	_dark.roughness = 0.25
	_dark.metallic = 0.4
	if meta.get("hum") is Dictionary:             # (an older model's "hum": true only says it hums, and is not one)
		hum = LM.loop(str(meta["hum"].get("sound", "")), float(meta["hum"].get("db", -8.0)))
		if hum != null:
			p.add_child(hum)
			hum.play()
	_model = model


## Power on, or off: see the top of this file.
func set_on(v: bool) -> void:
	if v == on:
		return
	on = v
	if light != null:
		light.visible = v
	if hum != null:
		if v:
			hum.play()
		else:
			hum.stop()
	if v:
		for w in _worn:
			if is_instance_valid(w[0]):
				w[0].set_surface_override_material(w[1], w[2])
		_worn.clear()
	else:
		_go_dark(_model)


func _go_dark(n: Node) -> void:
	if n is MeshInstance3D and n.mesh != null:
		for s in n.mesh.get_surface_count():
			var m: Material = n.get_active_material(s)
			if m != null and _names.has(m.resource_name):
				_worn.append([n, s, n.get_surface_override_material(s)])
				n.set_surface_override_material(s, _dark)
	for c in n.get_children():
		_go_dark(c)


## Whether its dark materials are dark now (for the test: something it was told to darken was found and darkened).
func is_dark() -> bool:
	return not _worn.is_empty()
