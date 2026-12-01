extends SelfTestPart
## An Installation's own test (it runs instead of the standard parts): levels written from a setting (SPEC 6.4).
## The level as entered was written and laid out from the world's seed: written again from the same seed it is the
## same, from another it is another. For each of the game's settings, over WORLDS seeds: each is written, laid out
## and can be finished; its spine is its setting's, in order; it has its power wing, with the generator's panel and
## security's; with power off at the start its core waits on the generator, and with power on it is locked by a card;
## every word is written out; whoever lives there is one of its setting's; its contradiction is one its setting
## lists. Over those seeds the choices come out more than one way, and some of them have a trap of their kind.
## Then it is played: the core's door, the generator, the core's terminal and the objective moving on; then the
## standard parts that walk, stand in its traps, fight, take, open and finish. (The traps part comes before the
## fights, as in the standard order: it stands in each working trap, then makes the player unkillable, so a hard draw
## of occupants cannot end the level halfway through the fights.)

const PARTS := ["movement", "reach", "traps", "actors", "containers", "pickups", "doors", "finish"]
const WORLDS := 8
const FORM_WORLDS := 4           # worlds for each layout form, kept to and let go
const FAITHFUL := 0.8            # of the ways a form means, the share that must join just their two rooms when kept to
const Rooms := preload("res://games/havenot/levels/installation_rooms.gd")      # what it asks of the rooms geometry
const Grand := preload("res://games/havenot/levels/installation_grand.gd")      # and of its grand architecture
const History := preload("res://games/havenot/levels/installation_history.gd")  # and of its history
const Threats := preload("res://games/havenot/levels/installation_threat.gd")   # and of threat levels
const Curios := preload("res://games/havenot/levels/installation_curios.gd")     # and of its curios


func replaces_standard() -> bool:
	return true


