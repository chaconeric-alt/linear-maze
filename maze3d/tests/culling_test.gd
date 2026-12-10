extends SelfTestPart
## The Draw distance setting (LevelCulling) and the shell's occluders (LevelOccluders). As designed it is "normal":
## a monster is drawn within the game's `actors` metres of the camera, a pickup within at least `pickups`, anything else
## within `per_metre` metres for each metre of its longest side and never nearer than `least`, and a thing that would be
## drawn beyond `most` always; the small lights things carry fade out short of their thing. "near" and "far" scale every
## distance; "all" draws everything at any distance with the occluders off. The occluders are the level's rock and the
## slabs between its storeys: none stands in the air of a room, where it would hide what the player can see.
## Near the end of the standard parts (it waits two frames, for a thing made in play to be settled, and that would
## shift every fight after it); it puts the setting back as it found it.


func run() -> void:
	var cu: LevelCulling = level.culling
	say(cu != null and Game.culling == "normal" and cu.setting == "normal", "as designed, the draw distance is normal")
	say(_distances(cu, 1.0), "on normal, every thing is drawn as far as its size says (monsters %s m, pickups at least %s m)" % [
		cu.spec["actors"], cu.spec["pickups"]])
	say(_lights(cu), "the lights things carry fade out where their thing stops being drawn")
	for s in ["near", "far"]:
		cu.apply(s)
		say(_distances(cu, LevelCulling.SCALE[s]) and cu.occluding() == (cu.occluders != null),
			"on %s, every distance is %s times normal, the occluders still on" % [s, LevelCulling.SCALE[s]])
	cu.apply("all")
	say(cu.limited() == 0 and not cu.occluding(), "on all, everything is drawn at any distance, and the occluders are off")
	cu.apply(Game.culling)
	var made := level.spawn_thing({"item": _an_item()}, _away())     # (made in play, as a drop is; out of the player's reach)
	await frames(2)
	say(is_instance_valid(made) and LevelCulling.drawn_to(made) == cu.reach(made) and cu.reach(made) > 0.0,
		"a thing made in play is given its distance as it comes (%.0f m)" % (LevelCulling.drawn_to(made) if is_instance_valid(made) else -1.0))
	if is_instance_valid(made):
		made.queue_free()
	_occluders(cu)


## Every culled thing's meshes have the distance its kind and size give, times k.
func _distances(cu: LevelCulling, k: float) -> bool:
	for t in level.get_children():
		if not LevelCulling.culled(t):
			continue
		var want := 0.0
		if t is Actor:
			want = float(cu.spec["actors"]) * k
		else:
			var r := maxf(float(cu.spec["least"]), LevelCulling.size_of(t) * float(cu.spec["per_metre"]))
			if t is Pickup:
				r = maxf(r, float(cu.spec["pickups"]))
			want = 0.0 if r > float(cu.spec["most"]) else r * k
		for g in t.find_children("*", "GeometryInstance3D", true, false):
			if not is_equal_approx((g as GeometryInstance3D).visibility_range_end, want):
				print("INFO  %s: %s drawn to %.1f m, not %.1f" % [t.name, g.name, (g as GeometryInstance3D).visibility_range_end, want])
				return false
	return true


## A thing's own light (not a room light) fades out over the last few metres before its thing is no longer drawn.
func _lights(cu: LevelCulling) -> bool:
	var seen := 0
	for t in level.get_children():
		if not LevelCulling.culled(t):
			continue
		var r := cu.reach(t)
		for l in t.find_children("*", "Light3D", true, false):
			var li := l as Light3D
			if li.has_meta("base"):
				continue
			seen += 1
			if r > 0.0 and not (li.distance_fade_enabled and is_equal_approx(li.distance_fade_begin, maxf(1.0, r - LevelCulling.FADE))):
				return false
	return seen > 0 or level.get_children().all(func(t: Node) -> bool: return not (t is Pickup or t is Door))


## The occluders: there are some (every level has rock), and none stands in a room's air. Each box is read back from
## the occluder's corners; a tall one must lie wholly in cells that are rock at its storey, a thin one (a slab) under a
## room whose floor is at that storey, over open air.
func _occluders(cu: LevelCulling) -> void:
	if cu.occluders == null:
		say(false, "the level has occluders")
		return
	var v: PackedVector3Array = (cu.occluders.occluder as ArrayOccluder3D).vertices
	var bad: Array = []
	var slabs := 0
	for b in range(0, v.size(), 8):
		var lo: Vector3 = v[b]
		var hi: Vector3 = v[b + 6]
		var thin := hi.y - lo.y < 1.0
		var s := floori((hi.y + 0.5) / level.H) if thin else floori((lo.y + 0.5) / level.H)
		slabs += 1 if thin else 0
		for x in range(floori(lo.x / level.C), floori(hi.x / level.C) + 1):
			for y in range(floori(lo.z / level.C), floori(hi.z / level.C) + 1):
				var ok: bool = (level.open_s(x, y, s) and level.open_s(x, y, s - 1)) if thin else not level.open_s(x, y, s)
				if not ok and bad.size() < 5:
					bad.append("%s at storey %d" % [Vector2i(x, y), s])
	say(v.size() > 0 and bad.is_empty(), "the shell's occluders: %d boxes (%d of them slabs between storeys), none in a room's air (%s)" % [
		v.size() / 8, slabs, bad])


## An open cell well away from the player, on their floor.
func _away() -> Vector2i:
	var at := level.cell_of(pl.global_position)
	for y in level.h:
		for x in level.w:
			if level.is_open(x, y) and not level.is_blocked(Vector2i(x, y)) and Vector2i(x, y).distance_to(at) > 3.0:
				return Vector2i(x, y)
	return at


func _an_item() -> String:
	for id in LM.defs.get("items", {}):
		if LM.defs["items"][id].get("kind", "") == "treasure":
			return id
	return ""
