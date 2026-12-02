extends Node3D
## Door - any kit model of type "door". The model's moving parts and how they move are in the
## kit (kit.json / generated.json: parts -> move, rot_axis, rot_deg, scale, delay), so a new kind of
## door is a new model plus a few numbers. Opens for whoever comes near unless locked or sealed; "personnel": true,
## for the player only (the Artilect Asylum's chamber doors, which its guardian cannot pass).
class_name Door

const LOCK_COLORS := {"red": Color(1.0, 0.12, 0.08), "blue": Color(0.15, 0.4, 1.0), "yellow": Color(1.0, 0.8, 0.1),
	"green": Color(0.15, 0.9, 0.3), "purple": Color(0.85, 0.2, 0.85), "flag": Color(0.7, 0.3, 1.0)}
const OPEN_COLOR := Color(0.2, 0.95, 0.85)

var level: Level
var cell_pos: Vector2i
var meta: Dictionary
var lock := ""           # a key colour, or "" for none
var flag: Variant = null # story flag(s) that unlock it
var need := ""
var sealed := false
var personnel := false          # opens for the player only
var jammed := false
var held := false
var t := 0.0
var target := 0.0
var _parts: Array = []
var _body: StaticBody3D
var _shape: CollisionShape3D
var _mat: StandardMaterial3D
var _light: OmniLight3D
var _check := 0.0
var _told := false
var _spark := 0.0
var _max_delay := 0.0
var working := true             # the level's systems let it move (its entry's "needs"): without them it stays as it is
var _needs: Dictionary = {}
var _dead_told := false


var storey := 0                 # which floor it is on (set before setup)
var _placed: Dictionary = {}    # lock, flag, sealed, jammed, held as the level placed it: the memory keeps what changed


func setup(lv: Level, p: Vector2i, entry: Dictionary, kit_id: String) -> void:
	level = lv
	cell_pos = p
	meta = LM.model_meta(kit_id, entry["door"])
	lock = entry.get("lock", "")
	flag = entry.get("flag")
	need = entry.get("need", "")
	sealed = entry.get("sealed", false)
	personnel = entry.get("personnel", false)
	jammed = entry.get("jammed", false)
	_needs = entry["needs"] if entry.get("needs") is Dictionary else {}
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var inst := LM.spawn_model(kit_id, entry["door"], {"lock": _mat})
	add_child(inst)
	for name in meta.get("parts", {}):
		var n := LM.find_node(inst, name)
		if n != null:
			var spec: Dictionary = meta["parts"][name]
			_parts.append({"n": n, "rest": n.transform, "spec": spec})
			_max_delay = max(_max_delay, spec.get("delay", 0.0))
	_body = StaticBody3D.new()
	_body.collision_layer = 1
	_shape = CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(lv.C, lv.H, 0.5)
	_shape.shape = b
	_shape.position.y = lv.H / 2
	_body.add_child(_shape)
	add_child(_body)
	_light = OmniLight3D.new()
	_light.omni_range = 4.5
	_light.light_energy = 0.7
	_light.position = Vector3(0, 3.3, 0)
	add_child(_light)
	_refresh()
	_placed = _state()


# ------------------------------------------------------------------ the level's memory (LevelMemory)
func _state() -> Dictionary:
	return {"lock": lock, "flag": flag, "sealed": sealed, "jammed": jammed, "held": held}


## Its lock, seal, jam and hold, where they differ from how the level placed it; and standing open, so that whatever
## stood in the doorway is not shut in the door when the level is built again (it closes as usual once nobody is near).
func remember() -> Dictionary:
	var r := {}
	var now := _state()
	for k in now:
		if now[k] != _placed[k]:
			r[k] = now[k]
	if is_passable():
		r["open"] = true
	return r


func recall(r: Dictionary) -> void:
	lock = str(r.get("lock", lock))
	flag = r.get("flag", flag)
	sealed = bool(r.get("sealed", sealed))
	jammed = bool(r.get("jammed", jammed))
	held = bool(r.get("held", held))
	_refresh()
	if r.get("open", false):
		t = 1.0
		target = 1.0
		_pose()



## Open far enough to walk through: its blocking shape is off.
func is_passable() -> bool:
	return _shape.disabled

func is_locked() -> bool:
	return sealed or lock != "" or (flag != null and not Game.has_flag(flag))


func _refresh() -> void:
	var c := OPEN_COLOR
	if sealed:
		c = Color(1.0, 0.1, 0.05)
	elif lock != "":
		c = LOCK_COLORS.get(lock, Color.WHITE)
	elif flag != null and not Game.has_flag(flag):
		c = LOCK_COLORS["flag"]
	_mat.albedo_color = Color(c.r * 2.5, c.g * 2.5, c.b * 2.5)
	_light.light_color = c
	level.block(cell_pos, is_locked() or personnel, storey)      # monsters plan no way through a personnel door


