extends SelfTestPart
## The Robotorium's Concourse A drafted as test bays and then wrecked (Eric, 10 Dec: "Not all the retail areas will be
## pristine -- let's create assets for looted shelves, damaged and completely smashed containers, trash and fallen debris
## on the floors, broken panels and lighting fallen in or dangling from the ceiling, debris and decay";
## tools/levels/robotorium_a_wreck.py, retail_wreck.py), checked by script. It runs instead of the standard parts (made
## for whole levels: nothing here fights), then the standard parts that fit.
##   Each bay is in its state: the spared one untouched, the others more wrecked the worse their state (the share of
##     their fixtures looted, smashed, pushed over or knocked flat, and their debris for their size); every piece of
##     wreckage of the kit is used, and windows are smashed.
##   Wreckage stays out of the way: debris and ceiling damage are not solid; every open cell of every bay can still be
##     walked to from its door; a pushed-over gondola fills its cell as a standing one did.
##   The ceiling's damage hangs from the ceiling (its top at the grid) high enough to walk under, clear of the lamps; a
##     hanging lamp has its failing light; a knocked-over piece lies on its side; a broken fabricator's plate is still.
##   The worse a bay's state, the fewer of its lamps are lit; its wear is drawn; its leaks and scorch are marked.
##   The goods left in smashed cabinets and counters sit on their places; each bay's marker reads its state.

const STATE := {"a1": "ransacked", "a2": "ruined", "a3": "spared", "a4": "touched", "a5": "ruined", "a6": "touched",
	"a7": "ruined", "a8": "ransacked"}
const RANK := {"spared": 0, "touched": 1, "ransacked": 2, "ruined": 3}
const WRECKED := ["rt_shop_gondola_looted", "rt_shop_gondola_tall_looted", "rt_shop_wall_bay_looted",
	"rt_shop_gondola_fallen", "rt_shop_cabinet_smashed", "rt_shop_case_smashed", "rt_shop_checkout_wrecked",
	"rt_shop_rail_fallen"]
const DEBRIS := ["rt_wreck_trash", "rt_wreck_trash_b", "rt_wreck_spill", "rt_wreck_glass", "rt_wreck_rubble",
	"rt_wreck_tiles", "rt_wreck_lamp_fallen", "rt_wreck_trolley", "rt_wreck_boards"]
const CEILING := ["rt_wreck_ceiling_hole", "rt_wreck_lamp_dangling", "rt_wreck_tiles_hanging", "rt_wreck_cables"]


func replaces_standard() -> bool:
	return true


func run() -> void:
	await frames(20)
	_states()
	_kinds()
	_out_of_the_way()
	_ceiling()
	_tipped()
	await _broken()
	_lights()
	_wear()
	_goods()
	_markers()
	Game.hud.begin_play()
	go(Vector2i(3, 9))
	look_at(level.center(Vector2i(10, 9)))
	await frames(5)
	for p in ["shadows", "movement", "reach", "identify", "pictures", "containers"]:
		await runner.part(p).run()


func _props(tag: String) -> Array:
	return level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return n is Prop)


func _wrecked(p: Prop) -> bool:
	return WRECKED.has(p.e["prop"]) or p.e.has("tip") or p.e.get("broken", false)


func _states() -> void:
	var score := {}
	for key in STATE:
		var ps: Array = _props(key)
		var hit := ps.filter(func(p: Prop) -> bool: return _wrecked(p)).size()
		var cells: int = level.data.get("tags", {}).get(key + "_cells", []).size()
		var mess: int = _props(key + "_wreck").size()
		score[key] = float(hit) / maxf(1.0, ps.size()) + float(mess) / maxf(1.0, cells)
		if STATE[key] == "spared":
			say(hit == 0 and mess == 0, "bay %s is spared: %d fixtures as they were, no debris" % [key, ps.size()])
		else:
			say(hit > 0 and mess > 0, "bay %s is %s: %d of %d fixtures wrecked, %d pieces of debris" % [key, STATE[key], hit, ps.size(), mess])
	var order := true
	for a in STATE:
		for b in STATE:
			if RANK[STATE[a]] < RANK[STATE[b]] and score[a] >= score[b]:
				order = false
	say(order, "the worse a bay's state, the more wrecked it is (%s)" % [score])


