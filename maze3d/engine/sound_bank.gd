extends RefCounted
## SoundBank - the game's sounds, by id: a recording where the game has one, otherwise made from its def as before
## (SPEC.md 3.5). A recording is a .ogg, .wav or .mp3 in the game's `sounds/` folder named for the sound (shot.ogg),
## or several numbered after it (shot_1.ogg, shot_2.ogg ...: one of them at random each time it plays), or the files
## the sound's def names (`file`, or `files` for several). A recording with no def is a sound of its own, by its name.
## Whichever it is, a sound plays the same way (LM.sound, LM.loop), so a recording can replace a synthesised sound
## without anything else changing.
class_name SoundBank

const EXTS := ["ogg", "wav", "mp3"]
const FOLDER := "sounds/"

var recorded: Dictionary = {}   # id -> the files it plays, for the sounds that have recordings (the self-test asks)
var problems: Array = []        # the files a def names that do not load (the registry warns of them)
var _streams: Dictionary = {}   # id -> [AudioStream, ...]: one, or a recording's variants
var _volume: Dictionary = {}    # id -> dB, a recording's own `volume`

static var _number := RegEx.create_from_string("^(.+)_(\\d+)$")


func _init(table: Dictionary, root: String) -> void:
	var found := _folder(root + FOLDER, table)
	for id in table:
		var d: Dictionary = table[id]
		var paths: Array = []
		for f in d.get("files", [d["file"]] if d.has("file") else []):
			var p := path_of(str(f), root)
			if load_stream(p) == null:
				problems.append("sound '%s': no recording '%s'" % [id, f])
			else:
				paths.append(p)
		if paths.is_empty():
			paths = found.get(id, [])
		if paths.is_empty():
			_streams[id] = [synth(d)]
		else:
			_use(id, paths, d)
	for id in found:
		if not _streams.has(id):
			_use(id, found[id], {})


func has(id: String) -> bool:
	return _streams.has(id)


## The sound to play: its one stream, or one of its recording's variants at random (only what it sounds like: the
## global stream).
func stream(id: String) -> AudioStream:
	var s: Array = _streams[id]
	return s[0] if s.size() == 1 else s[randi() % s.size()]


## How much louder or quieter than as recorded, in dB (the def's `volume`; 0 for a synthesised sound).
func volume(id: String) -> float:
	return float(_volume.get(id, 0.0))


func _use(id: String, paths: Array, d: Dictionary) -> void:
	var streams: Array = []
	for p in paths:
		var s := load_stream(p)
		if s != null:
			streams.append(_looped(s) if d.get("loop", false) else s)
	if streams.is_empty():
		_streams[id] = [synth(d)]
		return
	_streams[id] = streams
	recorded[id] = paths
	if d.has("volume"):
		_volume[id] = float(d["volume"])


## The recordings in the game's sounds folder, by the sound they are for: shot.ogg and shot_1.ogg ... are "shot"
## (unless shot_1 is a sound of its own). A built game lists an imported file by its .import; the name before it counts.
static func _folder(dir: String, table: Dictionary) -> Dictionary:
	var out := {}
	if not DirAccess.dir_exists_absolute(dir):
		return out
	for n in DirAccess.get_files_at(dir):
		var f := n.trim_suffix(".import").trim_suffix(".remap")
		if not f.get_extension().to_lower() in EXTS:
			continue
		var id := f.get_basename()
		var m := _number.search(id)
		if m != null and not table.has(id):
			id = m.get_string(1)
		var list: Array = out.get_or_add(id, [])
		if not list.has(dir + f):
			list.append(dir + f)
	for id in out:
		out[id].sort()
	return out


## The path of a recording named in a game's data: from the game's folder unless it says where.
static func path_of(file: String, root: String) -> String:
	if file.begins_with("res://") or file.begins_with("user://"):
		return file
	return root + file


## A recording as a stream, or null. One Godot has imported comes through the resource loader (as it will in a built
## game); one dropped into the folder and not imported yet is read as it is.
static func load_stream(p: String) -> AudioStream:
	if ResourceLoader.exists(p):
		var r: Variant = load(p)
		if r is AudioStream:
			return r
	if not FileAccess.file_exists(p):
		return null
	match p.get_extension().to_lower():
		"ogg":
			return AudioStreamOggVorbis.load_from_file(p)
		"wav":
			return AudioStreamWAV.load_from_file(p)
		"mp3":
			return AudioStreamMP3.load_from_file(p)
	return null


## A copy of the recording that plays round and round (a hum, running water), for a def that says `loop`.
static func _looped(s: AudioStream) -> AudioStream:
	var c: AudioStream = s.duplicate()
	if c is AudioStreamWAV:
		c.loop_mode = AudioStreamWAV.LOOP_FORWARD
		c.loop_begin = 0
		c.loop_end = int(c.get_length() * c.mix_rate)
	elif c is AudioStreamOggVorbis or c is AudioStreamMP3:
		c.loop = true
	return c


## A sound made from its def: a tone gliding from `freq` to `to` over `dur`, mixed with noise, shaped and filtered.
static func synth(d: Dictionary) -> AudioStreamWAV:
	var rate := 22050
	var dur: float = d.get("dur", 0.2)
	var n := int(rate * dur)
	var data := PackedByteArray()
	data.resize(n * 2)
	var f0: float = d.get("freq", 440.0)
	var f1: float = d.get("to", f0)
	var noise_amt: float = d.get("noise", 0.0)
	var decay: float = d.get("decay", 6.0)
	var wave: String = d.get("wave", "sine")
	var vib: float = d.get("vibrato", 0.0)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(str(d))
	var ph := 0.0
	var lp := 0.0
	var cutoff: float = d.get("lowpass", 1.0)
	var looped: bool = d.get("loop", false)          # a hum or running water: played round and round, no fade
	for i in n:
		var t := float(i) / n
		var f: float = lerp(f0, f1, t) * (1.0 + vib * sin(t * dur * 40.0))
		ph += f / rate
		var s := 0.0
		match wave:
			"square": s = 1.0 if fmod(ph, 1.0) < 0.5 else -1.0
			"saw": s = fmod(ph, 1.0) * 2.0 - 1.0
			_: s = sin(ph * TAU)
		s = s * (1.0 - noise_amt) + rng.randf_range(-1.0, 1.0) * noise_amt
		lp += (s - lp) * cutoff
		var env: float = 1.0 if looped else exp(-decay * t) * minf(1.0, t * n / 60.0)
		var v := int(clamp(lp * env * d.get("gain", 0.6), -1.0, 1.0) * 32000.0)
		data.encode_s16(i * 2, v)
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = rate
	w.data = data
	if looped:
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_end = n
	return w
