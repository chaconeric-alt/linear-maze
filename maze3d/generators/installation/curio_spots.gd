extends RefCounted
## CurioSpots - where each thing of a curio goes (InstallationCurios; SPEC 6.4), by its "at":
##   "wall": free floor against a wall, with free floor in front of it, stood back against the wall facing the room;
##   "hang": such a cell, hung on its wall (a wall model, or a sign lettered on it);
##   "middle": the free floor nearest the room's middle with free floor all round it (InstallationAnomalies.middle);
##     what of that ring the curio's other things leave is kept clear once they are in;
##   "along": the next cell along the same wall as the first thing; "beside": a cell beside the first, facing it, "lean"
##     metres nearer; "same": the cell of the thing before it, facing as that does, "back" metres nearer its wall (a
##     poster's slogan, the clerk at a window); "next": free floor beside the thing before it, wherever that is;
##   "elsewhere": free floor in another room; "away": a wall cell in another room (neither the way in nor the core);
##   "grid": a block of "size" by "size" free cells, one copy of the thing on each, its "phase" stepped along the
##     diagonals over its "period" (the dance floor's wave);
##   "trapped": the doorway of a room with a trap in it, the thing facing out of the room (a trap sign over the door).
## Every cell from the generator's stream, in the order the things are listed.
class_name CurioSpots

const DIRS := GenContext.DIRS
const NAMES := GenContext.NAMES
const RING := [Vector2i(-1, -1), Vector2i(0, -1), Vector2i(1, -1), Vector2i(-1, 0), Vector2i(1, 0), Vector2i(-1, 1), Vector2i(0, 1), Vector2i(1, 1)]


## What of thing `t` goes in, placed: [t] with its cell and facing; a grid's copies; [] if the room has no place for it.
## `first` and `last`: the curio's things put so far; `ring`: the cells round its middle, filled here.
static func place(ctx: GenContext, a: Dictionary, t: Dictionary, first: Dictionary, last: Dictionary, ring: Array) -> Array:
	var how := str(t.get("at", "wall"))
	var fat := CurioSpots._cell(first)
	var at := Vector2i(-1, -1)
	match how:
		"grid":
			return CurioSpots._grid(ctx, a, t)
		"trapped":
			return CurioSpots._over_door(ctx, a, t)
		"middle":
			at = InstallationAnomalies.middle(ctx, a)
			if at.x >= 0:
				ring.append_array(RING.map(func(d: Vector2i) -> Vector2i: return at + d))
		"same":
			at = CurioSpots._cell(last)
			var d := NAMES.find(str(last.get("face", "s")))
			t["face"] = last.get("face", "s")
			var back := float(t.get("back", 0.0))
			t["offset"] = [-DIRS[d].x * back, 0, -DIRS[d].y * back]
		"beside":
			at = CurioSpots._near(ctx, a, fat, -1)
			if at.x >= 0:
				var to: Vector2i = fat - at
				t["face"] = NAMES[DIRS.find(to)]
				t["offset"] = [to.x * float(t.get("lean", 0.0)), 0, to.y * float(t.get("lean", 0.0))]
		"along":
			at = CurioSpots._near(ctx, a, fat, InstallationPut.wall_side(ctx, fat) if fat.x >= 0 else -1)
		"next":
			at = CurioSpots._next_to(ctx, CurioSpots._cell(last))
		"elsewhere", "away":
			at = CurioSpots._elsewhere(ctx, a, how == "away")
		_:
			at = CurioSpots._walled(ctx, a)
	for k in ["at", "back", "lean"]:
		t.erase(k)
	if at.x < 0:
		return []
	t["at"] = [at.x, at.y]
	if how != "same":
		ctx.used[at] = true
	var wall := InstallationPut.wall_side(ctx, fat) if how == "along" else InstallationPut.wall_side(ctx, at)
	if how in ["wall", "hang", "along", "away"] and wall >= 0:
		CurioSpots._back_to(ctx, at, wall, t)
	return [t]


static func _cell(t: Dictionary) -> Vector2i:
	return Vector2i(int(t["at"][0]), int(t["at"][1])) if t.get("at") is Array else Vector2i(-1, -1)


## A thing against the wall on side `d` of its cell: facing the room, no window behind it; one that stands is pushed
## back against it by its depth (as InstallationPut stands a room's things), one that hangs hangs on it (and a sign is
## lettered on it).
static func _back_to(ctx: GenContext, at: Vector2i, d: int, t: Dictionary) -> void:
	ctx.no_win[at + DIRS[d]] = true
	t["face"] = NAMES[(d + 2) % 4]
	var meta: Dictionary = LM.model_meta(ctx.kit_name, str(t.get("prop", t.get("station", "")))) if t.has("prop") or t.has("station") else {}
	if meta.is_empty() or meta.get("mount", "") == "wall":
		return
	var push := maxf(0.0, 2.0 - float(meta.get("solid", [1.0, 1.0, 1.0])[2]) / 2.0 - 0.12)     # half a cell, less half its depth
	t["offset"] = [DIRS[d].x * push, 0, DIRS[d].y * push]


