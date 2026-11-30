extends RefCounted
## InstallationCurios - the very Have-Not things (SPEC 6.4; Eric's list of 30 Nov, the grandeur design's step 7): a
## NoSleep machine, the Employee Evaluation Station, a trouble-ticket board with a Monoid at its complaints window, Monty
## Haul, posters for a warlord, words in neon. They are the game's catalogue (defs "curios": what each is made of and
## the rooms it fits; "curio_rules": the budget, the words, the hints), laid once the rooms are furnished, in what room
## is left, from a stream of their own:
##   - A place has the budget's number of "curios" and of "decor" (each a range), each drawn by weight, none twice unless
##     it says "again", none below its "threat" level. Each goes in a room it fits ("rooms": a written room's purpose,
##     "quiet" for a quiet one, "*" any), not the way in or the core; one curio to a room (decor goes where it fits).
##   - Its things go in together, each where its "at" says (`_spot`); if one has no place, none go in, and the next
##     room it fits is tried.
##   - Its words are the place's (its name, its firm) with the rules' over them, and "@" words the place fills (`fills`):
##     its people, its gear, its containers, trouble tickets about what is where.
##   - Every thing it puts is marked "curio" (its id): a history passing over the room leaves it be, and the test finds it.
class_name InstallationCurios

const MARK := "curio"
const DIRS := GenContext.DIRS
const NAMES := GenContext.NAMES
const HINTS := 4                  # trouble tickets written for a place ("@hint1" .. "@hint4")


## The place's curios put in (`where`: InstallationPlace's areas, with their written rooms; `written`: the written level,
## for its name and words). What went where: [{"id", "room": the room it is in, as an index into the level's "rooms"}].
static func lay(ctx: GenContext, where: Array, written: Dictionary, arch: Dictionary, contra: Dictionary) -> Array:
	ctx.stage("installation curios")
	var rules: Dictionary = LM.defs.get("curio_rules", {})
	var cat: Dictionary = LM.defs.get("curios", {})
	var words: Dictionary = arch.get("words", {}).duplicate(true)
	words.merge(contra.get("words", {}), true)
	words.merge(written.get("installation", {}).get("words", {}), true)      # the place's own name and firm
	words.merge(rules.get("words", {}), true)
	var said := Dice.derive(ctx.seed_value, "installation curios said")
	var contents := InstallationContents.new(arch, contra, words, said, ctx.rng)
	var fill := InstallationCurios.fills(ctx, where, written, arch, contra, rules, contents)
	var open := InstallationCurios._rooms(ctx, where)
	var out: Array = []
	var busy := {}                                   # rooms with a curio already
	for kind in ["curios", "decor"]:
		var span: Array = rules.get("budget", {}).get(kind, [0, 0])
		var pool: Array = cat.keys().filter(func(id: String) -> bool:
			return cat[id].get("decor", false) == (kind == "decor") and int(cat[id].get("threat", 1)) <= Threat.of(written))
		for n in ctx.rng.randi_range(int(span[0]), int(span[1])):
			if pool.is_empty():
				break
			var id := InstallationContents.weighted(pool.map(func(k: String) -> Array: return [k, float(cat[k].get("weight", 1))]), {}, ctx.rng)
			var spec: Dictionary = cat[id]
			if not spec.get("again", false):
				pool.erase(id)
			var fit: Array = open.filter(func(r: Array) -> bool:
				return (kind == "decor" or not busy.has(r[0])) and InstallationCurios._fits(spec, r[1]))
			while not fit.is_empty():
				var r: Array = fit.pop_at(ctx.rng.randi() % fit.size())
				if InstallationCurios._put(ctx, ctx.areas[r[0]], id, contents.said_in(spec).get("things", []), fill):
					out.append({"id": id, "room": ctx.areas[r[0]]["room"]})
					if kind == "curios":
						busy[r[0]] = true
					break
	return out


## The rooms a curio may go in: [area index, what it is for: its written room's purpose, or "quiet"], neither the way in
## nor the core.
static func _rooms(ctx: GenContext, where: Array) -> Array:
	var out: Array = []
	for i in ctx.areas.size():
		var u: int = ctx.areas[i]["unit"]
		if u != 0 and u != ctx.last:
			var room: Dictionary = where[i].get("room", {})
			out.append([i, str(room.get("purpose", "")) if not room.is_empty() else "quiet"])
	return out


static func _fits(spec: Dictionary, purpose: String) -> bool:
	var rooms: Array = spec.get("rooms", [])
	return rooms.has("*") or rooms.has(purpose)


