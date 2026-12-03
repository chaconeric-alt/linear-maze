extends RefCounted
## LevelLooks - the game's alternative looks (its "looks": SPEC 3.1). A look the player has turned on (the title
## screen; Game.looks) gives rooms of some styles another style, and the furniture standing in those rooms other
## models, so new art can be tried in the places it was made for while the old stays, and the two compared in the same
## room (Eric, 2 Dec 2026: the Exalted Cup coffee shop from Marco's guides, beside the Anomalous Structure's).
## Only rooms the look restyles change: a food-court table elsewhere stays a food-court table. A style or model the
## level's kit has not got is left as it was. A look may also dress a kind of monster in another model, everywhere
## (actor_model). Nothing is kept: turn the look off and the next level built is as before.
class_name LevelLooks


## The look turned on that restyles style `s` in this kit (the first, in the game's order), or "" if none does.
static func look_for(s: String, kit: Dictionary) -> String:
	if Game.looks.is_empty():
		return ""
	var looks: Dictionary = LM.game.get("looks", {})
	for id in looks:
		if not Game.looks.has(id):
			continue
		var to: String = str(looks[id].get("styles", {}).get(s, ""))
		if to != "" and kit.get("styles", {}).has(to):
			return id
	return ""


## The style a room of style `s` has under look `id` ("" for none: `s` itself).
static func style(s: String, id: String) -> String:
	if id == "":
		return s
	return str(LM.game["looks"][id]["styles"][s])


## The furniture in a restyled cell ("look" in the cell: LevelData) takes that look's models: the piece itself
## ("prop"), the chairs round it ("around") and the chair in front of it ("seat"). Before the level is built.
static func furnish(ld: LevelData) -> void:
	for e in ld.data.get("things", []):
		if not (e is Dictionary and e.has("at")):
			continue
		var id: String = str(ld.cell(int(e["at"][0]), int(e["at"][1]), int(e.get("level", 0))).get("look", ""))
		if id == "":
			continue
		var models: Dictionary = LM.game["looks"][id].get("models", {})
		for key in ["prop", "around", "seat"]:
			var to := pick(models.get(str(e.get(key, "")), ""), e)
			if to != "" and LM.model_path(ld.kit_id, to) != "":
				e[key] = to


## A look's model for a piece may be one of several ("hs_monitor": ["md_tank", "md_regen"]): which, is decided by
## where the piece stands, not by a random number, so a room is furnished the same every time and nothing else's
## numbers move.
static func pick(to: Variant, e: Dictionary) -> String:
	if not to is Array:
		return str(to)
	if to.is_empty():
		return ""
	var at: Array = e["at"]
	return str(to[absi(int(at[0]) * 7 + int(at[1]) * 13 + int(e.get("level", 0)) * 5) % to.size()])


## What a monster of kind `kind` (def `d`) looks like: as its def says, or, while a look that names the kind is on
## (its "actors": {kind: {"model", "kit", "scale", "own_materials", "model_yaw", "model_y"}}), as the look says,
## wherever it is (Eric, 3 Dec: Marco's Nurse Bot). Only how it looks changes: what it is and does is its def's.
static func actor_model(kind: String, d: Dictionary) -> Dictionary:
	if Game.looks.is_empty():
		return d
	var looks: Dictionary = LM.game.get("looks", {})
	for id in looks:
		if Game.looks.has(id) and looks[id].get("actors", {}).has(kind):
			var m := d.duplicate()
			for k in ["kit", "scale", "own_materials", "model_yaw", "model_y"]:      # the old model's, not the new one's
				m.erase(k)
			m.merge(looks[id]["actors"][kind], true)
			return m
	return d
