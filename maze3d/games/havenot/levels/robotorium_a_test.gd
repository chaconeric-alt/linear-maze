extends SelfTestPart
## The Robotorium's Concourse A (Eric, 10 Dec: "This is great! Let's build it!"; the area spec in the design doc,
## tools/levels/robotorium_a.py), checked and played by script. It runs instead of the standard parts (the containers
## part would use the A shutter and be carried off to Landing Zone 1), then the standard parts that fit.
##   Its shape: three storeys; the sixteen shops in their states, the far end of the East Arcade the least looted; every
##     open cell of every shop walkable from its door; nothing that lives or lies there stands inside a fixture.
##   Its back of house: the north corridor bricked across behind A3 and A3's back fallen into the Compactor Room; the
##     west rim's floor fallen in; a way from Receiving to the Switchboard that never sets foot in an arcade or the court
##     (over the Catwalk), and from the west rim to the east under the court (the Undercroft).
##   Played (robotorium_a_play.gd): the safe rooms' bolts; the Staff Badge both ways; the Insult Factory tripping, then
##     stopped and the fire shutter rising; the warranty calls logged and cancelled; Leadership's manager; the feed cut;
##     the Display Shelter opened; the memory cores on the reader and the Counting Room's safe.
##   The standard parts that fit (with the draw distances and the occluders, the culling part); then the way out: the A
##     shutter to Landing Zone 1, and back in through its inner shutter.

const STATE := {"a1": "ransacked", "a2": "spared", "a3": "ruined", "a4": "ruined", "a5": "ransacked", "a6": "touched",
	"a7": "ruined", "a8": "spared", "a9": "touched", "a10": "spared", "a11": "ransacked", "a12": "touched",
	"a13": "touched", "a14": "ruined", "a15": "touched", "a16": "spared"}
const ARCADE_ROWS := [14, 15, 16, 17]


func replaces_standard() -> bool:
	return true


func run() -> void:
	await frames(20)
	_storeys()
	_shops()
	_nothing_inside()
	_bricked()
	_over_and_under()
	await load("res://games/havenot/levels/robotorium_a_play.gd").new(runner).run()
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(6, 5))                               # in the west service corridor: walls and a ceiling in reach
	look_at(level.center(Vector2i(11, 5)))
	await frames(5)
	var away := _travel_props()
	for n in away:                                   # (the standard containers part uses everything usable)
		n.remove_from_group("usable")
	for p in ["shadows", "movement", "reach", "pictures", "containers", "culling"]:     # (not "identify": it looks for walls
		# from the arrival, in the middle of a 112 m hall with shop windows down both sides)
		await runner.part(p).run()
	for n in away:
		if is_instance_valid(n):
			n.add_to_group("usable")
	await _out_and_back()


func _props(tag: String) -> Array:
	return level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return n is Prop and is_instance_valid(n))


func _wrecked(p: Prop) -> bool:
	var m := str(p.e["prop"])
	return m.ends_with("_looted") or m.ends_with("_smashed") or m.ends_with("_fallen") or m.ends_with("_wrecked") \
		or p.e.has("tip") or p.e.get("broken", false)


func _storeys() -> void:
	var floors: Array = level.data.get("floors", []).map(func(f: Dictionary) -> int: return int(f.get("level", 0)))
	var up := level.path(level.center(Vector2i(11, 5)), level.center(Vector2i(20, 5), level.H))
	var down := level.path(level.center(Vector2i(25, 30)), level.center(Vector2i(36, 29), -level.H))
	say(floors.has(1) and floors.has(-1) and not up.is_empty() and not down.is_empty(),
		"three storeys: the Catwalk up the west stair, the Undercroft down from the west rim (%s)" % [floors])


