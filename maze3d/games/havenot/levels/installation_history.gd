extends RefCounted
## What An Installation's test asks of a place's history in a world laid on the rooms generator's geometry
## (InstallationOverlays, SPEC 6.4; the grandeur design's step 6: "one or two layers of history over the lot"). The
## world has one overlay or two, not the same twice, each one its setting may have; each lies over one room at least and
## its "most" at most, never the way in or the core, and no room lies under two. In each of its rooms: its lights laid
## over the room's; if it floods, water on the room's floor and the level's water there; if it always brings some
## dressing that stands on the floor, some of it, and each of its wall pieces against a wall; its wear over the room, as
## it says; its marks only its own, each on a wall there is if it is on one; none of the grand architecture it burns
## out still hanging, and a floor piece only broken; if it always brings someone, one of them. Its memo stands in one of
## its rooms, and its line is in the intro.


## What is wrong with the world's history, or "". Counts what it saw into `seen` (overlay id -> worlds; "rooms", "two":
## worlds with two).
static func wrong(lv: Dictionary, w: Dictionary, arch: Dictionary, seen: Dictionary) -> String:
	var laid: Array = lv.get("installation", {}).get("overlays", [])
	var written: Array = w.get("installation", {}).get("overlays", [])
	var ids: Array = laid.map(func(o: Dictionary) -> String: return str(o["id"]))
	if laid.is_empty() or laid.size() > 2 or (ids.size() == 2 and ids[0] == ids[1]) or ids != written.map(func(o: Dictionary) -> String: return str(o["id"])):
		return "its histories %s (written %s)" % [ids, written.map(func(o: Dictionary) -> String: return str(o["id"]))]
	var by_id := {}
	for r in lv["rooms"]:
		by_id[r.get("id", "")] = r
	var core: String = by_id.get(w["programme"]["rooms"][-1]["id"], {}).get("name", "")
	var start: Array = lv["things"].filter(func(t: Dictionary) -> bool: return t.get("start", false))
	var under := {}
	for k in laid.size():
		var o: Dictionary = laid[k]
		var ov: Dictionary = LM.defs["overlays"].get(o["id"], {})
		if not arch.get("overlays", {}).has(o["id"]):
			return "a %s history, which its setting may not have" % o["id"]
		var at: Array = o["rooms"]
		if at.is_empty() or at.size() > int(ov.get("most", 4)):
			return "the %s history over %d rooms" % [o["id"], at.size()]
		for i in at:
			var room: Dictionary = lv["rooms"][i]
			if under.has(i) or str(room.get("name", "")) == core or (not start.is_empty() and holds(room, start[0])):
				return "the %s history over %s (the core is %s; under %s already)" % [o["id"], room.get("name", ""), core, under.get(i, "nothing")]
			under[i] = o["id"]
			var why := in_room(lv, room, ov, seen)
			if why != "":
				return "%s, under the %s history: %s" % [room.get("name", ""), o["id"], why]
		var said: Dictionary = written[k]
		if str(said.get("title", "")) != "" and not memo_in(lv, str(said["title"]), at):
			return "no memo of the %s history (%s) in its rooms" % [o["id"], said["title"]]
		if str(said.get("intro", "")) != "" and not str(lv.get("intro", "")).contains(str(said["intro"])):
			return "the %s history's line is not in the intro" % o["id"]
		seen[o["id"]] = int(seen.get(o["id"], 0)) + 1
		seen["rooms"] = int(seen.get("rooms", 0)) + at.size()
	seen["two"] = int(seen.get("two", 0)) + (1 if laid.size() == 2 else 0)
	return ""


## What is wrong with one room under an overlay (see the top of this file), or "". Counts its wear, marks and
## knocked-over pieces into `seen` ("worn", "marks": kind -> how many, "tipped").
static func in_room(lv: Dictionary, room: Dictionary, ov: Dictionary, seen: Dictionary) -> String:
	var look: Dictionary = ov.get("look", {})
	var lights: Dictionary = room.get("lights", {})
	for k in look.get("lights", {}):
		if lights.get(k) != look["lights"][k]:
			return "its lights %s, not %s" % [lights, look["lights"]]
	var here: Array = lv["things"].filter(func(t: Dictionary) -> bool: return holds(room, t))
	if look.get("water", false) and (lv.get("fluid", {}).is_empty() or wet(lv, room) == 0):
		return "no water"
	var dressing: Array = ov.get("dressing", [])      # (a piece hung on a wall goes nowhere in a room with no wall free)
	if dressing.any(func(d: Dictionary) -> bool: return int(d.get("count", [1, 1])[0]) >= 1 \
			and LM.model_meta(str(lv.get("kit", "")), str(d["prop"])).get("mount", "") != "wall"):
		var props: Array = dressing.map(func(d: Dictionary) -> String: return str(d["prop"]))
		if not here.any(func(t: Dictionary) -> bool: return props.has(str(t.get("prop", "")))):
			return "none of its dressing"
	var burnt: Array = ov.get("burn_out", [])
	for t in here:
		if burnt.has(str(t.get("feature", ""))) and not t.get("broken", false):
			return "its %s still standing, not broken" % t["feature"]
	var why := worn(lv, room, ov, here, seen)
	if why != "":
		return why
	var c: Dictionary = ov.get("contents", {})
	if int(c.get("count", [0, 0])[0]) >= 1:
		var who: Array = c.get("actors", []).map(func(e: Array) -> String: return str(e[0]))
		if not here.any(func(t: Dictionary) -> bool: return who.has(str(t.get("actor", "")))):
			return "none of %s there" % [who]
	return ""