func _kinds() -> void:
	var seen := {}
	for key in STATE:
		for p in _props(key) + _props(key + "_wreck"):
			seen[p.e["prop"]] = true
	var missing: Array = (WRECKED + DEBRIS + CEILING).filter(func(m: String) -> bool: return not seen.has(m))
	var legend: Dictionary = level.data.get("legend", {})
	var windows: bool = legend.values().any(func(v: Variant) -> bool: return v is Dictionary and str(v.get("window", "")) == "rt_window_smashed")
	say(missing.is_empty() and windows, "every piece of wreckage of the kit is used, windows smashed (missing %s)" % [missing])


func _out_of_the_way() -> void:
	var solid: Array = []
	for key in STATE:
		for p in _props(key + "_wreck"):
			if p.e.get("solid", true):
				solid.append("%s at %s" % [p.e["prop"], p.e["at"]])
	say(solid.is_empty(), "debris and ceiling damage are not solid (solid: %s)" % [solid])
	for key in STATE:
		var cells: Array = level.data.get("tags", {}).get(key + "_cells", [])
		var door: Array = level.data.get("tags", {}).get(key + "_door", [])[0]
		var from: Vector3 = level.center(Vector2i(door[0], door[1]))
		var bad: Array = []
		var open := 0
		for c in cells:
			var p := Vector2i(c[0], c[1])
			if level.is_blocked(p):
				continue
			open += 1
			if level.path(from, level.center(p)).is_empty():
				bad.append(p)
		say(open > 0 and bad.is_empty(), "bay %s: all %d open cells can be walked to from its door (not %s)" % [key, open, bad])
	var fallen: Array = []
	for key in STATE:
		fallen += _props(key).filter(func(p: Prop) -> bool: return p.e["prop"] == "rt_shop_gondola_fallen")
	var unblocked := fallen.filter(func(p: Prop) -> bool: return not level.is_blocked(Vector2i(p.e["at"][0], p.e["at"][1])))
	say(fallen.size() > 0 and unblocked.is_empty(), "%d gondolas pushed over, each filling its cell" % fallen.size())


## The lowest and highest a prop's meshes reach, over its floor.
func _span(p: Prop) -> Vector2:
	var lo := INF
	var hi := -INF
	for mi in p.inst.find_children("*", "MeshInstance3D", true, false):
		var bb: AABB = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
		lo = minf(lo, bb.position.y)
		hi = maxf(hi, bb.end.y)
	return Vector2(lo, hi) - Vector2.ONE * p.global_position.y


func _ceiling() -> void:
	var bad: Array = []
	var n := 0
	var lamps := 0
	var lit := 0
	for key in STATE:
		for p in _props(key + "_wreck"):
			if not CEILING.has(p.e["prop"]):
				continue
			n += 1
			var top: float = level.ceiling_y(int(p.e["at"][0]), int(p.e["at"][1]), 0)
			var s := _span(p)
			if s.y < top + 0.2 or s.y > top + 0.5 or s.x < 2.2:
				bad.append("%s at %s (%.2f to %.2f)" % [p.e["prop"], p.e["at"], s.x, s.y])
			if p.e["prop"] == "rt_wreck_lamp_dangling":
				lamps += 1
				for l in level.lights.all():
					if level.cell_of((l as Node3D).global_position) == Vector2i(p.e["at"][0], p.e["at"][1]) and (l as Node3D).global_position.y < 3.2:
						lit += 1
						break
	say(n > 10 and bad.is_empty(), "%d pieces of ceiling damage hang from the grid, high enough to walk under (wrong: %s)" % [n, bad])
	say(lamps > 0 and lit == lamps, "each of %d hanging lamps has its failing light (%d)" % [lamps, lit])


