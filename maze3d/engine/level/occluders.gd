extends RefCounted
## LevelOccluders - the level's shell as occluders, so that what stands behind a wall is not drawn (Concourse A's area
## spec, engine need 1: a 112 m hall with shops, back rooms and two more storeys behind its walls; Eric, 10 Dec, "Go
## ahead and do the culling"). Godot's occlusion culling draws the occluders into a small depth picture on the
## processor each frame and leaves out every thing, and every chunk of the shell, wholly behind them.
##
## The occluders are the rock: for each storey from the lowest floor to the top of the tallest room, the cells that are
## solid at that height (LevelData.open_s), merged into as few rectangles as cover them, each a box one storey high; and
## the slab between two storeys where a room stands on top of another (inside the slab the builder draws, between the
## lower room's ceiling tiles and the upper room's floor). Windows, doors, cells a slanted face cuts, and the
## air of a tall room are open, so they occlude nothing. Each box is drawn in by INSET on every side, so it stays behind
## the walls, floors and ceilings that are drawn on its faces and never hides a thing standing against them.
## All of it is one ArrayOccluder3D under one OccluderInstance3D ("Occluders"), made from the data, never baked.
class_name LevelOccluders

const INSET := 0.1               # metres each box stands back from the faces of its cells
const SLAB := 0.18               # how far under a storey's floor its slab's occluder goes: within the slab the builder
#                                  draws there (0.2 m), above the ceiling tiles of the room below (to 0.22 m under it)


## The occluder for a level's data: an OccluderInstance3D, or null for a level with nothing solid in it.
static func build(ld: LevelData) -> OccluderInstance3D:
	var verts := PackedVector3Array()
	var idx := PackedInt32Array()
	var boxes := 0
	var top := LevelOccluders.top(ld)
	for s in range(ld.f_min, top + 1):
		for r in LevelOccluders.rects(ld.w, ld.h, func(x: int, y: int) -> bool: return not ld.open_s(x, y, s)):
			LevelOccluders._box(verts, idx, ld, r, s * ld.H + INSET, (s + 1) * ld.H - INSET)
			boxes += 1
		if s > ld.f_min:                             # the slab under a room that stands on another
			var floor_here := func(x: int, y: int) -> bool:
				var c := ld.cell_s(x, y, s)
				return not c.is_empty() and int(c["f"]) == s and ld.open_s(x, y, s - 1) and not c.get("pit", false)
			for r in LevelOccluders.rects(ld.w, ld.h, floor_here):
				LevelOccluders._box(verts, idx, ld, r, s * ld.H - SLAB, s * ld.H - INSET * 0.3)
				boxes += 1
	if boxes == 0:
		return null
	var occ := ArrayOccluder3D.new()
	occ.set_arrays(verts, idx)
	var oi := OccluderInstance3D.new()
	oi.name = "Occluders"
	oi.occluder = occ
	oi.set_meta("boxes", boxes)
	return oi


## The highest storey any room reaches into.
static func top(ld: LevelData) -> int:
	var t := ld.f_max
	for f in ld.floors:
		for c in ld.floors[f]:
			if not c["solid"]:
				t = maxi(t, int(f) + int(c["height"]) - 1)
	return t


## The cells for which `want` holds, as few rectangles [x, y, w, h] as cover them, greedily: the longest run along a row,
## then down as far as every row below has the same run.
static func rects(w: int, h: int, want: Callable) -> Array:
	var used := PackedByteArray()
	used.resize(w * h)
	var out: Array = []
	for y in h:
		for x in w:
			if used[y * w + x] == 1 or not want.call(x, y):
				continue
			var rw := 1
			while x + rw < w and used[y * w + x + rw] == 0 and want.call(x + rw, y):
				rw += 1
			var rh := 1
			while y + rh < h and LevelOccluders._run(used, w, x, y + rh, rw, want):
				rh += 1
			for j in rh:
				for i in rw:
					used[(y + j) * w + x + i] = 1
			out.append([x, y, rw, rh])
	return out


static func _run(used: PackedByteArray, w: int, x: int, y: int, rw: int, want: Callable) -> bool:
	for i in rw:
		if used[y * w + x + i] == 1 or not want.call(x + i, y):
			return false
	return true


## A box over the cells of rectangle r, from y0 to y1, drawn in by INSET at its sides: eight corners, twelve triangles.
static func _box(verts: PackedVector3Array, idx: PackedInt32Array, ld: LevelData, r: Array, y0: float, y1: float) -> void:
	if y1 <= y0:
		return
	var x0: float = r[0] * ld.C + INSET
	var z0: float = r[1] * ld.C + INSET
	var x1: float = (r[0] + r[2]) * ld.C - INSET
	var z1: float = (r[1] + r[3]) * ld.C - INSET
	var b := verts.size()
	for p in [Vector3(x0, y0, z0), Vector3(x1, y0, z0), Vector3(x1, y0, z1), Vector3(x0, y0, z1),
			Vector3(x0, y1, z0), Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3(x0, y1, z1)]:
		verts.append(p)
	for t in [0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7]:
		idx.append(b + t)