## What is wrong with the world's room names that change the look (InstallationNames), or "". A room with a "look": a
## written room not the way in or the core, or a quiet one; one of the look's words in its name; not under a history,
## the look's lights in the room's and, if it always brings some, some of its dressing there. A quiet room under a
## history that names its rooms, named so. Counts into `seen` ("written", "quiet": rooms with a look; "for": quiet rooms
## named for their history; each look's id).
static func names(lv: Dictionary, arch: Dictionary, seen: Dictionary) -> String:
	var under := {}
	for o in lv.get("installation", {}).get("overlays", []):
		for i in o["rooms"]:
			under[i] = str(o["id"])
	for i in lv["rooms"].size():
		var r: Dictionary = lv["rooms"][i]
		var nm := str(r.get("name", ""))
		var quiet: bool = r.get("quiet", false)
		if quiet and under.has(i) and not LM.defs["overlays"][under[i]].get("room_name", []).is_empty():
			if not LM.defs["overlays"][under[i]]["room_name"].any(func(t: String) -> bool: return said_as(nm, t)):
				return "%s, under the %s history, not named for it" % [nm, under[i]]
			seen["for"] = int(seen.get("for", 0)) + 1
		if not r.has("look"):
			continue
		var nl: Dictionary = LM.defs["name_looks"].get(r["look"], {})
		var role: Dictionary = arch.get("roles", {}).get(str(r.get("role", "")), {})
		if nl.is_empty() or not nl.get("word", []).any(func(w: String) -> bool: return nm.contains(w)) \
			or role.get("way_in", false) or role.get("core", false) or (not quiet and role.is_empty()):
			return "%s with the look %s" % [nm, r["look"]]
		if not under.has(i):
			var why := in_room(lv, r, nl, {})
			if why != "":
				return "%s, its look %s: %s" % [nm, r["look"], why]
		seen["quiet" if quiet else "written"] = int(seen.get("quiet" if quiet else "written", 0)) + 1
		seen[r["look"]] = int(seen.get(r["look"], 0)) + 1
	return ""


## What is wrong with the world's anomalies (InstallationAnomalies), or "": two at most; each one of its room's type's
## anomalous tier, in a written room not the way in or the core, with floor all round it; its room lit as the rules
## say unless a history came over it; its memo in the same room. Counts into `seen` ("worlds": with one or more,
## "two": with two, "pieces").
static func anomalies(lv: Dictionary, arch: Dictionary, seen: Dictionary) -> String:
	var pieces: Array = lv["things"].filter(func(t: Dictionary) -> bool: return str(t.get("tag", "")) == InstallationAnomalies.TAG)
	if pieces.size() > 2:
		return "%d anomalies" % pieces.size()
	var under := {}
	for o in lv.get("installation", {}).get("overlays", []):
		for i in o["rooms"]:
			under[i] = true
	var look: Dictionary = LM.defs.get("anomaly_rules", {}).get("look", {}).get("lights", {})
	for t in pieces:
		var i := room_of(lv, t)
		var r: Dictionary = lv["rooms"][i] if i >= 0 else {}
		var role: Dictionary = arch.get("roles", {}).get(str(r.get("role", "")), {})
		var tier: Array = role.get("contents", {}).get("anomalous", []).map(func(e: Variant) -> String:
			return str(e.get("prop", "")) if e is Dictionary else str(e))
		if not tier.has(str(t.get("prop", ""))) or role.get("way_in", false) or role.get("core", false):
			return "an anomaly (%s) in %s, which may not have it" % [t.get("prop", "?"), r.get("name", "no room")]
		for dy in [-1, 0, 1]:
			for dx in [-1, 0, 1]:
				if str(lv["map"][int(t["at"][1]) + dy]).substr(int(t["at"][0]) + dx, 1) == "#":
					return "the anomaly in %s against a wall" % r["name"]
		if not under.has(i) and look.keys().any(func(k: String) -> bool: return r.get("lights", {}).get(k) != look[k]):
			return "the anomaly's room %s lit %s" % [r["name"], r.get("lights", {})]
		if not lv["things"].any(func(m: Dictionary) -> bool: return str(m.get("tag", "")) == InstallationAnomalies.MEMO and room_of(lv, m) == i):
			return "no memo of the anomaly in %s" % r["name"]
	seen["pieces"] = int(seen.get("pieces", 0)) + pieces.size()
	seen["worlds"] = int(seen.get("worlds", 0)) + (1 if not pieces.is_empty() else 0)
	seen["two"] = int(seen.get("two", 0)) + (1 if pieces.size() == 2 else 0)
	return ""


