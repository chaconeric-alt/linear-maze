extends SelfTestPart
## Carrying (SPEC.md 5.17), with the game's limits on (the self-test lifts them everywhere else: Debug.carry_anything).
## A treasure that does not fit the pack is left where it lies and nothing is paid; with room in the pack it is taken;
## a weapon found with both hands full goes into the pack; gear is worn, and a backpack makes the pack bigger. Each
## thing is dropped at the player's feet (made while playing). Afterwards the run and the player are put back as they
## were, so the parts after it see no change. Runs before pickups, which then takes everything else as before.


func run() -> void:
	if not LM.game.has("carrying"):
		say(true, "this game has no carrying limits")
		return
	var run_was: Dictionary = State.run().duplicate(true)
	var weapons_was: Array = pl.weapons.duplicate()
	var current_was: int = pl.current
	var gear_was: Array = pl.gear.duplicate()
	Debug.carry_anything = false
	await _full_pack()
	await _hands_full()
	await _gear()
	await _keyring()
	Debug.carry_anything = true
	State.data["run"] = run_was
	pl.arms.weapons = weapons_was
	pl.equip(current_was)
	pl.gear = gear_was
	Game.changed.emit()


## A full pack refuses treasure; with room, it is taken.
func _full_pack() -> void:
	var t := _item("treasure", "bulk")
	Game.haul.clear()
	Game.haul[t] = ceili(float(Carrying.capacity(pl.gear)) / Carrying.bulk(t))
	var credits := Game.credits
	var n := _drop(t)
	await frames(40)
	var left := is_instance_valid(n) and not n.is_queued_for_deletion()
	say(left and Game.credits == credits, "treasure (%s) that does not fit the pack is left where it lies, nothing paid (pack %d of %d)" % [_name(t), Carrying.used(), Carrying.capacity(pl.gear)])
	Game.haul.clear()
	await frames(4)
	say(not is_instance_valid(n) and int(Game.haul.get(t, 0)) == 1 and Game.credits > credits, "  with room made, it is taken (pack %d of %d)" % [Carrying.used(), Carrying.capacity(pl.gear)])


## With both hands full, a weapon found goes into the pack, not into a hand.
func _hands_full() -> void:
	var item := _item("weapon")
	var found: String = LM.defs["items"][item]["weapon"]
	var held: Array = LM.defs.get("weapons", {}).keys().filter(func(w: String) -> bool: return w != found).slice(0, Carrying.slots(pl.gear))
	pl.arms.weapons = held
	pl.equip(0)
	Game.haul.clear()
	var n := _drop(item)
	await frames(40)
	say(not is_instance_valid(n) and not pl.weapons.has(found) and int(Game.haul.get(item, 0)) == 1,
		"with both hands full (%s), a weapon found (%s) goes into the pack (pack %d)" % [", ".join(held), found, Carrying.used()])


## Gear is worn: a backpack makes the pack bigger, and the HUD says so.
func _gear() -> void:
	var g := _item("gear", "capacity")
	if g == "":
		say(true, "this game has no backpack")
		return
	pl.gear.clear()
	var before := Carrying.capacity(pl.gear)
	var n := _drop(g)
	await frames(40)
	var after := Carrying.capacity(pl.gear)
	say(not is_instance_valid(n) and pl.gear.has(g) and after == before + int(LM.defs["items"][g]["capacity"]) and Carrying.readout(pl.gear).contains("/%d" % after),
		"gear (%s) is worn, and the pack holds more: %d -> %d, the HUD says \"%s\"" % [_name(g), before, after, Carrying.readout(pl.gear).strip_edges().trim_prefix("·").strip_edges()])


## A key or pass (a "quest" item) found goes on the keyring and stays there: it is not in the pack, takes no room,
## counts as carried for a panel's `carrying`, is listed on the inventory screen, and is still there after coming home
## (banking an empty haul). The keyring is put back as it was.
func _keyring() -> void:
	var q := _item("quest")
	if q == "":
		say(true, "this game has no keys or passes")
		return
	var ring_was: Array = Profile.keyring().duplicate()
	var from_was: Dictionary = Profile.keyring_from().duplicate(true)
	Profile.keyring().erase(q)
	Profile.keyring_from().erase(q)
	Game.haul.clear()
	var n := _drop(q)
	await frames(40)
	var record: Dictionary = Profile.record()       # (the character's own dictionary: put back in place after banking)
	var record_was: Dictionary = record.duplicate(true)
	Profile.bank(0, [], 0.0, {})                      # home with nothing in the pack: the keyring is the world's, not the trip's
	record.merge(record_was, true)
	Game.hud.show_inventory()
	await frames(2)
	var listed := _shows(Game.hud.menu_fit(), _name(q))
	Game.hud.begin_play()
	say(not is_instance_valid(n) and Profile.keyring().has(q) and Game.haul.is_empty() and Carrying.carries(pl, q) and listed,
		"a key or pass (%s) goes on the keyring, not the pack; it counts as carried, the inventory screen (I) lists it, and it is kept after coming home" % _name(q))
	await _where_from(q)
	Profile.keyring().clear()
	Profile.keyring().append_array(ring_was)
	Profile.keyring_from().clear()
	Profile.keyring_from().merge(from_was)


## The key ring says where things came from (Keyring; Eric's playtesters, 5 Dec): the pass just found is noted with
## this level and named with its place; a key card of this level is named with it too; the inventory lists both as
## this place's; the key ring screen (K) has them under this place's name.
func _where_from(q: String) -> void:
	var lid := str(level.data.get("id", ""))
	var from: Array = Profile.keyring_from().get(q, [])
	var place := Keyring.place_name(Keyring.place_of(lid), str(level.data.get("name", "")))
	var had_red: bool = Game.keys.has("red")
	Game.keys["red"] = true
	Game.hud.show_inventory()
	await frames(2)
	var pass_here := _shows(Game.hud.menu_fit(), Keyring.pass_label(q))
	var card_here := _shows(Game.hud.menu_fit(), Keyring.card_label("red", lid, str(level.data.get("name", ""))))
	Game.hud.show_keyring()
	await frames(2)
	var ring := _shows(Game.hud.menu_fit(), place.to_upper()) and _shows(Game.hud.menu_fit(), _name(q))
	Game.hud.begin_play()
	if not had_red:
		Game.keys.erase("red")
	say(from.size() == 1 and from[0].get("level", "") == lid and Keyring.pass_label(q).contains(place) and pass_here and card_here and ring,
		"  it is noted where it was found and named with it (\"%s\"), as is this level's red card; the inventory lists both here, and the key ring (K) under %s" % [Keyring.pass_label(q), place])


func _shows(fit: HudFit, words: String) -> bool:
	if fit == null:
		return false
	var todo: Array = [fit]
	while not todo.is_empty():
		var c: Node = todo.pop_back()
		if c is Label and (c as Label).text.contains(words):
			return true
		todo.append_array(c.get_children())
	return false


## The first item of that kind (with that key above 0).
func _item(kind: String, need := "") -> String:
	var items: Dictionary = LM.defs.get("items", {})
	for id in items:
		if items[id].get("kind", "") == kind and (need == "" or float(items[id].get(need, 0)) > 0.0):
			return id
	return ""


func _name(item: String) -> String:
	return str(LM.defs["items"][item].get("name", item))


## Drop one at the player's feet.
func _drop(item: String) -> Node3D:
	var n: Node3D = level.spawn_thing({"item": item, "level": storey(pl.global_position)}, level.cell_of(pl.global_position))
	n.global_position = pl.global_position + Vector3(0, 0.4, 0)
	return n
