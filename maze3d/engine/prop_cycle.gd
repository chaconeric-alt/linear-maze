extends Node
## PropCycle - a place on a prop that shows its pictures in turn (a prop entry's "pictures" slot given a list:
## {"cam1": ["pictures/a.png", "pictures/b.png"]}, every 6 s, or {"cam1": {"files": [...], "every": 0.5, "from": 1}},
## starting at the list's "from"th): a security office's monitors cycling their cameras (Landing Zone 1). It swaps the
## texture of the quad PropScreen.picture made (a picture that lights itself goes dark with the prop's power as one
## alone does). SPEC.md 4.5.
class_name PropCycle

var quad: MeshInstance3D
var textures: Array = []
var every := 6.0
var shown := 0                     # which of them it shows now
var _t := 0.0


## Cycle the place `slot` of `prop` through `files` (an Array) or a {"files", "every", "from"}; null if none load.
static func attach(prop: Prop, slot: String, spec: Variant) -> PropCycle:
	var files: Array = spec if spec is Array else (spec as Dictionary).get("files", [])
	if files.is_empty():
		return null
	var q := PropScreen.picture(prop, slot, str(files[0]))
	if q == null:
		return null
	var c := PropCycle.new()
	c.name = "Cycle_" + slot
	c.quad = q
	for f in files:
		var path := str(f) if str(f).begins_with("res://") else str(LM.game.get("root", "res://")) + str(f)
		if ResourceLoader.exists(path):
			c.textures.append(load(path))
		else:
			push_warning("%s: no picture %s" % [prop.e.get("prop", "?"), path])
	if spec is Dictionary:
		c.every = maxf(0.1, float(spec.get("every", 6.0)))
		c.shown = int(spec.get("from", 0)) % maxi(1, c.textures.size())
	prop.add_child(c)
	c.show_now()
	return c


func show_now() -> void:
	if textures.is_empty() or not is_instance_valid(quad):
		return
	var m := quad.get_surface_override_material(0) as StandardMaterial3D
	if m:
		m.albedo_texture = textures[shown % textures.size()]


func _process(dt: float) -> void:
	_t += dt
	if _t < every or textures.size() < 2:
		return
	_t = 0.0
	shown = (shown + 1) % textures.size()
	show_now()