## Is the name one a history's words for a room could make ("#room#" any name)?
static func said_as(name: String, words: String) -> bool:
	for part in words.split("#room#", false):
		if not name.contains(part.strip_edges()):
			return false
	return true


## Is a memo of that title in one of those rooms (indices into the level's)?
static func memo_in(lv: Dictionary, title: String, at: Array) -> bool:
	for t in lv["things"]:
		if t.get("use") is Dictionary and str(t["use"].get("title", "")) == title and at.has(room_of(lv, t)):
			return true
	return false


## What is wrong with what the history left on the room's surfaces (SPEC 4.14), or "": its wear over the room with
## its amounts; only its own marks, a wall mark where there is a wall; its wall pieces against a wall.
static func worn(lv: Dictionary, room: Dictionary, ov: Dictionary, here: Array, seen: Dictionary) -> String:
	var w: Dictionary = ov.get("wear", {})
	if not w.is_empty():
		var mine: Array = lv.get("wear", []).filter(func(e: Dictionary) -> bool:
			return e.get("cells", []).any(func(c: Array) -> bool: return holds(room, {"at": c})))
		if not mine.any(func(e: Dictionary) -> bool: return w.keys().all(func(k: String) -> bool: return k == "line" or e.get(k) == w[k])):
			return "its wear %s, not %s" % [mine.map(func(e: Dictionary) -> Dictionary: return {"burn": e.get("burn"), "water": e.get("water"),
				"growth": e.get("growth"), "decay": e.get("decay")}), w]
		seen["worn"] = int(seen.get("worn", 0)) + 1
	var kinds: Array = ov.get("marks", []).map(func(m: Dictionary) -> String: return str(m["mark"]))
	var marks: Dictionary = seen.get("marks", {})
	for t in here.filter(func(t: Dictionary) -> bool: return t.has("mark")):
		if not kinds.has(str(t["mark"])):
			return "a %s mark, not one of its own" % t["mark"]
		if t.has("wall") and not on_rock(lv, t["at"], str(t["wall"])):
			return "a %s mark on the %s wall of %s, where there is none" % [t["mark"], t["wall"], t["at"]]
		marks[t["mark"]] = int(marks.get(t["mark"], 0)) + 1
	seen["marks"] = marks
	var dressing: Array = ov.get("dressing", []).map(func(d: Dictionary) -> String: return str(d["prop"]))
	for t in here.filter(func(t: Dictionary) -> bool: return dressing.has(str(t.get("prop", "")))):
		if LM.model_meta(str(lv.get("kit", "")), str(t["prop"])).get("mount", "") == "wall" \
				and not on_rock(lv, t["at"], {"s": "n", "n": "s", "e": "w", "w": "e"}.get(str(t.get("face", "s")), "n")):
			return "its %s at %s away from a wall" % [t["prop"], t["at"]]
	seen["tipped"] = int(seen.get("tipped", 0)) + here.filter(func(t: Dictionary) -> bool: return t.has("tip")).size()
	return ""


## Is there rock on that side ("n", "e", "s", "w") of the cell at `at` in the level's map?
static func on_rock(lv: Dictionary, at: Array, side: String) -> bool:
	var d: Vector2i = [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)][["n", "e", "s", "w"].find(side)]
	var q := Vector2i(int(at[0]), int(at[1])) + d
	return q.y >= 0 and q.y < lv["map"].size() and str(lv["map"][q.y]).substr(q.x, 1) == "#"


## Is thing t an occupant one of the world's histories brought, standing in one of that history's rooms?
static func brought(lv: Dictionary, t: Dictionary) -> bool:
	var i := room_of(lv, t)
	for o in lv.get("installation", {}).get("overlays", []):
		var who: Array = LM.defs["overlays"].get(o["id"], {}).get("contents", {}).get("actors", []).map(func(e: Array) -> String: return str(e[0]))
		if who.has(str(t.get("actor", ""))) and o["rooms"].has(i):
			return true
	return false


## The room thing t stands in, as an index into the level's rooms, or -1.
static func room_of(lv: Dictionary, t: Dictionary) -> int:
	for i in lv["rooms"].size():
		if holds(lv["rooms"][i], t):
			return i
	return -1


## Does room r's rectangle hold thing t?
static func holds(r: Dictionary, t: Dictionary) -> bool:
	var at: Array = t.get("at", [])
	var rc: Array = r.get("rect", [])
	return at.size() >= 2 and rc.size() >= 4 and Rect2i(int(rc[0]), int(rc[1]), int(rc[2]), int(rc[3])).has_point(Vector2i(int(at[0]), int(at[1])))


## The cells of water in the room's rectangle.
static func wet(lv: Dictionary, room: Dictionary) -> int:
	var rc: Array = room["rect"]
	var n := 0
	for y in range(int(rc[1]), int(rc[1]) + int(rc[3])):
		for x in range(int(rc[0]), int(rc[0]) + int(rc[2])):
			n += 1 if str(lv["map"][y]).substr(x, 1) == "~" else 0
	return n
