extends RefCounted
## InstallationOverlays - a place's later life laid over its purpose (SPEC 6.4; the grandeur design's step 6: "one or
## two layers of history over the lot: flooded, burned, a cult moved in, robots still renovating, a scavenger camp,
## overgrown"). The game's overlays (`defs/overlays.json`) say what each does; a setting's "overlays" which suit it, by
## weight. A place on the rooms generator's geometry has one, and a second now and then ("overlay_rules" "layers"
## "second": the chance).
##   - Written (`choose`, `words`, from the written level's own streams): which, its PUBLIC ADDRESS lines among the
##     place's, a line of it in the intro, its memo's words.
##   - Laid (`lay`, once the rooms are furnished): over a wing ("reach" "wing": one cluster's rooms, never the way in
##     or the core, nor another overlay's) or here and there ("place": each room at its "share"), at most "most" rooms.
##     In each of them: its lights ("look" "lights", laid over the room's), the water ("water": its free floor flooded
##     once the rest is in, the level's "fluid" its look), what it left on every surface ("wear": the level's "wear"
##     over the room's cells, SPEC 4.14; "marks": a scorch, soot or a leak on a wall, a sigil in the middle), its
##     furniture stripped ("strip": the share taken away) or knocked over ("tip"), its grand architecture burnt out
##     ("burn_out": features of those ids), its dressing ("dressing": a prop, how many, where: "floor", "wall" (never
##     away from one), "corner" or "shrine", beside the room's grand architecture), who lives there ("contents":
##     the room's own sent away if "swap", the overlay's "actors" in, each given the keys in "with", "loot" left
##     about). Its memo in its first room.
## What the level needs is never touched: panels, cards, anything tagged, containers with loot, the way in, the core;
## nor are the place's curios (InstallationCurios).
class_name InstallationOverlays

const DIRS := GenContext.DIRS
const NAMES := GenContext.NAMES
const ROOMY := 4                                  # a room under an overlay has at least this many cells of free floor


## Which overlays a place of this setting has: one of the setting's by weight, and now and then a second (another).
static func choose(arch: Dictionary, rng: RandomNumberGenerator) -> Array:
	var weights: Dictionary = arch.get("overlays", {})
	var list: Array = weights.keys().filter(func(id: String) -> bool: return LM.defs.get("overlays", {}).has(id)).map(
		func(id: String) -> Array: return [id, float(weights[id])])
	if list.is_empty():
		return []
	var out := [InstallationContents.weighted(list, {}, rng)]
	if rng.randf() < float(LM.defs.get("overlay_rules", {}).get("layers", {}).get("second", 0.0)) and list.size() > 1:
		out.append(InstallationContents.weighted(list.filter(func(e: Array) -> bool: return e[0] != out[0]), {}, rng))
	return out


## The overlays' words in the place's: their PUBLIC ADDRESS lines added to the place's ("pa"); for each, a line for the
## intro and its memo's title and text, written out in the place's words, and the place's name to head the memo:
## [{"id", "intro", "title", "text", "kicker"}].
static func words(ids: Array, place: Dictionary, said: RandomNumberGenerator) -> Array:
	var out: Array = []
	for id in ids:
		var w: Dictionary = LM.defs["overlays"][id].get("words", {})
		place["pa"] = place.get("pa", []) + w.get("pa", [])
		var mine: Dictionary = place.duplicate()
		mine.merge(w, true)
		out.append({"id": id, "intro": InstallationWords.line("intro", mine, said) if w.has("intro") else "",
			"title": InstallationWords.line("memo_title", mine, said) if w.has("memo_title") else "",
			"text": InstallationWords.line("memo", mine, said) if w.has("memo") else "",
			"kicker": InstallationWords.line("name", place, said) if place.has("name") else ""})
	return out


