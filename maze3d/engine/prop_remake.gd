extends Node
## PropRemake - a booth that makes one kind of robot into another (a prop's "remake": the Robotorium's SVELTE body
## booth, Eric 7 Dec: "a place in the mall where regular Monoids can upgrade to a High Fashion body"; they queue, and
## come out new). Robots of the kinds it `takes` standing in its line (the level tag `queue`, whose cells in the order
## written are the line, its first in front of the booth) are stood down and lined up, `space` metres apart, along
## the line from the booth's front. Every `every` seconds the one at the front walks up; the booth's doors open, it
## goes in and they shut on it; the booth works for `secs` (a pulsing light, `sound`); the doors open and out steps one
## of what it `makes` (in turn), with the entry `out` gives it (its "patrol", "faction" ...), and the doors shut behind
## it; the rest of the line moves up. "needs": the level's systems it runs on (it waits while they are not so). What
## it makes is remembered by the level as anything made in play is; what goes in is gone. Event "robot.remade"
## {"from", "to"}. Added by Prop when its entry has "remake". SPEC.md 4.5.
##   "remake": {"takes": ["monoid"], "makes": ["rt_hfm_stylish", "rt_hfm_pink"], "queue": "svelte_line", "space": 1.6,
##              "every": 18, "secs": 4, "sound": "machine_hum", "out": {"patrol": {"route": "catwalk"}}}
class_name PropRemake

enum Step { WAIT, CALL, IN, WORK, OUT }
const DOOR_T := 0.7                # seconds for the doors
const CALL_MAX := 15.0             # one that cannot reach the booth in this long is taken where it stands

var prop: Prop
var level: Level
var r: Dictionary
var powered := true                # its systems as its "needs" asks (LevelSystems tells it, set_enabled)
var step: int = Step.WAIT
var made := 0                      # how many it has made (which of `makes` is next)
var line: Array = []               # the robots waiting, front first
var _t := 0.0
var _slots: Array = []             # where each place in the line is, front first
var _who: Actor = null             # the one at the booth now
var _pulse := 0.0


## Give the prop one (named "Remake").
static func attach(p: Prop) -> PropRemake:
	var rm := PropRemake.new()
	rm.name = "Remake"
	p.add_child(rm)
	rm.setup(p)
	return rm


func setup(p: Prop) -> void:
	prop = p
	level = p.level
	r = p.e["remake"]
	_t = float(r.get("first", r.get("every", 18.0)))
	if r.get("needs") is Dictionary:
		level.systems.watch(self, r["needs"])
	_line_up.call_deferred()                         # once the level's robots are in


## Told by the level's systems whether what it runs on is as its "needs" asks.
func set_enabled(on: bool) -> void:
	powered = on


## The point in front of the booth where the line starts and the new ones step out.
func front() -> Vector3:
	var fwd := prop.global_transform.basis.z         # a piece faces its local +z (PropParts)
	var depth: float = float(prop.meta.get("solid", [1.0, 1.0, 1.0])[2])
	return prop.global_position + fwd * (depth * 0.5 + 0.9)


## Lay out the places in the line, and stand the robots waiting in it into them, nearest the front first.
func _line_up() -> void:
	var pts: Array = [front()]
	var cells: Array = level.tags.get(str(r.get("queue", "")), [])
	for c in cells:
		pts.append(level.center(c, prop.global_position.y))
	var space := float(r.get("space", 1.6))
	var s := 0.0
	for i in range(1, pts.size()):
		var a: Vector3 = pts[i - 1]
		var b: Vector3 = pts[i]
		var seg := a.distance_to(b)
		while s <= seg:
			_slots.append(a.lerp(b, s / maxf(seg, 0.001)))
			s += space
		s -= seg
	for a in level.actors:
		if _waits(a) and cells.has(level.cell_of(a.global_position)):
			line.append(a)
	line.sort_custom(func(p: Actor, q: Actor) -> bool: return _along(p) < _along(q))
	_move_up()


func _waits(a: Variant) -> bool:
	return a is Actor and is_instance_valid(a) and not a.dead and (r.get("takes", []) as Array).has(str(a.e.get("actor", "")))


## How far down the line (in places) one stands.
func _along(a: Actor) -> int:
	var best := 0
	for i in _slots.size():
		if _slots[i].distance_to(a.global_position) < _slots[best].distance_to(a.global_position):
			best = i
	return best


## Each one waiting to its place in the line (the front one's place is the second: the first is the booth's step).
func _move_up() -> void:
	line = line.filter(func(a: Variant) -> bool: return _waits(a) and not a.awake)
	for i in line.size():
		if i + 1 < _slots.size():
			(line[i] as Actor).park(_slots[i + 1])


func _process(dt: float) -> void:
	_t -= dt
	match step:
		Step.WAIT:
			if _t <= 0.0:
				_t = float(r.get("every", 18.0))
				_call()
		Step.CALL:
			if not is_instance_valid(_who) or _who.dead or _who.awake:
				_who = null                          # it died, or was angered, on the way: next time
				step = Step.WAIT
			elif Vector2(_who.global_position.x - front().x, _who.global_position.z - front().z).length() < 1.1 or _t <= 0.0:
				_take()
		Step.IN:
			if _t <= 0.0:
				prop.open_up(0.0)
				step = Step.WORK
				_t = float(r.get("secs", 4.0))
				LM.sound(str(r.get("sound", "machine_hum")), prop.global_position)
		Step.WORK:
			_pulse -= dt
			if _pulse <= 0.0:
				_pulse = 0.5
				Fx.flash(level, prop.global_position + Vector3(0, 1.6, 0), LM.col(r.get("color"), Color(1.0, 0.35, 0.7)), 3.0, 5.0, 0.3)
			if _t <= 0.0:
				_make()
		Step.OUT:
			if _t <= 0.0:
				prop.open_up(0.0)
				step = Step.WAIT
				_t = float(r.get("every", 18.0))


## The one at the front of the line walks up to the booth, which opens for it.
func _call() -> void:
	_move_up()
	if line.is_empty() or not powered:
		return
	_who = line.pop_front()
	_who.park(front())
	prop.open_up(1.0)
	step = Step.CALL
	_t = CALL_MAX
	_move_up()


## In it goes, and is gone.
func _take() -> void:
	level.actors.erase(_who)
	_who.queue_free()
	step = Step.IN
	_t = DOOR_T


## Out steps something new.
func _make() -> void:
	var makes: Array = r.get("makes", [])
	if makes.is_empty():
		step = Step.WAIT
		return
	var kind := str(makes[made % makes.size()])
	made += 1
	var e: Dictionary = {"actor": kind}
	e.merge(r.get("out", {}))
	var at := front()
	var n := level.spawn_thing(e, level.cell_of(at))
	if n != null:
		n.global_position = at
		n.rotation.y = prop.global_rotation.y        # facing out of the booth
		(n as Actor).home = at
	Events.emit("robot.remade", {"from": str(r.get("takes", [""])[0]), "to": kind})
	prop.open_up(1.0)
	step = Step.OUT
	_t = DOOR_T + 1.5


## What it remembers between visits: how many it has made.
func remember() -> Dictionary:
	return {"remade": made} if made > 0 else {}


func recall(rm: Dictionary) -> void:
	made = int(rm.get("remade", made))
