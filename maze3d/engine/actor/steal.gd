extends Node
## ActorSteal - a thief (an actor def's "steals", E12 of the Robotorium's program spec: the Mall Rat): {"reach": metres
## (6), "nest": the tag of its nest, "kinds": the kinds of item it takes (["treasure"])}. Every LOOK seconds it looks
## for a pickup of those kinds lying within reach on its own floor that it can walk to (something dropped, the goods
## of a container opened), nearest first, and goes for it whatever else it was doing; it takes it (gone from where it
## lay), runs home and leaves it lying by its nest, and is itself again. Killed carrying it, it drops it where it
## falls. What it carries goes with it in the level's memory. A thing set down to stay ("placed") it leaves alone, and
## its own hoard, by its nest. With "grab" ({"clip": "grab", "secs": 1.15, "at": 0.56, "near": 0.5}) it comes within
## "near" metres, stops and plays that clip, and takes the thing "at" seconds into it (the Mall Rat rears up on its hind
## legs for it: Eric, 7 Dec); with "carry" ({"bone": "head", "at": [x, y, z]}) what it carries rides on that bone of its
## model, at that place in the model's rest pose, rather than in front of its body.
## Added when the def has "steals"; asked each tick before it hunts.
class_name ActorSteal

const LOOK := 0.5                  # seconds between looks
const GRAB := 1.0                  # metres from a thing it takes it at
const HOME := 1.6                  # metres from its nest it leaves it at

var a: Actor
var cfg: Dictionary = {}
var carrying: Dictionary = {}      # the entry of what it carries, or {}
var _aim: Node3D = null            # the pickup it is after
var _t := 0.0
var _shown: Node3D = null          # what it carries, in its mouth
var _grab := -1.0                  # seconds into its grab, or below 0 when it is not grabbing


func setup(actor: Actor) -> void:
	a = actor
	cfg = a.d["steals"]


## Is it stealing (going for something, or home with it)? Then it has the tick.
func holds(dt: float) -> bool:
	if a.surf != 0 or a.stun > 0.0 or a.off_duty:
		return false
	if _grab >= 0.0 and not carrying.is_empty():
		return _grabbing(dt, cfg["grab"], a.global_position + a.global_transform.basis.z)      # (the rest of the clip)
	if not carrying.is_empty():
		return _home(dt)
	if _aim != null and (not is_instance_valid(_aim) or _aim.is_queued_for_deletion()):
		_aim = null
		_grab = -1.0
	if _aim == null:
		_t -= dt
		if _t > 0.0:
			return false
		_t = LOOK
		_aim = _find()
		if _aim == null:
			return false
	var at := _aim.global_position
	a.state = ActorCore.State.ALERT
	var g: Dictionary = cfg.get("grab", {}) if cfg.get("grab") is Dictionary else {}
	if _grab < 0.0 and Vector2(at.x - a.global_position.x, at.z - a.global_position.z).length() > float(g.get("near", GRAB)):
		a.move.go(dt, at, 1.0)
		return true
	if g.is_empty():
		_take(_aim)
		_aim = null
		return true
	return _grabbing(dt, g, at)


## Stopped over the thing, its grab clip playing: taken `at` seconds in; done after `secs`, and off home with it.
func _grabbing(dt: float, g: Dictionary, at: Vector3) -> bool:
	_grab = maxf(_grab, 0.0) + dt
	a.velocity.x = move_toward(a.velocity.x, 0, 30 * dt)
	a.velocity.z = move_toward(a.velocity.z, 0, 30 * dt)
	a.move.fall(dt)
	a.move_and_slide()
	a.move.turn_to(Vector3(at.x - a.global_position.x, 0, at.z - a.global_position.z), dt, 8.0)
	a.play(str(g.get("clip", "grab")))
	if _grab >= float(g.get("at", 0.5)) and carrying.is_empty():
		_take(_aim)
	if _grab >= float(g.get("secs", 1.0)):
		_grab = -1.0
		_aim = null
	return true