## The written overlays (`written`: from `words`) laid on the rooms (`where`: InstallationPlace's), with `contents` for
## who lives there and the memo's other words: [{"id", "rooms": [the rooms it lies over, as indices into the level's
## "rooms"]}] (names repeat: two quiet rooms can be called the same).
static func lay(ctx: GenContext, where: Array, written: Array, contents: InstallationContents) -> Array:
	var out: Array = []
	var held := {}                                # areas already under an overlay
	for ow in written:
		var ov: Dictionary = LM.defs.get("overlays", {}).get(str(ow.get("id", "")), {})
		if ov.is_empty():
			continue
		ctx.stage("installation history %s" % ow["id"])
		contents.rng = ctx.rng
		var areas := InstallationOverlays._region(ctx, where, ov, held)
		var rooms: Array = []
		for i in areas:
			held[i] = true
			InstallationOverlays._room(ctx, ctx.areas[i], ov, contents)
			if not rooms.has(ctx.areas[i]["room"]):
				rooms.append(ctx.areas[i]["room"])
		for i in areas if str(ow.get("text", "")) != "" else []:     # its memo in the first of its rooms with room for it
			if InstallationOverlays._memo(ctx, ctx.areas[i], ow, contents):
				break
		for i in areas if ov.get("look", {}).get("water", false) else []:      # last: the memo needs dry floor
			InstallationOverlays._flood(ctx, ctx.areas[i], ov["look"].get("fluid", {}))
		out.append({"id": ow["id"], "rooms": rooms})
	return out


## The areas an overlay lies over (see the top of this file), in order, at most its "most".
static func _region(ctx: GenContext, where: Array, ov: Dictionary, held: Dictionary) -> Array:
	var open := func(i: int) -> bool:
		var u: int = ctx.areas[i]["unit"]
		return u != 0 and u != ctx.last and not held.has(i)
	var roomy := func(i: int) -> bool:            # floor enough left for who and what it brings
		return InstallationOverlays._free(ctx, ctx.areas[i]) >= ROOMY
	var out: Array = []
	if str(ov.get("reach", "wing")) == "wing":
		var wings := {}                           # a cluster's block -> its areas
		for i in where.size():
			var b: Dictionary = where[i]["block"]
			if str(b.get("cluster", "")) != "":
				var key := "%s %s" % [b.get("cluster", ""), b.get("name", "")]
				wings[key] = wings.get(key, []) + [i]
		var keys: Array = wings.keys().filter(func(k: String) -> bool: return wings[k].all(open))
		if not keys.is_empty():
			out = wings[keys[ctx.rng.randi() % keys.size()]].filter(roomy)
	if out.is_empty():                            # here and there (and a wing that has nowhere to go)
		for i in ctx.areas.size():
			if open.call(i) and ctx.rng.randf() < float(ov.get("share", 0.35)) and roomy.call(i):
				out.append(i)
	return out.slice(0, int(ov.get("most", 4)))


## One room under an overlay (see the top of this file).
static func _room(ctx: GenContext, a: Dictionary, ov: Dictionary, contents: InstallationContents) -> void:
	InstallationOverlays.over(ctx, a, ov, false)
	var c: Dictionary = ov.get("contents", {})               # who lives there first: they matter more than the dressing
	if c.get("swap", false):
		ctx.things = ctx.things.filter(func(t: Dictionary) -> bool:            # (one the level needs stays: tagged)
			return not (t.has("actor") and not t.has("tag") and not t.has("curio") and InstallationOverlays._in(ctx, a, t)))
	var span: Array = c.get("count", [0, 0])
	for k in ctx.rng.randi_range(int(span[0]), int(span[1])) if c.has("actors") else 0:
		for t in contents.occupant(InstallationContents.weighted(c["actors"], {}, ctx.rng)):
			if t.has("actor") and not t.has("station"):
				t.merge(c.get("with", {}).duplicate(true), true)       # what the history did to them (a glorphed death)
			InstallationPut.put(ctx, a, t)
	InstallationOverlays.dress(ctx, a, ov)
	var loot: Array = c.get("loot", [0, 0])
	for k in ctx.rng.randi_range(int(loot[0]), int(loot[1])):
		InstallationPut.put(ctx, a, {"item": InstallationContents.weighted(contents.arch.get("loot", []), {}, ctx.rng), "rest": true})


