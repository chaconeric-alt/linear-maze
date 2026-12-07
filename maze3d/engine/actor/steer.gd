extends RefCounted
## ActorSteer - keeping a monster on foot moving round what stands in its way (Eric, 5 Dec: monsters stuck on a dead
## body or a desk when the player is just the other side of it). The walking graph has a point a cell, in its middle,
## and knows only furniture that fills a cell, not a body, a crate or a chair standing in one; and a hunter close to its
## target that sees it over something low walks straight at it. So:
##  - it looks ahead at knee height as it goes (three rays: its middle and both sides) and, with something in the way,
##    turns the least it must to pass it, keeping to the side it picked for a while so it does not dither;
##  - it charges straight at its target only when the walk there is clear as well as the sight (walk_clear);
##  - it notices when it is not getting anywhere: it takes its route again at once and goes round by one side for a
##    moment, the other side if that fails too;
##  - it keeps AVOID metres from anything it "avoids" (a Wet Floor sign set down), as from furniture.
## Flyers, climbers and things on the ceiling go their own ways (ActorWary, ActorClimb).
class_name ActorSteer

const MASK := 1 | Level.GLASS     # walls, floors, furniture, doors, glass: not other bodies, not the player
const KNEE := 0.3                 # metres over its feet the rays look
const LOOK := 0.9                 # metres beyond its radius it looks ahead
const TURNS := [30.0, 60.0, 90.0, 120.0]       # degrees it tries turning, each side, least first
const EVERY := 3                  # physics frames between looks
const KEEP_SIDE := 1.2            # seconds it keeps to the side it turned to
const WINDOW := 0.6               # seconds over which it measures how far it got
const SLOW := 0.3                 # got less than this share of the way it meant to: stuck
const DETOUR := 0.9               # seconds it goes round by a side after getting stuck (longer each time in a row)
const CLEAR_CACHE := 0.25         # seconds a walk_clear answer is good for
const AVOID := 1.2                # metres it keeps from a thing it "avoids" (a Wet Floor sign set down)

var a: Actor
var stuck_count := 0              # stuck this many times in a row
var stuck_total := 0              # stuck this many times in all (the self-test and --trace ask)
var _turn := 0.0
var _side := 0
var _side_t := 0.0
var _frame := 0
var _from := Vector3.ZERO
var _win := 0.0
var _expect := 0.0
var _detour_t := 0.0
var _clear_at := Vector3.INF
var _clear := false
var _clear_t := 0.0
var _avoid: Array = []            # where the things it avoids stand, at its last look


func _init(actor: Actor) -> void:
	a = actor


## Does it walk (and so steer)? Not a flyer, not on a wall or a ceiling.
func walker() -> bool:
	return not a.move.fly and a.surf == 0 and a.d.get("mount", "") != "ceiling"


## Going round after getting stuck: it does not charge straight at its target meanwhile.
func detouring() -> bool:
	return _detour_t > 0.0


## The way it wants to go, turned round whatever is in the way. Looks every EVERY frames, staggered across actors.
func steer(want: Vector3, dt: float) -> Vector3:
	_side_t -= dt
	_detour_t -= dt
	_clear_t -= dt
	if want.length() < 0.01 or not walker():
		_turn = 0.0
		return want
	_frame += 1
	if (_frame + a.get_instance_id()) % EVERY == 0:
		_avoid = a.avoided().map(func(n: Node3D) -> Vector3: return n.global_position) if a.d.has("avoids") else []
		_turn = _choose(Vector3(want.x, 0, want.z).normalized())
	if _turn == 0.0:
		return want
	return want.rotated(Vector3.UP, deg_to_rad(_turn))


## How many degrees to turn from `dir`: 0 if the way is clear (and it is not going round after getting stuck).
func _choose(dir: Vector3) -> float:
	var reach := _radius() + LOOK
	if _detour_t > 0.0:                              # stuck lately: round by its side, the other if that side is shut
		for s in [_side, -_side]:
			if _free(dir.rotated(Vector3.UP, deg_to_rad(75.0 * s)), reach) >= reach:
				return 75.0 * s
	if _free(dir, reach) >= reach:
		return 0.0
	var side := _side if _side_t > 0.0 and _side != 0 else _pick_side(dir, reach)
	for t in TURNS:
		for s in [side, -side]:
			if _free(dir.rotated(Vector3.UP, deg_to_rad(t * s)), reach) >= reach:
				_side = s
				_side_t = KEEP_SIDE
				return t * s
	return 0.0                                       # hemmed in: it presses on, and the stuck check takes over