func run() -> void:
	var written: Dictionary = LM.levels.get("installation", {})
	var seed_value := int(level.data.get("seed", -1))
	var a := ProgrammeGen.make(InstallationGen.write(written, seed_value), seed_value)
	var b := ProgrammeGen.make(InstallationGen.write(written, seed_value + 1), seed_value + 1)
	var info: Dictionary = level.data.get("installation", {})
	say(a.get("map") == level.data.get("map") and a.get("things") == level.data.get("things") and a.get("name") == level.data.get("name")
		and (b.get("map") != a.get("map") or b.get("name") != a.get("name")),
		"written from the world's seed (%d): %s (%s), built to %s and now %s; the same seed writes it the same, another another" % [
		seed_value, level.data.get("name", "?"), _kind(info), info.get("mandate", "?"), info.get("now", "?")])
	var tally := {"rooms": 0, "quiet": 0, "tall": 0, "three": 0, "decks": 0, "storeys": 0, "worlds": 0, "written": 0, "wings": 0, "keyed": 0, "zones": 0,
		"common": 0, "uncommon": 0, "rare": 0, "anomalous": 0, "density": {}, "features": {}, "history": {}, "names": {}, "odd": {}, "curios": {}}
	for id in InstallationSettings.ids():
		_worlds(id)
		_on_rooms(id, tally)
	var share := float(tally["quiet"]) / maxf(1.0, tally["rooms"])
	say(share >= 0.15 and share <= 0.45 and tally["three"] > 0 and tally["decks"] * 2 >= tally["worlds"] and tally["storeys"] * 2 >= tally["worlds"],
		"  on the rooms generator's geometry, over %d worlds: %d rooms, %d of them quiet (%d%%), %d two storeys tall or more and %d three; balconies in %d worlds and another storey in %d" % [
		tally["worlds"], tally["rooms"], tally["quiet"], roundi(share * 100), tally["tall"], tally["three"], tally["decks"], tally["storeys"]])
	say(tally["wings"] > 0, "  the generator's wing locked by a yellow card in another wing in %d of those %d worlds" % [tally["wings"], tally["worlds"]])
	say(tally["keyed"] > 0 and tally["zones"] > 0,
		"  the core shut on two keys turned in two clusters in %d; a danger zone, a tempting detour in a quiet room off the way, in %d" % [tally["keyed"], tally["zones"]])
	var fs: Dictionary = tally["features"]
	say(fs.get("tall_window", 0) > 0 and fs.get("screen_wall", 0) > 0,
		"  grand architecture where its needs are met, over those worlds: %d tall windows, %d walls of screens" % [fs.get("tall_window", 0), fs.get("screen_wall", 0)])
	say(fs.get("machine_block", 0) > 0 and fs.get("fountain", 0) > 0 and fs.get("colonnade", 0) > 0 and fs.get("glass_ceiling", 0) > 0,
		"  and %d machines, %d fountains, %d colonnades (%d columns) and %d glass ceilings" % [fs.get("machine_block", 0), fs.get("fountain", 0),
		fs.get("colonnade", 0), fs.get("columns", 0), fs.get("glass_ceiling", 0)])
	_later_life(tally)
	var cu: Array = Curios.report(tally["curios"])
	say(cu[0], cu[1])
	say(fs.get("hex", 0) > 0 and fs.get("tri", 0) > 0,
		"  rooms on the slant: %d six-sided and %d triangular, each cut as it should be, no doorway opening on to a slant" % [fs.get("hex", 0), fs.get("tri", 0)])
	var per := {}
	for den in tally["density"]:
		per[den] = float(tally["density"][den][0]) / maxf(1.0, tally["density"][den][1])
	say(tally["common"] > tally["uncommon"] and tally["uncommon"] > tally["anomalous"] and tally["anomalous"] * 10 <= tally["written"]
		and per.get("sparse", 0.0) < per.get("normal", 0.0) and per.get("normal", 0.0) < per.get("cluttered", 0.0)
		and per.get("cluttered", 0.0) < per.get("crowded", 0.0),
		"  what stands in the %d written rooms by their tiers: something common in %d, uncommon in %d, rare in %d, anomalous in %d; props to a cell of floor: %s" % [
		tally["written"], tally["common"], tally["uncommon"], tally["rare"], tally["anomalous"],
		", ".join(["sparse", "normal", "cluttered", "crowded"].map(func(d: String) -> String: return "%s %.2f" % [d, per.get(d, 0.0)]))])
	_forms()
	_threat()
	await _played(info)
	for played in [Curios.medicare, Curios.dial, Curios.pedestal, Curios.dance_floor, Curios.glorphed, Curios.happy_fun]:   # (each gone again)
		var c: Array = await played.call(self, level, pl)
		say(c[0], "played: " + c[1])
	for p in PARTS:
		await runner.part(p).run()


## What step 6 laid over those worlds (installation_history.gd): their histories, their names that change the look,
## their anomaly budget.
func _later_life(tally: Dictionary) -> void:
	var hs: Dictionary = tally["history"]
	var kinds: Array = LM.defs.get("overlays", {}).keys().filter(func(id: String) -> bool: return hs.get(id, 0) > 0)
	say(kinds.size() >= 5 and hs.get("two", 0) > 0 and hs.get("two", 0) * 2 < tally["worlds"],
		"  their histories: %d kinds of the %d over those worlds (%s), over %d rooms; two in %d worlds, one in the rest" % [
		kinds.size(), LM.defs.get("overlays", {}).size(), ", ".join(kinds.map(func(id: String) -> String: return "%s %d" % [id, hs[id]])),
		hs.get("rooms", 0), hs.get("two", 0)])
	var mk: Dictionary = hs.get("marks", {})
	say(hs.get("worn", 0) > 0 and mk.size() >= 3 and hs.get("tipped", 0) > 0,
		"  what they left on the surfaces: wear over %d rooms; marks (%s), each its history's own, a wall mark on a wall; %d pieces knocked over; every wall piece of theirs on a wall" % [
		hs.get("worn", 0), ", ".join(mk.keys().map(func(k: String) -> String: return "%s %d" % [k, mk[k]])), hs.get("tipped", 0)])
	var ns: Dictionary = tally["names"]
	say(ns.get("bad", []).is_empty() and ns.get("written", 0) > 0 and ns.get("quiet", 0) > 0 and ns.get("crimson", 0) > 0
		and ns.get("abandoned", 0) > 0 and ns.get("for", 0) > 0,
		"  names that change the look, each as it says: %d written rooms and %d quiet ones (%s); %d quiet rooms named for their history%s" % [
		ns.get("written", 0), ns.get("quiet", 0), ", ".join(LM.defs.get("name_looks", {}).keys().filter(func(id: String) -> bool: return ns.has(id)).map(
		func(id: String) -> String: return "%s %d" % [id, ns[id]])), ns.get("for", 0),
		"" if ns.get("bad", []).is_empty() else "; not: " + "; ".join(ns["bad"].slice(0, 3))])
	var od: Dictionary = tally["odd"]
	say(od.get("bad", []).is_empty() and od.get("worlds", 0) > 0 and od.get("worlds", 0) < tally["worlds"],
		"  the anomaly budget: a set piece in %d of the %d worlds (%d in all), two in %d, never more; each of its room's anomalous tier, with floor all round it, its room lit for it and its memo there%s" % [
		od.get("worlds", 0), tally["worlds"], od.get("pieces", 0), od.get("two", 0), "" if od.get("bad", []).is_empty() else "; not: " + "; ".join(od["bad"].slice(0, 3))])