## A room under a look, an overlay's or a name's (InstallationNames): its "look" "lights" laid over the room's, its
## furniture stripped and knocked over and its grand architecture burnt out as it says (_clear), its wear and marks
## (InstallationWear), then, if `dressed`, its dressing.
static func over(ctx: GenContext, a: Dictionary, ov: Dictionary, dressed := true) -> void:
	var e: Dictionary = ctx.rooms[a["room"]]
	var lights: Dictionary = e.get("lights", {}).duplicate()
	lights.merge(ov.get("look", {}).get("lights", {}), true)
	if not lights.is_empty():
		e["lights"] = lights
	InstallationOverlays._clear(ctx, a, ov)
	InstallationWear.lay(ctx, a, ov)
	if dressed:
		InstallationOverlays.dress(ctx, a, ov)


## The look's "dressing" in the room, each piece as many times as its "count" draws, where its "at" says.
static func dress(ctx: GenContext, a: Dictionary, ov: Dictionary) -> void:
	for d in ov.get("dressing", []):
		var dn: Array = d.get("count", [1, 1])
		for k in ctx.rng.randi_range(int(dn[0]), int(dn[1])):
			InstallationOverlays._dress(ctx, a, str(d["prop"]), str(d.get("at", "floor")))


## Its furniture stripped ("strip": taken away) or knocked over ("tip", once "char": a piece small enough lying on
## its side), its grand architecture burnt out ("burn_out": a wall piece taken down and soot left where it hung, a
## floor piece left standing, broken: dark and still); only what the level does not need (see the top of this file).
static func _clear(ctx: GenContext, a: Dictionary, ov: Dictionary) -> void:
	var keep: Array = []
	var burn: Array = ov.get("burn_out", [])
	var tip := float(ov.get("tip", ov.get("char", 0.0)))
	for t in ctx.things:
		if not InstallationOverlays._in(ctx, a, t) or not t.has("prop") or t.has("tag") or t.has("holds") or t.has("use") \
			or t.has("actor") or t.has("station") or t.has("curio"):
			keep.append(t)
			continue
		if t.has("feature"):
			if not burn.has(t["feature"]):
				keep.append(t)
			elif LM.model_meta(ctx.kit_name, str(t["prop"])).get("mount", "") == "wall":
				InstallationWear.soot_where(ctx, t)
			else:
				keep.append(t.merged({"broken": true}))
			continue
		var x := ctx.rng.randf()
		if x < tip:
			keep.append(InstallationWear.knocked(ctx, t))
		elif x >= tip + float(ov.get("strip", 0.0)):
			keep.append(t)
		else:                                     # taken away: its cell free again for the overlay's own
			ctx.used.erase(Vector2i(int(t["at"][0]), int(t["at"][1])))
	for t in keep:                                # (but not a cell something else still stands on)
		if t.has("at") and int(t.get("level", 0)) == 0 and InstallationOverlays._in(ctx, a, t):
			ctx.used[Vector2i(int(t["at"][0]), int(t["at"][1]))] = true
	ctx.things = keep