func _tipped() -> void:
	var bad: Array = []
	var n := 0
	for key in STATE:
		for p in _props(key):
			if p.e.has("tip"):
				n += 1
				if absf((p.inst.global_transform.basis.y.normalized()).dot(Vector3.UP)) > 0.3:
					bad.append("%s at %s" % [p.e["prop"], p.e["at"]])
	say(n > 0 and bad.is_empty(), "%d pieces knocked over lie on their sides (standing: %s)" % [n, bad])


func _broken() -> void:
	var parts: Array = []
	for key in STATE:
		for p in _props(key):
			if p.e.get("broken", false):
				var nd: Node3D = p.inst.find_child("plate", true, false)
				if nd != null:
					parts.append([nd, nd.global_transform.basis])
	await frames(30)
	var moved: Array = parts.filter(func(q: Array) -> bool: return not (q[0] as Node3D).global_transform.basis.is_equal_approx(q[1]))
	say(parts.size() > 0 and moved.is_empty(), "the broken fabricators stand still (%d, %d turning)" % [parts.size(), moved.size()])


func _lights() -> void:
	var lamps := {}                                           # state -> [lamp cells, lit]
	for r in level.data.get("rooms", []):
		var key := ""
		for k in STATE:
			if str(r["name"]).begins_with(k.to_upper()):
				key = k
		if key == "":
			continue
		var li: Dictionary = r["lights"]
		var rect: Array = r["rect"]
		var got: Array = lamps.get(STATE[key], [0, 0])
		for y in range(rect[1], rect[1] + rect[3]):
			for x in range(rect[0], rect[0] + rect[2]):
				if (x + int(li["ox"])) % int(li["every"]) == 0 and (y + int(li["oy"])) % int(li["every"]) == 0:
					got[0] += 1
		for l in level.lights.by_room.get(r["name"], []):
			if is_instance_valid(l) and (l as Node3D).global_position.y > 3.2:      # its ceiling lamps, not a hanging one
				got[1] += 1
		lamps[STATE[key]] = got
	var share := {}
	for st in lamps:
		share[st] = snappedf(float(lamps[st][1]) / maxf(1.0, lamps[st][0]), 0.01)
	say(share["spared"] >= 0.99 and share["spared"] > share["touched"] and share["touched"] > share["ransacked"] and
		share["ransacked"] > share["ruined"] and share["ruined"] < 0.5,
		"the worse a bay's state, the fewer of its lamps are lit (the share lit, by state: %s)" % [share])


func _wear() -> void:
	var worn := 0
	for p in _props("a2"):
		for mi in p.inst.find_children("*", "MeshInstance3D", true, false):
			if (mi as MeshInstance3D).material_overlay != null:
				worn += 1
				break
	var marks := 0
	for key in STATE:
		var cells: Array = level.data.get("tags", {}).get(key + "_cells", [])
		for t in level.data.get("things", []):
			if t.has("mark") and cells.has(t["at"]):
				marks += 1
	say(level.wear.material != null and worn > 10 and marks >= 6, "the bays' wear is drawn (%d of A2's fixtures worn), %d leaks and scorches marked" % [worn, marks])


func _goods() -> void:
	var want := 0
	var props: Array = []
	for key in STATE:
		for p in _props(key):
			var n := mini(p.e.get("holds", []).size(), p.meta.get("slots", []).size())
			if n > 0:
				want += n
				props.append(p)
	var got := 0
	for c in level.get_children():
		if c is Pickup:
			for p in props:
				if (c as Node3D).global_position.distance_to(p.global_position) < 2.0:
					got += 1
					break
	say(want > 10 and got >= want, "the goods left in cabinets, counters and on plinths sit on their places (%d of %d)" % [got, want])


func _markers() -> void:
	var bad: Array = []
	for key in STATE:
		var plaque: Array = _props(key + "_plaque")
		var use: Dictionary = plaque[0].e.get("use", {}) if plaque.size() == 1 else {}
		var text := str(use.get("text", ""))                    # the words' key, or its words once read
		if not (text.ends_with("awreck." + STATE[key]) or text.begins_with(STATE[key].to_upper())):
			bad.append(key)
	say(bad.is_empty(), "each bay's marker reads its state (wrong: %s)" % [bad])