## Threat levels (installation_threat.gd): opening them; at level 4, each setting's people its own at that level, the
## stronger kinds among them; a monster made at level 3 as tough as level 3 says.
func _threat() -> void:
	var open: Array = Threats.opening("threat_test_beaten")
	say(open[0], "threat levels: none is level 1, level 3 tougher by the game's numbers; beaten at the highest opened, a place opens the next (%s), and not without its flag, below the highest or at the last" % open[1])
	var seen := {}
	var why := Threats.people(4, 2, seen)
	var tiers: Array = seen.keys().filter(func(k: String) -> bool: return k.begins_with("tier "))
	say(why == "" and seen.size() - tiers.size() >= 3, "  written at threat 4 (two worlds of each setting): every monster one its setting allows at 4, the stronger kinds among them (%s)%s" % [
		", ".join(seen.keys().filter(func(k: String) -> bool: return not tiers.has(k)).map(func(k: String) -> String: return "%s %d" % [k, seen[k]])),
		"" if why == "" else "; not: " + why])
	say(why == "" and seen.get("tier 4", 0) > 0, "  and in each, its find: a weapon and a suit of armour of its level, or now and then the next (%s)" % [
		", ".join(tiers.map(func(k: String) -> String: return "%s: %d" % [k, seen[k]]))])
	var suit: Array = Threats.armour(pl, "smart_mesh")
	say(suit[0], "  " + suit[1])
	var made: Array = Threats.made(level, level.cell_of(pl.global_position) + Vector2i(0, 0), "roach")
	say(made[0], "  " + made[1])


## WORLDS seeds of one setting, written and laid out.
func _worlds(arch_id: String) -> void:
	var arch := InstallationSettings.resolve(arch_id)
	var bad: Array = []
	var contras := {}
	var wingsets := {}
	var powers := {}
	var trapped := 0
	var graph := {"bad": [], "by": {}, "loops": 99, "saved": 9999}       # the mission graph's checks, over the worlds
	for i in WORLDS:
		var s := 3000 + i * 37
		var w := InstallationGen.write({"id": "installation", "setting": arch_id, "kit": "omni"}, s)
		var lv := ProgrammeGen.make(w, s)
		var why := _wrong(arch, w, lv)
		if why != "":
			bad.append("seed %d: %s" % [s, why])
		contras[w["installation"]["contradiction"]] = true
		wingsets[",".join(w["programme"]["wings"].map(func(x: Dictionary) -> String: return x["id"]))] = true
		powers[w["systems"].get("power", {}).get("start", "")] = true
		trapped += 1 if lv.get("things", []).any(func(t: Dictionary) -> bool: return t.has("trap")) else 0
		if not lv.is_empty():
			_graph(lv, s, graph)
	say(bad.is_empty(), "%s: %d worlds, each written, laid out and finishable, its spine in order, its power wing and panels, its core shut the way its power says, every word written out, its people its own%s" % [
		arch_id, WORLDS, "" if bad.is_empty() else "; not: " + "; ".join(bad.slice(0, 3))])
	say(contras.size() >= 2 and wingsets.size() >= 2 and powers.size() == 2 and trapped > 0, "  its choices come out more than one way: %d contradictions (%s), %d sets of wings, power starting %s, a trap of its kind in %d of the %d" % [
		contras.size(), ", ".join(contras.keys()), wingsets.size(), " and ".join(powers.keys()), trapped, WORLDS])
	say(graph["bad"].is_empty() and graph["by"].size() == 2,
		"  its ways through: in every world a loop (%d at least), its gate held shut without both its ways, passed by its own way without the way round and by the way round without its own way (a card in %d, security shut down in %d); the way round, taken, makes the gate a short way back (%d steps saved at least)%s" % [
		graph["loops"], graph["by"].get("card", 0), graph["by"].get("security", 0), graph["saved"],
		"" if graph["bad"].is_empty() else "; not: " + "; ".join(graph["bad"].slice(0, 3))])