## A free cell of the room's floor against a wall, with free floor in front of it, not beside a doorway; or (-1, -1).
static func _walled(ctx: GenContext, a: Dictionary) -> Vector2i:
	var free := CurioSpots._free(ctx, a)
	var ok: Array = free.keys().filter(func(c: Vector2i) -> bool:
		var d := InstallationPut.wall_side(ctx, c)
		return d >= 0 and free.has(c - DIRS[d]))
	return ok[ctx.rng.randi() % ok.size()] if not ok.is_empty() else Vector2i(-1, -1)


## A free cell beside `of`; with `wall` (a direction), one with a wall on that side too. (-1, -1) if none.
static func _near(ctx: GenContext, a: Dictionary, of: Vector2i, wall: int) -> Vector2i:
	if of.x < 0:
		return of
	var free := CurioSpots._free(ctx, a)
	var ok: Array = DIRS.map(func(d: Vector2i) -> Vector2i: return of + d).filter(func(c: Vector2i) -> bool:
		return free.has(c) and (wall < 0 or ctx.g[c.y + DIRS[wall].y][c.x + DIRS[wall].x] == "#"))
	return ok[ctx.rng.randi() % ok.size()] if not ok.is_empty() else Vector2i(-1, -1)


## Free floor beside `of` in the same unit (nothing on it, nothing kept clear, not beside a doorway); (-1, -1) if none.
static func _next_to(ctx: GenContext, of: Vector2i) -> Vector2i:
	if of.x < 0:
		return of
	var near := InstallationPut.by_doors(ctx)
	var ok: Array = DIRS.map(func(d: Vector2i) -> Vector2i: return of + d).filter(func(c: Vector2i) -> bool:
		return ctx.g[c.y][c.x] == "." and ctx.room_of[c.y][c.x] == ctx.room_of[of.y][of.x] and not ctx.used.has(c) \
			and not ctx.taken.has(c) and not near.has(c))
	return ok[ctx.rng.randi() % ok.size()] if not ok.is_empty() else Vector2i(-1, -1)


## A free cell in another room, neither the way in nor the core (`walled`: one against a wall, as "wall"); (-1, -1) if
## there is none.
static func _elsewhere(ctx: GenContext, a: Dictionary, walled: bool) -> Vector2i:
	var others: Array = ctx.areas.filter(func(o: Dictionary) -> bool: return o != a and o["unit"] != 0 and o["unit"] != ctx.last)
	while not others.is_empty():
		var o: Dictionary = others.pop_at(ctx.rng.randi() % others.size())
		if walled:
			var c := CurioSpots._walled(ctx, o)
			if c.x >= 0:
				return c
			continue
		var free: Array = CurioSpots._free(ctx, o).keys()
		if not free.is_empty():
			return free[ctx.rng.randi() % free.size()]
	return Vector2i(-1, -1)


## A grid of copies of `t` on the free block nearest the room's middle (see the top of this file); [] if it has none.
static func _grid(ctx: GenContext, a: Dictionary, t: Dictionary) -> Array:
	var n := int(t.get("size", 3))
	var free := CurioSpots._free(ctx, a)
	var mid: Vector2 = Vector2((a["rect"] as Rect2i).get_center())
	var best := Vector2i(-1, -1)
	for c in free:
		var whole := true
		for k in n * n:
			whole = whole and free.has(c + Vector2i(k % n, k / n))
		if whole and (best.x < 0 or (Vector2(c) + Vector2(n, n) * 0.5).distance_to(mid) < (Vector2(best) + Vector2(n, n) * 0.5).distance_to(mid)):
			best = c
	if best.x < 0:
		return []
	var period := float(t.get("period", 2.0))
	var out: Array = []
	for k in n * n:
		var c := best + Vector2i(k % n, k / n)
		var e := t.duplicate(true)
		for key in ["at", "size"]:
			e.erase(key)
		e["at"] = [c.x, c.y]
		e["phase"] = snappedf(period * float((k % n + k / n) % n) / n, 0.01)
		ctx.used[c] = true
		out.append(e)
	return out


## The doorway of this room, if it has a trap in it, with `t` there facing out (a sign over the door: the room's side
## of the doorway is where it is lettered); [] if it has no trap, or no doorway.
static func _over_door(ctx: GenContext, a: Dictionary, t: Dictionary) -> Array:
	var ours := {}
	for c in InstallationPut.floor_of(ctx, a):
		ours[c] = true
	if not ctx.things.any(func(e: Dictionary) -> bool: return e.has("trap") and ours.has(CurioSpots._cell(e)) and int(e.get("level", 0)) == 0):
		return []
	var doors: Array = ctx.door_cells.filter(func(dc: Array) -> bool: return ours.has((dc[0] as Vector2i) + DIRS[dc[1]]))
	if doors.is_empty():
		return []
	var dc: Array = doors[ctx.rng.randi() % doors.size()]
	t.erase("at")
	t["at"] = [dc[0].x, dc[0].y]
	t["face"] = NAMES[(int(dc[1]) + 2) % 4]
	return [t]


## The room's free floor (nothing on it, not beside a doorway), as a set.
static func _free(ctx: GenContext, a: Dictionary) -> Dictionary:
	var near := InstallationPut.by_doors(ctx)
	var out := {}
	for c in InstallationPut.floor_of(ctx, a):
		if not ctx.used.has(c) and not near.has(c):
			out[c] = true
	return out
