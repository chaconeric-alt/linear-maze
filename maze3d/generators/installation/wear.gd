extends RefCounted
## InstallationWear - what a place's history leaves on its surfaces, not as pieces set down (SPEC 4.14, 6.4; Eric,
## 1 Dec: "replace the previous way in the generator with this approach"). A room under a history (or a name's look)
## has its cells written into the level's "wear" with the history's amounts, and its marks put where they go: a
## scorch anywhere on its floor, soot or a leak on one of its walls, a sigil in its middle. Its furniture is knocked
## over rather than charred away, and a burnt-out wall piece leaves its soot on the wall it hung on.
class_name InstallationWear

const WALL_OF := {"s": "n", "n": "s", "e": "w", "w": "e"}      # a wall piece faces away from the wall it hangs on
const TIP_MAX := Vector2(1.6, 1.3)               # small enough to lie on its side: its widest, its height (metres)


## The look's "wear" over the room's cells (the level's "wear": one entry to a room, its "line" drawn from a range),
## then its "marks", each as many times as its "count" draws.
static func lay(ctx: GenContext, a: Dictionary, ov: Dictionary) -> void:
	var w: Dictionary = ov.get("wear", {})
	if not w.is_empty():
		var e: Dictionary = w.duplicate(true)
		e["cells"] = InstallationWear.cells(ctx, a)
		if w.get("line") is Array:
			e["line"] = snappedf(ctx.rng.randf_range(float(w["line"][0]), float(w["line"][1])), 0.05)
		ctx.wear.append(e)
	for m in ov.get("marks", []):
		var n: Array = m.get("count", [1, 1])
		for k in ctx.rng.randi_range(int(n[0]), int(n[1])):
			InstallationWear._mark(ctx, a, m)


## Every cell of the room that is not rock, as [x, y].
static func cells(ctx: GenContext, a: Dictionary) -> Array:
	var out: Array = []
	var r: Rect2i = a["rect"]
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			if ctx.room_of[y][x] == a["unit"] and ctx.g[y][x] != "#":
				out.append([x, y])
	return out


## One mark in the room where its "at" says ("wall": a cell against one, on that wall; "middle": the floor cell
## nearest the room's middle; "floor": any), its "size" drawn from a range. None if the room has no such place, or
## the level has as many marks as the engine draws.
static func _mark(ctx: GenContext, a: Dictionary, m: Dictionary) -> void:
	var floor := InstallationPut.floor_of(ctx, a)
	if floor.is_empty() or InstallationWear.marks(ctx) >= LevelWear.MAX_MARKS:
		return
	var sz: Variant = m.get("size", 2.0)
	var e := {"mark": str(m["mark"]), "size": snappedf(ctx.rng.randf_range(float(sz[0]), float(sz[1])), 0.1) if sz is Array else float(sz)}
	if m.has("strength"):
		e["strength"] = m["strength"]
	var c: Vector2i = floor[ctx.rng.randi() % floor.size()]
	match str(m.get("at", "floor")):
		"wall":
			var walled: Array = floor.filter(func(q: Vector2i) -> bool: return InstallationPut.wall_side(ctx, q) >= 0)
			if walled.is_empty():
				return
			c = walled[ctx.rng.randi() % walled.size()]
			e["wall"] = GenContext.NAMES[InstallationPut.wall_side(ctx, c)]
		"middle":
			var mid := Vector2((a["rect"] as Rect2i).get_center())
			for q in floor:
				if Vector2(q).distance_to(mid) < Vector2(c).distance_to(mid):
					c = q
	e["at"] = [c.x, c.y]
	ctx.things.append(e)


## A burnt-out wall piece taken down: soot on the wall it hung on, where it hung.
static func soot_where(ctx: GenContext, t: Dictionary) -> void:
	if InstallationWear.marks(ctx) < LevelWear.MAX_MARKS:
		ctx.things.append({"mark": "soot", "at": [int(t["at"][0]), int(t["at"][1])], "wall": WALL_OF.get(str(t.get("face", "s")), "n"),
			"size": 2.4})


## A piece of furniture knocked over: lying on its side, turned 80 to 95 degrees about x or z, no longer solid or in
## the way. As it stood if it is too big, hangs on a wall, spans cells, or has seats, chairs or a footlocker with it.
static func knocked(ctx: GenContext, t: Dictionary) -> Dictionary:
	var m := LM.model_meta(ctx.kit_name, str(t["prop"]))
	var s: Array = m.get("solid", []) if m.get("solid") is Array else []
	if s.size() < 3 or m.get("mount", "") == "wall" or m.has("cells") or float(s[1]) > TIP_MAX.y \
			or maxf(float(s[0]), float(s[2])) > TIP_MAX.x or ["seat", "chairs", "around", "foot", "holds"].any(func(k: String) -> bool: return t.has(k)):
		return t
	var k: Dictionary = t.duplicate(true)
	var ang := snappedf(ctx.rng.randf_range(80.0, 95.0), 1.0) * (1.0 if ctx.rng.randf() < 0.5 else -1.0)
	k["tip"] = [ang, 0] if ctx.rng.randf() < 0.5 else [0, ang]
	k["solid"] = false
	k["blocks"] = false
	return k


## Is there a free cell against a wall in the room, as InstallationPut would put a wall piece there?
static func wall_free(ctx: GenContext, a: Dictionary) -> bool:
	var near := InstallationPut.by_doors(ctx)
	return InstallationPut.floor_of(ctx, a).any(func(c: Vector2i) -> bool:
		return not ctx.used.has(c) and not near.has(c) and InstallationPut.wall_side(ctx, c) >= 0)


## How many marks the level has so far.
static func marks(ctx: GenContext) -> int:
	return ctx.things.filter(func(t: Dictionary) -> bool: return t.has("mark")).size()
