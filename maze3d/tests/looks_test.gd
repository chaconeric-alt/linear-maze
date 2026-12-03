extends SelfTestPart
## The game's alternative looks (LevelLooks). With a look on, a room of a style it restyles is built in the look's
## style and the furniture standing in it takes the look's models; a room of another style, and furniture outside the
## restyled room, are as they were; with the look off, everything is as it was made. A piece given one of several models
## gets one of them, by where it stands; a kind of monster the look dresses wears its model only while the look is on.
## It reads a small level's data only (no nodes, no frames) and puts Game.looks back as it found it, so no fight after
## it moves.


func run() -> void:
	var looks: Dictionary = LM.game.get("looks", {})
	var was: Array = Game.looks.duplicate()
	for id in looks:
		for from in looks[id].get("styles", {}):
			var kit := _kit_with(from, str(looks[id]["styles"][from]))
			if kit != "":
				_check(id, looks[id], from, kit)
	if looks.is_empty():
		print("INFO  looks: the game has none")
	for id in looks:
		_choices(id, looks[id])
		_actors(id, looks[id])
	Game.looks = was


## A piece the look gives one of several models: whichever it gets is one of them, and the same piece in the same place
## gets the same one every time (it is decided by where it stands, not by a random number).
func _choices(id: String, look: Dictionary) -> void:
	for m in look.get("models", {}):
		var to: Variant = look["models"][m]
		if not to is Array:
			continue
		var picked := {}
		var same := true
		for x in range(6):
			var a := LevelLooks.pick(to, {"at": [x, 3]})
			same = same and a == LevelLooks.pick(to, {"at": [x, 3]})
			picked[a] = true
		var known := true
		for a in picked:
			known = known and to.has(a)
		say(known and same and picked.size() > 1,
			"look %s: a %s becomes one of %s, the same one where it stands, and not always the same one" % [id, m, ", ".join(PackedStringArray(to))])


## A look that dresses a kind of monster: with it on, that kind wears the look's model (in the look's kit); off, its own.
func _actors(id: String, look: Dictionary) -> void:
	for kind in look.get("actors", {}):
		var d: Dictionary = LM.defs.get("actors", {}).get(kind, {})
		var want: Dictionary = look["actors"][kind]
		Game.looks = [id]
		var on := LevelLooks.actor_model(kind, d)
		Game.looks = []
		var off := LevelLooks.actor_model(kind, d)
		say(on.get("model") == want.get("model") and on.get("kit", "") == want.get("kit", "") and on.get("hp") == d.get("hp")
			and off.get("model") == d.get("model") and ResourceLoader.exists("res://" + str(want.get("model"))),
			"look %s: a %s wears %s with it on, its own model with it off, and is the same %s either way" % [id, kind, want.get("model"), kind])


## One look's restyling of one style, in a kit that has both styles.
func _check(id: String, look: Dictionary, from: String, kit: String) -> void:
	var to := str(look["styles"][from])
	var other := ""                                   # a style the look leaves alone (it may restyle several)
	var touched: Dictionary = look.get("styles", {})
	for s in LM.kits[kit]["styles"]:
		if not touched.has(s) and not touched.values().has(s):
			other = s
			break
	var piece := ""
	for m in look.get("models", {}):
		if LM.model_path(kit, m) != "" and look["models"][m] is String and LM.model_path(kit, str(look["models"][m])) != "":
			piece = m
			break
	Game.looks = [id]
	var on := _read(kit, from, other, piece)
	Game.looks = []
	var off := _read(kit, from, other, piece)
	var swapped: String = str(look.get("models", {}).get(piece, piece))
	say(on.cell(1, 1)["style"] == to and on.cell(3, 1)["style"] == other and str(on.data["things"][0].get("prop")) == swapped
		and str(on.data["things"][1].get("prop")) == piece,
		"look %s on: the %s room is built as %s and its %s is a %s; the %s room beside it, and its %s, are as made" % [id, from, to, piece, swapped, other, piece])
	say(off.cell(1, 1)["style"] == from and str(off.data["things"][0].get("prop")) == piece,
		"look %s off: the %s room and its %s are as made" % [id, from, piece])


## The first kit with both styles, or "".
func _kit_with(from: String, to: String) -> String:
	for k in LM.kits:
		if LM.kits[k]["styles"].has(from) and LM.kits[k]["styles"].has(to):
			return k
	return ""


## Two one-cell rooms side by side: the first of style `from`, the second of `other`, a `piece` standing in each.
func _read(kit: String, from: String, other: String, piece: String) -> LevelData:
	var d := {"id": "looks_test", "kit": kit, "style": other, "map": ["#####", "#...#", "#####"],
		"rooms": [{"name": "Restyled", "rect": [1, 1, 1, 1], "style": from}],
		"things": [{"prop": piece, "at": [1, 1]}, {"prop": piece, "at": [3, 1]}]}
	var ld := LevelData.new(d)
	ld.parse()
	return ld
