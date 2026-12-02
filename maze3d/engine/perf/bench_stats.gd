extends RefCounted
## BenchStats - one benchmark scene's frames: each frame's time and what the engine counted for it (PerfReadout.sample),
## and what they come to. Steady speed is judged by the slow frames as much as the average: the median, the 95th and
## 99th percentile frame times (95% and 99% of frames took no longer), the "1% low" (the frame rate of the slowest 1% of
## frames, averaged: 1000 / the mean of their times), the worst frame, and the stalls (frames over 50 ms, a visible
## hitch). The first seconds of a scene, while shaders are first compiled, are kept apart as its warm-up.
class_name BenchStats

const STALL_MS := 50.0

var scene: Dictionary            # the game's bench entry: level, name, fight
var trial := ""                  # the diagnose run's change laid over it (BenchTrials), or "" as the game draws it
var facts: Dictionary = {}       # what that change changed, counted
var load_ms := 0                 # how long the level took to build
var ms: PackedFloat32Array = []
var warm_ms: PackedFloat32Array = []
var rows: Array = []             # [ms, draws, triangles, cpu ms, gpu ms, logic ms] per frame, for the raw file
var _sum := {"draws": 0.0, "triangles": 0.0, "objects": 0.0}
var _times := {"cpu_ms": PackedFloat32Array(), "gpu_ms": PackedFloat32Array(), "logic_ms": PackedFloat32Array()}
var _max := {"draws": 0, "triangles": 0}
var memory := {"video": 0, "textures": 0, "ram": 0}       # the most in use at any frame
var rooms := 0                  # the rooms on the tour's way round, and how many it cuts to (cannot walk to)
var cuts := 0
var travelled := 0.0             # metres the camera went, and the times it stopped to look round
var stops := 0
var hunting := 0                 # the monsters hunting the player at the end (the fight)


func _init(entry: Dictionary, change := "") -> void:
	scene = entry
	trial = change


func warm(dt: float) -> void:
	warm_ms.append(dt * 1000.0)


func add(dt: float, s: Dictionary) -> void:
	var t := dt * 1000.0
	ms.append(t)
	for k in _sum:
		_sum[k] += float(s[k])
	for k in _times:
		_times[k].append(float(s[k]))
	for k in _max:
		_max[k] = maxi(_max[k], int(s[k]))
	for k in memory:
		memory[k] = maxi(memory[k], int(s[k]))
	rows.append([t, s["draws"], s["triangles"], s["cpu_ms"], s["gpu_ms"], s["logic_ms"]])


func frames() -> int:
	return ms.size()


## What the frames come to: fps (frames over the time they took), median, p95, p99, low1 (fps), worst (ms), stalls,
## the averages and peaks of what was drawn, and the typical (median) frame's drawing and script times: the drawing
## timers can carry a level's building or a change of shadows into a frame as seconds that were never drawing, and a
## median is not moved by a few such frames where an average is.
func summary() -> Dictionary:
	var n := ms.size()
	var sorted := ms.duplicate()
	sorted.sort()
	var total := 0.0
	for t in sorted:
		total += t
	var slow := maxi(1, n / 100)
	var slow_total := 0.0
	for i in range(maxi(0, n - slow), n):
		slow_total += sorted[i]
	var stalls := 0
	for t in sorted:
		if t > STALL_MS:
			stalls += 1
	var out := {"frames": n, "fps": 1000.0 * n / maxf(total, 0.001), "median": _at(sorted, 0.5), "p95": _at(sorted, 0.95),
		"p99": _at(sorted, 0.99), "low1": 1000.0 * slow / maxf(slow_total, 0.001), "worst": sorted[n - 1] if n > 0 else 0.0,
		"stalls": stalls, "draws_max": _max["draws"], "triangles_max": _max["triangles"]}
	for k in _sum:
		out[k] = _sum[k] / maxf(1.0, n)
	for k in _times:
		var v: PackedFloat32Array = _times[k].duplicate()
		v.sort()
		out[k] = _at(v, 0.5)
	var warm_worst := 0.0
	for t in warm_ms:
		warm_worst = maxf(warm_worst, t)
	out["warm_worst"] = warm_worst
	return out


## The frame time below which that share of frames fell (nearest rank).
static func _at(sorted: PackedFloat32Array, share: float) -> float:
	if sorted.is_empty():
		return 0.0
	return sorted[clampi(ceili(share * sorted.size()) - 1, 0, sorted.size() - 1)]


## The scene's block in the report, in plain words.
func text() -> String:
	var s := summary()
	var lines := PackedStringArray()
	lines.append("%s  [%s]" % [scene.get("name", scene.get("level", "?")), scene.get("level", "?")])
	lines.append("  built in %.1f s · worst frame while warming up %.0f ms" % [load_ms / 1000.0, s["warm_worst"]])
	lines.append("  %.1f fps average · median %.1f ms · 95%% %.1f ms · 99%% %.1f ms · 1%% low %.1f fps · worst %.1f ms · %d stalls over %d ms" % [
		s["fps"], s["median"], s["p95"], s["p99"], s["low1"], s["worst"], s["stalls"], int(STALL_MS)])
	lines.append("  draws %d average, %d most · triangles %s average, %s most · objects %d average" % [
		roundi(s["draws"]), s["draws_max"], PerfReadout.millions(s["triangles"]), PerfReadout.millions(s["triangles_max"]), roundi(s["objects"])])
	lines.append("  a typical frame's time: drawing, graphics card %.1f ms and processor %.1f ms · the game's scripts %.1f ms" % [s["gpu_ms"], s["cpu_ms"], s["logic_ms"]])
	lines.append("  memory at most: video %s (textures %s) · RAM %s" % [PerfReadout.megabytes(memory["video"]), PerfReadout.megabytes(memory["textures"]), PerfReadout.megabytes(memory["ram"])])
	if scene.get("fight", false):
		lines.append("  %d frames · a fight: %d monsters hunting at the end" % [s["frames"], hunting])
	else:
		lines.append("  %d frames · the way round takes in %d rooms (%d cut to, not walked); the camera walked %d m and looked round %d times" % [s["frames"], rooms, cuts, roundi(travelled), stops])
	return "\n".join(lines)
