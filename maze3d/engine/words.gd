extends RefCounted
## Words - a game's lines of text kept in one place, so they can be changed without touching a level (Eric, 6 Dec: "keep
## all the blurbs and text as easily editable"). Every .json file in the game's "words/" folder is a dictionary of
## entries by key ("rt.ground.sign.bunker_door": "THE ROBOTORIUM ...", or a list of lines). Anywhere a level, a def or
## a panel has text:
##   "@<key>"        the whole string is that entry (a key with a dot in it, or one there is: other "@words", a
##                   generator's templates, are left alone) (a list stays a list where a list is wanted: a message's "pick")
##   "{w:<key>}"     the entry is put in place, inside other words
## Resolved as the text is shown (Game.say, panels, signs, what things say), so a change to a words file shows on the
## next run with no level script run again. A key that is not there is warned of once and shows as the key itself.
## SPEC.md 3.8.
class_name Words

static var _table: Dictionary = {}
static var _loaded := ""
static var _warned: Dictionary = {}


## Read every words file of the game whose folder is `root` ("res://games/havenot/"). LM.boot calls it.
static func load_game(root: String) -> void:
	_table = {}
	_warned = {}
	_loaded = root
	var dir := DirAccess.open(root + "words")
	if dir == null:
		return
	var names: Array = []
	for f in dir.get_files():
		if f.ends_with(".json"):
			names.append(f)
	names.sort()                                     # the same order everywhere: a later file's entry wins
	for f in names:
		var d: Variant = LM.read_json(root + "words/" + f)
		if d is Dictionary:
			for k in d:
				_table[str(k)] = d[k]


## Is "@<key>" one of ours: an entry, or (missing, and so warned of) a dotted key ("rt.ground.x")? Other "@words"
## (a generator's templates, "@monster1") are left as they are.
static func _ours(key: String) -> bool:
	return _table.has(key) or (key.contains(".") and not key.begins_with(".") and not key.ends_with("."))


## Is there an entry of that key?
static func has(key: String) -> bool:
	return _table.has(key)


## Every key there is (Schema checks the keys a level names against them).
static func keys() -> Array:
	return _table.keys()


## The entry of that key as it is (a line, or a list of lines); the key itself if there is none.
static func entry(key: String) -> Variant:
	if _table.has(key):
		return _table[key]
	if not _warned.has(key):
		_warned[key] = true
		push_warning("Words: no entry \"%s\"" % key)
	return key


## `v` (words, a list of them, or a dictionary: a panel, an effect) with every "@key" and "{w:key}" put as its entry; a
## copy only where something was put. A whole "@key" whose entry is a list becomes that list.
static func fill(v: Variant) -> Variant:
	if v is String:
		return Words._one(v)
	if v is Array:
		return (v as Array).map(func(x: Variant) -> Variant: return Words.fill(x))
	if v is Dictionary:
		var out := {}
		for k in v:
			out[k] = Words.fill(v[k])
		return out
	return v


## As fill, but always a line: a list is put one item to a line.
static func text(v: Variant) -> String:
	var r: Variant = Words.fill(v)
	if r is Array:
		return "\n".join((r as Array).map(func(x: Variant) -> String: return str(x)))
	return str(r)


static func _one(s: String) -> Variant:
	if s.begins_with("@") and s.length() > 1 and not s.contains(" ") and Words._ours(s.substr(1)):
		return Words.fill(Words.entry(s.substr(1)))
	var at := s.find("{w:")
	while at >= 0:
		var end := s.find("}", at)
		if end < 0:
			break
		var e: Variant = Words.entry(s.substr(at + 3, end - at - 3))       # ({w:...} is only ever ours)
		var put := "\n".join(e) if e is Array else str(e)
		s = s.substr(0, at) + put + s.substr(end + 1)
		at = s.find("{w:", at + put.length())
	return s
