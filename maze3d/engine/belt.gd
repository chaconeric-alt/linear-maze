extends Node3D
## Belt - a conveyor belt across a cell (the Artilect Asylum's processing line, where the player is the package):
## {"belt": "E", "at": [x, y], "speed": 1.8, "model": a kit model for its frame, "off": a flag}. It carries the player
## standing on it the way it runs ("E", "W", "N", "S") at `speed` metres a second on top of their own walking, so they
## can walk against it; its surface is seen to move. A "disable" effect on its tag, or its flag, stops it, and the
## level's memory keeps it stopped.
class_name Belt

const DIRS := {"E": Vector3(1, 0, 0), "W": Vector3(-1, 0, 0), "N": Vector3(0, 0, -1), "S": Vector3(0, 0, 1)}

var level: Level
var push := Vector3.ZERO          # what it adds to the velocity of whoever stands on it, running
var running := true
var _mat: ShaderMaterial
var _speed := 1.8


func setup(lv: Level, e: Dictionary, p: Vector2i, storey: int, kit_id: String) -> void:
	level = lv
	var dir: Vector3 = DIRS.get(str(e["belt"]), Vector3.RIGHT)
	_speed = float(e.get("speed", 1.8))
	push = dir * _speed
	rotation.y = -atan2(dir.z, dir.x)             # its own +x runs the way the belt does
	if e.has("model"):
		add_child(LM.spawn_model(kit_id, str(e["model"])))
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(lv.C - 0.05, 0.05, lv.C - 0.7)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://engine/shaders/belt.gdshader")
	_mat.set_shader_parameter("speed", _speed)
	bm.material = _mat
	mi.mesh = bm
	mi.position.y = 0.03
	add_child(mi)
	lv.belts[Vector3i(p.x, p.y, storey)] = self
	var offs: Array = e["off"] if e.get("off") is Array else ([e["off"]] if e.has("off") else [])
	for f in offs:
		if Game.has_flag(f):
			set_enabled(false)
	Game.flag_set.connect(func(n): if offs.has(n): set_enabled(false))


## Started or stopped by the story (an "enable" or "disable" effect, its flag, the level's memory).
func set_enabled(on: bool) -> void:
	running = on
	_mat.set_shader_parameter("speed", _speed if on else 0.0)


func remember() -> Dictionary:
	return {} if running else {"off": true}


func recall(r: Dictionary) -> void:
	if r.get("off", false):
		set_enabled(false)