## Which side to go round by: the one with more room at 45 degrees; the same room, its own dice say.
func _pick_side(dir: Vector3, reach: float) -> int:
	var l := _free(dir.rotated(Vector3.UP, deg_to_rad(45.0)), reach * 1.6)
	var r := _free(dir.rotated(Vector3.UP, deg_to_rad(-45.0)), reach * 1.6)
	if absf(l - r) > 0.05:
		return 1 if l > r else -1
	return 1 if a.rng.randf() < 0.5 else -1


## How far it could go that way (up to `reach`) before its middle or either side meets something, at knee height.
func _free(dir: Vector3, reach: float) -> float:
	var side := dir.cross(Vector3.UP).normalized() * _radius() * 0.9
	var from := a.global_position + Vector3(0, KNEE, 0)
	var best := reach
	for off in [Vector3.ZERO, side, -side]:
		best = minf(best, _ray(from + off, dir, reach))
	for p in _avoid:                                 # a thing it avoids is a ring AVOID metres round to keep out of
		var rel: Vector3 = p - a.global_position
		rel.y = 0.0
		var t := rel.dot(dir)
		var across := (rel - dir * t).length()
		if t > 0.0 and across < AVOID:
			best = minf(best, maxf(0.0, t - sqrt(AVOID * AVOID - across * across)))
	return best


## How far a ray goes before something it would walk into: a floor, ramp or step it walks up does not count, nor a
## door (it opens for a hunter coming).
func _ray(from: Vector3, dir: Vector3, reach: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * reach, MASK, [a.get_rid()])
	var hit := a.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty() or (hit["normal"] as Vector3).y > 0.6:
		return reach
	var c: Object = hit["collider"]
	if c is Node and ((c as Node).get_parent() is Door or c is Door):
		return reach
	return from.distance_to(hit["position"])


func _radius() -> float:
	return float(a.d.get("radius", 0.5))


## Could it walk straight to `to` (its target) without meeting anything, its middle and both sides at knee height? It
## stops short by `short` metres (its target's own body, and its reach). The answer is kept a moment.
func walk_clear(to: Vector3, short := 0.6) -> bool:
	if not walker():
		return true
	if _clear_t > 0.0 and _clear_at.distance_to(to) < 0.5:
		return _clear
	var flat := Vector3(to.x - a.global_position.x, 0, to.z - a.global_position.z)
	var reach := maxf(0.0, flat.length() - short)
	_clear = reach < 0.05 or _free(flat.normalized(), reach) >= reach
	_clear_at = to
	_clear_t = CLEAR_CACHE
	return _clear


## Forget the last walk_clear answer (a different place is asked about next).
func clear_cache() -> void:
	_clear_t = 0.0


## Each tick it moves: how far it got against how far it meant to (`meant`, metres a second; 0 when it means to
## stand). Not getting anywhere for WINDOW seconds, it is stuck: its route is taken again at once (a.move.path_t), and
## it goes round by a side for DETOUR seconds, longer and by the other side each time in a row.
func track(dt: float, meant: float) -> void:
	if meant < 0.3 or not walker():
		_win = 0.0
		_expect = 0.0
		return
	if _win == 0.0:
		_from = a.global_position
	_win += dt
	_expect += meant * dt
	if _win < WINDOW:
		return
	var moved := Vector2(a.global_position.x - _from.x, a.global_position.z - _from.z).length()
	if moved < _expect * SLOW:
		stuck_count += 1
		stuck_total += 1
		if _side == 0:
			_side = 1 if a.rng.randf() < 0.5 else -1
		elif stuck_count > 1:
			_side = -_side
		_side_t = KEEP_SIDE
		_detour_t = DETOUR * minf(float(stuck_count), 3.0)
		_clear_t = 0.0
		a.move.path_t = 0.0
	else:
		stuck_count = 0
	_win = 0.0
	_expect = 0.0
