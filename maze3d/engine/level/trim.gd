extends RefCounted
## LevelTrim - a room's "trim" (SPEC 4.1): a coloured band along the foot of its walls and another under its ceiling,
## so one part of a big place can be told from the next at a glance, and where one part ends (the Carbon House's
## sectors: Eric's playtesters, 5 Dec, could not tell which sector they were in or where it began). The bands follow
## every wall of the room, a thin wall's face too, and stop at its doorways, windows and openings. Plain paint by
## default (Eric, 5 Dec: visible enough without glowing); a trim's `glow` makes them glow. Boxes, batched one draw per
## colour; no collision, no shadows.
class_name LevelTrim

const DEPTH := 0.12             # how far a band stands out from the wall's face
const BASE := 0.3               # the band along the foot of the walls, metres high
const TOP := 0.2                # the band under the ceiling
const GLOW := 0.0               # plain, unless the trim asks to glow

var ld: LevelData


func _init(data: LevelData) -> void:
	ld = data


## The bands of every room that has a trim, as children of `holder`. Nothing when no room has one.
func build(holder: Node3D) -> void:
	var by: Dictionary = {}                     # colour and glow -> [colour, glow, transforms]
	for f in ld.floors:
		for y in ld.h:
			for x in ld.w:
				var c := ld.cell(x, y, f)
				if c["solid"] or c["door"] != "":
					continue
				var t := ld.trim_of(c["room"])
				if t.is_empty():
					continue
				_cell(by, t, c, Vector2i(x, y), f)
	for k in by:
		var mmi := LevelBuilder.box_cloud(by[k][2], by[k][0], by[k][1])
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.name = "Trim"
		holder.add_child(mmi)


func _cell(by: Dictionary, t: Dictionary, c: Dictionary, p: Vector2i, f: int) -> void:
	var col := LevelBuilder.tint_of(t.get("color"))
	var glow := float(t.get("glow", GLOW))
	var key := "%s|%s" % [col.to_html(), glow]
	if not by.has(key):
		by[key] = [Color(col.r, col.g, col.b), glow, []]
	var closed: Array = LevelData.DIAG[c["diag"]][0] if c["diag"] != "" else (c["slant"]["closed"] if c.has("slant") else [])
	var top_lv := int(c["height"]) - 1
	var ceil := ld.ceiling_y(p.x, p.y, f + top_lv) - f * ld.H
	for d in 4:
		if d in closed:
			continue
		var base := float(t.get("base", BASE))
		var top := float(t.get("top", TOP))
		if base > 0.0 and _wall(c, p, f, d, 0):
			by[key][2].append(_band(p, f, d, c, base, base / 2.0))
		if top > 0.0 and _wall(c, p, f, d, top_lv):
			by[key][2].append(_band(p, f, d, c, top, ceil - top / 2.0))


## Is there a wall on side d of the cell at storey lv over its floor (the builder's own rule, LevelBuilder._walls)?
func _wall(c: Dictionary, p: Vector2i, f: int, d: int, lv: int) -> bool:
	var edge: String = c["edges"].get(d, "")
	if edge != "":
		return edge != "window" or lv > 0
	var n: Vector2i = p + LevelData.DIRS[d]
	return not ld.open_s(n.x, n.y, f + lv)


## A unit box stretched into a band `tall` metres high, its middle `mid` metres over the floor, on the face of side d.
func _band(p: Vector2i, f: int, d: int, c: Dictionary, tall: float, mid: float) -> Transform3D:
	var hz := Vector3(LevelData.DIRS[d].x, 0, LevelData.DIRS[d].y)
	var face := ld.C / 2.0 - (0.15 if c["edges"].get(d, "") != "" else 0.0)        # a thin wall's face is nearer
	var along := Vector3(absf(hz.z), 0, absf(hz.x))
	var basis := Basis(along * ld.C, Vector3.UP * tall, Vector3(absf(hz.x), 0, absf(hz.z)) * DEPTH)
	var at := ld.center(p, f * ld.H) + hz * (face - DEPTH / 2.0) + Vector3(0, mid, 0)
	return Transform3D(basis, at)
