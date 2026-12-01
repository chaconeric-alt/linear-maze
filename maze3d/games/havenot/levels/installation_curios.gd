extends RefCounted
## What An Installation's test asks of the very Have-Not things (InstallationCurios; the game's defs/curios.json): over
## the worlds it lays, each place's curios as the budget and the catalogue say; and, played, a Medicare station that
## takes the co-pay and heals, and a Dial-A-Monster that vends one.

const History := preload("res://games/havenot/levels/installation_history.gd")


## One laid world's curios into `seen` ("worlds", "curios", "decor", "kinds" {id: places}, "bad": [why]): each a curio
## of the catalogue, in a room it fits that is neither the way in nor the core (`arch`: the setting, for its rooms'
## roles), one curio to a room, none twice unless it may be, no more than the budget; things of it in the level, marked,
## some in its room; no word of it left unwritten.
static func tally(lv: Dictionary, arch: Dictionary, seen: Dictionary) -> void:
	var cat: Dictionary = LM.defs.get("curios", {})
	var budget: Dictionary = LM.defs.get("curio_rules", {}).get("budget", {})
	var bad: Array = seen.get("bad", [])
	var kinds: Dictionary = seen.get("kinds", {})
	var busy := {}
	var here := {}
	var n := {"curios": 0, "decor": 0}
	for c in lv.get("installation", {}).get("curios", []):
		var id := str(c.get("id", ""))
		var spec: Dictionary = cat.get(id, {})
		var room: Dictionary = lv["rooms"][int(c.get("room", 0))]
		var kind := "decor" if spec.get("decor", false) else "curios"
		var why := ""
		if spec.is_empty():
			why = "no curio '%s'" % id
		else:
			why = _wrong(lv, id, spec, room, arch.get("roles", {}).get(str(room.get("role", "")), {}))
		if why == "" and kind == "curios" and busy.has(int(c.get("room", 0))):
			why = "two curios in %s" % room.get("name", "?")
		if why == "" and here.has(id) and not spec.get("again", false):
			why = "%s twice in one place" % id
		if why != "":
			bad.append(why)
		if kind == "curios":
			busy[int(c.get("room", 0))] = true
		here[id] = true
		n[kind] += 1
		kinds[id] = int(kinds.get(id, 0)) + 1
	for k in n:
		if n[k] > int(budget.get(k, [0, 0])[1]):
			bad.append("%d %s in a place (at most %d)" % [n[k], k, budget[k][1]])
		seen[k] = int(seen.get(k, 0)) + n[k]
	seen.merge({"worlds": int(seen.get("worlds", 0)) + 1, "kinds": kinds, "bad": bad}, true)


## Why one placed curio is wrong ("" if it is not): a room it does not fit, the way in or the core, none of its things
## in its room (or its doorway: a trap sign), a word left unwritten in them.
static func _wrong(lv: Dictionary, id: String, spec: Dictionary, room: Dictionary, role: Dictionary) -> String:
	var fits: Array = spec.get("rooms", [])
	var what := "quiet" if room.get("quiet", false) else str(room.get("purpose", ""))
	if not fits.has("*") and not fits.has(what):
		return "%s in %s (%s), which it does not fit" % [id, room.get("name", "?"), what]
	if role.get("way_in", false) or role.get("core", false):
		return "%s in the way in or the core" % id
	var its: Array = lv["things"].filter(func(t: Dictionary) -> bool: return str(t.get("curio", "")) == id)
	if not its.any(func(t: Dictionary) -> bool: return History.holds(room, t) or _at_door(room, t)):
		return "%s: none of its things in %s or its doorway" % [id, room.get("name", "?")]
	for t in its:
		var said := JSON.stringify(t)
		for m in [RegEx.create_from_string("#[a-z_]+#"), RegEx.create_from_string("@[a-z]+")]:
			var hit := (m as RegEx).search(said)
			if hit != null:
				return "%s: '%s' left unwritten" % [id, hit.get_string()]
	return ""


## Played: a Medicare station made at the start, its co-pay paid from 60 credits: the credits gone and 50 health
## back; its insurance card asked for without one: nothing. [ok, what was seen]
static func medicare(t: SelfTestPart, level: Level, pl: Player) -> Array:
	var e: Dictionary = LM.defs["curios"]["medicare"]["things"][0].duplicate(true)
	e.erase("at")
	var m := level.spawn_thing(e, level.start_cell)
	pl.hp = 20.0
	Game.credits = 60
	var paid: bool = await t.pick(m, "Pay the co-pay")
	await t.frames(3)
	var after := [pl.hp, Game.credits]
	var carded: bool = await t.pick(m, "Insert an insurance card")
	await t.frames(3)
	_gone(level, m)
	return [paid and is_equal_approx(after[0], 70.0) and after[1] == 0 and is_equal_approx(pl.hp, 70.0),
		"a Medicare station made at the start: the co-pay paid (60 credits to %d), health 20 to %.0f; its insurance card asked for without one: health still %.0f%s" % [
		after[1], after[0], pl.hp, "" if carded else " (no such option)"]]


