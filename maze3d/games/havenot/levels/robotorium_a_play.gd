extends SelfTestPart
## Concourse A played by script (called by robotorium_a_test.gd):
##   The safe rooms: the Wellness Room's bolt seals both its doors, and drawn, opens them again.
##   The Staff Badge: on the custodial supervisor's body; and from Vape, who climbs into the recycler for it (40 Reward
##     Points, the badge out of the return slot).
##   The Insult Factory: its master switch trips with the valves shut (OVERHEAT LOCK); the three valves opened, it
##     stops, every Knife Fighter turns, and ten seconds later the fire shutter is up and its sign says so.
##   The warranty calls: walked past Extended Warranty's door, the player is logged; three offers refused at the
##     Switchboard, cancelled.
##   Leadership: asked for the manager, Mall Watch is at war with the player.
##   The feed cut: the doomscrollers turn on the player.
##   The Display Shelter: "The world has ended" opens its vault door.
##   The memory cores: each plays on Cash 4 Cores' reader, and the attendant's opens the Counting Room's safe.


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await _bolts()
	await _badge()
	await _vape()
	await _factory()
	await _calls()
	await _leadership()
	await _feed()
	await _shelter()
	await _cores()


func w(key: String) -> String:
	return Words.text("@rt.a." + key)


func _close() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	await frames(3)


func _pickups(kind: String) -> int:
	return level.get_children().filter(func(c: Node) -> bool:
		return c is Pickup and is_instance_valid(c) and not c.is_queued_for_deletion() and c.d.get("item", "") == kind).size()


func _bolts() -> void:
	var doors := [door(11, 4), door(14, 2)]
	var open_before: bool = doors.all(func(d: Door) -> bool: return d != null and not d.is_locked())
	var bolted: bool = await pick(thing("bolt_panel"), w("bolt.shoot"))
	await frames(3)
	var sealed: bool = doors.all(func(d: Door) -> bool: return d.sealed)
	await _close()
	var drawn: bool = await pick(thing("bolt_panel"), w("bolt.draw"))
	await frames(3)
	var again: bool = doors.all(func(d: Door) -> bool: return not d.is_locked())
	await _close()
	say(open_before and bolted and sealed and drawn and again,
		"the Wellness Room's bolt seals both its doors, and drawn, opens them again")


func _badge() -> void:
	var body := thing("supervisor") as Prop
	pl.global_position = body.global_position + Vector3(1.4, 0.05, 0)
	body.use(pl)
	await frames(30)
	await _close()
	await frames(30)
	var dropped := _pickups("rt_staff_badge")
	await take("rt_staff_badge")
	await frames(4)
	say(dropped == 1 and Game.has_flag("rt_staff_badge"), "the custodial supervisor's body gives up the Staff Badge, and taken, it is the badge's flag (%d dropped, used %d)" % [dropped, body.used])


func _vape() -> void:
	var vape := thing("vape") as Actor
	var before := Points.held()
	var taken: Array = []                            # (a badge dropped at the player's feet is taken at once)
	var seen := func(p: Dictionary) -> void:
		if str(p.get("item", "")) == "rt_staff_badge":
			taken.append(p)
	Events.on("item.taken", seen)
	var asked: bool = await pick(vape, w("vape.badge"))
	await _close()
	var recycled: bool = await pick(vape, w("vape.machine"))
	await frames(6)
	await _close()
	await frames(600)
	Events.off("item.taken", seen)
	var badge := taken.size() + _pickups("rt_staff_badge")
	var spot: Array = level.data.get("tags", {}).get("recycler_spot", [[0, 0]])[0]
	var near: bool = vape.global_position.distance_to(level.center(Vector2i(spot[0], spot[1]))) < 2.5
	say(asked and recycled and Points.held() == before + 40 and badge == 1 and near,
		"Vape, asked for the badge and told to get in the machine, goes to the recycler: 40 points and a badge (%d to %d points, %.1f m off)" % [
		before, Points.held(), vape.global_position.distance_to(level.center(Vector2i(spot[0], spot[1])))])


