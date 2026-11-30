extends RefCounted
## What An Installation's test asks of the grand architecture in a world laid on the rooms generator's geometry
## (InstallationFeatures, SPEC 6.4; the grandeur design's step 5: "each feature only where its needs are met"). Every
## piece is one its room's type may carry, in a model of its setting's look, and runs on power if its feature does;
## and by its kind:
##   - wall: the room as tall as the piece; every cell it covers the room's own plain floor, no balcony, ramp or cut
##     corner on it; the wall behind it wall at every storey it spans, with no door or window in it;
##   - floor: the room as tall as the piece; every cell of its footprint the room's plain floor, no balcony, ramp or
##     cut corner on it; the cells all round it the room's floor too, to walk round it by (a pool laid there later is
##     still floor: it is waded);
##   - row: each column as tall as the room, on the room's plain floor with no balcony or ramp over it;
##   - ceiling: a room with a ceiling of its own is as tall as the feature needs, its ceiling the look's glass and its
##     lights the look's lit glass.
## And its angled rooms (RoomAngles): a six-sided room has all four corners cut on the slant, a triangular one one or
## two; each has corners cut away to rock; and no doorway or corridor opens on to what was cut (`angles`).


## What is wrong with the world's grand architecture, or "". Counts what it saw into `seen` (feature id -> how many;
## "columns", every column of the colonnades).
static func wrong(lv: Dictionary, arch: Dictionary, seen: Dictionary) -> String:
	var lofts := {}
	for e in lv.get("decks", []) + lv.get("ramps", []) + lv.get("diags", []):
		lofts[Vector2i(int(e["at"][0]), int(e["at"][1]))] = true
	var looks: Variant = arch.get("look", "*")
	var counted := {}
	for t in lv.get("things", []):
		if not t.has("feature"):
			continue
		var f: Dictionary = LM.defs["features"][t["feature"]]
		var room := room_at(lv, Vector2i(int(t["at"][0]), int(t["at"][1])))
		if not arch["roles"].get(str(room.get("role", "")), {}).get("features", {}).has(t["feature"]) or not models_of(f, looks).has(t["prop"]):
			return "a %s (%s) in %s, which may not have it" % [t["feature"], t["prop"], room.get("name", "no room")]
		if bool(f.get("power", false)) != (t.get("needs", {}).get("power", "") == "on"):
			return "a %s whose power is wrong (%s)" % [t["prop"], t.get("needs", {})]
		var why: String
		match str(f["kind"]):
			"wall":
				why = on_wall(lv, t, room, lofts)
			"floor":
				why = on_floor(lv, t, room, lofts)
			"row":
				why = in_row(lv, t, room, lofts)
		if why != "":
			return why
		var once := "%s %s" % [t["feature"], room.get("name", "")]          # a colonnade is one feature, many columns
		if str(f["kind"]) != "row" or not counted.has(once):
			counted[once] = true
			seen[t["feature"]] = int(seen.get(t["feature"], 0)) + 1
		if str(f["kind"]) == "row":
			seen["columns"] = int(seen.get("columns", 0)) + 1
	return ceilings(lv, arch, seen)


## A wall piece (see the top of this file), or why not.
static func on_wall(lv: Dictionary, t: Dictionary, room: Dictionary, lofts: Dictionary) -> String:
	var rows: Array = lv["map"]
	var up: Array = lv.get("floors", []).filter(func(f: Dictionary) -> bool: return int(f["level"]) == 1)
	var wins := {}
	for wv in lv.get("windows", []):
		wins[Vector2i(int(wv[0]), int(wv[1]))] = true
	var size := size_of(lv, t["prop"])
	var wall: int = (LevelData.DIR_NAMES[t["face"]] + 2) % 4
	if int(room.get("height", 1)) < size.y:
		return "a %s %d storeys tall in %s, %d storeys tall" % [t["prop"], size.y, room["name"], room.get("height", 1)]
	var at := Vector2i(int(t["at"][0]), int(t["at"][1]))
	for k in size.x:
		var q: Vector2i = at + LevelData.DIRS[(wall + 1) % 4] * k
		var b: Vector2i = q + LevelData.DIRS[wall]
		var behind_up: bool = size.y < 2 or up.is_empty() or up[0]["map"][b.y][b.x] == "#"
		if not inside(room, q) or rows[q.y][q.x] != "." or lofts.has(q) or rows[b.y][b.x] != "#" or wins.has(b) or not behind_up:
			return "a %s in %s at %s, not on a plain wall there" % [t["prop"], room["name"], q]
	return ""