## The nearest thing of its kinds within reach, on its floor, that it can walk to; null for none.
func _find() -> Node3D:
	var reach := float(cfg.get("reach", 6.0))
	var kinds: Array = cfg.get("kinds", ["treasure"])
	var best: Node3D = null
	var bd := INF
	var nest := _nest()
	for n in a.get_tree().get_nodes_in_group("pickups"):
		if not is_instance_valid(n) or n.is_queued_for_deletion() or not (n is Pickup) or n.d.get("placed", false):
			continue
		if nest != null and n.global_position.distance_to(nest.global_position) < HOME + 1.0:
			continue                                 # its hoard
		if not kinds.has(str(n.d.get("kind", "treasure"))):
			continue
		var dd: float = n.global_position.distance_to(a.global_position)
		if dd < bd and dd <= reach and a.level.floor_of(n.global_position) == a.level.floor_of(a.global_position) \
				and a.level.reach(a.global_position, n.global_position):
			best = n
			bd = dd
	return best


func _take(p: Node3D) -> void:
	carrying = (p as Pickup).entry()
	carrying.erase("placed")
	Events.emit("item.stolen", {"by": a.level.key_of(a), "key": a.level.key_of(p), "item": str(carrying.get("item", ""))})
	p.queue_free()
	_show()


## Its nest: the first thing there now with its "nest" tag; null for none.
func _nest() -> Node3D:
	for n in a.level.things_by_tag.get(str(cfg.get("nest", "")), []):
		if is_instance_valid(n) and not n.is_queued_for_deletion():
			return n
	return null


## Home to its nest with it, and leave it there; with no nest, where it is.
func _home(dt: float) -> bool:
	var nest := _nest()
	if nest == null:
		_leave(a.global_position)
		return true
	var at := nest.global_position
	var flat := Vector3(at.x - a.global_position.x, 0, at.z - a.global_position.z)
	a.state = ActorCore.State.ALERT
	if flat.length() > HOME:
		a.move.go(dt, at, 1.0)
		return true
	_leave(a.global_position + flat * 0.5)
	return true


## Put down what it carries, lying there (a pickup made in play: the level remembers it).
func _leave(at: Vector3) -> void:
	var e := carrying.duplicate()
	carrying = {}
	if is_instance_valid(_shown):
		_shown.queue_free()
	e["rest"] = true
	var n := a.level.spawn_thing(e, a.level.cell_of(at))
	if n != null:
		n.global_position = Vector3(at.x, a.level.floor_y(at), at.z)
	Events.emit("item.hoarded", {"by": a.level.key_of(a), "item": str(e.get("item", ""))})


## Killed: what it carried falls where it does.
func dropped() -> void:
	if not carrying.is_empty():
		_leave(a.global_position)


## What it carries, in its mouth: on its "carry" bone if it has one, else in front of it.
func _show() -> void:
	var d: Dictionary = LM.get_def("items", str(carrying.get("item", "")))
	_shown = LM.spawn_model(str(d.get("kit", a.level.kit_id)), str(d.get("model", "item_chips")))
	_shown.scale = Vector3.ONE * 0.6
	var c: Dictionary = cfg.get("carry", {}) if cfg.get("carry") is Dictionary else {}
	var sk := LM.find_type(a.vis, "Skeleton3D") as Skeleton3D if a.vis != null else null
	var bi := sk.find_bone(str(c.get("bone", ""))) if sk != null and not c.is_empty() else -1
	if bi < 0:
		_shown.position = Vector3(0, float(a.d.get("height", 0.5)) * 0.6, -float(a.d.get("radius", 0.35)) - 0.1)
		a.add_child(_shown)
		return
	var ba := BoneAttachment3D.new()                 # in its jaws: it moves with the head
	sk.add_child(ba)
	ba.bone_idx = bi
	var at := LM.vec(c.get("at"), Vector3.ZERO)
	var holder := Node3D.new()
	ba.add_child(holder)
	holder.transform = sk.get_bone_global_rest(bi).affine_inverse() * Transform3D(Basis(), at)
	holder.add_child(_shown)
	_shown.scale = Vector3.ONE * 0.6 / maxf(0.01, a.vis.scale.x)       # (the model is scaled by its def; the thing is not)
	_shown = ba


func remember() -> Dictionary:
	return {"stolen": carrying} if not carrying.is_empty() else {}


func recall(r: Dictionary) -> void:
	if r.get("stolen") is Dictionary and not (r["stolen"] as Dictionary).is_empty():
		carrying = r["stolen"]
		_show()