## Played: a Dial-A-Monster made at the start, its first dial turned (a Gladiator Roach): one more roach in the level,
## vended where the machine stands. [ok, what was seen]
static func dial(t: SelfTestPart, level: Level, pl: Player) -> Array:
	var e: Dictionary = InstallationCurios.filled(LM.defs["curios"]["dial_monster"]["things"][0], {"@monster1": "roach",
		"@monster1_name": "Gladiator Roach", "@monster2": "roach", "@monster2_name": "Gladiator Roach"})
	e.erase("at")
	var d := level.spawn_thing(e, level.start_cell)
	var roaches := func() -> Array: return level.actors.filter(func(a: Actor) -> bool: return is_instance_valid(a) and not a.dead and str(a.d.get("id", "")) == "roach")
	var was: int = roaches.call().size()
	var turned: bool = await t.pick(d, "Dial: Gladiator Roach")
	await t.frames(3)
	var now: Array = roaches.call()
	var near: bool = now.any(func(a: Actor) -> bool: return a.global_position.distance_to(d.global_position) < 4.5)
	for a in now:
		a.hurt(a.max_hp * 10.0 + 10000.0, {"type": "physical"})      # (gone at once: the test plays on without it)
	_gone(level, d)
	return [turned and now.size() == was + 1 and near, "a Dial-A-Monster made at the start, its dial turned to the Gladiator Roach: %d roach%s before, %d after, %s" % [
		was, "" if was == 1 else "es", now.size(), "vended where it stands" if near else "not by the machine"]]


## A thing in the ring of cells round the room's rect: in a doorway of it.
static func _at_door(room: Dictionary, t: Dictionary) -> bool:
	var r: Array = room.get("rect", [0, 0, 0, 0])
	var c: Array = t.get("at", [-9, -9])
	return Rect2i(int(r[0]) - 1, int(r[1]) - 1, int(r[2]) + 2, int(r[3]) + 2).has_point(Vector2i(int(c[0]), int(c[1]))) and not History.holds(room, t)


## Played: a treasure pedestal made at the start, its ink cartridge taken (the player in reach of it, or stood by it):
## its worth paid, and the level's security gone to alert (its lasers and its sleeping guards come on with it); then
## back to how it was for the rest of the test. [ok, what was seen]
static func pedestal(t: SelfTestPart, level: Level, pl: Player) -> Array:
	var e: Dictionary = LM.defs["curios"]["pedestal"]["things"][0].duplicate(true)
	e.erase("at")
	var was := str(level.systems.state.get("security", ""))
	var had := Game.credits
	var p := level.spawn_thing(e, level.start_cell)
	await t.frames(40)                               # (a thing just made cannot be taken at once)
	var ink: Array = p.get_tree().get_nodes_in_group("pickups").filter(func(n: Node) -> bool:
		return n is Pickup and str(n.entry().get("item", "")) == "ink")
	if not ink.is_empty():                           # stood where it is, as the pickups part takes what is on furniture
		var at: Vector3 = (ink[0] as Node3D).global_position
		pl.global_position = Vector3(at.x, level.floor_y(at) + 0.05, at.z)
		await t.frames(8)
	var now := str(level.systems.state.get("security", ""))
	var worth := int(LM.defs["items"]["ink"].get("value", 0))
	var paid := Game.credits - had
	if was != "" and was != now:
		level.systems.set_state("security", was)
	_gone(level, p)
	return [paid >= worth and now == "alert" and was != "alert",
		"a treasure pedestal made at the start, its ink cartridge taken: %d credits paid (it is worth %d), security %s to %s" % [paid, worth, was, now]]


## Played: a plate of the danger dance floor made at the start (on the power, off by its controls' flag): it runs with
## the power on; the controls' flag stops it; the power off and on again does not start it, and the level's memory
## keeps it off. Then the power as it was. [ok, what was seen]
static func dance_floor(t: SelfTestPart, level: Level, pl: Player) -> Array:
	var e: Dictionary = LM.defs["curios"]["dance_floor"]["things"][0].duplicate(true)
	for k in ["at", "size"]:
		e.erase(k)
	var was := str(level.systems.state.get("power", ""))
	var hp: float = pl.hp
	var plate := level.spawn_thing(e, level.start_cell) as Trap
	level.systems.set_state("power", "on")
	await t.frames(2)
	var ran: bool = plate.enabled
	Game.set_flag(str(e["off"]))
	var stopped: bool = not plate.enabled
	level.systems.set_state("power", "off")
	level.systems.set_state("power", "on")
	await t.frames(2)
	var after: bool = plate.enabled
	var kept: Dictionary = plate.remember()
	level.systems.set_state("power", was)
	pl.hp = hp
	_gone(level, plate)
	return [ran and stopped and not after and kept == {"off": true}, "a dance floor plate made at the start: %s with the power on, %s by its controls, %s once the power is off and on again (it remembers %s)" % [
		"runs" if ran else "does not run", "stopped" if stopped else "not stopped", "still off" if not after else "on again", JSON.stringify(kept)]]