func command(what: String) -> void:
	match what:
		"unlock":
			lock = ""
			flag = null
			sealed = false
		"open":
			lock = ""
			flag = null
			sealed = false
			held = true
		"seal":
			sealed = true
			held = false
		"close":
			held = false
	_refresh()
	_changed(what)


## Tell the world its lock or its seal changed (not each time it swings open for someone).
func _changed(by: String) -> void:
	Events.emit("door.changed", {"key": level.key_of(self), "by": by, "locked": is_locked(), "sealed": sealed, "held": held})


func _someone_near() -> bool:
	var pl := Game.player
	if pl and is_instance_valid(pl):
		var d := Vector2(pl.global_position.x - global_position.x, pl.global_position.z - global_position.z).length()
		if d < 4.2 and absf(pl.global_position.y - global_position.y) < 2.6:
			if is_locked():
				_try_player(d)
			else:
				return true
		else:
			_told = false
	if is_locked() or personnel:
		return false
	for a in level.actors:
		if is_instance_valid(a) and not a.dead and (a.awake or (a.off_duty and a.going_somewhere())) and a.global_position.distance_to(global_position) < 3.4:      # ... or off duty and going somewhere
			return true
	return false


func _try_player(d: float) -> void:
	if d > 3.0 or sealed:
		if sealed and d < 3.0 and not _told:
			_told = true
			Game.say("Sealed.", "warn")
		return
	if lock != "" and Game.keys.has(lock):
		Game.say("%s card accepted. Have a productive day." % lock.capitalize(), "good")
		LM.sound("unlock", global_position)
		lock = ""
		_refresh()
		_changed("card")
	elif flag != null and Game.has_flag(flag):
		flag = null
		_refresh()
		_changed("flag")
	elif not _told:
		_told = true
		LM.sound("denied", global_position)
		Game.say("Locked. It needs %s." % (need if need != "" else ("the %s card" % lock if lock != "" else "authorisation")), "warn")


func _process(dt: float) -> void:
	_check -= dt
	if _check <= 0.0:
		_check = 0.12
		var was := target
		if flag != null and lock == "" and not sealed and Game.has_flag(flag):
			flag = null
			_refresh()
		if working:
			target = 1.0 if (held or _someone_near()) else 0.0
		else:
			_refuse()
		if target != was:
			LM.sound(meta.get("sound", "door_slide"), global_position, -4.0, 0.7 if jammed else 1.0)
	if t == target:
		return
	var speed: float = 1.0 / max(0.05, meta.get("time", 0.5))
	if jammed:
		speed *= 0.3 + 0.5 * abs(sin(Debug.now_msec() * 0.02))
		_spark -= dt
		if _spark <= 0.0:
			_spark = randf_range(0.08, 0.3)
			Fx.sparks(level, global_position + Vector3(randf_range(-1.2, 1.2), randf_range(0.3, 3.0), 0).rotated(Vector3.UP, rotation.y), Color(1.0, 0.8, 0.4), 6, 4.0)
	t = move_toward(t, target, dt * speed)
	_pose()


## The level's systems let it move, or not (LevelSystems): without them it stays as it is, shut or open.
func set_working(on: bool) -> void:
	working = on
	_dead_told = false


## Not working: the player who comes up to it is told why, once.
func _refuse() -> void:
	var pl := Game.player
	if pl == null or not is_instance_valid(pl) or _dead_told:
		return
	if Vector2(pl.global_position.x - global_position.x, pl.global_position.z - global_position.z).length() < 3.0 \
			and absf(pl.global_position.y - global_position.y) < 2.6 and t < 0.5:
		_dead_told = true
		LM.sound("denied", global_position)
		Game.say(level.systems.refusal(_needs), "warn")


## Its parts where t (0 shut .. 1 open) puts them; passable past 0.55.
func _pose() -> void:
	_shape.disabled = t > 0.55
	for p in _parts:
		var spec: Dictionary = p["spec"]
		var span: float = 1.0 - _max_delay
		var k: float = clamp((t - spec.get("delay", 0.0)) / max(0.01, span), 0.0, 1.0)
		k = k * k * (3.0 - 2.0 * k)
		var rest: Transform3D = p["rest"]
		var xf := rest
		if spec.has("rot_axis"):
			xf.basis = rest.basis * Basis(LM.vec(spec["rot_axis"]).normalized(), deg_to_rad(spec.get("rot_deg", 0.0)) * k)
		if spec.has("scale"):                        # the part shrinks as it opens (an iris blade drawing into its slot)
			xf.basis = xf.basis.scaled_local(Vector3.ONE * lerpf(1.0, spec["scale"], k))
		xf.origin = rest.origin + LM.vec(spec.get("move")) * k
		p["n"].transform = xf
