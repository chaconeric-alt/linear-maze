extends RefCounted
## Regrow - the monsters of a place that come back or breed while the player is away, by the place's own rules (Eric's
## playtesters, 5 Dec: "Over time monsters would regenerate somewhat, with rules in any given installation to determine
## which monsters regenerate or multiply, and with something like a 10% chance of regenerating monsters appearing
## (randomly) per day of rest"). Beside Restock, which is a maker's (a station, a nest, a tank); this is the place's.
##   installation (defs "installations") or level data: "regrow": {"returns": ["ch_snorg"], "multiplies": ["ch_cricket"],
##       "chance": 0.1, "most": 1.5}
##   the game's (game.json) "regrow": {"chance": 0.1}: the chance a place's rules give when they do not say
## On a visit, for each day since the level was left (State.day, which moves on a day for each expedition and for each
## day rested in the bunker):
##   - each monster of a kind that `returns`, made by the level's data and killed, comes back where the data put it, at
##     `chance` a day;
##   - each living monster of a kind that `multiplies` (one the data made, or one bred already) breeds one more beside it
##     at `chance` a day, while there are fewer of its kind than `most` times as many as the level's data made.
## The rolls are the world's own (its seed, the monster, the day), so a world comes back the same way every time. A
## safe level (make_safe) stirs no more. The keys of what came back or was bred go out with Restock's
## (level.restocked).
class_name Regrow


## The rules for a level: its installation's "regrow", or its own; {} for none.
static func rules(data: Dictionary) -> Dictionary:
	var inst := Installations.of_level(str(data.get("id", "")))
	var r: Dictionary = data.get("regrow", {})
	if inst != "" and Installations.all()[inst].has("regrow"):
		r = Installations.all()[inst]["regrow"]
	if r.is_empty():
		return {}
	var out: Dictionary = r.duplicate()
	out["chance"] = float(r.get("chance", LM.game.get("regrow", {}).get("chance", 0.1)))
	return out


## Catch the level's monsters up for the days `from` (the day it was left) to `to` (today), in its memory `mem`, before
## its things are made. The keys of what came back or was bred.
static func catch_up(level: Level, mem: Dictionary, from: int, to: int) -> Array:
	var r := Regrow.rules(level.data)
	if r.is_empty() or to <= from or mem.get("safe", false):
		return []
	var seed := State.world_seed()
	var plan: Array = level.spawner.plan().filter(func(st: Dictionary) -> bool: return (st.get("e", {}) as Dictionary).has("actor") and not st["e"].has("station"))
	var back := Regrow._returns(r, mem, plan, seed, from, to)
	return back + Regrow._multiplies(level, r, mem, plan, seed, from, to)


## Did the roll for `what` on `day` come up, at `chance`?
static func rolled(seed: int, what: String, day: int, chance: float) -> bool:
	var dice := RandomNumberGenerator.new()          # (a string's hash alone barely changes from one day to the next)
	dice.seed = ("%d#%s#%d" % [seed, what, day]).hash()
	return dice.randf() < chance


static func _returns(r: Dictionary, mem: Dictionary, plan: Array, seed: int, from: int, to: int) -> Array:
	var kinds: Array = r.get("returns", [])
	var gone: Array = mem.get("gone", [])
	var back: Array = []
	for st in plan:
		if not kinds.has(st["e"]["actor"]) or not gone.has(st["key"]):
			continue
		for day in range(from + 1, to + 1):
			if Regrow.rolled(seed, st["key"], day, r["chance"]):
				gone.erase(st["key"])
				back.append(st["key"])
				break
	return back


static func _multiplies(level: Level, r: Dictionary, mem: Dictionary, plan: Array, seed: int, from: int, to: int) -> Array:
	var bred: Array = []
	if not mem.has("extra"):
		mem["extra"] = {}
	for kind in r.get("multiplies", []):
		var made := plan.filter(func(st: Dictionary) -> bool: return st["e"]["actor"] == kind)
		var cap := int(ceil(made.size() * float(r.get("most", 1.5))))
		for day in range(from + 1, to + 1):
			var parents := Regrow._living(level, mem, made, kind)
			for p in parents:
				if parents.size() + bred.filter(func(b: Array) -> bool: return b[1] == kind and b[2] == day).size() >= cap:
					break
				if Regrow.rolled(seed, p[0], day, r["chance"]):
					var k := "extra:%d" % int(mem.get("extra_n", 0))
					mem["extra_n"] = int(mem.get("extra_n", 0)) + 1
					mem["extra"][k] = {"e": Regrow._young(p[1]), "at": Regrow._beside(level, p[2], k), "yaw": 0.0}
					bred.append([k, kind, day])
	return bred.map(func(b: Array) -> String: return b[0])


## The living monsters of `kind`: those the data made and that are not gone, and those bred or made in play. [key,
## entry, where: [x, y, z]].
static func _living(level: Level, mem: Dictionary, made: Array, kind: String) -> Array:
	var out: Array = []
	var gone: Array = mem.get("gone", [])
	for st in made:
		if not gone.has(st["key"]):
			var at: Variant = mem.get("things", {}).get(st["key"], {}).get("at")
			var p: Vector3 = Vector3(at[0], at[1], at[2]) if at is Array else level.center(st["p"], int(st["e"].get("level", 0)) * level.H)
			out.append([st["key"], st["e"], [p.x, p.y, p.z]])
	for k in mem.get("extra", {}):
		var x: Dictionary = mem["extra"][k]
		if x.get("e", {}).get("actor", "") == kind:
			out.append([k, x["e"], x["at"]])
	return out


## A bred one's entry: its parent's kind and settings, but not its parent's tag, beat or place in a story.
static func _young(e: Dictionary) -> Dictionary:
	var y: Dictionary = e.duplicate(true)
	for k in ["tag", "patrol", "at", "restock", "lounge", "off_duty"]:
		y.erase(k)
	return y


## Beside its parent, in the parent's cell: a metre toward the cell's middle (or from it, if it stands there), one of
## four ways by its key.
static func _beside(level: Level, at: Array, k: String) -> Array:
	var p := Vector3(at[0], at[1], at[2])
	var mid := level.center(level.cell_of(p), p.y)
	var dir := (mid - p)
	if dir.length() < 0.6:
		var ways := [Vector3(1, 0, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(0, 0, -1)]
		dir = ways[absi(k.hash()) % 4]
	var q := p + dir.normalized() * minf(1.0, maxf(dir.length(), 1.0))
	return [q.x, p.y, q.z]