## Played: a Custodian made at the start as a glorphed history brings it (its contents' "with" laid on it) and killed:
## the Glorph Spores its death lets out, where it fell; then they are killed too. [ok, what was seen]
static func glorphed(t: SelfTestPart, level: Level, _pl: Player) -> Array:
	var e: Dictionary = {"actor": "custodian", "alert": false}
	e.merge(LM.defs["overlays"]["glorphed"]["contents"].get("with", {}).duplicate(true))
	var c := level.spawn_thing(e, level.start_cell) as Actor
	await t.frames(5)
	var fell: Vector3 = c.global_position
	var spores := func() -> Array: return level.actors.filter(func(a: Actor) -> bool: return is_instance_valid(a) and not a.dead and str(a.d.get("id", "")) == "glorph_spore")
	var before: Array = spores.call()
	c.hurt(c.max_hp * 10.0 + 10000.0, {"type": "physical"})
	await t.frames(5)
	var now: Array = spores.call()
	var new: Array = now.filter(func(a: Actor) -> bool: return not before.has(a))
	var near: bool = new.all(func(a: Actor) -> bool: return a.global_position.distance_to(fell) < 3.0)
	for a in now:
		a.hurt(a.max_hp * 10.0 + 10000.0, {"type": "physical"})      # (gone at once: the test plays on without them)
	return [new.size() == 2 and near, "a glorphed Custodian made at the start and killed: %d Glorph Spore%s before, %d after, %s" % [
		before.size(), "" if before.size() == 1 else "s", now.size(), "where it fell" if near else "not where it fell"]]


## Played: a Happy-Fun-Machine made at the start, off duty, a token bought from it: 5 credits paid, the token by it;
## then the token taken. [ok, what was seen]
static func happy_fun(t: SelfTestPart, level: Level, pl: Player) -> Array:
	var m := level.spawn_thing({"actor": "happy_fun", "off_duty": true, "still": true, "lounge": "none"}, level.start_cell)
	await t.frames(5)
	var tokens := func() -> Array: return m.get_tree().get_nodes_in_group("pickups").filter(func(n: Node) -> bool:
		return n is Pickup and str(n.entry().get("item", "")) == "happy_fun_token")
	var was: int = tokens.call().size()
	Game.credits = 5
	var bought: bool = await t.pick(m, "Buy a Happy-Fun Token")
	await t.frames(3)
	var now: Array = tokens.call()
	var near: bool = now.any(func(n: Node) -> bool: return (n as Node3D).global_position.distance_to(m.global_position) < 4.0)
	var left := Game.credits
	for n in now:                                    # taken, as the pickups part would (a treasure made is counted)
		pl.global_position = Vector3((n as Node3D).global_position.x, level.floor_y((n as Node3D).global_position) + 0.05, (n as Node3D).global_position.z)
		await t.frames(8)
	_gone(level, m)
	return [bought and left == 0 and now.size() == was + 1 and near, "a Happy-Fun-Machine made at the start, a token bought: credits 5 to %d, %d token%s before, %d after, %s" % [
		left, was, "" if was == 1 else "s", now.size(), "by the machine" if near else "not by it"]]


## A thing made for a check taken away again, so nothing after it finds it (its panel closed).
static func _gone(level: Level, n: Node) -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	level.things.erase(n.get_meta("key", ""))
	n.queue_free()


## The worlds' curios in a line for the test: [ok, words].
static func report(seen: Dictionary) -> Array:
	var cat: Dictionary = LM.defs.get("curios", {})
	var kinds: Dictionary = seen.get("kinds", {})
	var worlds := maxi(1, int(seen.get("worlds", 0)))
	var bad: Array = seen.get("bad", [])
	var ok: bool = bad.is_empty() and kinds.size() * 4 >= cat.size() * 3 and int(seen.get("curios", 0)) >= 2 * worlds and int(seen.get("decor", 0)) >= 2 * worlds
	return [ok, "  the very Have-Not things: %d curios and %d pieces of decor over %d worlds, %d kinds of the %d (%s), each in a room it fits, never the way in or the core, one curio to a room, its words all written%s" % [
		seen.get("curios", 0), seen.get("decor", 0), worlds, kinds.size(), cat.size(),
		", ".join(cat.keys().filter(func(k: String) -> bool: return kinds.has(k)).map(func(k: String) -> String: return "%s %d" % [k, kinds[k]])),
		"" if bad.is_empty() else "; not: " + "; ".join(bad.slice(0, 3))]]