## A curio's things in the room, each where it says (`_spot`), or none of them (false).
static func _put(ctx: GenContext, a: Dictionary, id: String, things: Array, fill: Dictionary) -> bool:
	var had := ctx.things.size()
	var marks := {"used": ctx.used.duplicate(), "taken": ctx.taken.duplicate(), "no_win": ctx.no_win.duplicate()}
	var first := {}
	var last := {}
	var ring: Array = []                             # the floor round a thing in the middle, kept clear once its own are in
	for spec in things:
		var t: Dictionary = InstallationCurios.filled(spec, fill)
		if t.has("chance") and ctx.rng.randf() >= float(t["chance"]):
			continue
		t.erase("chance")
		if t.get("prop") is Array:
			t["prop"] = t["prop"][ctx.rng.randi() % t["prop"].size()]
		if not InstallationCurios._spot(ctx, a, t, first, last, ring):
			ctx.things.resize(had)
			ctx.used = marks["used"]
			ctx.taken = marks["taken"]
			ctx.no_win = marks["no_win"]
			return false
		t[MARK] = id
		ctx.things.append(t)
		if first.is_empty():
			first = t
		last = t
	for c in ring:
		if not ctx.used.has(c):
			ctx.taken[c] = true
	return true


## Where one thing of a curio goes, by its "at" (false if the room has no place for it):
##   "wall": on free floor against a wall, with free floor in front of it, turned to the room (as InstallationPut turns);
##   "hang": on such a cell, hung on its wall; "middle": the free floor nearest the middle with free floor all round it
##   (InstallationAnomalies.middle; what of that floor the curio's other things do not take is kept clear); "along": the next cell along the same wall as the first thing;
##   "beside": a cell beside the first, facing it, "lean" metres nearer; "same": the cell of the thing before it,
##   facing as that does, "back" metres nearer its wall (a poster's slogan, the clerk at a window); "elsewhere": free
##   floor in another room, neither the way in nor the core.
static func _spot(ctx: GenContext, a: Dictionary, t: Dictionary, first: Dictionary, last: Dictionary, ring: Array) -> bool:
	var how := str(t.get("at", "wall"))
	var fat := Vector2i(int(first["at"][0]), int(first["at"][1])) if first.has("at") else Vector2i(-1, -1)
	var at := Vector2i(-1, -1)
	match how:
		"middle":
			at = InstallationAnomalies.middle(ctx, a)
			if at.x >= 0:
				for d in [Vector2i(-1, -1), Vector2i(0, -1), Vector2i(1, -1), Vector2i(-1, 0), Vector2i(1, 0), Vector2i(-1, 1), Vector2i(0, 1), Vector2i(1, 1)]:
					ring.append(at + d)
		"same":
			at = Vector2i(int(last["at"][0]), int(last["at"][1]))
			var d := NAMES.find(str(last.get("face", "s")))
			t["face"] = last.get("face", "s")
			var back := float(t.get("back", 0.0))
			t["offset"] = [-DIRS[d].x * back, 0, -DIRS[d].y * back]
		"beside":
			at = InstallationCurios._near(ctx, a, fat, -1)
			if at.x >= 0:
				var to: Vector2i = fat - at
				t["face"] = NAMES[DIRS.find(to)]
				t["offset"] = [to.x * float(t.get("lean", 0.0)), 0, to.y * float(t.get("lean", 0.0))]
		"along":
			at = InstallationCurios._near(ctx, a, fat, InstallationPut.wall_side(ctx, fat) if fat.x >= 0 else -1)
		"elsewhere":
			at = InstallationCurios._elsewhere(ctx, a)
		_:
			at = InstallationCurios._walled(ctx, a)
	for k in ["at", "back", "lean"]:
		t.erase(k)
	if at.x < 0:
		return false
	t["at"] = [at.x, at.y]
	if how != "same":
		ctx.used[at] = true
	var wall := InstallationPut.wall_side(ctx, fat) if how == "along" else InstallationPut.wall_side(ctx, at)
	if how in ["wall", "hang", "along"] and wall >= 0:
		InstallationCurios._back_to(ctx, at, wall, t)
	return true


## A thing against the wall on side `d` of its cell: facing the room, no window behind it; one that stands is pushed
## back against it by its depth (as InstallationPut stands a room's things), one that hangs hangs on it (and a sign is
## lettered on it).
static func _back_to(ctx: GenContext, at: Vector2i, d: int, t: Dictionary) -> void:
	ctx.no_win[at + DIRS[d]] = true
	t["face"] = NAMES[(d + 2) % 4]
	var meta: Dictionary = LM.model_meta(ctx.kit_name, str(t.get("prop", ""))) if t.has("prop") else {}
	if meta.is_empty() or meta.get("mount", "") == "wall":
		return
	var push := maxf(0.0, 2.0 - float(meta.get("solid", [1.0, 1.0, 1.0])[2]) / 2.0 - 0.12)     # half a cell, less half its depth
	t["offset"] = [DIRS[d].x * push, 0, DIRS[d].y * push]


## A free cell of the room's floor against a wall, with free floor in front of it, not beside a doorway; or (-1, -1).
static func _walled(ctx: GenContext, a: Dictionary) -> Vector2i:
	var free := InstallationCurios._free(ctx, a)
	var ok: Array = free.keys().filter(func(c: Vector2i) -> bool:
		var d := InstallationPut.wall_side(ctx, c)
		return d >= 0 and free.has(c - DIRS[d]))
	return ok[ctx.rng.randi() % ok.size()] if not ok.is_empty() else Vector2i(-1, -1)


