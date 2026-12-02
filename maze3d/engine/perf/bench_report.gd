extends RefCounted
## BenchReport - what a benchmark found, written down: a text report (the computer and how it was drawing, then each
## scene in plain words) and, beside it, every frame of every scene as a CSV file, so two runs can be compared frame by
## frame and nothing rests on the averages alone. Both go in user://bench/ under the time of the run; the text is put on
## the clipboard too, ready to paste wherever it is to be read.
class_name BenchReport

const DIR := "user://bench/"


## The whole report: heading, the machine, the settings it was drawn with, each scene, and how the numbers are counted.
static func text(title: String, settings: String, scenes: Array, when: String) -> String:
	var out := PackedStringArray()
	out.append("%s benchmark · %s" % [title, when])
	out.append_array(PerfFacts.machine())
	out.append("Drawn at: %s" % settings)
	out.append("")
	for st in scenes:
		out.append((st as BenchStats).text())
		out.append("")
	out.append("Frame rates are uncapped (vsync off for the run). 95% and 99%: the frame time that 95% and 99% of frames")
	out.append("took no longer than. 1% low: the frame rate of the slowest 1% of frames. A stall: a frame over 50 ms.")
	out.append("Drawing times are what Godot measured for the graphics card and the processor (0 where the driver cannot")
	out.append("time it); the game's scripts are the monsters, the player, doors, traps and the rest of the game's own work.")
	return "\n".join(out)


## Every frame of every scene, one row each.
static func csv(scenes: Array) -> String:
	var out := PackedStringArray(["scene,frame,ms,draws,triangles,cpu_ms,gpu_ms,logic_ms"])
	for st in scenes:
		var s := st as BenchStats
		for i in s.rows.size():
			var r: Array = s.rows[i]
			out.append("%s,%d,%.3f,%d,%d,%.3f,%.3f,%.3f" % [s.scene.get("level", "?"), i, r[0], r[1], r[2], r[3], r[4], r[5]])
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