## WORLDS seeds of one setting laid on the rooms generator's geometry, as the title screen's button lays them
## (InstallationPlace, SPEC 6.4): each laid out and finishable; every cluster with the rooms it must have, and every
## spine room; within a cluster, no two rooms that would fit better swapped; its core shut the way its power says (and
## not reached without that key); its people its own (or brought by its history); every word written out; its grand
## architecture only where its needs are met and its rooms on the slant cut as they should be (Grand.wrong,
## Grand.angles); its history laid as it says (History.wrong); and its gate, its locked wing, the
## core's two keys and its danger zone, if it has them, as they must be (Rooms.gate, interlock, detour). Adds what it
## saw to `tally`.
func _on_rooms(arch_id: String, tally: Dictionary) -> void:
	var arch := InstallationSettings.resolve(arch_id)
	var bad: Array = []
	var graph := {"bad": [], "by": {}, "loops": 99, "saved": 9999, "wings": 0}
	for i in WORLDS:
		var s := 5000 + i * 41
		var w := InstallationGen.write({"id": "written", "setting": arch_id, "style": "corridor", "legend": {}, "things": [],
			"objectives": [], "triggers": []}, s, true)
		var lv := InstallationPlace.make(w, s, LM.game.get("generator_params", {}))
		var why := Rooms.wrong_on_rooms(arch, w, lv)
		if why != "":
			bad.append("seed %d: %s" % [s, why])
			continue
		Rooms.gate(lv, s, graph)
		for why2 in [Rooms.interlock(lv), Rooms.detour(lv)]:
			if why2 != "":
				graph["bad"].append("seed %d: %s" % [s, why2])
		tally["keyed"] += 1 if lv["legend"].get("Z", {}).get("flag") is Dictionary else 0
		tally["zones"] += 0 if lv.get("zones", []).is_empty() else 1
		tally["worlds"] += 1
		tally["decks"] += 1 if not lv.get("decks", []).is_empty() else 0
		tally["storeys"] += 1 if not lv.get("floors", []).is_empty() else 0
		Rooms.contents_seen(lv, arch, tally)
		var grand := Grand.wrong(lv, arch, tally["features"])
		if grand != "":
			bad.append("seed %d: %s" % [s, grand])
		var slant := Grand.angles(lv, tally["features"])
		if slant != "":
			bad.append("seed %d: %s" % [s, slant])
		var past := History.wrong(lv, w, arch, tally["history"])
		if past != "":
			bad.append("seed %d: %s" % [s, past])
		var named := History.names(lv, arch, tally["names"])         # (said over all the worlds, in run())
		if named != "":
			tally["names"]["bad"] = tally["names"].get("bad", []) + ["%s seed %d: %s" % [arch_id, s, named]]
		var odd := History.anomalies(lv, arch, tally["odd"])            # (so is this)
		if odd != "":
			tally["odd"]["bad"] = tally["odd"].get("bad", []) + ["%s seed %d: %s" % [arch_id, s, odd]]
		Curios.tally(lv, arch, tally["curios"])
		for r in lv["rooms"]:
			tally["rooms"] += 1
			tally["quiet"] += 0 if r.has("role") else 1
			tally["tall"] += 1 if int(r.get("height", 1)) >= 2 else 0
			tally["three"] += 1 if int(r.get("height", 1)) >= 3 else 0
	say(bad.is_empty(), "%s on the rooms generator's geometry: %d worlds, each laid out and finishable, every cluster with the rooms it must have, no two of a cluster's rooms that would fit better swapped, its core shut the way its power says, its people its own or its history's, its grand architecture where its needs are met, its history laid as it says%s" % [
		arch_id, WORLDS, "" if bad.is_empty() else "; not: " + "; ".join(bad.slice(0, 3))])
	say(graph["bad"].is_empty() and graph["by"].size() == 2,
		"  its ways through on that geometry: in every world a loop (%d at least), its gate held shut without its own way and the way round, passed by either alone (a card in %d, security shut down in %d); the way round, taken, makes the gate a short way back (%d steps saved at least); a locked wing shut without its card in %d%s" % [
		graph["loops"], graph["by"].get("card", 0), graph["by"].get("security", 0), graph["saved"], graph["wings"],
		"" if graph["bad"].is_empty() else "; not: " + "; ".join(graph["bad"].slice(0, 3))])
	tally["wings"] += graph["wings"]


