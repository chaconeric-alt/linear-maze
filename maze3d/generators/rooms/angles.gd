extends RefCounted
## RoomAngles - rooms with walls on the slant (the grandeur design's step 5): six-sided, a hall whose four corners are
## cut back to a point at either end, and triangular, a square room cut corner to corner or a long one whose two
## corners at one end are cut back to meet at a point over the other. The cells cut away become rock and the cells
## along the slant are cut across ("diags": a wall across the cell, its outer half rock). Cut once the corridors and
## doors are in, beside the eight-sided rooms' corners (Galleries.cut_corners), so the way the rooms are joined is as
## it was; and only where no doorway or corridor opens on to what is cut. Only where the params ask for it ("shapes"
## "angled": the chance a plain or eight-sided room five cells across or more is tried), on a layout form; its numbers
## its own, so a level without it draws no number more and comes out as it did.
class_name RoomAngles

const CORNERS := GenContext.CORNERS


## Every plain or eight-sided room (not the way in nor the core) at the params' chance: six-sided if it will go, else
## its ways of being triangular in an order of the seed's, the first that will go cut; a room none will go in stays as
## it was.
static func cut(ctx: GenContext) -> void:
	var chance: float = float(ctx.sh.get("angled", 0.0))
	if chance <= 0.0 or ctx.form == "":
		return
	var rng := Dice.derive(ctx.seed_value, "room angles")
	var area_of := {}                                # unit -> its one area (-1 if it has two: a suite)
	for k in ctx.areas.size():
		var u: int = ctx.areas[k]["unit"]
		area_of[u] = k if not area_of.has(u) else -1
	for i in range(1, ctx.rects.size()):
		if i == ctx.last or not ctx.shape[i] in ["rect", "oct"] or int(area_of.get(i, -1)) < 0 or rng.randf() >= chance:
			continue
		var r: Rect2i = ctx.rects[i]
		if mini(r.size.x, r.size.y) < 5:
			continue
		var tries: Array = RoomAngles.triangles(r)
		for k in range(tries.size() - 1, 0, -1):         # shuffled, from the room's own numbers
			var j := rng.randi_range(0, k)
			var t: Variant = tries[k]
			tries[k] = tries[j]
			tries[j] = t
		for plan in RoomAngles.hexagon(r) + tries:      # six-sided first: it goes less often, all four corners clear
			if RoomAngles._fits(ctx, i, r, plan["cuts"]):
				RoomAngles._apply(ctx, r, plan["cuts"])
				ctx.shape[i] = plan["shape"]
				ctx.rooms[ctx.areas[area_of[i]]["room"]]["shape"] = plan["shape"]      # for the test
				break


## The six-sided plan for a room: its four corners cut back towards a point at either end of its long axis. Each cut
## is [corner, k, deepest, along y]: the cells nearer the corner than k (counted along both edges) go, those exactly k
## away are cut across, down the short side no further than `deepest` (an odd short side keeps its middle cell whole:
## a short straight wall at each point).
static func hexagon(r: Rect2i) -> Array:
	var short := mini(r.size.x, r.size.y)
	var k := short / 2 - 1 if short % 2 == 0 else (short - 1) / 2
	var deepest := k if short % 2 == 0 else k - 1
	if 2 * k + 2 > maxi(r.size.x, r.size.y):         # a square one would meet itself
		return []
	var cuts: Array = []
	for cn in CORNERS:
		cuts.append([cn, k, deepest, r.size.x >= r.size.y])
	return [{"shape": "hex", "cuts": cuts}]


## The triangular plans for a room. A square one (or a cell off square): one corner cut back to the far two, the room
## the other half of the square, any corner. A long one: the two corners at one end of its short axis cut back until
## they meet over the far side, the point at either end; only where they reach to within a cell of the far side (a
## room twice as long as it is deep, or nearly), so that it reads as a triangle.
static func triangles(r: Rect2i) -> Array:
	var along_x := r.size.x >= r.size.y
	var long := maxi(r.size.x, r.size.y)
	var short := mini(r.size.x, r.size.y)
	var out: Array = []
	if long - short <= 1:
		for cn in CORNERS:
			out.append({"shape": "tri", "cuts": [[cn, short - 1, short, along_x]]})
	var k := mini(short - 1, (long - 2) / 2)
	if k < short - 2:
		return out
	for end in 2:                                   # the point at the north (west) end, or the south (east)
		var cuts: Array = []
		for cn in CORNERS:
			if (cn[2] if along_x else cn[1]) == end:
				cuts.append([cn, k, short, along_x])
		out.append({"shape": "tri", "cuts": cuts})
	return out


## The cells one cut takes: [[cell, true if cut away, false if cut across]], in the room `r`. A cut is [corner, k,
## deepest, along y]: `deepest` counts down the room's height if the last is true, else along its width.
static func cells_of(r: Rect2i, cut: Array) -> Array:
	var cn: Array = cut[0]
	var k: int = cut[1]
	var out: Array = []
	for dy in k + 1:
		for dx in k + 1 - dy:
			if (dy if cut[3] else dx) > int(cut[2]) and dx + dy == k:
				continue
			var c := Vector2i(r.position.x + dx if cn[1] == 0 else r.end.x - 1 - dx, r.position.y + dy if cn[2] == 0 else r.end.y - 1 - dy)
			out.append([c, dx + dy < k])
	return out


## Will these cuts go in room i: every cell they take its own plain floor with nothing there yet, none taken twice,
## and no doorway or corridor beside any of them outside the room?
static func _fits(ctx: GenContext, i: int, r: Rect2i, cuts: Array) -> bool:
	var seen := {}
	for cut in cuts:
		for e in RoomAngles.cells_of(r, cut):
			var c: Vector2i = e[0]
			if seen.has(c) or ctx.g[c.y][c.x] != "." or ctx.room_of[c.y][c.x] != i or ctx.taken.has(c) or ctx.used.has(c):
				return false
			seen[c] = true
			for d in GenContext.DIRS:
				if not r.has_point(c + d) and ctx.g[c.y + d.y][c.x + d.x] != "#":
					return false
	return true


## Cut them: rock where the cells go, a wall across where they are cut across (its corner the room's).
static func _apply(ctx: GenContext, r: Rect2i, cuts: Array) -> void:
	for cut in cuts:
		for e in RoomAngles.cells_of(r, cut):
			var c: Vector2i = e[0]
			if e[1]:
				ctx.g[c.y][c.x] = "#"
				ctx.room_of[c.y][c.x] = -1
				ctx.cut[c] = true
			else:
				ctx.diags.append({"at": [c.x, c.y], "corner": cut[0][0]})
				ctx.taken[c] = true
				ctx.is_diag[c] = true
