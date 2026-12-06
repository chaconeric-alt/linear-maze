extends RefCounted
## Keyring - the keys, passes and IDs a character has, named by where they came from and gathered by place (Eric's
## playtesters, 5 Dec: "IDs or key cards should include the installation they were found in, and the level if an
## installation has multiple 'Red Cards' ... a 'digital key ring' which captures all that"). Two kinds:
##   - a pass (an item of kind "quest": the officer's card, the Commander's keys) is on the world's keyring for good
##     (Profile.keyring, Profile.keyring_from: where and when it was found), and opens what asks for it wherever that is;
##   - a key card (a door colour) belongs to the level it was found in (its memory's "keys") and opens that level's
##     doors of its colour; it is still there on every later visit (a death takes back only what that expedition found).
## A place is an installation (defs "installations") or a level that is in none. A name says the place, and the level as
## well where the place has more than one: "Officer's key card · The Carbon House", "Red key card · The Warlord's
## Bunker, Level 2". here(): what belongs to the place being played (the inventory shows those); by_place(): all of
## it, place by place (the key ring screen, K). A pass found before its place was noted (an older world) goes with the
## first level whose data names it.
class_name Keyring

const SEP := " · "

static var _guessed := {}         # item id -> the level whose data names it (for passes found before origins were kept)


## The place a level belongs to: its installation, or the level itself.
static func place_of(level_id: String) -> String:
	var inst := Installations.of_level(level_id)
	return inst if inst != "" else level_id


## A place's name: the installation's, or the level's.
static func place_name(place: String, fallback := "") -> String:
	if Installations.has(place):
		return Installations.name_of(place)
	var n := str(LM.levels.get(place, {}).get("name", ""))
	return n if n != "" else (fallback if fallback != "" else place)


## Where a level is, in words: its place, and the level's own name where its place has several levels.
static func where(level_id: String, fallback := "") -> String:
	var lname := Keyring.level_part(level_id)
	return Keyring.place_name(Keyring.place_of(level_id), fallback) + (", " + lname if lname != "" else "")


## The level's own name, if its place has several levels ("" otherwise): what tells two red cards of one place apart.
static func level_part(level_id: String) -> String:
	var lvls: Array = Installations.all().get(Keyring.place_of(level_id), {}).get("levels", [])
	return str(LM.levels.get(level_id, {}).get("name", "")) if lvls.size() > 1 else ""


## Where a pass on the keyring was found: [{"level", "key", "day", "name"}] (worked out for one found before it was
## noted: the first level whose data names it).
static func origins(id: String) -> Array:
	var from: Array = Profile.keyring_from().get(id, [])
	if not from.is_empty():
		return from
	if not _guessed.has(id):
		_guessed[id] = ""
		for lid in LM.levels:
			if JSON.stringify(LM.levels[lid]).contains("\"%s\"" % id):
				_guessed[id] = lid
				break
	return [{"level": _guessed[id]}] if _guessed[id] != "" else []


static func item_name(id: String) -> String:
	return str(LM.get_def("items", id).get("name", id))


## A pass's name with where it was found: "Officer's key card · The Carbon House".
static func pass_label(id: String) -> String:
	var from := Keyring.origins(id)
	if from.is_empty():
		return Keyring.item_name(id)
	var at: Array = from.map(func(f: Dictionary) -> String: return Keyring.where(str(f.get("level", "")), str(f.get("name", ""))))
	return Keyring.item_name(id) + SEP + ", ".join(at)


## A key card's name with its level: "Red key card · The Warlord's Bunker, Level 2".
static func card_label(color: String, level_id: String, fallback := "") -> String:
	var w: Dictionary = LM.game.get("words", {})
	return (str(w.get("keyring_card", "%s key card")) % color.capitalize()) + SEP + Keyring.where(level_id, fallback)


## The levels' key cards held: level id -> {"colors": [colour], "name": the level's name}. A level's memory is kept by
## its key, which is its id but for a generated one ("gen:rooms:crypt#5"); the level being played is told by its own
## id and name, and what it holds now.
static func cards() -> Dictionary:
	var out := {}
	for k in State.data.get("levels", {}):
		var ks: Dictionary = State.data["levels"][k].get("keys", {})
		if not ks.is_empty() and k != State.level_key:
			out[k] = {"colors": ks.keys(), "name": ""}
	if Game.level != null and is_instance_valid(Game.level) and not Game.keys.is_empty():
		out[str(Game.level.data.get("id", State.level_key))] = {"colors": Game.keys.keys(), "name": str(Game.level.data.get("name", ""))}
	return out


## The place being played ("" in none).
static func here_place() -> String:
	return Keyring.place_of(str(Game.level.data.get("id", ""))) if Game.level != null and is_instance_valid(Game.level) else ""


## What belongs to the place being played: its passes and its levels' key cards, named in full.
static func here() -> Array:
	var out: Array = []
	for p in Keyring.by_place():
		if p["place"] == Keyring.here_place():
			out.append_array(p["lines"].map(func(e: Dictionary) -> String: return e["full"]))
	return out


## Everything, place by place, the place being played first and then as found: [{"place", "name", "lines": [{"full":
## the name with its place, "short": the name with its level only (under its place's heading)}]}].
static func by_place() -> Array:
	var places := {}
	var order: Array = []
	var add := func(place: String, name: String, full: String, short: String) -> void:
		if not places.has(place):
			places[place] = {"place": place, "name": name, "lines": []}
			order.append(place)
		places[place]["lines"].append({"full": full, "short": short})
	for id in Profile.keyring():
		var from := Keyring.origins(str(id))
		var lid := str(from[0].get("level", "")) if not from.is_empty() else ""
		var lpart := Keyring.level_part(lid)
		add.call(Keyring.place_of(lid), Keyring.place_name(Keyring.place_of(lid), str(from[0].get("name", ""))) if lid != "" else "",
			Keyring.pass_label(str(id)), Keyring.item_name(str(id)) + (" (%s)" % lpart if lpart != "" else ""))
	var held := Keyring.cards()
	var w: Dictionary = LM.game.get("words", {})
	for k in held:
		var lpart := Keyring.level_part(str(k))
		var lname := str(held[k]["name"])
		for c in held[k]["colors"]:
			add.call(Keyring.place_of(str(k)), Keyring.place_name(Keyring.place_of(str(k)), lname), Keyring.card_label(str(c), str(k), lname),
				(str(w.get("keyring_card", "%s key card")) % str(c).capitalize()) + (" (%s)" % lpart if lpart != "" else ""))
	var here_id := Keyring.here_place()
	if order.has(here_id):
		order.erase(here_id)
		order.push_front(here_id)
	return order.map(func(p: String) -> Dictionary: return places[p])
