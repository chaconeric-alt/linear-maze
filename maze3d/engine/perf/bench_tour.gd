extends RefCounted
## BenchTour - the benchmark's walk round a level: a camera of its own at eye height goes from room to room along the
## level's walking graph at a brisk walk, turning to face where it goes, and in each room it stops and looks once all
## the way round, so every wall, every piece of furniture and every light of the place is drawn at some point. The
## player stays where they started (frozen and unhurt), so no trap, pit or way out is set off by the tour, and the
## same level is walked the same way every time. Rooms are visited nearest first; on a level without rooms, patches of
## floor stand in for them. A room that cannot be walked to (behind a locked door, up a lift) is jumped to, as a film
## cuts: what is measured is the drawing of the place, not the way in. When the rooms run out before the time does, it
## walks back the way it came.
class_name BenchTour

const SPEED := 4.0               # metres a second
const LOOK := 3.0                # seconds to look once round where it stops
const TURN := 5.0                # how quickly it turns to face where it is going
const EYE := 1.62                # the player's eye height (Player.EYE)
const PATCH := 8                 # cells a side of the patches of floor that stand in for rooms on a level without them
const CLIMB := 6.0               # a metre up or down counts as this many across, so a floor's rooms are seen before the next

var level: Level
var cam: Camera3D
var points: Array = []           # [Vector3 on the floor, true where it stops to look round, true where it jumps there]
var travelled := 0.0             # metres walked
var stops := 0                   # times it stopped to look round
var _i := 0                      # the leg being walked: points[_i] to points[_i + 1]
var _along := 0.0
var _spin := -1.0                # seconds of looking round left, or -1 while walking
var _yaw := 0.0


func _init(lv: Level, start: Vector3, fov: float) -> void:
	level = lv
	points = route(lv, start)
	cam = Camera3D.new()
	cam.name = "BenchCamera"
	cam.fov = fov
	lv.add_child(cam)
	cam.current = true
	cam.global_position = start + Vector3(0, EYE, 0)


## The way round: from start to the nearest room not yet seen, and on, each leg along the walking graph, or a jump.
static func route(lv: Level, start: Vector3) -> Array:
	var spots := room_spots(lv)
	var out: Array = [[start, false, false]]
	var at := start
	while not spots.is_empty():
		var best := 0
		for i in spots.size():
			if _far(at, spots[i]) < _far(at, spots[best]):
				best = i
		var to: Vector3 = spots[best]
		spots.remove_at(best)
		var leg := lv.path(at, to)
		if leg.size() < 2 and at.distance_to(to) < lv.C:      # it is there already: look round
			out.append([to, true, false])
			at = to
			continue
		if leg.size() < 2 or leg[leg.size() - 1].distance_to(to) > lv.C:
			out.append([to, true, true])
			at = to
			continue
		for j in range(1, leg.size()):
			out.append([leg[j], j == leg.size() - 1, false])
		at = leg[leg.size() - 1]
	return out


static func _far(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length() + absf(a.y - b.y) * CLIMB


## One place in each room on each floor: the open cell nearest the middle of the room's cells (doors and windows left
## out). Floor without a room is taken in patches.
static func room_spots(lv: Level) -> Array:
	var groups := {}             # "room|floor" -> [sum x, sum y, count, cells]
	for f in lv.floors:
		for y in lv.h:
			for x in lv.w:
				var c: Dictionary = lv.cell(x, y, f)
				if c.is_empty() or c["solid"] or c.get("void", false) or c["door"] != "" or c["window"] != "":
					continue
				var room: String = c["room"] if c["room"] != "" else "~%d,%d" % [x / PATCH, y / PATCH]
				var key := "%s|%d" % [room, f]
				if not groups.has(key):
					groups[key] = [0, 0, 0, [], f]
				var g: Array = groups[key]
				g[0] += x
				g[1] += y
				g[2] += 1
				g[3].append(Vector2i(x, y))
	var out: Array = []
	for key in groups:
		var g: Array = groups[key]
		var mid := Vector2(float(g[0]) / g[2], float(g[1]) / g[2])
		var near: Vector2i = g[3][0]
		for p in g[3]:
			if Vector2(p).distance_squared_to(mid) < Vector2(near).distance_squared_to(mid):
				near = p
		out.append(lv.center(near, float(g[4]) * lv.H))
	return out


## One frame of the walk (or of looking round).
func step(dt: float) -> void:
	if points.size() < 2:
		_yaw += TAU * dt / LOOK                      # nowhere to go: look round where it is
		cam.rotation = Vector3(0, _yaw, 0)
		return
	if _spin >= 0.0:
		_spin -= dt
		_yaw += TAU * dt / LOOK
		cam.rotation = Vector3(0, _yaw, 0)
		return
	var a: Vector3 = points[_i][0]
	var b: Vector3 = points[_i + 1][0]
	var d := maxf(a.distance_to(b), 0.001)
	_along += SPEED * dt
	if points[_i + 1][2]:                            # a cut to a room it cannot walk to: no walk, no distance
		_along = d
	else:
		travelled += SPEED * dt
	if _along >= d:
		_along = 0.0
		_i += 1
		if _i >= points.size() - 1:                  # the end of the way round: back the way it came
			_back()
		if points[_i][1]:
			_spin = LOOK
			stops += 1
		a = points[_i][0]
		b = points[_i + 1][0]
		d = maxf(a.distance_to(b), 0.001)
	var go := b - a
	if Vector2(go.x, go.z).length() > 0.01:
		_yaw = lerp_angle(_yaw, atan2(-go.x, -go.z), 1.0 - exp(-TURN * dt))
	cam.global_position = a.lerp(b, _along / d) + Vector3(0, EYE, 0)
	cam.rotation = Vector3(0, _yaw, 0)


## Turn the way round about: the walk back is the same legs the other way, a jump still a jump.
func _back() -> void:
	var jumps: Array = []
	for p in points:
		jumps.append(p[2])
	points.reverse()
	for k in points.size():                          # a jump belonged to the leg into its point; reversed, to the leg out of it
		points[k] = [points[k][0], points[k][1], jumps[points.size() - k] if k > 0 else false]
	_i = 0