## A free cell beside `of`; with `wall` (a direction), one with a wall on that side too. (-1, -1) if none.
static func _near(ctx: GenContext, a: Dictionary, of: Vector2i, wall: int) -> Vector2i:
	if of.x < 0:
		return of
	var free := InstallationCurios._free(ctx, a)
	var ok: Array = DIRS.map(func(d: Vector2i) -> Vector2i: return of + d).filter(func(c: Vector2i) -> bool:
		return free.has(c) and (wall < 0 or ctx.g[c.y + DIRS[wall].y][c.x + DIRS[wall].x] == "#"))
	return ok[ctx.rng.randi() % ok.size()] if not ok.is_empty() else Vector2i(-1, -1)


## A free cell in another room, neither the way in nor the core; (-1, -1) if none.
static func _elsewhere(ctx: GenContext, a: Dictionary) -> Vector2i:
	var others: Array = ctx.areas.filter(func(o: Dictionary) -> bool: return o != a and o["unit"] != 0 and o["unit"] != ctx.last)
	while not others.is_empty():
		var free: Array = InstallationCurios._free(ctx, others.pop_at(ctx.rng.randi() % others.size())).keys()
		if not free.is_empty():
			return free[ctx.rng.randi() % free.size()]
	return Vector2i(-1, -1)


## The room's free floor (nothing on it, not beside a doorway), as a set.
static func _free(ctx: GenContext, a: Dictionary) -> Dictionary:
	var near := InstallationPut.by_doors(ctx)
	var out := {}
	for c in InstallationPut.floor_of(ctx, a):
		if not ctx.used.has(c) and not near.has(c):
			out[c] = true
	return out


## What the "@" words of a place are (see the top of this file): "@name"; "@monster1".."@monster3" its people at its
## threat level, "@monster1_name".. what they are called; "@armour" a suit of the next level up (the last at the
## last), "@armour_name", "@armour_cost" (the rules' "prices" "armour" a level); "@shelf", "@box" its containers;
## "@neon" one of the rules' colours; "@hint1".. trouble tickets (CurioHints).
static func fills(ctx: GenContext, where: Array, written: Dictionary, arch: Dictionary, contra: Dictionary, rules: Dictionary,
		contents: InstallationContents) -> Dictionary:
	var f := {"@name": str(written.get("name", "")), "@shelf": contents.container("shelf"), "@box": contents.container("box")}
	var lv := Threat.of(written)
	var who: Array = arch.get("occupants", {}).get("actors", []).filter(func(e: Array) -> bool: return e.size() < 3 or int(e[2]) <= lv)
	var picked: Array = []
	for k in 3:
		var id := InstallationContents.weighted(who, contra.get("bias", {}), ctx.rng)
		for again in 6:                              # three different kinds, where the place has three
			if not picked.has(id):
				break
			id = InstallationContents.weighted(who, contra.get("bias", {}), ctx.rng)
		picked.append(id)
		f["@monster%d" % (k + 1)] = id
		f["@monster%d_name" % (k + 1)] = str(LM.defs.get("actors", {}).get(id, {}).get("name", id))
	var tier := mini(lv + 1, Threat.levels())
	var items: Dictionary = LM.defs.get("items", {})
	var suits: Array = items.keys().filter(func(k: String) -> bool: return items[k].get("armor") is Dictionary and int(items[k].get("tier", 0)) == tier)
	suits.sort()
	if not suits.is_empty():
		f["@armour"] = suits[0]
		f["@armour_name"] = str(items[suits[0]].get("name", suits[0]))
		f["@armour_cost"] = tier * int(rules.get("prices", {}).get("armour", 100))
	var colors: Array = rules.get("neon", {}).get("colors", [[1.0, 0.35, 0.7]])
	f["@neon"] = colors[ctx.rng.randi() % colors.size()]
	var hints := CurioHints.write(ctx, where, rules.get("hints", {}), contents.words, contents.said, HINTS)
	for k in hints.size():
		f["@hint%d" % (k + 1)] = hints[k]
	return f


## `v` with its "@" words put in: a string that is one of them is its value (a number stays a number); one that holds
## them has them in it, the longest first ("@monster1_name" before "@monster1").
static func filled(v: Variant, f: Dictionary) -> Variant:
	if v is String:
		if f.has(v):
			return f[v]
		var s: String = v
		if s.contains("@"):
			var keys: Array = f.keys()
			keys.sort_custom(func(x: String, y: String) -> bool: return x.length() > y.length())
			for k in keys:
				s = s.replace(k, str(f[k]))
		return s
	if v is Array:
		return (v as Array).map(func(x: Variant) -> Variant: return InstallationCurios.filled(x, f))
	if v is Dictionary:
		var d := {}
		for k in v:
			d[k] = InstallationCurios.filled(v[k], f)
		return d
	return v