func _factory() -> void:
	var sys := level.systems
	var master := thing("composer") as Prop
	await pick(master, w("master.stop"))
	await frames(3)
	var tripped: bool = sys.state.get("a_factory", "") == "on"
	await _close()
	for n in [1, 2, 3]:
		await pick(thing("valve_%d" % n), w("valve.open"))
		await _close()
	var valves: bool = [1, 2, 3].all(func(n: int) -> bool: return sys.state.get("a_valve_%d" % n, "") == "open")
	await pick(master, w("master.stop"))
	await frames(3)
	await _close()
	var stopped: bool = sys.state.get("a_factory", "") == "off"
	var knives: Array = level.things_by_tag.get("knife_patrol", []).filter(func(n: Node) -> bool: return n is Actor and not n.dead)
	var angry: bool = knives.all(func(a: Actor) -> bool: return a.awake)
	var up_early: bool = Game.has_flag("rt_a_shutter_up")
	await frames(660)
	say(tripped and valves and stopped and angry and knives.size() == 4 and not up_early and Game.has_flag("rt_a_shutter_up"),
		"the Factory trips with its valves shut; the three opened, it stops, the Knife Fighters turn, and 10 s on the fire shutter is up (%s)" % [
		[tripped, valves, stopped, angry, knives.size(), up_early, Game.has_flag("rt_a_shutter_up")]])
	for a in knives:                                 # (the rest of the script is not a fight)
		if is_instance_valid(a):
			a.stand_down()


func _calls() -> void:
	var cells: Array = level.data.get("tags", {}).get("a12_front", [])
	go(Vector2i(60, 15))
	await frames(3)
	go(Vector2i(cells[1][0], cells[1][1]))
	await frames(10)
	var logged := Game.has_flag("rt_a_logged")
	var board := thing("switchboard") as Prop
	var steps := 0
	if await pick(board, w("retain.cancel")):
		steps += 1
	await _close()
	for i in 3:
		if await pick(board, w("retain.anyway")):
			steps += 1
		await _close()
	say(logged and steps == 4 and Game.has_flag("rt_a_cancelled"),
		"walked past Extended Warranty, the player is logged; three offers refused at the Switchboard, the calls end")


func _leadership() -> void:
	var before: bool = Factions.hostile("mallwatch", "player")
	var asked: bool = await pick(thing("intercom"), w("lead.manager"))
	await _close()
	say(not before and asked and Factions.hostile("mallwatch", "player"), "asked for Leadership's manager, Mall Watch comes for the player")
	for a in level.things_by_tag.get("gate_watch", []):
		if a is Actor and is_instance_valid(a):
			a.stand_down()


func _feed() -> void:
	var before: bool = Factions.hostile("feed", "player")
	await pick(thing("feed_breaker"), w("feed.cut"))
	await _close()
	say(not before and level.systems.state.get("a_feed", "") == "off" and Factions.hostile("feed", "player"),
		"the feed cut, the doomscrollers turn on the player (%s, %s, %s)" % [before, level.systems.state.get("a_feed", ""), Factions.hostile("feed", "player")])
	for a in level.things_by_tag.get("doomscrollers", []):
		if a is Actor and is_instance_valid(a):
			a.stand_down()


func _shelter() -> void:
	var vault := door(54, 25)
	var shut_before: bool = vault != null and vault.sealed
	await pick(thing("shelter_door"), w("shelter.ended"))
	await _close()
	say(shut_before and not vault.is_locked() and Game.has_flag("rt_a_shelter"), "\"The world has ended\": the Display Shelter's vault door opens")


func _cores() -> void:
	var played := 0
	for c in ["custodian", "qualia", "attendant", "monoid"]:
		await take("rt_a_core_" + c)
	var reader := thing("core_reader") as Prop
	for c in ["custodian", "qualia", "attendant", "monoid"]:
		if await pick(reader, w("reader.play_" + c)):
			played += 1
		await _close()
	var safe: bool = await pick(thing("counting_safe"), w("safe.code"))
	await frames(4)
	await _close()
	say(played == 4 and safe and Game.has_flag("rt_a_safe") and _pickups("rt_a_safe_points") == 1,
		"the four memory cores play on the reader, and the attendant's opens the Counting Room's safe (%d played)" % played)