## Each shop in its state (the spared untouched, the rest wrecked, the worse the more), and walkable from its door.
func _shops() -> void:
	var rank := {"spared": 0, "touched": 1, "ransacked": 2, "ruined": 3}
	var wrong: Array = []
	var far := 0.0
	var near := 0.0
	for key in STATE:
		var ps: Array = _props(key)
		var hit := ps.filter(_wrecked).size()
		var mess: int = _props(key + "_wreck").size()
		var wrecked := hit + mess > 0
		if wrecked != (STATE[key] != "spared"):
			wrong.append("%s %s: %d wrecked, %d debris" % [key, STATE[key], hit, mess])
		var x: int = int(level.data.get("tags", {}).get(key + "_door", [[0, 0]])[0][0])
		if x < 30:
			near += rank[STATE[key]]
		else:
			far += rank[STATE[key]]
	say(wrong.is_empty() and far < near, "the sixteen shops in their states, the East Arcade the less looted (%.0f to the West's %.0f; wrong: %s)" % [far, near, wrong])
	var shut: Array = []
	for key in STATE:
		var cells: Array = level.data.get("tags", {}).get(key + "_cells", [])
		var door: Array = level.data.get("tags", {}).get(key + "_door", [])[0]
		var from := level.center(Vector2i(door[0], door[1]))
		for c in cells:
			var p := Vector2i(c[0], c[1])
			if not level.is_blocked(p) and level.path(from, level.center(p)).is_empty():
				shut.append("%s %s" % [key, p])
	say(shut.is_empty(), "every open cell of every shop can be walked to from its door (not %s)" % [shut])


## No monster or pickup the level put stands inside a fixture that fills its cell.
func _nothing_inside() -> void:
	var inside: Array = []
	for t in level.data.get("things", []):
		if not (t.has("item") or (t.has("actor") and not t.has("station"))) or int(t.get("level", 0)) != 0:
			continue
		var p := Vector2i(t["at"][0], t["at"][1])
		if level.is_blocked(p) and level.doors.get(p) == null:
			inside.append("%s at %s" % [t.get("item", t.get("actor", "")), p])
	say(inside.is_empty(), "nothing that lives or lies in Concourse A stands inside a fixture (%s)" % [inside])


func _bricked() -> void:
	var brick: bool = not level.open_s(14, 5, 0)
	var a3: bool = level.open_s(17, 6, 0) and not level.path(level.center(Vector2i(17, 9)), level.center(Vector2i(17, 3))).is_empty()
	var rim: bool = not (level.open_s(18, 30, 0) or level.open_s(19, 30, 0) or level.open_s(20, 30, 0))
	say(brick and a3 and rim, "the north corridor bricked across behind A3, A3's back fallen into the Compactor Room, the west rim's floor fallen in")


## The back of house reaches nearly everywhere: Receiving to the Switchboard without the arcades or the court; the west
## rim to the east under the court.
func _over_and_under() -> void:
	var avoid: Array = []
	for y in range(7, 31):
		for x in range(1, 71):
			if (y in ARCADE_ROWS) or (x >= 30 and x <= 41):
				avoid.append([Vector2i(x, y), 0])
	var north := level.path(level.center(Vector2i(2, 3)), level.center(Vector2i(66, 3)), avoid)
	var court: Array = avoid.filter(func(a: Array) -> bool: return a[0].x >= 30 and a[0].x <= 41)
	var south := level.path(level.center(Vector2i(25, 30)), level.center(Vector2i(46, 30)), court)
	say(not north.is_empty() and not south.is_empty(),
		"Receiving to the Switchboard by the back of house and the Catwalk alone, and the west rim to the east by the Undercroft")


func _travel_props() -> Array:
	var out: Array = []
	for n in get_tree().get_nodes_in_group("usable"):
		if n is Prop and str(n.e.get("use", {})).contains("\"travel\""):
			out.append(n)
	return out


## Out through the A shutter to Landing Zone 1, arriving inside its bay; back in through the inner shutter, arriving at
## Concourse A's west end.
func _out_and_back() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	var sh := thing("a_shutter") as Prop
	pl.global_position = sh.global_position + sh.global_transform.basis.z * 1.6
	sh.use(pl)
	await frames(5)
	await arrived()
	await frames(5)
	var lz1: bool = main.level_id() == "robotorium_lz1"
	var at: Vector2i = main.level.cell_of(main.player.global_position) if lz1 else Vector2i(-1, -1)
	level = main.level
	pl = main.player
	var inner := thing("into_a") as Prop
	if inner != null:
		pl.global_position = inner.global_position + inner.global_transform.basis.z * 1.6
		inner.use(pl)
	await frames(5)
	await arrived()
	await frames(5)
	level = main.level
	pl = main.player
	var back: Vector2i = level.cell_of(pl.global_position) if main.level_id() == "robotorium_a" else Vector2i(-1, -1)
	say(lz1 and at == Vector2i(33, 9) and back == Vector2i(2, 16),
		"the A shutter leads out to Landing Zone 1's bay (%s), its inner shutter back to Concourse A's west end (%s)" % [at, back])
