extends RefCounted
## LevelSlants - walls along a straight line at any angle through the cell grid: the Robotorium's 60-degree faces (a cut
## corner, "diag", does 45 degrees only). A level's "faces" (or a floor's, on that floor):
##   [{"from": [-2, 23], "to": [14, -4.7], "level": 0, "open": "right"}]
## in cell units (cell x, y spans x to x+1 and y to y+1; y runs south). "open" is the inside: the side on the right, or
## the left, looking from "from" to "to". A face cuts every open cell its line crosses: such a cell gets a "slant",
##   {"a", "b": the line's ends on the cell's edges, "n": the way the open side lies, "closed": the sides wholly beyond
##    the line, "open": how much of each side (n, e, s, w) is on the open side, 0 to 1, "c": the open part's middle,
##    "poly": the open part's outline, "area": how much of the floor is open}
## all in the cell's own units (0 to 1 from its north-west corner). A cell left with under a quarter of its floor is made
## solid, with a warning. The cells wholly beyond a face are the map's to make solid (levelkit.face does it).
## Read by the builder (the style's wall turned along the line and stretched to it; no wall on a closed side), collision
## (a slab along the line), the walking graph (the cell's point is the open part's middle; a side is passable with at
## least 1.2 m of it open), the trim bands and the map. SPEC.md 4.2.
class_name LevelSlants

const CORNERS := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]     # nw ne se sw: side d runs d to d+1
const MIN_OPEN := 0.25           # of a cell's floor: less, and it is made solid
const EPS := 0.0005


## Every face of the level and its floors, laid on the cells they cross (LevelData.parse, once the map is read).
static func read(ld: LevelData) -> void:
	for fc in ld.data.get("faces", []):
		LevelSlants._face(ld, fc, int(fc.get("level", 0)))
	for fd in ld.data.get("floors", []):
		for fc in fd.get("faces", []):
			LevelSlants._face(ld, fc, int(fc.get("level", fd.get("level", 1))))


static func _face(ld: LevelData, fc: Dictionary, f: int) -> void:
	if not ld.floors.has(f):
		push_warning("Level %s: a face on storey %d, which has no floor" % [ld.data.get("id"), f])
		return
	var p0 := Vector2(float(fc["from"][0]), float(fc["from"][1]))
	var p1 := Vector2(float(fc["to"][0]), float(fc["to"][1]))
	var dv := p1 - p0
	if dv.length() < 0.01:
		return
	var n := Vector2(-dv.y, dv.x).normalized() * (1.0 if str(fc.get("open", "right")) == "right" else -1.0)
	for y in range(maxi(0, floori(minf(p0.y, p1.y)) - 1), mini(ld.h, ceili(maxf(p0.y, p1.y)) + 1)):
		for x in range(maxi(0, floori(minf(p0.x, p1.x)) - 1), mini(ld.w, ceili(maxf(p0.x, p1.x)) + 1)):
			var c := ld.cell(x, y, f)
			if c["solid"]:
				continue
			var s := LevelSlants.cut(Vector2(x, y), p0, n)
			if s.is_empty():
				continue
			if float(s["area"]) < MIN_OPEN:
				c["solid"] = true
				push_warning("Level %s: cell %d,%d is under a quarter open beside its face: made solid" % [ld.data.get("id"), x, y])
				continue
			c["slant"] = s


## The cell whose north-west corner is `o`, cut by the line through `p0` with the open side toward `n`: its slant, or
## {} if the line does not cross it.
static func cut(o: Vector2, p0: Vector2, n: Vector2) -> Dictionary:
	var g: Array = []
	for k in 4:
		g.append((o + CORNERS[k] - p0).dot(n))
	var poly := PackedVector2Array()
	var on: Array = []
	var frac: Array = []
	for k in 4:
		var a: Vector2 = CORNERS[k]
		var b: Vector2 = CORNERS[(k + 1) % 4]
		var ga: float = g[k]
		var gb: float = g[(k + 1) % 4]
		if ga >= -EPS:
			poly.append(a)
		if absf(ga) <= EPS:
			on.append(a)
		if (ga > EPS and gb < -EPS) or (ga < -EPS and gb > EPS):
			var q := a + (b - a) * (ga / (ga - gb))
			poly.append(q)
			on.append(q)
		frac.append(1.0 if ga >= -EPS and gb >= -EPS else (0.0 if ga <= EPS and gb <= EPS else maxf(ga, gb) / absf(ga - gb)))
	if on.size() < 2 or (on[0] as Vector2).distance_to(on[1]) < 0.02 or poly.size() < 3:
		return {}
	var closed: Array = []
	for k in 4:
		if float(frac[k]) <= 0.001:
			closed.append(k)
	return {"a": on[0], "b": on[1], "n": n, "closed": closed, "open": frac, "poly": poly,
		"area": LevelSlants._area(poly), "c": LevelSlants._middle(poly)}


## Where the wall along the line stands in the world, at the floor of storey f: its middle, turned so that its face
## looks to the open side (a wall tile's face looks along its +Z), unscaled.
static func frame(ld: LevelData, x: int, y: int, f: int) -> Transform3D:
	var s: Dictionary = ld.cell(x, y, f)["slant"]
	var m: Vector2 = (Vector2(x, y) + ((s["a"] as Vector2) + (s["b"] as Vector2)) / 2.0) * ld.C
	var nv: Vector2 = s["n"]
	return Transform3D(Basis(Vector3.UP, atan2(nv.x, nv.y)), Vector3(m.x, f * ld.H, m.y))


## How long the wall along the line is, in cells.
static func length(s: Dictionary) -> float:
	return (s["a"] as Vector2).distance_to(s["b"])


## The open part's middle in the world, at height y.
static func middle(ld: LevelData, x: int, y: int, s: Dictionary, at_y: float) -> Vector3:
	var m: Vector2 = (Vector2(x, y) + (s["c"] as Vector2)) * ld.C
	return Vector3(m.x, at_y, m.y)


## Is side d of a slanted cell too little open to walk through (under 1.2 m)?
static func shut(ld: LevelData, s: Dictionary, d: int) -> bool:
	return float(s["open"][d]) * ld.C < 1.2


static func _area(poly: PackedVector2Array) -> float:
	var a := 0.0
	for i in poly.size():
		a += poly[i].cross(poly[(i + 1) % poly.size()])
	return absf(a) / 2.0


static func _middle(poly: PackedVector2Array) -> Vector2:
	var a := 0.0
	var m := Vector2.ZERO
	for i in poly.size():
		var k := poly[i].cross(poly[(i + 1) % poly.size()])
		a += k
		m += (poly[i] + poly[(i + 1) % poly.size()]) * k
	if absf(a) < 1e-6:
		return Vector2(0.5, 0.5)
	return m / (3.0 * a)
