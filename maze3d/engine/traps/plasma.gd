extends TrapKind
## The plasma emitter (the Artilect Asylum's weapons grid): a great lamp hung under the ceiling, far too big for the
## room, its aperture glowing blue at rest. Every "period" (4.5 s) it warns for "warn" (1.2 s): the aperture turns
## amber, a tone rises, and the strip of floor under it lights; then it discharges for a quarter of a second, a red
## column from the lamp to the floor, and everything in its cell at any height takes "damage" (24, beam) once. Then
## it cools back to blue. Off (a "disable" effect on its tag, its flag, the power it needs) it hangs dark.
## "model": a kit model for the housing in place of the plain drum, its origin at its top (hung from the ceiling).
class_name TrapPlasma

const FIRE := 0.25                # seconds the discharge lasts
const GAP := 0.35                 # how far in from the cell's edge it reaches
const REST := Color(0.25, 0.45, 1.0)
const WARN := Color(1.0, 0.6, 0.1)
const BURN := Color(1.0, 0.15, 0.12)

var _aperture: StandardMaterial3D
var _strip: MeshInstance3D
var _column: MeshInstance3D
var _struck := false
var _warned := false


func build(kit_id: String) -> void:
	var lv := trap.level
	var top := lv.H - 0.05
	if e.has("model"):
		var m := LM.spawn_model(kit_id, str(e["model"]))
		trap.add_child(m)
		m.position.y = top
	else:
		trap.add_child(_drum(Vector3(0, top - 0.45, 0), 1.1, 0.9, Color(0.07, 0.08, 0.11)))
		trap.add_child(_drum(Vector3(0, top - 0.95, 0), 0.8, 0.12, Color(0.13, 0.16, 0.24)))
	_aperture = StandardMaterial3D.new()
	_aperture.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var ap := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.55
	cm.bottom_radius = 0.55
	cm.height = 0.05
	cm.material = _aperture
	ap.mesh = cm
	ap.position.y = top - 1.03
	trap.add_child(ap)
	_strip = MeshInstance3D.new()                 # the floor it will strike, lit while it warns
	var sm := BoxMesh.new()
	sm.size = Vector3(lv.C - GAP * 2, 0.02, lv.C - GAP * 2)
	sm.material = Fx.glow_mat(WARN, 0.6).duplicate()
	(sm.material as StandardMaterial3D).billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED
	_strip.mesh = sm
	_strip.position.y = 0.03
	trap.add_child(_strip)
	_column = MeshInstance3D.new()
	var col := CylinderMesh.new()
	col.top_radius = 0.6
	col.bottom_radius = 0.9
	col.height = top - 1.05
	col.material = Fx.glow_mat(BURN, 2.5).duplicate()
	(col.material as StandardMaterial3D).billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED
	_column.mesh = col
	_column.position.y = col.height / 2.0
	_column.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	trap.add_child(_column)
	trap.light.position.y = top - 1.4
	trap.light.omni_range = 7.0
	_show(REST, 0.5, false, false)


func _drum(at: Vector3, r: float, h: float, c: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r * 0.92
	cm.height = h
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = 0.7
	m.roughness = 0.4
	cm.material = m
	mi.mesh = cm
	mi.position = at
	return mi


func _show(c: Color, glow: float, strip: bool, column: bool) -> void:
	_aperture.albedo_color = Color(c.r * glow, c.g * glow, c.b * glow)
	trap.light.light_color = c
	trap.light.light_energy = glow * 0.6
	_strip.visible = strip
	_column.visible = column


func off() -> void:
	on = false
	_aperture.albedo_color = Color(0.04, 0.05, 0.08)
	_strip.visible = false
	_column.visible = false


func _period() -> float:
	return maxf(float(e.get("warn", 1.2)) + FIRE + 1.0, float(e.get("period", 4.5)))


func tick(_dt: float, pl: Node3D, who: Array) -> void:
	var period := _period()
	var ph := fmod(trap.t, period)
	var warn_from := period - FIRE - float(e.get("warn", 1.2))
	on = ph >= period - FIRE
	if on:
		_show(BURN, 3.0, true, true)
	elif ph >= warn_from:
		_show(WARN, 1.2 + 1.5 * (ph - warn_from) / (period - FIRE - warn_from), true, false)
	else:
		_show(REST, 0.5, false, false)
	if ph >= warn_from and not _warned:
		_warned = true
		if trap.near(pl):
			LM.sound("shock_charge", trap.global_position, -4.0)
	if on and not _struck:
		_struck = true
		LM.sound("plasma", trap.global_position)
		for v in who:
			if trap.here(v.global_position - trap.global_position, -GAP):
				v.hurt(e.get("damage", 24.0), {"type": "laser", "from": trap.global_position})
	elif ph < warn_from:
		_struck = false
		_warned = false


func danger(_who: Node3D, rel: Vector3, _sp: Vector2, room: float, lead: float) -> bool:
	var period := _period()
	var ph := fmod(trap.t, period)
	return ph >= period - FIRE - float(e.get("warn", 1.2)) - lead and trap.here(rel, room - GAP)
