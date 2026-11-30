extends RefCounted
## CurioHints - the trouble tickets on a Monoid's board (InstallationCurios; Eric's list, 30 Nov: "Some of the tickets
## give ideas about how to access areas. Some of the tickets tell you where dangerous robots are."). They are written
## from where things are in the place as it is laid: its key cards first, then its people, each in the written room it
## is in, in the rules' "hints" lines ("card", "monster": "{what}" and "{where}" put in), and its jokes ("none") for the
## rest. Every number from the curios' words stream.
class_name CurioHints


## `n` tickets for the place (see the top of this file).
static func write(ctx: GenContext, where: Array, hints: Dictionary, words: Dictionary, said: RandomNumberGenerator, n: int) -> Array:
	var cards: Array = []
	var people: Array = []
	var seen := {}
	for t in ctx.things:
		if not t.get("at") is Array or int(t.get("level", 0)) != 0:
			continue
		var i := CurioHints._area_at(ctx, Vector2i(int(t["at"][0]), int(t["at"][1])))
		if i < 0 or where[i].get("room", {}).is_empty():
			continue
		var room := str(where[i]["room"].get("name", ""))
		var fact: Array = []
		if str(t.get("item", "")) == "keycard":
			fact = ["card", str(t.get("color", "red")), room]
		elif t.has("actor") and not t.get("off_duty", false):
			fact = ["monster", CurioHints._a(str(LM.defs.get("actors", {}).get(t["actor"], {}).get("name", t["actor"]))), room]
		if not fact.is_empty() and not seen.has(str(fact)):
			seen[str(fact)] = true
			(cards if fact[0] == "card" else people).append(fact)
	var out: Array = []
	for fact in CurioHints._shuffled(cards, said) + CurioHints._shuffled(people, said):
		if out.size() < n:
			out.append(CurioHints._line(hints.get(fact[0], []), words, said).format({"what": fact[1], "where": fact[2]}))
	while out.size() < n:
		out.append(CurioHints._line(hints.get("none", []), words, said))
	return out


static func _line(lines: Array, words: Dictionary, said: RandomNumberGenerator) -> String:
	return InstallationWords.expand(str(lines[said.randi() % lines.size()]), words, said) if not lines.is_empty() else ""


static func _shuffled(list: Array, said: RandomNumberGenerator) -> Array:
	var out := list.duplicate()
	for i in range(out.size() - 1, 0, -1):
		var j := said.randi() % (i + 1)
		var x: Variant = out[i]
		out[i] = out[j]
		out[j] = x
	return out


## "a Monoid", "an Auditor".
static func _a(name: String) -> String:
	return ("an " if "AEIOU".contains(name.left(1).to_upper()) else "a ") + name


## The area a cell of the main floor is in, or -1.
static func _area_at(ctx: GenContext, c: Vector2i) -> int:
	for i in ctx.areas.size():
		if (ctx.areas[i]["rect"] as Rect2i).has_point(c) and ctx.room_of[c.y][c.x] == ctx.areas[i]["unit"]:
			return i
	return -1
