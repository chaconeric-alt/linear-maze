extends Node3D
## SignBoard - a sign on a wall ("sign" in a level entry; LevelSigns draws its face). Its words can change, as a status
## screen's do (Eric's testers, 7 Dec: "status signs ... with the ability to change as statuses change while persistent
## signs remain as they are"): "{sys:<name>}" in them is that system's state now (its level's own name for the state,
## "IN SERVICE", where it gives one), put in again whenever a system changes; the "sign" effect gives a tagged sign new
## words; the level's memory keeps words so changed. A sign with a "count" has a number that climbs (SignCount).
class_name SignBoard

var level: Node3D
var ld: LevelData
var e: Dictionary
var cell: Vector2i
var words := ""                    # its words now, as written: before "{sys:...}" is put in
var label: Label3D
var count: SignCount
var _drawn := ""                   # what it showed when last drawn


func setup(lv: Node3D, data: LevelData, entry: Dictionary, p: Vector2i) -> void:
	level = lv
	ld = data
	e = entry
	cell = p
	words = Words.text(e["sign"])                  # "@key": the game's words files (Words)
	if e.get("count") is Dictionary:
		count = SignCount.new()
		count.level = lv
		count.words = words
		count.cfg = e["count"]
		add_child(count)
	draw()
	if words.contains("{sys:"):                    # a status: drawn again once the level is entered (its systems as the
		_listen()                                  # level's memory left them) and as they change


## Its face, drawn afresh with its words as they are now.
func draw() -> void:
	for c in get_children():
		if c != count:
			remove_child(c)
			c.queue_free()
	_drawn = shown()
	label = LevelSigns.draw(self, ld, e, cell, _drawn)
	if count != null:
		count.label = label


## What it says now: its count, or its words with the systems' states put in.
func shown() -> String:
	if count != null:
		return count.text()
	if words.contains("{sys:") and level is Level and (level as Level).systems != null:
		return (level as Level).systems.fill(words)
	return words


## New words (the "sign" effect), drawn at once.
func set_words(text: String) -> void:
	words = Words.text(text)
	if count != null:
		count.words = words
	draw()
	if words.contains("{sys:"):
		_listen()


func _listen() -> void:
	Events.on("system.changed", _on_system)        # (once each: the bus keeps a listener once)
	Events.on("level.entered", _on_system)


func _on_system(_ev: Dictionary) -> void:
	if shown() != _drawn:                            # (only when what it says has changed)
		draw()


func _exit_tree() -> void:
	Events.off("system.changed", _on_system)
	Events.off("level.entered", _on_system)


# ------------------------------------------------------------------ the level's memory (LevelMemory)
func remember() -> Dictionary:
	return {"words": words} if words != Words.text(e["sign"]) else {}


func recall(r: Dictionary) -> void:
	if r.has("words"):
		set_words(str(r["words"]))
