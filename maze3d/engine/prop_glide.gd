extends Node
## PropGlide - a prop that glides round a route for ever (a prop's "glide", E15 of the Robotorium's program spec: the
## crate riding Receiving's belt): {"route": a level tag whose cells, in the order written, make the loop; "speed" in
## metres a second (1.8); "off": a flag, or a list of them, that stops it where it is; "needs": the level's systems
## it runs on, as a thing's "needs" reads ({"gf_conveyor": "on"}): it stops while they are not so, and goes on when
## they are again}. It goes from the middle of one
## cell to the middle of the next and from the last back to the first, starting from the route's cell nearest where
## the prop was put. Where it has got to and whether it has stopped are remembered (Prop.remember). Added by Prop when
## its entry has "glide". SPEC.md 4.5.
class_name PropGlide

var prop: Node3D
var speed := 1.8
var stopped := false               # stopped for good, by an "off" flag
var powered := true                # its systems as its "needs" asks (LevelSystems tells it, set_enabled)
var s := -1.0                      # metres round the loop; below 0 until it has found its place on the route
var waiting := ""                  # the flag it waits for ("when"), until it is set
var once := false                  # along the route once, then stopped at its end
var _points: Array = []            # the route's cell middles, at the prop's height
var _length := 0.0
var _offs: Array = []


## Give the prop one (named "Glide": Prop asks for it to remember and recall it).
static func attach(p: Node3D) -> PropGlide:
	var gl := PropGlide.new()
	gl.name = "Glide"
	p.add_child(gl)
	gl.setup(p)
	return gl


func setup(p: Node3D) -> void:
	prop = p
	var g: Dictionary = p.e["glide"]
	speed = float(g.get("speed", 1.8))
	var o: Variant = g.get("off", [])
	_offs = o if o is Array else [o]
	for f in _offs:
		if Game.has_flag(str(f)):
			stopped = true
	once = bool(g.get("once", false))
	if g.has("when") and not Game.has_flag(str(g["when"])):
		waiting = str(g["when"])
	Game.flag_set.connect(_on_flag)
	if g.get("needs") is Dictionary:
		(p.get("level") as Level).systems.watch(self, g["needs"])


## Told by the level's systems whether what it runs on is as its "needs" asks.
func set_enabled(on: bool) -> void:
	powered = on


func _on_flag(n: String) -> void:
	if _offs.has(n):
		stopped = true
	if n == waiting:
		waiting = ""


## The loop, from the level's tag, once the prop stands where it was put.
func _route() -> void:
	var lv: Node = prop.get("level")
	var cells: Array = lv.tags.get(str(prop.e["glide"].get("route", "")), [])
	var y: float = prop.global_position.y
	for c in cells:
		_points.append(lv.center(c, y))
	_length = 0.0
	for i in _points.size():
		if once and i == _points.size() - 1:
			break                                      # (once: no way back from the last to the first)
		_length += (_points[i] as Vector3).distance_to(_points[(i + 1) % _points.size()])
	if s >= 0.0 or _points.size() < 2:
		return
	var best := 0                                  # where it starts: the route's point nearest the prop
	for i in _points.size():
		if (_points[i] as Vector3).distance_to(prop.global_position) < (_points[best] as Vector3).distance_to(prop.global_position):
			best = i
	s = _along(best)


## Metres round the loop to point i.
func _along(i: int) -> float:
	var d := 0.0
	for k in i:
		d += (_points[k] as Vector3).distance_to(_points[k + 1])
	return d


## The point `d` metres round the loop.
func at(d: float) -> Vector3:
	d = fposmod(d, _length)
	for i in _points.size():
		var a: Vector3 = _points[i]
		var b: Vector3 = _points[(i + 1) % _points.size()]
		var seg := a.distance_to(b)
		if d <= seg:
			return a.lerp(b, d / maxf(seg, 0.001))
		d -= seg
	return _points[0]


func _physics_process(dt: float) -> void:
	if _points.is_empty():
		_route()
		if _points.size() < 2:
			set_physics_process(false)
			return
		prop.global_position = at(s)
	if stopped or not powered or waiting != "":
		return
	if once and s + speed * dt >= _length:
		s = _length - 0.001
		stopped = true                                 # at the end of its way, for good
	else:
		s = fposmod(s + speed * dt, _length)
	prop.global_position = at(s)


func remember() -> Dictionary:
	return {"glide": snappedf(maxf(s, 0.0), 0.01), "glide_stopped": stopped} if s >= 0.0 else {}


func recall(r: Dictionary) -> void:
	if r.has("glide"):
		s = float(r["glide"])
	stopped = stopped or bool(r.get("glide_stopped", false))
