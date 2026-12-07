extends SelfTestPart
## A character's own things (SPEC 5.28, 5.29, 3.8): points got from an item and spent at a panel's price, flags that
## are the character's ("char:"), a new scavenger with none of either, an old save brought up to them; the game's words
## files ("@key", "{w:key}"); a message that picks its line and never says the same twice running; and the radio's
## broadcasts: sent in order while their flag is set, counted, and none without it (their noise is the Robotorium's test). Leaves the character as it found
## them. Runs just before the finish part, on every level.

var _said: Array = []


func run() -> void:
	Game.toast.connect(_heard)
	_new_character()
	await _item_points()
	await _price()
	_char_flags()
	_words()
	_pick()
	_broadcasts()
	Game.toast.disconnect(_heard)


func _heard(text: String, kind: String) -> void:
	_said.append([text, kind])


## A new scavenger has no points and no flags of their own; a version-5 save is brought up to them.
func _new_character() -> void:
	var w := WorldState.blank()
	var c: Dictionary = w["characters"]["roster"][0]
	var old := WorldState.blank()
	old["v"] = 5
	for who in old["characters"]["roster"]:
		who.erase("points")
		who.erase("flags")
	var up := StateMigrations.up(old)
	var oc: Dictionary = up["characters"]["roster"][0]
	say(int(c.get("points", -1)) == 0 and c.get("flags") == {} and int(up["v"]) == State.VERSION
		and int(oc.get("points", -1)) == 0 and oc.get("flags") == {},
		"a new character has no points and no flags of their own; an old save's get none (version %d)" % int(up["v"]))


## An item that carries points gives them as it is taken.
func _item_points() -> void:
	var id := ""
	for k in LM.defs.get("items", {}):              # an item that is only points first, else any that carries them
		var kd := str(LM.defs["items"][k].get("kind", "treasure"))
		if int(LM.defs["items"][k].get("points", 0)) > 0 and (kd == "points" or (id == "" and kd in ["treasure", "quest"])):
			id = str(k)
			if kd == "points":
				break
	if id == "":
		print("INFO  no item carries points in this game")
		return
	var before := Points.held()
	var n: Node3D = level.spawn_thing({"item": id, "level": storey(pl.global_position)}, level.cell_of(pl.global_position))
	n.global_position = pl.global_position + Vector3(0, 0.4, 0)
	await frames(40)                                 # (a pickup is armed half a second after it is made)
	var p := int(LM.defs["items"][id]["points"])
	say(Points.held() == before + p and _said.any(func(s: Array) -> bool: return str(s[0]).contains(Points.title())),
		"%s gives its %d points as it is taken (%d now)" % [id, p, Points.held()])
	Points.add(before - Points.held(), true)


## A panel option priced in points shows its price, is refused without enough, and takes them with.
func _price() -> void:
	var have := Points.held()
	Points.add(5, true)
	var hud: Hud = Game.hud
	hud.repanel(null, {"kicker": "Test", "title": "A price in points", "text": "You have {points}.",
		"options": [{"label": "Dear", "points": have + 1000, "result": "Bought."}, {"label": "Cheap", "points": 3, "result": "Got it."}]})
	await frames(2)
	var labels: Array = Game.interaction.offered().map(func(o: Array) -> String: return str(o[1]))
	await Game.interaction.choose(0)
	var refused := Points.held() == have + 5
	await Game.interaction.choose(1)
	say(str(labels[1]).ends_with("[%s]" % Points.label(3)) and refused and Points.held() == have + 2 and Points.fill("{points}") == str(have + 2),
		"a price in points shows (%s), is refused without enough, and is paid with enough" % labels[1])
	hud.close_panel()
	Points.add(have - Points.held(), true)
	await frames(2)


## A "char:" flag is the character's: seen everywhere, kept on their record, not among the level's.
func _char_flags() -> void:
	Game.set_flag("char:selftest")
	var mine: Dictionary = State.character().get("flags", {})
	say(Game.has_flag("char:selftest") and mine.has("char:selftest") and not Game.flags.has("char:selftest"),
		"a \"char:\" flag is the character's, not the level's")
	mine.erase("char:selftest")


## "@key" is a words file's entry; "{w:key}" puts one inside other words; a missing key shows as itself.
func _words() -> void:
	var keys: Array = Words.keys().filter(func(k: Variant) -> bool: return Words.entry(str(k)) is String)
	if keys.is_empty():
		print("INFO  this game has no words files")
		return
	var k := str(keys[0])
	var e := str(Words.entry(k))
	say(Words.fill("@" + k) == e and Words.fill("(" + "{w:" + k + "})") == "(" + e + ")"
		and Words.text({"a": ["@" + k]}["a"]) == e,
		"the words files: \"@%s\" and \"{w:%s}\" put its entry in place" % [k, k])


## A message's "pick": one of its lines, never the one said last.
func _pick() -> void:
	_said.clear()
	for i in 12:
		Game.run_effects([{"type": "message", "pick": ["one", "two", "three"]}])
	var twice := false
	for i in range(1, _said.size()):
		twice = twice or _said[i][0] == _said[i - 1][0]
	var all := {}
	for s in _said:
		all[s[0]] = true
	say(_said.size() == 12 and not twice and all.size() >= 2, "a message picks its line, never the same twice running (%d kinds)" % all.size())


## The game's first broadcast: sent while its flag is set, its lines in order, counted; nothing without the flag.
func _broadcasts() -> void:
	var all: Dictionary = LM.game.get("broadcasts", {})
	if all.is_empty():
		return
	var id := str(all.keys()[0])
	var b: Dictionary = all[id]
	var c := State.character()
	var sent_was: Dictionary = c.get("sent", {}).duplicate()
	var flag := str(b.get("when", ""))
	var had_flag := flag != "" and Game.has_flag(flag)
	if had_flag:                                     # (set already in this run: as if it were not, for the test)
		State.flags_for(flag).erase(flag)
	var loud: Variant = b.get("noise", 0.0)
	b["noise"] = 0.0                                 # no noise here: it would wake the level for the finish part
	var does: Variant = b.get("do")
	b.erase("do")
	_said.clear()
	Broadcasts.tick(level, 100000.0)
	var quiet := _said.is_empty()
	if flag != "":
		Game.set_flag(flag)
	Broadcasts.tick(level, 0.0)
	Broadcasts.tick(level, 100000.0)
	Broadcasts.tick(level, 100000.0)
	var lines: Variant = Words.fill(b.get("lines", []))
	var first := str(lines[0]).replace("{sent}", str(int(sent_was.get(id, 0)) + 1)) if lines is Array and int(sent_was.get(id, 0)) == 0 else ""
	say(quiet and _said.size() == 2 and _said[0][1] == "broadcast" and (first == "" or str(_said[0][0]).ends_with(first))
		and Broadcasts.sent(id) == int(sent_was.get(id, 0)) + 2,
		"a broadcast comes while its flag is set, its lines in order and counted, and not before (%d sent)" % _said.size())
	if flag != "" and not had_flag:
		State.flags_for(flag).erase(flag)
	c["sent"] = sent_was
	b["noise"] = loud
	if does != null:
		b["do"] = does
