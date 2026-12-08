extends SelfTestPart
## The test floor has to have everything in it: every style, every piece of furniture (a window's model shown as a window),
## every door, monster and item (a level with "covers_all": true).


func run() -> void:
	var missing: Array = []
	var styles := {}
	var windows := {}
	for f in level.floors:
		for y in level.h:
			for x in level.w:
				var c: Dictionary = level.cell(x, y, f)
				if not c["solid"]:
					styles[c["style"]] = true
				if c["window"] != "":
					windows[c["window"]] = true       # a window cell's model is there as the window
	for s in level.kit["styles"]:
		if not styles.has(s):
			missing.append("style " + s)
	var have := {}
	for n in level.get_children():
		if n is Prop:
			have[n.e["prop"]] = true
			for k in n.get_children():
				if k is Prop:
					have[k.e["prop"]] = true
	var doors := {}
	for src in [level.data.get("legend", {})] + level.data.get("floors", []).map(func(fd): return fd.get("legend", {})):
		for ch in src:
			if src[ch] is Dictionary and src[ch].has("door"):
				doors[src[ch]["door"]] = true
	for id in level.kit["models"]:
		var m: Dictionary = level.kit["models"][id]
		if m.get("type", "") == "prop" and not have.has(id) and not windows.has(id) and not id.begins_with("trap_") and id != "window_obs":
			missing.append("prop " + id)
		elif m.get("type", "") == "door" and not doors.has(id):
			missing.append("door " + id)
	var who := {}
	for a in level.actors:
		if is_instance_valid(a):
			who[str(LM.defs["actors"].find_key(a.d))] = true
	for id in LM.defs["actors"]:
		if not who.has(id):
			missing.append("monster " + id)
	var things := JSON.stringify(level.data.get("things", []))
	for id in LM.defs["items"]:
		if not things.contains("\"%s\"" % id):
			missing.append("item " + id)
	say(missing.is_empty(), "the test floor has everything in it (%s)" % ("missing: " + ", ".join(PackedStringArray(missing)) if not missing.is_empty() else "%d styles, %d kinds of furniture, %d of door, %d of monster" % [styles.size(), have.size(), doors.size(), who.size()]))
	_wear()


## The wear (SPEC 4.14): every kind of mark made, the wear layer over what stands in each worn part, and every
## knocked-over piece lying on the floor, not in it or over it.
func _wear() -> void:
	var kinds := {}
	for m in level.wear.marks:
		kinds[int(m[1].x)] = true
	var worn: Array = level.data.get("wear", [])
	var covered := 0
	var stack: Array = [level]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if n is GeometryInstance3D and (n as GeometryInstance3D).material_overlay is ShaderMaterial \
				and ((n as GeometryInstance3D).material_overlay as ShaderMaterial).shader == LevelWear.SHADER:
			covered += 1
		stack.append_array(n.get_children())
	var off: Array = []
	var tipped := 0
	for n in level.get_children():
		if n is Prop and n.e.has("tip"):
			tipped += 1
			var acc: Array = [null]
			Pickup.bounds(n.inst, n.global_transform, acc)
			var low: float = (acc[0] as AABB).position.y - level.floor_y(n.global_position)
			if absf(low) > 0.05:
				off.append("%s %.2f m" % [n.e["prop"], low])
	say(kinds.size() == LevelWear.MARKS.size() and not worn.is_empty() and covered > 0 and off.is_empty() and tipped > 0,
		"its wear: %d of the %d kinds of mark, %d worn parts, the wear layer over %d meshes; %d pieces knocked over, %s" % [
		kinds.size(), LevelWear.MARKS.size(), worn.size(), covered, tipped, "each on the floor" if off.is_empty() else "not on the floor: " + ", ".join(off)])
