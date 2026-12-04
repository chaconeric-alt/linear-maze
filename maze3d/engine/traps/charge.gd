extends TrapKind
## The wall charge (the Carbon House, 4 Dec): a panel on one wall of its cell (the wall behind it, as its "face" looks
## out), a red lamp that blinks and ticks while it is armed. Anything it does not spare that comes within "near"
## (2.5 m) of it starts its fuse: a rising whine for "delay" seconds (1.2), then it goes up ("blast", 3.5 m; "damage",
## 45, explosive, less with distance) and is gone for good. Shot, or caught in another blast, it goes up at once; a charge
## its sector's defenses have switched off is dead metal and does nothing. With "door": the side ("n", "e", "s", "w") of
## the door in its cell it is wired to, it waits instead for that door to open with the player on that side (a rigged
## door), and goes off "delay" (0.3) after. Its "effects" run as it goes up. "model": a kit model for the panel.
class_name TrapCharge

const LAMP_Y := 1.25

var _panel: Node3D
var _lamp: MeshInstance3D
var _plate: StaticBody3D
var _armed := -1.0                # seconds left before it goes up; -1 while it waits
var _spent := false
var _door_open := false
var _at := Vector3.ZERO           # the panel's face, from the trap's middle


## What a shot or a blast finds: it sets the charge off.
class Plate extends StaticBody3D:
	var charge: TrapCharge

	func hurt(_amount: float, _info: Dictionary = {}) -> void:
		charge.go_off()

	## A blast reaches it though it is in the ray's way itself: charges set each other off.
	func open_to_blast() -> bool:
		return true


func build(kit_id: String) -> void:
	var dir := TrapCharge.facing(str(e.get("face", "s")))
	_at = -dir * (trap.level.C * 0.5 - 0.12) + Vector3(0, LAMP_Y, 0)
	var yaw := atan2(dir.x, dir.z)
	if str(e.get("model", "")) != "":
		_panel = LM.spawn_model(kit_id, str(e["model"]))
	if _panel == null:
		_panel = MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.55, 0.75, 0.14)
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.22, 0.22, 0.2)
		m.metallic = 0.6
		m.roughness = 0.5
		bm.material = m
		(_panel as MeshInstance3D).mesh = bm
	_panel.position = _at
	_panel.rotation.y = yaw
	trap.add_child(_panel)
	_lamp = MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.05
	sm.height = 0.1
	sm.material = Fx.glow_mat(Color(1.0, 0.08, 0.04), 4.0)
	_lamp.mesh = sm
	_lamp.position = _at + dir * 0.1 + Vector3(0, 0.25, 0)
	trap.add_child(_lamp)
	trap.light.light_color = Color(1.0, 0.1, 0.05)
	trap.light.omni_range = 2.5
	trap.light.position = _at + dir * 0.4
	_plate = Plate.new()
	_plate.charge = self
	_plate.collision_layer = 1
	_plate.collision_mask = 0
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(0.55, 0.75, 0.2)
	cs.shape = bx
	_plate.add_child(cs)
	_plate.position = _at
	_plate.rotation.y = yaw
	trap.add_child(_plate)
	_plate.add_to_group("breakable")


## The way a "face" looks: "s" is +Z, as a model's front.
static func facing(f: String) -> Vector3:
	match f:
		"n":
			return Vector3(0, 0, -1)
		"e":
			return Vector3(1, 0, 0)
		"w":
			return Vector3(-1, 0, 0)
	return Vector3(0, 0, 1)


func off() -> void:
	on = false
	_armed = -1.0
	_lamp.visible = false


## Gone up: nothing left to see or name.
func there() -> bool:
	return not _spent


func tick(dt: float, pl: Node3D, who: Array) -> void:
	if _spent:
		return
	var fast := _armed >= 0.0
	var blink := fmod(trap.t, 0.16 if fast else 1.2) < (0.08 if fast else 0.1)
	if blink and not _lamp.visible and trap.global_position.distance_to(pl.global_position) < 9.0:
		LM.sound("tick", trap.global_position + _at)
	_lamp.visible = blink
	trap.light.light_energy = 0.8 if blink else 0.0
	if _armed >= 0.0:
		_armed -= dt
		if _armed <= 0.0:
			go_off()
		return
	if e.has("door"):
		_watch_door(pl)
		return
	var face: Vector3 = trap.global_position + _at
	for v in who:
		var rel: Vector3 = v.global_position - face
		if Vector2(rel.x, rel.z).length() < float(e.get("near", 2.5)):
			_arm(float(e.get("delay", 1.2)))
			return


## A rigged door: it goes off when the door in its cell opens with the player on the wired side.
func _watch_door(pl: Node3D) -> void:
	var d: Door = trap.level.doors.get(trap.cell_pos) if trap.storey == 0 else trap.level.doors_up.get(Vector3i(trap.cell_pos.x, trap.cell_pos.y, trap.storey))
	if d == null:
		return
	var open := d.is_passable()
	if open and not _door_open and trap.hurts(pl):
		var side := TrapCharge.facing(str(e["door"]))
		if (pl.global_position - d.global_position).dot(side) > 0.0:
			_arm(float(e.get("delay", 0.3)))
	_door_open = open


func _arm(secs: float) -> void:
	_armed = secs
	on = true
	LM.sound("whine", trap.global_position + _at)


## Up it goes, now: once only (the level remembers it gone), unless its defenses are off.
func go_off() -> void:
	if _spent or not trap.enabled:
		return
	_spent = true
	var at: Vector3 = trap.global_position + _at
	trap.set_enabled(false)
	_panel.visible = false
	_plate.queue_free()
	Fx.explode(trap.level, at, float(e.get("blast", 3.5)), float(e.get("damage", 45.0)), Color(1.0, 0.55, 0.15), null,
		trap.hurts(Game.player), {"kind": "explosive"})
	Game.run_effects(e.get("effects", []), {})


func danger(_who: Node3D, rel: Vector3, sp: Vector2, room: float, _lead: float) -> bool:
	return not _spent and Vector2(rel.x - _at.x, rel.z - _at.z).length() < float(e.get("near", 2.5)) + room and sp.x < 2.5