## Each layout form (RoomForms, SPEC 6.2), forced, over FORM_WORLDS seeds, the settings in turn, kept to (follow 1)
## and let go (follow 0): each laid out and finished; at 1, nearly every way the form means is a corridor joining those
## two rooms and no other (FAITHFUL), more than at 0; and its shape: four ways out or more of the hub's (the stack's,
## the campus's) hall, a loop on the main floor round the ring, the concentric rings and between the twins, one at
## most in the tree (but for the gate's way round), the spine's rooms joined one to the next from the way in to the
## core; and in every world, kept to or let go, the gate and the locked wing as they must be (Rooms.gate).
func _forms() -> void:
	var ids: Array = InstallationSettings.ids()
	for form in RoomForms.FORMS:
		var seen := {1.0: [], 0.0: []}
		var bad: Array = []
		var shape: Array = []
		var graph := {"bad": [], "by": {}, "loops": 99, "saved": 9999, "wings": 0}
		for follow in [1.0, 0.0]:
			for k in FORM_WORLDS:
				var s := 7000 + k * 53
				var w := InstallationGen.write({"id": "written", "setting": ids[k % ids.size()], "style": "corridor", "legend": {},
					"things": [], "objectives": [], "triggers": []}, s, true)
				var params: Dictionary = LM.game.get("generator_params", {}).duplicate(true)
				params.merge({"form": form, "follow": follow}, true)
				var lv := InstallationPlace.make(w, s, params)
				if lv.is_empty() or lv["installation"].get("form", "") != form:
					bad.append("seed %d at %d: not laid out on it" % [s, follow])
					continue
				Rooms.gate(lv, s, graph)
				var joins := Rooms.joins_of(lv)
				seen[follow].append(Rooms.faithful(lv, joins))
				if follow == 1.0:
					shape.append(Rooms.shape_of(form, lv, joins))
		var kept := Rooms.mean(seen[1.0])
		var loose := Rooms.mean(seen[0.0])
		var shaped := shape.all(func(x: Array) -> bool: return x[0])
		say(bad.is_empty() and kept >= FAITHFUL and kept > loose + 0.1 and shaped,
			"form %s: %d worlds kept to and %d let go, each laid out and finished; kept to, %d%% of its ways join just the two rooms they are for (let go, %d%%); %s%s" % [
			form, seen[1.0].size(), seen[0.0].size(), roundi(kept * 100), roundi(loose * 100),
			", ".join(shape.map(func(x: Array) -> String: return x[1])), "" if bad.is_empty() else "; not: " + "; ".join(bad.slice(0, 2))])
		say(graph["bad"].is_empty() and not graph["by"].is_empty(),
			"  its gate, where the form puts it: in all %d worlds held without its own way and the way round, passed by either alone (a card in %d, security shut down in %d), a short way back from its release (%d steps saved at least), a locked wing shut without its card in %d%s" % [
			seen[1.0].size() + seen[0.0].size(), graph["by"].get("card", 0), graph["by"].get("security", 0), graph["saved"], graph["wings"],
			"" if graph["bad"].is_empty() else "; not: " + "; ".join(graph["bad"].slice(0, 3))])


