extends RefCounted
## InstallationFeatures - grand architecture put into a written installation's rooms where they can carry it (SPEC 6.4;
## the grandeur design's step 5: "each feature only where its needs are met"). A room type's "features" name the game's
## features (`defs/features.json`: each a kind, the models it comes in by look, what a room must have to take it) with
## the chance of each; the setting's "look" says which models (a lab's corporate atrium, a works' wired glass).
##   - kind "wall": on the longest straight run of the room's wall with rock behind it, no doorway, no cut corner, no
##     balcony or ramp before it; the biggest of its models that fits the run (its width in cells) and the room's height
##     (its height in storeys), centred on the run. Nothing stands in front of it, no window or door upstairs goes
##     through the wall behind it.
##   - kind "floor": a piece across several cells (its model's "cells"), the tallest the room has the storeys for, on
##     free floor near the room's middle with the room's floor all round it (_on_floor).
##   - kind "row": a colonnade, columns as tall as the room in two rows along it (_in_rows).
##   - kind "ceiling": the room's ceiling its look's glass, lit every third cell (_overhead).
## A feature that runs on power ("power") needs the level's power on: dark without it (Prop.set_enabled, PropPower).
## Placed before the room's things, so they keep clear of it; each room draws from its own stream.
class_name InstallationFeatures

const DIRS := GenContext.DIRS
const NAMES := GenContext.NAMES


## Every written room's features (`where`: InstallationPlace's rooms; `arch`: the setting, resolved; `spine`: the
## programme's spine rooms). A setting with several looks takes one of them for the whole level.
static func place(ctx: GenContext, where: Array, arch: Dictionary, spine: Array) -> void:
	var defs: Dictionary = LM.defs.get("features", {})
	var roles: Dictionary = arch.get("roles", {})
	ctx.stage("installation look")
	var looks: Variant = arch.get("look", "*")
	var look := str(looks[ctx.rng.randi() % looks.size()] if looks is Array else looks)
	for i in ctx.areas.size():
		var a: Dictionary = ctx.areas[i]
		var room: Dictionary = spine[0] if a["unit"] == 0 else (spine[-1] if a["unit"] == ctx.last else where[i]["room"])
		var wants: Dictionary = roles.get(str(room.get("role", "")), {}).get("features", {})
		if wants.is_empty():
			continue
		ctx.stage("installation features %d %s" % [i, a["rect"].position])     # each room its own numbers
		for id in wants:
			if ctx.rng.randf() < float(wants[id]) and defs.has(id):
				InstallationFeatures.put(ctx, a, id, defs[id], look)


## One feature in one room, if it fits there (see the top of this file). False if it does not.
static func put(ctx: GenContext, a: Dictionary, id: String, f: Dictionary, look: String) -> bool:
	var models: Array = f.get("models", {}).get(look, f.get("models", {}).get("*", []))
	if int(a["height"]) < int(f.get("needs", {}).get("storeys", 1)) or models.is_empty():
		return false
	match str(f.get("kind", "")):
		"wall":
			return InstallationFeatures._on_wall(ctx, a, id, f, models)
		"floor":
			return InstallationFeatures._on_floor(ctx, a, id, f, models)
		"row":
			return InstallationFeatures._in_rows(ctx, a, id, models)
		"ceiling":
			return InstallationFeatures._overhead(ctx, a, models)
	return false


