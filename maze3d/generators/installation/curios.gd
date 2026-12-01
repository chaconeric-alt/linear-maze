extends RefCounted
## InstallationCurios - the very Have-Not things (SPEC 6.4; Eric's list of 30 Nov, the grandeur design's step 7): a
## NoSleep machine, the Employee Evaluation Station, a trouble-ticket board with a Monoid at its complaints window, Monty
## Haul, posters for a warlord, words in neon. They are the game's catalogue (defs "curios": what each is made of and
## the rooms it fits; "curio_rules": the budget, the words, the hints), laid once the rooms are furnished, in what room
## is left, from a stream of their own:
##   - A place has the budget's number of "curios" and of "decor" (each a range), each drawn by weight, none twice unless
##     it says "again", none below its "threat" level. Each goes in a room it fits ("rooms": a written room's purpose,
##     "quiet" for a quiet one, "*" any), not the way in or the core; one curio to a room (decor goes where it fits).
##   - Its things go in together, each where its "at" says (CurioSpots); if one has no place, or a word the place cannot
##     fill, none go in, and the next room it fits is tried.
##   - Its words are the place's (its name, its firm) with the rules' over them, and "@" words the place fills (`fills`):
##     its people, its gear, its containers, trouble tickets about what is where.
##   - Every thing it puts is marked "curio" (its id): a history passing over the room leaves it be, and the test finds it.
class_name InstallationCurios

const MARK := "curio"
const HINTS := 4                  # trouble tickets written for a place ("@hint1" .. "@hint4")
static var UNFILLED := RegEx.create_from_string("@[a-z]")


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


## A curio's things in the room, each where it says (CurioSpots), or none of them (false).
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
		var put: Array = [] if UNFILLED.search(JSON.stringify(t)) != null else CurioSpots.place(ctx, a, t, first, last, ring)
		if put.is_empty():                           # no place for it here (or a word the place could not fill)
			ctx.things.resize(had)
			ctx.used = marks["used"]
			ctx.taken = marks["taken"]
			ctx.no_win = marks["no_win"]
			return false
		for e in put:
			e[MARK] = id
			ctx.things.append(e)
		if first.is_empty():
			first = put[0]
		last = put[-1]
	for c in ring:
		if not ctx.used.has(c):
			ctx.taken[c] = true
	return true


## What the "@" words of a place are (see the top of this file): "@name"; "@monster1".."@monster3" its people at its
## threat level, "@monster1_name".. what they are called; "@armour" a suit of the next level up (the last at the
## last), "@armour_name", "@armour_cost" (the rules' "prices" "armour" a level); "@shelf", "@box" its containers;
## "@neon" one of the rules' colours; "@hint1".. trouble tickets (CurioHints); "@guard" one of its people that waits in a
## station, "@guard_station" that station (none if it has none: a curio that wants one goes nowhere).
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
	var guards: Array = who.filter(func(e: Array) -> bool: return ctx.stations.has(str(e[0])))     # (drawn last: below)
	var colors: Array = rules.get("neon", {}).get("colors", [[1.0, 0.35, 0.7]])
	f["@neon"] = colors[ctx.rng.randi() % colors.size()]
	var hints := CurioHints.write(ctx, where, rules.get("hints", {}), contents.words, contents.said, HINTS)
	for k in hints.size():
		f["@hint%d" % (k + 1)] = hints[k]
	if not guards.is_empty():
		var g := InstallationContents.weighted(guards, {}, ctx.rng)
		f["@guard"] = g
		f["@guard_station"] = ctx.stations[g]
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
