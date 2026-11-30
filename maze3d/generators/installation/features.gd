extends RefCounted
## InstallationFeatures - grand architecture put into a written installation's rooms where they can carry it (SPEC 6.4;
## the grandeur design's step 5: "each feature only where its needs are met"). A room type's "features" name the game's
## features (`defs/features.json`: each a kind, the models it comes in by look, what a room must have to take it) with
## the chance of each; the setting's "look" says which models (a lab's corporate atrium, a works' wired glass).
##   - kind "wall": on the longest straight run of the room's wall with rock behind it, no doorway, no cut corner, no
##     balcony or ramp before it; the biggest of its models that fits the run (its width in cells) and the room's height
##     (its height in storeys), centred on the run. Nothing stands in front of it, no window or door upstairs goes
##     through the wall behind it.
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
