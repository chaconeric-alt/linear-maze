extends RefCounted
## BenchReport - what a benchmark found, written down: a text report (the computer and how it was drawing, then each
## scene in plain words; for the diagnose run, a table to a level, a line to each change, held against the level as it
## is) and, beside it, every frame of every run as a CSV file, so two runs can be compared frame by frame and nothing
## rests on the averages alone. Both go in user://bench/ under the time of the run; the text is put on the clipboard
## too, ready to paste wherever it is to be read.
class_name BenchReport

const DIR := "user://bench/"


## The whole report: heading, the machine, the settings it was drawn with, each scene, and how the numbers are counted.
static func text(title: String, settings: String, scenes: Array, when: String) -> String:
	var out := PackedStringArray()
	out.append("%s · %s" % [title, when])
	out.append_array(PerfFacts.machine())
	out.append("Drawn at: %s" % settings)
	out.append("")
	for st in scenes:
		out.append((st as BenchStats).text())
		out.append("")
	out.append("Frame rates are uncapped (vsync off for the run). 95% and 99%: the frame time that 95% and 99% of frames")
	out.append("took no longer than. 1% low: the frame rate of the slowest 1% of frames. A stall: a frame over 50 ms.")
	out.append("Drawing times are what Godot measured for the graphics card and the processor in a typical frame (the median;")
	out.append("0 where the driver cannot time it); the game's scripts are the monsters, the player, doors, traps and the rest.")
	return "\n".join(out)


## The diagnose run's report: for each level, a line to each change, and how far each moved the 95% frame time from
## the level as it is (the frames that make a stutter: the average hides them).
static func trials_text(title: String, settings: String, runs: Array, when: String, left_out: Array = []) -> String:
	var out := PackedStringArray(["%s · %s" % [title, when]])
	out.append_array(PerfFacts.machine())
	out.append("Drawn at: %s" % settings)
	out.append("Each line is the level built afresh, warmed up, then measured along the same walk (or the same fight), with one change.")
	var levels: Array = []
	for st in runs:
		if not levels.has(st.scene):
			levels.append(st.scene)
	for e in levels:
		out.append("")
		out.append("%s  [%s], %s" % [e.get("name", ""), e.get("level", ""), "a fight" if e.get("fight", false) else "a walk round"])
		out.append("  %-72s %6s %6s %6s %6s %6s %7s %9s %5s %5s %7s %8s" % ["change", "fps", "median", "95%", "99%", "1% low", "draws", "triangles", "card", "proc", "scripts", "95% vs"])
		var base := {}
		var moved: Array = []
		for st in runs:
			if st.scene != e:
				continue
			var s: Dictionary = (st as BenchStats).summary()
			if st.trial == "as_is":
				base = s
			var vs := "" if base.is_empty() or st.trial == "as_is" else "%+.0f%%" % (100.0 * (s["p95"] - base["p95"]) / maxf(base["p95"], 0.001))
			if vs != "":
				moved.append([s["p95"] - base["p95"], BenchTrials.words(st.trial), vs])
			out.append("  %-72s %6.1f %6.1f %6.1f %6.1f %6.1f %7d %9s %5.1f %5.1f %7.1f %8s" % [BenchTrials.words(st.trial), s["fps"], s["median"], s["p95"], s["p99"],
				s["low1"], roundi(s["draws"]), PerfReadout.millions(s["triangles"]), s["gpu_ms"], s["cpu_ms"], s["logic_ms"], vs])
		for st in left_out:                          # the changes with nothing to change in this level
			if st.scene == e:
				out.append("  %-72s %s" % [BenchTrials.words(st.trial), BenchTrials.idle_why(st.trial)])
		moved.sort_custom(func(a, b): return a[0] < b[0])
		var best := PackedStringArray()
		for m in moved.slice(0, 3):
			if m[0] < -0.01 * base.get("p95", 0.0):        # a cut of more than 1%: less is noise
				best.append("%s (%s)" % [m[1], m[2]])
		out.append("  Most help to the 95%% frame time: %s" % (", ".join(best) if not best.is_empty() else "none of the changes"))
	out.append("")
	out.append("fps is the average; median, 95%, 99% are frame times in ms (95% of frames took no longer); 1% low is the frame")
	out.append("rate of the slowest 1% of frames. card and proc: the graphics card's and the processor's time drawing a typical")
	out.append("frame; scripts: the game's own work in it. A change that cuts the 95% time a lot is what holds the game back there.")
	return "\n".join(out)


## Every frame of every run, one row each (trial: the diagnose run's change, empty in the benchmark).
static func csv(scenes: Array) -> String:
	var out := PackedStringArray(["scene,trial,frame,ms,draws,triangles,cpu_ms,gpu_ms,logic_ms"])
	for st in scenes:
		var s := st as BenchStats
		for i in s.rows.size():
			var r: Array = s.rows[i]
			out.append("%s,%s,%d,%.3f,%d,%d,%.3f,%.3f,%.3f" % [s.scene.get("level", "?"), s.trial, i, r[0], r[1], r[2], r[3], r[4], r[5]])
	return "\n".join(out)


## Write both files; the path of the text report (as the computer names it), or "" if it could not be written.
static func save(report: String, raw: String, stamp: String) -> String:
	DirAccess.make_dir_recursive_absolute(DIR)
	var path := DIR + "bench-%s.txt" % stamp
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return ""
	f.store_string(report + "\n")
	f.close()
	var g := FileAccess.open(DIR + "bench-%s.csv" % stamp, FileAccess.WRITE)
	if g != null:
		g.store_string(raw + "\n")
		g.close()
	DisplayServer.clipboard_set(report)
	return ProjectSettings.globalize_path(path)


## The run's time, for the report's heading and its file names: "2026-12-02 10:30" and "20261202-103012".
static func stamps() -> Array:
	var t := Time.get_datetime_dict_from_system()
	return ["%04d-%02d-%02d %02d:%02d" % [t["year"], t["month"], t["day"], t["hour"], t["minute"]],
		"%04d%02d%02d-%02d%02d%02d" % [t["year"], t["month"], t["day"], t["hour"], t["minute"], t["second"]]]
