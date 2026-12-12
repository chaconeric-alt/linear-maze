extends RefCounted
## The benchmark's own test (--bench=check, a line of tests/baseline.txt): Bench plays every bench scene for a second
## and hands over what it measured; this checks that every scene was built and measured, that the tour had rooms to
## go round and the fight had monsters hunting, that the numbers are in order, that the report and the frames were
## written, and that the saved world was never touched. With --diagnose (its own line) it plays the diagnose levels
## under every change (BenchTrials) and checks too that each change changed something, that the window's resolution,
## anti-aliasing and shadow atlas were put back, and that the report has every change and its verdict. With --fixed-fps 60 every frame takes 1/60 s, so the run
## prints the same lines every time. It also holds every bitmap texture of the models to what keeps video memory down
## (SPEC 8.2): compressed for the graphics card, at most 2048 pixels a side, a normal map as a normal map.


func run(b: Bench) -> void:
	var fails := 0
	var counted: int = b.runs.filter(func(r): return r[1] != BenchTrials.PRIME).size()
	var idle: bool = b.left_out.all(func(st): return BenchTrials.idle(st.trial, st.facts))
	fails += _say(b.done.size() + b.left_out.size() == counted and idle, "every run was built and measured, or left out with nothing to change (%d of %d measured, %d left out: %s)" % [b.done.size(), counted, b.left_out.size(), b.left_out.map(func(st): return "%s %s" % [st.scene.get("level", ""), st.trial])])
	var frames := 0
	for st in b.done:
		var s: BenchStats = st
		var m: Dictionary = s.summary()
		var id: String = s.scene.get("level", "?") + ("" if s.trial == "" else " " + s.trial)
		frames += s.frames()
		print("INFO  bench %s: %d frames counted, %d warming up, %d rooms on the way round (%d cut to), %d hunting" % [id, s.frames(), s.warm_ms.size(), s.rooms, s.cuts, s.hunting])
		fails += _say(s.frames() >= 55, "%s: a second of frames was counted" % id)
		fails += _say(m["median"] <= m["p95"] and m["p95"] <= m["p99"] and m["p99"] <= m["worst"] and m["fps"] > 0.0 and m["low1"] <= m["fps"] + 0.001, "%s: median, 95%%, 99%% and worst frame are in order, and the 1%% low is no faster than the average" % id)
		if s.trial != "" and s.trial != "as_is":
			print("INFO  %s changed: %s" % [id, s.facts])
			fails += _say(_changed(s), "%s: the change changed something" % id)
		if s.scene.get("fight", false):
			fails += _say(s.hunting > 0, "%s: in the fight, monsters are hunting the player" % id)
		else:
			fails += _say(s.rooms >= 2 and (s.travelled > 0.0 or s.stops > 0), "%s: the tour has rooms to go round, and the camera walked or looked round" % id)
	var text := FileAccess.get_file_as_string(b.report_path) if b.report_path != "" else ""
	var named := text != ""
	for e in b.scenes:
		named = named and text.contains(str(e.get("name", "")))
	fails += _say(named and text.contains("Graphics card:") and text.contains("Renderer:"), "the report was written, with the machine and every scene")
	if b.diagnose:
		var all := text.count("Most help to the 95% frame time") == b.scenes.size()
		for t in BenchTrials.ALL:
			all = all and text.contains(t[1])
		fails += _say(all, "the report has every change, and for each level what helped most")
		var vp := b.get_viewport()
		fails += _say(BenchTrials.window(vp) == b.window_before, "the window's resolution, anti-aliasing and shadow atlas were put back")
	var raw := FileAccess.get_file_as_string(b.report_path.get_basename() + ".csv") if b.report_path != "" else ""
	fails += _say(raw.strip_edges().split("\n").size() == frames + 1, "the frames were written beside it, one row each (%d)" % frames)
	fails += _say(State.memory_only, "the saved world was never read or written")
	fails += _textures()
	print("RESULT  %d failures" % fails)
	b.get_tree().quit(fails)


## Whether a diagnose change did what it says (BenchTrials.apply's count of what it changed).
func _changed(s: BenchStats) -> bool:
	match s.trial:
		"shadows_full", "shadows_low":
			return s.facts.get("tier", "") == s.trial.trim_prefix("shadows_")
		"no_shadows", "half_shadows":
			return s.facts.get("lights", 0) > 0
		"slots_small", "slots_big":
			return s.facts.get("slots", 0) == 256 and s.facts.get("atlas", 0) == (16384 if s.trial == "slots_big" else 8192)
		"things_no_shadows":
			return s.facts.get("things", 0) > 0
		"plain":
			return s.facts.get("plain", 0) > 0
		"half_res":
			return s.facts.get("scale", 0.0) == 0.5
		"no_effects":
			return s.facts.get("effects", 0) == 1
		"frozen":
			return s.facts.get("frozen", 0) > 0
		"no_culling":
			return s.facts.get("limited", 0) > 0 and s.facts.get("after", -1) == 0 and not s.facts.get("occluders", true)
		"every_tick":
			return s.facts.get("monsters", 0) > 0
	return false


## Every .jpg and .png beside a model (the monsters' and the outside furniture's maps) and in a kit's art folder (the
## pictures its materials name), by its import settings.
func _textures() -> int:
	var dirs: Array = ["res://actors/"]
	for k in DirAccess.get_directories_at("res://kits/"):
		dirs.append("res://kits/%s/models/" % k)
		dirs.append("res://kits/%s/models/ext/" % k)
		dirs.append("res://kits/%s/art/" % k)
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