## One world's ways through (the mission graph, SPEC 6.3 and 6.4), proved on its level: it has a loop; its gate holds
## with both its ways withheld (its own: the card or security; and the way round, sealed), and opens by either alone;
## from the gate's release the way back through the open gate is shorter than round.
func _graph(lv: Dictionary, s: int, out: Dictionary) -> void:
	var g: Dictionary = lv.get("installation", {}).get("gate", {})
	var ring: Array = lv.get("rooms", []).filter(func(r: Dictionary) -> bool: return r.get("link", "") == g.get("link", "?"))
	var rel: Array = lv.get("things", []).filter(func(t: Dictionary) -> bool: return t.get("tag", "") == "gate_release")
	if g.is_empty() or ring.size() != 1 or rel.size() != 1:
		out["bad"].append("seed %d: no gate, way round or release" % s)
		return
	var loops := ProgrammeGraph.loops(lv)
	var seal: Array = [ring[0]["rect"]]
	var neither := ProgrammeCheck.solve(lv, {"withhold": g["withhold"], "seal": seal})
	var by_own := ProgrammeCheck.solve(lv, {"seal": seal})
	var round := ProgrammeCheck.solve(lv, {"withhold": g["withhold"]})
	var full := ProgrammeCheck.solve(lv)
	var held: Array = full["flags"] + full["systems"]
	for c in full["cards"]:
		held += ["card:" + c, "key_" + c]
	var shut: Array = held.filter(func(k: String) -> bool: return k != g["flag"] and not g["withhold"].has(k))
	var from := [Vector2i(int(rel[0]["at"][0]), int(rel[0]["at"][1])), 0]
	var back := ProgrammeGraph.steps(lv, from, ProgrammeCheck.start_of(lv), held)
	var back_round := ProgrammeGraph.steps(lv, from, ProgrammeCheck.start_of(lv), shut)
	var why := ""
	if loops < 1:
		why = "no loop"
	elif neither["ok"] or not neither["missed"].has(g["name"]):
		why = "the gate does not hold (missed: %s)" % ", ".join(neither["missed"])
	elif not (by_own["missed"] == [ring[0]["name"]] and by_own["behind"].is_empty()) or not round["ok"]:      # (sealed, the way round itself is missed)
		why = "not passed both ways (by %s: %s; round: %s)" % [g["by"], by_own["ok"], round["ok"]]
	elif back < 0 or back_round < 0 or back >= back_round:
		why = "no short way back (%d steps, %d round)" % [back, back_round]
	if why != "":
		out["bad"].append("seed %d: %s" % [s, why])
		return
	out["by"][g["by"]] = int(out["by"].get(g["by"], 0)) + 1
	out["loops"] = mini(out["loops"], loops)
	out["saved"] = mini(out["saved"], back_round - back)


## What is wrong with one written installation and its level, or "".
func _wrong(arch: Dictionary, w: Dictionary, lv: Dictionary) -> String:
	if lv.is_empty():
		return "not laid out"
	if not ProgrammeCheck.solve(lv).get("ok", false):
		return "cannot be finished"
	var prog: Dictionary = w["programme"]
	var steps: Array = arch.get("spine", [])
	if prog["rooms"].size() != steps.size():
		return "spine of %d, not %d" % [prog["rooms"].size(), steps.size()]
	for i in steps.size():
		var role: Variant = steps[i].get("role", "")
		if not (role.has(prog["rooms"][i]["role"]) if role is Array else role == prog["rooms"][i]["role"]):
			return "spine room %d is %s" % [i, prog["rooms"][i]["role"]]
	var tags := _tags(lv)
	if not (tags.has("gen_panel") and tags.has("sec_panel") and tags.has("core_terminal")):
		return "panels missing (%s)" % ", ".join(tags.keys())
	var core_lock: Array = prog["locks"].filter(func(l: Dictionary) -> bool: return l.get("room", "") == prog["rooms"][-1]["id"])
	var off: bool = str(w["systems"].get("power", {}).get("start", "")) == "off"
	if core_lock.is_empty() or (off and not core_lock[0].has("flag")) or (not off and not core_lock[0].has("color")):
		return "the core is shut wrong (power %s, lock %s)" % ["off" if off else "on", core_lock]
	var hashes := Rooms.hashed(lv)
	if not hashes.is_empty():
		return "words not written out: %s" % hashes[0]
	var allowed: Array = arch.get("occupants", {}).get("actors", []).map(func(e: Array) -> String: return str(e[0]))
	for t in lv.get("things", []):
		if t.has("actor") and not allowed.has(str(t["actor"])):
			return "a %s lives there" % t["actor"]
	if not arch.get("contradictions", []).has(w["installation"]["contradiction"]):
		return "contradiction %s" % w["installation"]["contradiction"]
	return ""


