extends TrapKind
## The laser: emitters on the walls either side at each of "heights" (0.5, 1.15, 1.8 m), and a beam across between
## each pair, on for cycle[0] seconds and off for cycle[1] (no "cycle": always on). A beam within a body's height burns
## it ("damage", 14, every half second). "trip": true makes it a tripwire: no damage; it runs its "effects" once and goes
## out. An end with no wall to hold its emitters (a laser out on a room's floor) has a post instead (the kit's
## "trap_laser_post"), standing a little inside the cell, solid, with the emitters on its face.
## A razor field (the Artilect Asylum's cutter): "hidden": true shows no beam until it fires, and "rearm": seconds makes
## it strike once, whoever crosses it, then lie dark that long before it can strike again (a single great hit, not a
## burn every half second). It flashes for half a second as it strikes, so the plane can be seen after the first.
class_name TrapLaser

const POST_IN := 0.3             # how far inside the cell's edge a post's face stands
const POST_BOX := Vector3(0.32, 2.3, 0.32)
const FLASH := 0.5               # seconds a hidden beam shows after it strikes

var _beams: Array = []
var along_x := true              # the beams run east and west (else north and south)


func build(kit_id: String) -> void:
	var lv := trap.level
	var p := trap.cell_pos
	along_x = trap.solid_at(p.x - 1, p.y) and trap.solid_at(p.x + 1, p.y)
	if e.has("axis"):
		along_x = e["axis"] == "x"
	trap.rotation.y = 0.0 if along_x else PI / 2
	var mat := Fx.glow_mat(Color(1.0, 0.1, 0.05), 4.0).duplicate()
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED
	var ends := {}                                   # -1, 1 -> where that end's emitters sit, along the beam
	for s in [-1, 1]:
		ends[s] = s * lv.C / 2
		var side := Vector2i(s, 0) if along_x else Vector2i(0, -s)       # (turned a quarter, the beam's +x is north)
		if not trap.solid_at(p.x + side.x, p.y + side.y):
			ends[s] = s * (lv.C / 2 - POST_IN)
			_post(kit_id, float(s), ends[s])
	for hgt in e.get("heights", [0.5, 1.15, 1.8]):
		for s in [-1, 1]:
			var em := LM.spawn_model(kit_id, "trap_laser")
			trap.add_child(em)
			em.position = Vector3(ends[s], hgt, 0)
			em.rotation.y = -s * PI / 2
		var mi := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.018
		cm.bottom_radius = 0.018
		cm.height = ends[1] - ends[-1] - 0.4
		cm.radial_segments = 6
		cm.material = mat
		mi.mesh = cm
		mi.rotation.z = PI / 2
		mi.position = Vector3((ends[1] + ends[-1]) / 2.0, hgt, 0)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		trap.add_child(mi)
		_beams.append(mi)
	trap.light.light_color = Color(1.0, 0.1, 0.05)
	trap.light.position.y = 1.2


## A post at one end, its face (where the emitters go) at x, the post behind it; solid, so nothing walks through it.
func _post(kit_id: String, s: float, x: float) -> void:
	var post := LM.spawn_model(kit_id, "trap_laser_post")
	trap.add_child(post)
	post.position = Vector3(x, 0, 0)
	post.rotation.y = -s * PI / 2
	var body := StaticBody3D.new()
	body.collision_layer = 1
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = POST_BOX
	cs.shape = bx
	body.add_child(cs)
	trap.add_child(body)
	body.position = Vector3(x + s * POST_BOX.x / 2.0, POST_BOX.y / 2.0, 0)


func off() -> void:
	on = false
	for b in _beams:
		b.visible = false


func harmless() -> bool:
	return e.get("trip", false)


func tick(_dt: float, pl: Node3D, who: Array) -> void:
	on = _laser_on(0.0)
	var rearm := float(e.get("rearm", 0.0))
	var seen: bool = on and (not e.get("hidden", false) or trap.cool > rearm - FLASH)
	for b in _beams:
		b.visible = seen
	trap.light.light_energy = 0.8 if seen else 0.0
	if not on or trap.cool > 0.0:                    # a razor still rearming strikes nobody
		return
	for v in who:
		var rel: Vector3 = v.global_position - trap.global_position
		var across: float = rel.z if along_x else rel.x
		if not trap.here(rel) or absf(across) >= trap.reach(v) or not _beam_in(trap.span(v, v.global_position)):
			continue
		if e.get("trip", false):
			if v == pl:                                # a tripwire: it tells somebody, once
				LM.sound("alarm", trap.global_position)
				Game.run_effects(e.get("effects"))
				trap.set_enabled(false)
				return
			continue
		if not trap.due(v, 0.5):
			continue
		var at_h := _beam_at(trap.span(v, v.global_position))
		v.hurt(e.get("damage", 14.0), {"type": "laser", "from": trap.global_position})
		LM.sound("zap", trap.global_position)
		Fx.sparks(trap.level, Vector3(v.global_position.x, trap.global_position.y + at_h, v.global_position.z), Color(1, 0.3, 0.1), 8)
		if v == pl:
			Game.run_effects(e.get("effects"))
		if rearm > 0.0:                                # a razor: one stroke, then dark while it rearms
			trap.cool = rearm
			LM.sound("crash", trap.global_position)
			return


func danger(_who: Node3D, rel: Vector3, sp: Vector2, room: float, lead: float) -> bool:
	var across: float = rel.z if along_x else rel.x
	return _laser_on(lead) and trap.cool <= lead and trap.here(rel, Trap.SPARE) and absf(across) < room and _beam_in(Vector2(sp.x - 0.1, sp.y + 0.1))


## Is any beam within that span (bottom, top)?
func _beam_in(sp: Vector2) -> bool:
	return _beam_at(sp) >= 0.0


## The height of the first beam within that span, or -1.
func _beam_at(sp: Vector2) -> float:
	for b in _beams:
		if b.position.y > sp.x and b.position.y < sp.y:
			return b.position.y
	return -1.0


## Is the laser on now, or will it come on within `lead` seconds?
func _laser_on(lead: float) -> bool:
	var cyc: Array = e.get("cycle", [])      # [seconds on, seconds off]; none = always on
	if cyc.is_empty():
		return true
	var ph := fmod(trap.t, cyc[0] + cyc[1])
	return ph < cyc[0] or cyc[0] + cyc[1] - ph <= lead
