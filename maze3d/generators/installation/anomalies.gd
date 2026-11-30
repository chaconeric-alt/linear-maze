extends RefCounted
## InstallationAnomalies - the anomaly budget (SPEC 6.4; the grandeur design's step 6: "at most one memorable anomaly
## in a place, rarely two"). What a room type may hold of its "anomalous" tier is not drawn room by room: a place has an
## anomaly now and then ("anomaly_rules" "budget" "first": the chance) and, with one, rarely a second ("second"), never
## more. Each is a set piece in a written room whose type has an anomalous tier and that has room for it (not the way
## in or the core, nor one with a name that changes its look, nor one that has one already: the seed's pick), put in
## before the room's things: one of that tier alone on the free floor
## nearest the room's middle with free floor all round it, kept clear (`taken`) so it can be walked round; tagged (TAG:
## nothing later takes it away, and the test finds it); the room lit as the rules' "look" "lights" say; and a memo
## about it against a wall in the rules' "words" ("memo_title", "memo"; tagged MEMO).
class_name InstallationAnomalies

const TAG := "anomaly"
const MEMO := "anomaly_memo"


## The place's anomalies put in, from a stream of their own (`installation anomalies`), once its grand architecture is
## in and before its rooms' things (`where`: InstallationPlace's areas, with their written rooms); `contents` writes
## the memo in the place's words. How many there are.
static func lay(ctx: GenContext, where: Array, arch: Dictionary, contents: InstallationContents) -> int:
	ctx.stage("installation anomalies")
	contents.rng = ctx.rng
	var rules: Dictionary = LM.defs.get("anomaly_rules", {})
	var open: Array = []                          # [area, its type's anomalous tier] for each room that may have one
	for i in ctx.areas.size():
		var a: Dictionary = ctx.areas[i]
		var room: Dictionary = where[i].get("room", {})
		var role: Dictionary = arch.get("roles", {}).get(str(room.get("role", "")), {})
		var tier: Array = role.get("contents", {}).get("anomalous", [])
		if a["unit"] != 0 and a["unit"] != ctx.last and not tier.is_empty() and not role.get("core", false) \
			and not room.has("look") and InstallationAnomalies._middle(ctx, a).x >= 0:      # (a name's look is its own)
			open.append([a, tier])
	var n := 0
	for chance in [float(rules.get("budget", {}).get("first", 0.0)), float(rules.get("budget", {}).get("second", 0.0))]:
		if open.is_empty() or ctx.rng.randf() >= chance:
			break
		var pick: Array = open.pop_at(ctx.rng.randi() % open.size())
		n += 1 if InstallationAnomalies._set_piece(ctx, pick[0], pick[1], rules, contents) else 0
	return n


## One set piece in the room (see the top of this file); false if the room has no free floor for it.
static func _set_piece(ctx: GenContext, a: Dictionary, tier: Array, rules: Dictionary, contents: InstallationContents) -> bool:
	var e: Variant = tier[ctx.rng.randi() % tier.size()]
	var t: Dictionary = (e as Dictionary).duplicate(true) if e is Dictionary else {"prop": str(e)}
	var at := InstallationAnomalies._middle(ctx, a)
	if at.x < 0:
		return false
	t.merge({"at": [at.x, at.y], "face": "s", "tag": TAG}, true)
	ctx.used[at] = true
	ctx.things.append(t)
	for dy in [-1, 0, 1]:                         # the floor round it kept clear, to walk round it by
		for dx in [-1, 0, 1]:
			if dx != 0 or dy != 0:
				ctx.taken[at + Vector2i(dx, dy)] = true
	var room: Dictionary = ctx.rooms[a["room"]]
	var lights: Dictionary = room.get("lights", {}).duplicate()
	lights.merge(rules.get("look", {}).get("lights", {}), true)
	room["lights"] = lights
	var m: Dictionary = contents.panel("memo")
	var w: Dictionary = contents.words.duplicate()    # the place's words, and the rules' over them
	w.merge(rules.get("words", {}), true)
	if m.get("use") is Dictionary:
		m["use"]["title"] = InstallationWords.line("memo_title", w, ctx.rng)
		m["use"]["text"] = InstallationWords.line("memo", w, ctx.rng)
	m["tag"] = MEMO
	InstallationPut.put(ctx, a, m)
	return true


## The cell of the room nearest its middle with free plain floor all round it as well as under it (so the piece can
## be walked round and never cuts the room in two), not beside a doorway; (-1, -1) if none.
static func _middle(ctx: GenContext, a: Dictionary) -> Vector2i:
	var near := InstallationPut.by_doors(ctx)
	var free := {}
	for c in InstallationPut.floor_of(ctx, a):
		if not ctx.used.has(c) and not near.has(c):
			free[c] = true
	var mid := Vector2((a["rect"] as Rect2i).get_center())
	var best := Vector2i(-1, -1)
	for c in free:
		var ring := true
		for dy in [-1, 0, 1]:
			for dx in [-1, 0, 1]:
				ring = ring and free.has(c + Vector2i(dx, dy))
		if ring and (best.x < 0 or Vector2(c).distance_squared_to(mid) < Vector2(best).distance_squared_to(mid)):
			best = c
	return best