func _tags(lv: Dictionary) -> Dictionary:
	var out := {}
	for t in lv.get("things", []):
		if str(t.get("tag", "")) != "":
			out[t["tag"]] = true
	return out


## How many doors are shut on that flag now.
func _shut_on(flag: String) -> int:
	var n := 0
	for d in level.get_children():
		if d is Door and d.is_locked() and d.flag != null and (str(d.flag) == flag or (d.flag is Array and d.flag.has(flag))):
			n += 1
	return n


## Played: the gate's doors are shut until its release, on the far side, unlocks them; with power off, the core's door
## is shut and the generator's panel opens it; the core's terminal logs what the place is doing.
func _played(info: Dictionary) -> void:
	await _released(info.get("gate", {}))
	var core_t: Node3D = thing("core_terminal")
	var gen: Node3D = thing("gen_panel")
	if core_t == null or gen == null:
		say(false, "the installation has its generator panel and its core's terminal")
		return
	var flag := str(info.get("core_lock", "")).trim_prefix("flag ")
	var shut := _shut_on(flag)
	var started := await pick(gen, "Start the generator")
	await frames(10)
	var on: bool = level.systems.state.get("power", "") == "on" and Game.has_flag("power_on")
	var open := _shut_on(flag)
	var logged := await pick(core_t, "Log what it is doing")
	await frames(5)
	Game.hud.refresh()
	var moved_on: bool = Game.hud.objective_text().contains("Leave")      # the core reached, the way out is next
	pl.global_position = level.center(level.start_cell, 0.05 + level.start_level * level.H)      # back at the start for the parts
	await frames(5)
	if str(info.get("core_lock", "")).begins_with("flag"):
		say(shut > 0 and started and on and open < shut and logged and Game.has_flag("core_reached") and moved_on,
			"played: the %s's doors are shut (%d) until the generator is started; then power is on, they open, its terminal logs what the place is doing, and the objective moves on to the way out" % [
			_kind(info), shut])
	else:
		say(started and on and logged and Game.has_flag("core_reached") and moved_on,
			"played: power on, the generator's panel answers, the core's terminal logs what the place is doing (its doors locked %s), and the objective moves on to the way out" % info.get("core_lock", "?"))


## The gate shut, then its release used from the far side: its doors open, and stay so.
func _released(g: Dictionary) -> void:
	var rel: Node3D = thing("gate_release")
	var shut := _shut_on(str(g.get("flag", "?")))
	if rel != null:
		pl.global_position = rel.global_position + rel.global_transform.basis.z * 1.6
		pl.global_position.y = level.floor_y(pl.global_position + Vector3(0, 0.5, 0)) + 0.05
		rel.use(pl)
		await frames(10)
	var open := _shut_on(str(g.get("flag", "?")))
	say(rel != null and shut > 0 and open == 0 and Game.has_flag(str(g.get("flag", "?"))),
		"played: the gate (%s) is shut (%d doors) until its release on the far side unlocks it; then it stands open (%d shut)" % [g.get("name", "?"), shut, open])


## What kind of place the setting is, in words ("Industrial Reclamation Plant").
func _kind(info: Dictionary) -> String:
	return InstallationSettings.name_of(str(info.get("archetype", "?")))
