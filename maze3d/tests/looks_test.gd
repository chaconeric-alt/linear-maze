extends SelfTestPart
## The game's alternative looks (LevelLooks). With a look on, a room of a style it restyles is built in the look's
## style and the furniture standing in it takes the look's models; a room of another style, and furniture outside the
## restyled room, are as they were; with the look off, everything is as it was made. It reads a small level's data only
## (no nodes, no frames) and puts Game.looks back as it found it, so no fight after it moves.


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
	Game.looks = was


## One look's restyling of one style, in a kit that has both styles.
func _check(id: String, look: Dictionary, from: String, kit: String) -> void:
	var to := str(look["styles"][from])
	var other := ""
	for s in LM.kits[kit]["styles"]:
		if s != from and s != to:
			other = s
			break
	var piece := ""
	for m in look.get("models", {}):
		if LM.model_path(kit, m) != "" and LM.model_path(kit, str(look["models"][m])) != "":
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
