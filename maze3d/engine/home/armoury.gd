extends RefCounted
## HomeArmoury - the bunker's armoury rack as the loadout (SPEC.md 5.17): what the character takes when they leave, as
## many weapons as their hands hold and the gear they will wear, chosen from what the bunker has (the rack, the gear
## in store, and the game's own kit, the handgun); and the outfitter, where gear, weapons and suits are bought, and sold
## back at half (an armourer, the Carbon House, 4 Dec). What they came home with is what they take unless they choose
## again here (Profile.load_of). Its words are the game's (defs/home.json: rack_*, gear_*, outfitter_*); what is for sale
## is the bunker's "outfitter" ([item, price] or [item, price, threat]: offered once the world has opened that level).
class_name HomeArmoury

var home: Home


func _init(h: Home) -> void:
	home = h


## The rack's panel: what they will take and wear, what else there is, and a line for each to change it.
func rack() -> void:
	var ld := Profile.load_of()
	var worn := Profile.worn()
	var hands := "%d of %d" % [ld["weapons"].size(), Carrying.slots(worn)] if Carrying.limited() else "%d" % ld["weapons"].size()
	var rest: Array = weapons().filter(func(w: String) -> bool: return not ld["weapons"].has(w))
	var text: String = home.word("rack_text") % [_names(ld["weapons"], "weapons"), hands, _names(worn, "items"), _names(rest, "weapons")]
	var opts: Array = []
	for w in weapons():
		opts.append({"label": home.word("rack_leave" if ld["weapons"].has(w) else "rack_take") % _name(w, "weapons"), "do": _toggle.bind(w)})
	for g in Profile.d.get("gear", []):
		opts.append({"label": home.word("gear_off" if worn.has(g) else "gear_wear") % _name(g, "items"), "do": _toggle_gear.bind(g)})
	opts.append({"label": home.word("outfitter_open"), "do": outfitter})
	home.say_panel("rack", text, opts)


## What can be taken: the game's own kit, then what is on the rack.
func weapons() -> Array:
	var out: Array = LM.game.get("player", {}).get("weapons", []).duplicate()
	for w in Profile.d["weapons"]:
		if not out.has(w):
			out.append(w)
	return out


## What is for sale now: [item id, price in credits], those of a threat level the world has not opened left out.
func goods() -> Array:
	return home.cfg.get("outfitter", []).filter(func(g: Array) -> bool: return g.size() < 3 or int(g[2]) <= Threat.opened())


## The outfitter's panel: what is for sale, and a line to sell back.
func outfitter() -> void:
	var opts: Array = []
	var list := goods()
	for i in list.size():
		opts.append({"label": home.word("outfitter_item") % [_name(list[i][0], "items"), int(list[i][1]), home.word("outfitter_have") if owns(list[i][0]) else ""], "do": buy.bind(i)})
	if not sellable().is_empty():
		opts.append({"label": home.word("outfitter_sell"), "do": selling})
	opts.append({"label": home.word("outfitter_back"), "do": rack})
	home.panel(home.word("outfitter_kicker"), home.word("outfitter_title"), home.word("outfitter_text") % int(Profile.d["credits"]), opts)


## The bunker has it: a weapon on the rack (or the game's own kit), gear in the store.
func owns(id: String) -> bool:
	var it := LM.get_def("items", id)
	if it.get("kind") == "weapon":
		return weapons().has(str(it.get("weapon", id)))
	return Profile.d.get("gear", []).has(id)


## Buy the i-th thing for sale, paid from the bunker's credits: a weapon to the rack, gear or a suit to the store.
## False if it is had already or too dear.
func buy(i: int) -> bool:
	var id: String = goods()[i][0]
	var price := int(goods()[i][1])
	if owns(id):
		Game.say(home.word("outfitter_had") % _name(id, "items"), "info")
		return false
	if int(Profile.d["credits"]) < price:
		Game.say(home.word("buy_short") % [_name(id, "items"), price, int(Profile.d["credits"])], "warn")
		LM.sound("denied")
		return false
	Profile.d["credits"] = int(Profile.d["credits"]) - price
	var it := LM.get_def("items", id)
	var part := "weapons" if it.get("kind") == "weapon" else "gear"
	if not Profile.d.has(part):
		Profile.d[part] = []
	Profile.d[part].append(str(it.get("weapon", id)) if part == "weapons" else id)
	Profile.save()
	Game.credits = int(Profile.d["credits"])
	Game.changed.emit()
	Game.say(home.word("outfitter_done") % _name(id, "items"), "good")
	if Game.hud and Game.hud.in_panel():
		outfitter()
	return true


## What the outfitter will buy back: anything the bunker has that it sells (at any threat level), but the game's own kit.
func sellable() -> Array:
	var kit: Array = LM.game.get("player", {}).get("weapons", [])
	return home.cfg.get("outfitter", []).filter(func(g: Array) -> bool:
		var it := LM.get_def("items", str(g[0]))
		return owns(str(g[0])) and not (it.get("kind") == "weapon" and kit.has(str(it.get("weapon", g[0])))))


func selling() -> void:
	var opts: Array = []
	for g in sellable():
		opts.append({"label": home.word("outfitter_sell_item") % [_name(g[0], "items"), int(g[1]) / 2], "do": sell.bind(str(g[0]))})
	opts.append({"label": home.word("outfitter_back_shop"), "do": outfitter})
	home.panel(home.word("outfitter_kicker"), home.word("outfitter_sell_title"), home.word("outfitter_text") % int(Profile.d["credits"]), opts)


## Sell it back for half what it is sold for: off the rack or out of the store, and out of the load.
func sell(id: String) -> bool:
	var row: Array = sellable().filter(func(g: Array) -> bool: return str(g[0]) == id)
	if row.is_empty():
		return false
	var it := LM.get_def("items", id)
	if it.get("kind") == "weapon":
		var w := str(it.get("weapon", id))
		Profile.d["weapons"].erase(w)
		Profile.leave(w)
	else:
		Profile.take_off(id)
		Profile.d["gear"].erase(id)
	var paid := int(row[0][1]) / 2
	Profile.d["credits"] = int(Profile.d["credits"]) + paid
	Profile.save()
	Game.credits = int(Profile.d["credits"])
	Game.changed.emit()
	Game.say(home.word("outfitter_sold") % [_name(id, "items"), paid], "good")
	if Game.hud and Game.hud.in_panel():
		if sellable().is_empty():
			outfitter()
		else:
			selling()
	return true


func _toggle(w: String) -> void:
	if Profile.load_of()["weapons"].has(w):
		Profile.leave(w)
	elif not Profile.carry(w):
		Game.say(home.word("rack_full"), "warn")
		LM.sound("denied")
	rack()


func _toggle_gear(g: String) -> void:
	if Profile.worn().has(g):
		Profile.take_off(g)
	else:
		Profile.wear(g)
	rack()


func _name(id: String, kind: String) -> String:
	return str(LM.defs.get(kind, {}).get(id, {}).get("name", id))


func _names(ids: Array, kind: String) -> String:
	return ", ".join(ids.map(func(id: String) -> String: return _name(id, kind))) if not ids.is_empty() else home.word("list_none")
