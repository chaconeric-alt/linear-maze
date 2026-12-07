extends Node3D
## Toss - something the player throws, in the air: its model flies in an arc from the hand to where it will land (a
## metre and a half over the straight line at the top), turning over, and becomes a pickup lying there. A bait lures
## as it lands (Bait). PlayerTools.throw starts one. SPEC.md 5.17.
class_name Toss

const SPEED := 9.0                 # metres a second along the ground
const RISE := 1.5                  # metres over the straight line at the top of the arc

var level: Level
var item := ""
var _from := Vector3.ZERO
var _to := Vector3.ZERO
var _t := 0.0
var _len := 0.5


static func launch(lv: Level, item_id: String, from: Vector3, to: Vector3) -> Toss:
	var t := Toss.new()
	t.level = lv
	t.item = item_id
	t._from = from
	t._to = to
	t._len = clampf(Vector2(to.x - from.x, to.z - from.z).length() / SPEED, 0.25, 1.0)
	lv.add_child(t)
	var d: Dictionary = LM.get_def("items", item_id)
	var m := LM.spawn_model(str(d.get("kit", lv.kit_id)), str(d.get("model", "item_chips")))
	m.scale = Vector3.ONE * float(d.get("scale", 1.6)) * 0.72
	t.add_child(m)
	t.global_position = from
	return t


func _physics_process(dt: float) -> void:
	_t += dt
	var k := clampf(_t / _len, 0.0, 1.0)
	global_position = _from.lerp(_to, k) + Vector3(0, RISE * 4.0 * k * (1.0 - k), 0)
	rotation.x = k * TAU
	if k < 1.0:
		return
	var n := level.spawn_thing({"item": item, "rest": true}, level.cell_of(_to))
	if n != null:
		n.global_position = _to
		var b: Dictionary = LM.get_def("items", item).get("bait", {})
		if not b.is_empty():
			Bait.lure(level, n, b)
	Events.emit("item.thrown", {"item": item, "at": [snappedf(_to.x, 0.01), snappedf(_to.z, 0.01)]})
	queue_free()