## A wall piece: the room's longest run of wall, the biggest model that fits it and the room.
static func _on_wall(ctx: GenContext, a: Dictionary, id: String, f: Dictionary, models: Array) -> bool:
	var best: Array = []
	var side := -1
	for d in 4:
		for run in InstallationFeatures.runs(ctx, a, d):
			if run.size() > best.size():
				best = run
				side = d
	var pick := ""
	var span := 0
	var tall := 0
	for m in models:
		var sz := InstallationFeatures.size_of(ctx, str(m))
		if sz.x <= best.size() and sz.y <= int(a["height"]) and (sz.y > tall or (sz.y == tall and sz.x > span)):
			pick = str(m)
			span = sz.x
			tall = sz.y
	if pick == "":
		return false
	var cells: Array = best.slice((best.size() - span) / 2, (best.size() - span) / 2 + span)
	var along: Vector2i = DIRS[(side + 1) % 4]
	var e := {"prop": pick, "feature": id, "at": [cells[0].x, cells[0].y], "face": NAMES[(side + 2) % 4], "blocks": false,
		"offset": [along.x * (span - 1) * 2.0, 0, along.y * (span - 1) * 2.0]}     # flat on the wall: walk up to it
	if f.get("power", false):
		e["needs"] = {"power": "on"}
	ctx.things.append(e)
	for c in cells:
		ctx.used[c] = true
		ctx.taken[c] = true                       # no landing upstairs before it, nor a pool
		ctx.no_win[c + DIRS[side]] = true
		ctx.no_door_up[c + DIRS[side]] = true
	return true


## A floor piece (a machine, a fountain): the tallest of its models the room has the storeys for, on the block of
## free floor its footprint needs nearest the room's middle, with the room's own floor all round it to walk round it
## by (so never against a wall, nor cutting the room in two).
static func _on_floor(ctx: GenContext, a: Dictionary, id: String, f: Dictionary, models: Array) -> bool:
	var pick := ""
	var tall := 0
	for m in models:
		var sz := InstallationFeatures.size_of(ctx, str(m))
		if sz.y <= int(a["height"]) and sz.y > tall:
			pick = str(m)
			tall = sz.y
	if pick == "":
		return false
	var size := LevelData.cells_of(LM.model_meta(ctx.kit_name, pick), "s")
	var r: Rect2i = a["rect"]
	var mid := Vector2(r.position) + Vector2(r.size - size) / 2.0
	var best := Vector2i(-1, -1)
	var lofts := InstallationFeatures._lofted(ctx)
	for y in range(r.position.y + 1, r.end.y - size.y):
		for x in range(r.position.x + 1, r.end.x - size.x):
			var at := Vector2i(x, y)
			if InstallationFeatures._clear_block(ctx, a, at, size, lofts) and (best.x < 0 or Vector2(at).distance_to(mid) < Vector2(best).distance_to(mid)):
				best = at
	if best.x < 0:
		return false
	var e := {"prop": pick, "feature": id, "at": [best.x, best.y], "face": "s"}
	if f.get("power", false):
		e["needs"] = {"power": "on"}
	ctx.things.append(e)
	for c in LevelData.footprint(best, LM.model_meta(ctx.kit_name, pick), "s"):
		ctx.used[c] = true
		ctx.taken[c] = true                       # nothing on it, no landing over it
	return true


## A block of `size` cells from `at` is the room's own free plain floor, and the ring round it the room's floor too.
static func _clear_block(ctx: GenContext, a: Dictionary, at: Vector2i, size: Vector2i, lofts: Dictionary) -> bool:
	for j in range(-1, size.y + 1):
		for i in range(-1, size.x + 1):
			var c := at + Vector2i(i, j)
			var ring := i < 0 or j < 0 or i >= size.x or j >= size.y
			if ctx.g[c.y][c.x] != "." or ctx.room_of[c.y][c.x] != a["unit"] or ctx.taken.has(c):
				return false
			if not ring and (ctx.used.has(c) or lofts.has(c) or ctx.is_diag.has(c)):
				return false
	return true


