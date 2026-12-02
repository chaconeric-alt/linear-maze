extends RefCounted
## The benchmark's own test (--bench=check, a line of tests/baseline.txt): Bench plays every bench scene for a second
## and hands over what it measured; this checks that every scene was built and measured, that the tour had rooms to
## go round and the fight had monsters hunting, that the numbers are in order, that the report and the frames were
## written, and that the saved world was never touched. With --fixed-fps 60 every frame takes 1/60 s, so the run
## prints the same lines every time. It also holds every bitmap texture of the models to what keeps video memory down
## (SPEC 8.2): compressed for the graphics card, at most 2048 pixels a side, a normal map as a normal map.


func run(b: Bench) -> void:
	var fails := 0
	fails += _say(b.done.size() == b.scenes.size(), "every bench scene was built and measured (%d of %d)" % [b.done.size(), b.scenes.size()])
	var frames := 0
	for st in b.done:
		var s: BenchStats = st
		var m: Dictionary = s.summary()
		var id: String = s.scene.get("level", "?")
		frames += s.frames()
		print("INFO  bench %s: %d frames counted, %d warming up, %d rooms on the way round (%d cut to), %d hunting" % [id, s.frames(), s.warm_ms.size(), s.rooms, s.cuts, s.hunting])
		fails += _say(s.frames() >= 55, "%s: a second of frames was counted" % id)
		fails += _say(m["median"] <= m["p95"] and m["p95"] <= m["p99"] and m["p99"] <= m["worst"] and m["fps"] > 0.0 and m["low1"] <= m["fps"] + 0.001, "%s: median, 95%%, 99%% and worst frame are in order, and the 1%% low is no faster than the average" % id)
		if s.scene.get("fight", false):
			fails += _say(s.hunting > 0, "%s: in the fight, monsters are hunting the player" % id)
		else:
			fails += _say(s.rooms >= 2 and (s.travelled > 0.0 or s.stops > 0), "%s: the tour has rooms to go round, and the camera walked or looked round" % id)
	var text := FileAccess.get_file_as_string(b.report_path) if b.report_path != "" else ""
	var named := text != ""
	for e in b.scenes:
		named = named and text.contains(str(e.get("name", "")))
	fails += _say(named and text.contains("Graphics card:") and text.contains("Renderer:"), "the report was written, with the machine and every scene")
	var raw := FileAccess.get_file_as_string(b.report_path.get_basename() + ".csv") if b.report_path != "" else ""
	fails += _say(raw.strip_edges().split("\n").size() == frames + 1, "the frames were written beside it, one row each (%d)" % frames)
	fails += _say(State.memory_only, "the saved world was never read or written")
	fails += _textures()
	print("RESULT  %d failures" % fails)
	b.get_tree().quit(fails)


## Every .jpg and .png beside a model (the monsters' and the outside furniture's maps), by its import settings.
func _textures() -> int:
	var dirs: Array = ["res://actors/"]
	for k in DirAccess.get_directories_at("res://kits/"):
		dirs.append("res://kits/%s/models/" % k)
		dirs.append("res://kits/%s/models/ext/" % k)
	var n := 0
	var bad: Array = []
	for d in dirs:
		if not DirAccess.dir_exists_absolute(d):
			continue
		for f in DirAccess.get_files_at(d):
			if not (f.ends_with(".jpg") or f.ends_with(".png")):
				continue
			n += 1
			var imp := FileAccess.get_file_as_string(d + f + ".import")
			var limit := int(imp.get_slice("process/size_limit=", 1).get_slice("\n", 0)) if imp.contains("process/size_limit=") else 0
			var ok := imp.contains("compress/mode=2") and limit > 0 and limit <= 2048
			if f.get_basename().ends_with("_normal"):
				ok = ok and imp.contains("compress/normal_map=1")
			if not ok:
				bad.append(f)
	if not bad.is_empty():
		print("INFO  textures not compressed, not held to 2048 px, or a normal map not marked: ", bad)
	return _say(n > 0 and bad.is_empty(), "every model's bitmap texture is compressed for the card and at most 2048 px (%d)" % n)


func _say(ok: bool, what: String) -> int:
	print(("PASS  " if ok else "FAIL  ") + what)
	return 0 if ok else 1
