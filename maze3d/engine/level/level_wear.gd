## LevelWear - what a place's later life left on its surfaces (SPEC 4.14): the level's "wear" (parts of it burned,
## flooded, overgrown or decayed, each spilling a little way out through its doors) drawn into a damage map, and its
## "mark" things (a scorch, soot up a wall, a leak, a painted sigil); then one overlay material that reads them
## (engine/shaders/wear.gdshader) put over every model and tile that stands where there is any wear, so it runs on
## across the floor, the walls and the furniture alike. Monsters, pickups and the water are left out: they move, or
## are not the place itself.
class_name LevelWear
extends RefCounted

const SHADER := preload("res://engine/shaders/wear.gdshader")
const RES := 4                                   # map texels to a cell's side: walls take the colour of their own room
const KINDS := ["burn", "water", "growth", "decay"]
const MARKS := {"scorch": 1, "soot": 2, "leak": 3, "sigil": 4}
const MAX_MARKS := 24                            # (the shader's arrays)

var level: Level
var ld: LevelData
var marks: Array = []                            # [Vector4 at (x, y, z, size), Vector4 (kind, out x, out z, strength)]
var material: ShaderMaterial
var _cells: Dictionary = {}                      # Vector2i -> Color: how worn each open cell is (r burn ... a decay)
var _lines: Dictionary = {}                      # Vector2i -> the old water line, metres over its floor
var _box := Rect2i()                             # the cells with any wear, and one round them


func _init(lv: Level, data: LevelData) -> void:
	level = lv
	ld = data


## A "mark" thing: where it is and which way its wall faces, kept for the shader. A wall mark ("wall": "n") sits on
## that wall of its cell, facing into the room; a floor mark in the middle of the cell (and its "offset").
func add_mark(e: Dictionary, p: Vector2i, s: int) -> void:
	if marks.size() >= MAX_MARKS or not MARKS.has(e.get("mark", "")):
		push_warning("Level %s: mark '%s' not made" % [ld.data.get("id"), e.get("mark", "")])
		return
	var c := ld.cell_s(p.x, p.y, s)
	var pos := ld.center(p, float(c.get("f", s)) * ld.H) + LM.vec(e.get("offset"), Vector3.ZERO)
	var out := Vector2.ZERO
	if e.has("wall"):
		var d: Vector2i = LevelData.DIRS[LevelData.DIR_NAMES.get(e["wall"], 0)]
		pos += Vector3(d.x, 0, d.y) * (ld.C / 2.0)
		out = Vector2(-d.x, -d.y)
	marks.append([Vector4(pos.x, pos.y, pos.z, float(e.get("size", 2.0))),
		Vector4(MARKS[e["mark"]], out.x, out.y, float(e.get("strength", 1.0)))])
	_box = _box.merge(Rect2i(p - Vector2i(2, 2), Vector2i(5, 5))) if _box.has_area() else Rect2i(p - Vector2i(2, 2), Vector2i(5, 5))


## After the things are in: the map drawn and the overlay put over what stands in the worn part. Nothing if the
## level has no wear and no marks.
func apply() -> void:
	var areas: Array = ld.data.get("wear", [])
	if areas.is_empty() and marks.is_empty():
		return
	for a in areas:
		_area(a)
	material = ShaderMaterial.new()
	material.shader = SHADER
	_maps()
	material.set_shader_parameter("mark_count", marks.size())
	var at := PackedVector4Array()
	var kind := PackedVector4Array()
	for m in marks:
		at.append(m[0])
		kind.append(m[1])
	for i in range(marks.size(), MAX_MARKS):
		at.append(Vector4.ZERO)
		kind.append(Vector4.ZERO)
	material.set_shader_parameter("mark_at", at)
	material.set_shader_parameter("mark_kind", kind)
	_cover(level)


## How worn each open cell is: the area's own cells in full (its "cells", or every open cell of its "rect"), then out
## through open cells and doors (never through a wall) for "spill" cells, fading as it goes.
func _area(a: Dictionary) -> void:
	var s := int(a.get("level", 0))
	var col := Color(float(a.get("burn", 0.0)), float(a.get("water", 0.0)), float(a.get("growth", 0.0)), float(a.get("decay", 0.0)))
	var spill := int(a.get("spill", 1))
	var dist: Dictionary = {}
	var todo: Array = []
	var own: Array = a.get("cells", []).map(func(c: Array) -> Vector2i: return Vector2i(int(c[0]), int(c[1])))
	if a.has("rect"):
		var r: Array = a["rect"]
		for y in range(int(r[1]), int(r[1]) + int(r[3])):
			for x in range(int(r[0]), int(r[0]) + int(r[2])):
				own.append(Vector2i(x, y))
	for c in own:
		if _open(c, s) and not dist.has(c):
			dist[c] = 0
			todo.append(c)
	while not todo.is_empty():
		var q: Vector2i = todo.pop_front()
		if dist[q] >= spill:
			continue
		for d in 4:
			var nb: Vector2i = q + LevelData.DIRS[d]
			if not dist.has(nb) and _open(nb, s) and not ld.cell_s(q.x, q.y, s)["edges"].has(d):
				dist[nb] = dist[q] + 1
				todo.append(nb)
	for q in dist:
		var k := 1.0 - float(dist[q]) / float(spill + 1)
		var was: Color = _cells.get(q, Color(0, 0, 0, 0))
		_cells[q] = Color(maxf(was.r, col.r * k), maxf(was.g, col.g * k), maxf(was.b, col.b * k), maxf(was.a, col.a * k))
		if col.g > 0.0:
			_lines[q] = float(a.get("line", 1.0))
		var box := Rect2i(q - Vector2i.ONE, Vector2i(3, 3))
		_box = _box.merge(box) if _box.has_area() else box