## A colonnade: columns as tall as the room (the model of its height; none if it has none), in two rows along its
## length one cell in from its long walls, on every other cell, where the floor is free and plain, with no balcony or
## ramp over it and no doorway beside it. Only in a room at least five cells across and long; four columns at least.
static func _in_rows(ctx: GenContext, a: Dictionary, id: String, models: Array) -> bool:
	var pick := ""
	for m in models:
		if InstallationFeatures.size_of(ctx, str(m)).y == int(a["height"]):
			pick = str(m)
	var r: Rect2i = a["rect"]
	if pick == "" or mini(r.size.x, r.size.y) < 5:
		return false
	var lofts := InstallationFeatures._lofted(ctx)
	var doors := {}
	for dc in ctx.door_cells:
		doors[dc[0]] = true
	var wide := r.size.x >= r.size.y
	var at: Array = []
	for row in 2:
		var off := 1 if row == 0 else (r.size.y if wide else r.size.x) - 2
		for k in range(1, (r.size.x if wide else r.size.y) - 1, 2):
			var c := r.position + (Vector2i(k, off) if wide else Vector2i(off, k))
			if ctx.g[c.y][c.x] == "." and ctx.room_of[c.y][c.x] == a["unit"] and not ctx.used.has(c) and not ctx.taken.has(c) \
				and not lofts.has(c) and not ctx.is_diag.has(c) and not InstallationFeatures._by_door(c, doors):
				at.append(c)
	if at.size() < 4:
		return false
	for c in at:
		ctx.things.append({"prop": pick, "feature": id, "at": [c.x, c.y], "face": "s"})
		ctx.used[c] = true
	return true


## Is there a doorway within a cell of c (round it, corners too)?
static func _by_door(c: Vector2i, doors: Dictionary) -> bool:
	for j in range(-1, 2):
		for i in range(-1, 2):
			if doors.has(c + Vector2i(i, j)):
				return true
	return false


## A glass ceiling: the room's ceiling its look's glass (`models`: the plain tile, then the lit one), the lit one where
## its lights go, every third cell.
static func _overhead(ctx: GenContext, a: Dictionary, models: Array) -> bool:
	if models.size() < 2:
		return false
	var e: Dictionary = ctx.rooms[a["room"]]
	e["ceiling"] = [str(models[0])]
	e["lights"] = {"tile": str(models[1]), "every": 3, "dead": 0.0}
	return true


## The room's runs of wall on side d, each a list of its cells in order along DIRS[d + 1]: cells of the room's own
## plain floor, free, with no cut corner, balcony or ramp, and rock (not a doorway) behind them on that side.
static func runs(ctx: GenContext, a: Dictionary, d: int) -> Array:
	var r: Rect2i = a["rect"]
	var along: Vector2i = DIRS[(d + 1) % 4]
	var cells: Array = []
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var c := Vector2i(x, y)
			if ctx.g[(c + DIRS[d]).y][(c + DIRS[d]).x] == "#" and not r.has_point(c + DIRS[d]):
				cells.append(c)
	cells.sort_custom(func(p: Vector2i, q: Vector2i) -> bool: return p.x * along.x + p.y * along.y < q.x * along.x + q.y * along.y)
	var lofts := InstallationFeatures._lofted(ctx)
	var out: Array = []
	var run: Array = []
	for c in cells:
		var ok: bool = ctx.g[c.y][c.x] == "." and ctx.room_of[c.y][c.x] == a["unit"] and not ctx.is_diag.has(c) \
			and not ctx.used.has(c) and not ctx.taken.has(c) and not lofts.has(c)
		if ok and (run.is_empty() or run[-1] + along == c):
			run.append(c)
		else:
			if run.size() > 0:
				out.append(run)
			run = [c] if ok else []
	if run.size() > 0:
		out.append(run)
	return out


## A model's size in cells across and storeys up (its "solid": width, height).
static func size_of(ctx: GenContext, model: String) -> Vector2i:
	var s: Array = LM.model_meta(ctx.kit_name, model).get("solid", [4.0, 4.0, 1.0])
	return Vector2i(maxi(1, ceili(float(s[0]) / 4.0 - 0.05)), maxi(1, ceili(float(s[1]) / 4.0 - 0.05)))


## The cells with a balcony or a ramp on them, at any storey.
static func _lofted(ctx: GenContext) -> Dictionary:
	var out := {}
	for dk in ctx.decks:
		out[Vector2i(int(dk["at"][0]), int(dk["at"][1]))] = true
	for rp in ctx.ramps:
		var at: Array = rp.get("at", []) if rp is Dictionary else rp
		if at.size() >= 2:
			out[Vector2i(int(at[0]), int(at[1]))] = true
	return out