## A floor piece (see the top of this file), or why not.
static func on_floor(lv: Dictionary, t: Dictionary, room: Dictionary, lofts: Dictionary) -> String:
	var rows: Array = lv["map"]
	var size := size_of(lv, t["prop"])
	if int(room.get("height", 1)) < size.y:
		return "a %s %d storeys tall in %s, %d storeys tall" % [t["prop"], size.y, room["name"], room.get("height", 1)]
	var at := Vector2i(int(t["at"][0]), int(t["at"][1]))
	var foot := LevelData.cells_of(LM.model_meta(str(lv.get("kit", "")), t["prop"]), t.get("face", "s"))
	for j in range(-1, foot.y + 1):
		for i in range(-1, foot.x + 1):
			var c := at + Vector2i(i, j)
			var ring := i < 0 or j < 0 or i >= foot.x or j >= foot.y
			var floor_here: bool = rows[c.y][c.x] == "." or (ring and rows[c.y][c.x] == "~")      # round it a pool may lie: it is waded
			if not inside(room, c) or not floor_here or (not ring and lofts.has(c)):
				return "a %s in %s at %s, not on clear floor with room round it" % [t["prop"], room["name"], at]
	return ""


## A column of a colonnade (see the top of this file), or why not.
static func in_row(lv: Dictionary, t: Dictionary, room: Dictionary, lofts: Dictionary) -> String:
	var c := Vector2i(int(t["at"][0]), int(t["at"][1]))
	if size_of(lv, t["prop"]).y != int(room.get("height", 1)) or not inside(room, c) or lv["map"][c.y][c.x] != "." or lofts.has(c):
		return "a %s in %s at %s, %d storeys tall: not as tall as the room, or not on its floor" % [t["prop"], room.get("name", "no room"), c, room.get("height", 1)]
	return ""


## The rooms with a ceiling of their own (see the top of this file): what is wrong, or "".
static func ceilings(lv: Dictionary, arch: Dictionary, seen: Dictionary) -> String:
	for r in lv["rooms"]:
		if not r.has("ceiling"):
			continue
		var ok := false
		for id in arch["roles"].get(str(r.get("role", "")), {}).get("features", {}):
			var f: Dictionary = LM.defs["features"][id]
			var m := models_of(f, arch.get("look", "*"))
			if str(f["kind"]) == "ceiling" and int(r.get("height", 1)) >= int(f.get("needs", {}).get("storeys", 1)) and m.size() >= 2 \
				and m.has(r["ceiling"][0]) and m.has(r.get("lights", {}).get("tile", "")):
				ok = true
				seen[id] = int(seen.get(id, 0)) + 1
		if not ok:
			return "%s has a ceiling of its own (%s) it should not" % [r["name"], r["ceiling"]]
	return ""


## The models a feature comes in, in any of the setting's looks.
static func models_of(f: Dictionary, looks: Variant) -> Array:
	var out: Array = []
	for lk in (looks if looks is Array else [looks]):
		out += f["models"].get(lk, f["models"].get("*", []))
	return out


## A model's size in cells across and storeys up.
static func size_of(lv: Dictionary, model: String) -> Vector2i:
	var solid: Array = LM.model_meta(str(lv.get("kit", "")), model)["solid"]
	return Vector2i(ceili(float(solid[0]) / 4.0 - 0.05), ceili(float(solid[1]) / 4.0 - 0.05))


## Is cell c inside the room's rectangle?
static func inside(room: Dictionary, c: Vector2i) -> bool:
	var r: Array = room.get("rect", [0, 0, 0, 0])
	return c.x >= r[0] and c.y >= r[1] and c.x < r[0] + r[2] and c.y < r[1] + r[3]


## The room a cell is in ({} if none).
static func room_at(lv: Dictionary, c: Vector2i) -> Dictionary:
	for r in lv["rooms"]:
		if inside(r, c):
			return r
	return {}


## The world's angled rooms (see the top of this file): what is wrong, or "". Counts them into `seen` ("hex", "tri").
static func angles(lv: Dictionary, seen: Dictionary) -> String:
	var rows: Array = lv["map"]
	var slant := {}
	for e in lv.get("diags", []):
		slant[Vector2i(int(e["at"][0]), int(e["at"][1]))] = str(e["corner"])
	for r in lv["rooms"]:
		if not r.has("shape"):
			continue
		var corners := {}
		var cut := 0
		var rc: Array = r["rect"]
		for y in range(rc[1], rc[1] + rc[3]):
			for x in range(rc[0], rc[0] + rc[2]):
				var c := Vector2i(x, y)
				if slant.has(c):
					corners[slant[c]] = true
				elif rows[y][x] != "#":
					continue
				cut += 1 if rows[y][x] == "#" else 0
				for d in LevelData.DIRS:
					if not inside(r, c + d) and rows[c.y + d.y][c.x + d.x] != "#":
						return "%s: a way opens on to its slant at %s" % [r["name"], c]
		var want: Array = [4, 4] if r["shape"] == "hex" else [1, 2]
		if cut == 0 or corners.size() < want[0] or corners.size() > want[1]:
			return "%s is not %s: %d cells cut away, its slant on %s" % [r["name"], r["shape"], cut, corners.keys()]
		seen[r["shape"]] = int(seen.get(r["shape"], 0)) + 1
	return ""