## One piece of an overlay's dressing in the room, where it says (see the top of this file); none if no room for it.
static func _dress(ctx: GenContext, a: Dictionary, prop: String, at: String) -> void:
	match at:
		"corner":
			InstallationPut.dress(ctx, a, [prop], 1, 2)
		"shrine":
			var by := InstallationOverlays._by_feature(ctx, a)
			if by.x < 0:
				InstallationOverlays._dress(ctx, a, prop, "floor")
			else:
				ctx.used[by] = true
				ctx.things.append({"prop": prop, "at": [by.x, by.y], "face": "s", "blocks": false})
		_:
			var mount: bool = LM.model_meta(ctx.kit_name, prop).get("mount", "") == "wall"
			if mount and not InstallationWear.wall_free(ctx, a):      # a piece that hangs on a wall goes nowhere else
				return
			if InstallationPut.put(ctx, a, {"prop": prop, "at": "wall" if at == "wall" or mount else "", "blocks": false}) and mount:
				InstallationOverlays._hang(ctx, ctx.things[-1])


## A wall piece of dressing turned from its wall (the first of north, west, east, south that is rock, as the level
## hangs it), and no window or door upstairs put through that wall.
static func _hang(ctx: GenContext, e: Dictionary) -> void:
	var c := Vector2i(int(e["at"][0]), int(e["at"][1]))
	for d in [0, 3, 1, 2]:
		var w: Vector2i = c + DIRS[d]
		if ctx.g[w.y][w.x] == "#":
			e["face"] = NAMES[(d + 2) % 4]
			ctx.no_win[w] = true
			ctx.no_door_up[w] = true
			return


## A free plain cell of the room beside one of its grand architecture's (a machine, a fountain), or (-1, -1).
static func _by_feature(ctx: GenContext, a: Dictionary) -> Vector2i:
	for t in ctx.things:
		if t.has("feature") and InstallationOverlays._in(ctx, a, t):
			var at := Vector2i(int(t["at"][0]), int(t["at"][1]))
			for c in InstallationPut.floor_of(ctx, a):
				if not ctx.used.has(c) and absi(c.x - at.x) <= 2 and absi(c.y - at.y) <= 2:
					return c
	return Vector2i(-1, -1)


## The room's free plain floor under water (what stands in it stays dry: an island), the level's water its look.
static func _flood(ctx: GenContext, a: Dictionary, fluid: Dictionary) -> void:
	var busy := {ctx.start: true}
	for t in ctx.things:
		if t.has("at") and int(t.get("level", 0)) == 0:
			busy[Vector2i(int(t["at"][0]), int(t["at"][1]))] = true
	var n := 0
	for c in InstallationPut.floor_of(ctx, a):
		if not busy.has(c) and not ctx.trapped.has(c):
			ctx.g[c.y][c.x] = "~"
			n += 1
	if n > 0:
		ctx.flooded = true
		if not fluid.is_empty() and not ctx.p.has("fluid"):
			ctx.p["fluid"] = fluid


## The overlay's memo, against a wall of the room: the game's memo panel with the overlay's words. False if no room.
static func _memo(ctx: GenContext, a: Dictionary, ow: Dictionary, contents: InstallationContents) -> bool:
	var m: Dictionary = contents.panel("memo")
	if m.get("use") is Dictionary:
		m["use"]["title"] = str(ow["title"])
		m["use"]["text"] = str(ow["text"])
		if str(ow.get("kicker", "")) != "":
			m["use"]["kicker"] = str(ow["kicker"])
	return InstallationPut.put(ctx, a, m)


## How many cells of the area's floor are free (as InstallationPut would put something there).
static func _free(ctx: GenContext, a: Dictionary) -> int:
	var near := InstallationPut.by_doors(ctx)
	return InstallationPut.floor_of(ctx, a).filter(func(c: Vector2i) -> bool: return not ctx.used.has(c) and not near.has(c)).size()


## Does thing t stand in area a (on its main floor)?
static func _in(ctx: GenContext, a: Dictionary, t: Dictionary) -> bool:
	var at: Array = t.get("at", [])
	return at.size() >= 2 and int(t.get("level", 0)) == 0 and (a["rect"] as Rect2i).has_point(Vector2i(int(at[0]), int(at[1]))) \
		and ctx.room_of[int(at[1])][int(at[0])] == a["unit"]
