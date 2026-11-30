extends RefCounted
## What An Installation's test asks of threat levels (Threat, SPEC 5.26; the grandeur design's step 7: harder places
## are earned, Eric, 30 Nov):
##   - a place's level and what it does: none is level 1, and each level's health and damage are the game's numbers;
##   - opening them: beaten at the highest level opened (out alive, its "cleared" flag set), a place opens the next;
##     not beaten (the flag not set), below the highest, or at the last level, it opens nothing;
##   - written at a level, a place has only the people its setting allows at that level, and the stronger kinds come
##     in higher up (`people`);
##   - a monster made in a place at level 3 has its kind's health times level 3's (`made`).

const Rooms := preload("res://games/havenot/levels/installation_rooms.gd")      # (who else may live there)
const History := preload("res://games/havenot/levels/installation_history.gd")


## The rules of opening levels, on the world as it is (put back afterwards). [ok, what it came to in words].
static func opening(flag: String) -> Array:
	var was: Variant = State.world().get("threat")
	var bad: Array = []
	State.world()["threat"] = 1
	var at := func(n: int) -> Dictionary: return {"threat": {"level": n, "cleared": flag}}
	if Threat.of({}) != 1 or Threat.scale({}, "hp") != 1.0 or Threat.scale(at.call(3), "hp") != float(LM.game["threat"]["hp"][2]):
		bad.append("level 3's health is not the game's")
	if Threat.beaten(at.call(1)) != "" or Threat.opened() != 1:
		bad.append("opened without its flag")
	Game.set_flag(flag)
	var said := Threat.beaten(at.call(1))
	if said == "" or Threat.opened() != 2:
		bad.append("level 1 beaten opened %d" % Threat.opened())
	if Threat.beaten(at.call(1)) != "" or Threat.opened() != 2:
		bad.append("level 1 beaten again opened more")
	State.world()["threat"] = Threat.levels()
	if Threat.beaten(at.call(Threat.levels())) != "" or Threat.opened() != Threat.levels():
		bad.append("the last level opened another")
	if was == null:
		State.world().erase("threat")
	else:
		State.world()["threat"] = was
	return [bad.is_empty(), "\"%s\"%s" % [said, "" if bad.is_empty() else "; not: " + "; ".join(bad)]]


## Over `worlds` seeds of each setting written at threat level `n` on the rooms generator's geometry: every monster one
## its setting allows at that level; counts into `seen` the stronger kinds (those not allowed at level 1) found.
static func people(n: int, worlds: int, seen: Dictionary) -> String:
	for id in InstallationSettings.ids():
		var arch := InstallationSettings.resolve(id)
		var acts: Array = arch.get("occupants", {}).get("actors", [])
		var ok: Array = acts.filter(func(e: Array) -> bool: return e.size() < 3 or int(e[2]) <= n).map(func(e: Array) -> String: return str(e[0]))
		var low: Array = acts.filter(func(e: Array) -> bool: return e.size() < 3 or int(e[2]) <= 1).map(func(e: Array) -> String: return str(e[0]))
		for i in worlds:
			var s := 6000 + i * 37
			var w := InstallationGen.write({"id": "written", "setting": id, "style": "corridor", "legend": {}, "things": [],
				"objectives": [], "triggers": [], "threat": {"level": n, "cleared": "core_reached"}}, s, true)
			var lv := InstallationPlace.make(w, s, LM.game.get("generator_params", {}))
			if Threat.of(lv) != n:
				return "%s seed %d: at threat %d, not %d" % [id, s, Threat.of(lv), n]
			for t in lv.get("things", []):
				if not t.has("actor") or Rooms.in_zone(lv, t) or History.brought(lv, t):
					continue                              # (a danger zone's monsters are its own; a history's, its)
				if not ok.has(str(t["actor"])):
					return "%s seed %d: a %s at threat %d" % [id, s, t["actor"], n]
				if not low.has(str(t["actor"])):
					seen[str(t["actor"])] = int(seen.get(str(t["actor"]), 0)) + 1
	return ""


## A monster made where the place is at level 3: its health its kind's times the game's for level 3, the level's data
## put back after. [ok, words].
static func made(level: Level, cell: Vector2i, id: String) -> Array:
	var was: Variant = level.data.get("threat")
	level.data["threat"] = {"level": 3}
	var a := level.spawn_thing({"actor": id, "alert": false}, cell) as Actor
	if was == null:
		level.data.erase("threat")
	else:
		level.data["threat"] = was
	var want := float(LM.defs["actors"][id].get("hp", 30.0)) * float(LM.game["threat"]["hp"][2])
	var got := a.max_hp if a != null else -1.0
	if a != null:
		a.hurt(got * 10.0 + 10000.0, {"type": "physical"})      # (gone at once: the test plays on without it)
	return [is_equal_approx(got, want), "a %s made at threat 3: %.0f health (%.0f at threat 1)" % [id, got, want / float(LM.game["threat"]["hp"][2])]]