func _open(p: Vector2i, s: int) -> bool:
	if p.x < 0 or p.y < 0 or p.x >= ld.w or p.y >= ld.h:
		return false
	var c := ld.cell_s(p.x, p.y, s)
	return not c.is_empty() and not c["solid"]


## The two maps, RES texels to a cell. A texel in a wall takes the open cell nearest it, so each face of a wall
## between two rooms wears as its own room does.
func _maps() -> void:
	var wear := Image.create(ld.w * RES, ld.h * RES, false, Image.FORMAT_RGBAH)
	var room := Image.create(ld.w * RES, ld.h * RES, false, Image.FORMAT_RGBAH)
	var edge := Image.create(ld.w * RES, ld.h * RES, false, Image.FORMAT_RH)
	var box := _box.intersection(Rect2i(0, 0, ld.w, ld.h))
	for ty in range(box.position.y * RES, box.end.y * RES):
		for tx in range(box.position.x * RES, box.end.x * RES):
			var c := _nearest_open(Vector2(tx + 0.5, ty + 0.5) / RES)
			if c.x < 0:
				continue
			var cs := ld.cell_s(c.x, c.y, 0)
			var fl := float(cs["f"]) * ld.H
			wear.set_pixel(tx, ty, _cells.get(c, Color(0, 0, 0, 0)))
			room.set_pixel(tx, ty, Color(fl, ld.ceiling_y(c.x, c.y, int(cs["f"])), fl + float(_lines.get(c, 0.0)), 1.0))
			edge.set_pixel(tx, ty, Color(_to_wall(Vector2(tx + 0.5, ty + 0.5) / RES) * ld.C, 0, 0))
	material.set_shader_parameter("wear_map", ImageTexture.create_from_image(wear))
	material.set_shader_parameter("wear_room", ImageTexture.create_from_image(room))
	material.set_shader_parameter("wear_edge", ImageTexture.create_from_image(edge))
	material.set_shader_parameter("wear_origin", Vector2.ZERO)
	material.set_shader_parameter("wear_size", Vector2(ld.w * ld.C, ld.h * ld.C))


## How far a point (in cells) is from the nearest cell that is not open, in cells, up to 3 (moss and damp gather
## along the walls and in the corners).
func _to_wall(at: Vector2) -> float:
	var c := Vector2i(floori(at.x), floori(at.y))
	var best := 3.0
	for dy in range(-3, 4):
		for dx in range(-3, 4):
			var q := c + Vector2i(dx, dy)
			if not _open(q, 0):
				best = minf(best, at.distance_to(Vector2(clampf(at.x, q.x, q.x + 1), clampf(at.y, q.y, q.y + 1))))
	return best


## The open cell at a point (in cells), or the one of its eight neighbours whose square is nearest it; (-1, -1) if none.
func _nearest_open(at: Vector2) -> Vector2i:
	var c := Vector2i(floori(at.x), floori(at.y))
	if _open(c, 0):
		return c
	var best := Vector2i(-1, -1)
	var best_d := 0.75
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var nb := c + Vector2i(dx, dy)
			if _open(nb, 0):
				var near := Vector2(clampf(at.x, nb.x, nb.x + 1), clampf(at.y, nb.y, nb.y + 1))
				if at.distance_to(near) < best_d:
					best_d = at.distance_to(near)
					best = nb
	return best


## The overlay over every mesh in the worn part of the level (and over tiles batched across it: the map keeps the
## rest of them clean), never a monster's, a pickup's or anything under them.
func _cover(n: Node) -> void:
	var world := AABB(Vector3(_box.position.x * ld.C, -1000.0, _box.position.y * ld.C),
		Vector3(_box.size.x * ld.C, 2000.0, _box.size.y * ld.C))
	var on_thing := material.duplicate() as ShaderMaterial          # furniture, doors and machines burn on every side
	on_thing.set_shader_parameter("on_thing", true)
	var stack: Array = [[n, false]]
	while not stack.is_empty():
		var x: Node = stack[-1][0]
		var thing: bool = stack.pop_back()[1] or x is Prop or x is Door or x is Station
		if x is Actor or x is Pickup:
			continue
		if (x is MeshInstance3D or x is MultiMeshInstance3D) and (x as GeometryInstance3D).material_overlay == null:
			var g := x as VisualInstance3D
			if (g.global_transform * g.get_aabb()).intersects(world):
				(x as GeometryInstance3D).material_overlay = on_thing if thing else material
		for c in x.get_children():
			stack.append([c, thing])
