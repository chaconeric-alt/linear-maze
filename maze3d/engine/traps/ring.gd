extends TrapKind
## The ring: a ring turning in a well round its middle (the Robotorium's Balance Engine, E13 of its program spec). It
## never stops: anything within "radius" metres (2.2) of the middle and lower than "height" (1.2) above the floor is
## hit for "damage" (30, physical) and thrown outward at "knock" metres a second (12), a little up, at most once a
## second each. Flyers and climbers keep clear of it (danger). Its look is whatever stands on it (the engine's model,
## whose ring spins), or "model", a kit model built here.
class_name TrapRing

const GAP := 1.0                 # seconds before it can throw the same one again


func build(kit_id: String) -> void:
	if e.has("model"):
		trap.add_child(LM.spawn_model(kit_id, str(e["model"])))
	trap.light.light_color = Color(1.0, 0.7, 0.3)
	trap.light.position.y = 0.6
	trap.light.light_energy = 0.4
	on = true


func tick(_dt: float, pl: Node3D, who: Array) -> void:
	for v in who:
		if not _inside(v, v.global_position) or not trap.due(v, GAP):
			continue
		var at: Vector3 = v.global_position
		v.hurt(float(e.get("damage", 30.0)), {"type": "physical", "from": trap.global_position, "knock": float(e.get("knock", 12.0)),
			"lift": 3.0})
		Fx.sparks(trap.level, Vector3(at.x, trap.global_position.y + 0.5, at.z), Color(1.0, 0.75, 0.35), 18, 5.0)
		if v == pl:
			LM.sound("crash", at, -4.0)


## Within its radius (a body's own reach counted) and low enough to be caught.
func _inside(v: Node3D, at: Vector3, margin := 0.0) -> bool:
	var rel := at - trap.global_position
	var flat := Vector2(rel.x, rel.z).length()
	return flat < float(e.get("radius", 2.2)) + trap.reach(v) * 0.5 + margin and trap.span(v, at).x < float(e.get("height", 1.2))


func danger(who: Node3D, rel: Vector3, sp: Vector2, room: float, _lead: float) -> bool:
	return Vector2(rel.x, rel.z).length() < float(e.get("radius", 2.2)) + room and sp.x < float(e.get("height", 1.2))
