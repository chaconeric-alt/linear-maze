extends RefCounted
## WorldCodes - words a world makes up once and keeps (the Carbon House's Stand Down code, 4 Dec; SPEC 4.12):
## "{code:<name>}" in a panel's words (its text, its options' labels and results) is put as the world's code of that
## name: a word from the game's "codes" "words" and three digits ("KESTREL 4-4-1"), drawn from the world's seed, so the
## same in every place and on every visit in one world and another in the next.
class_name WorldCodes


## The world's code of this name.
static func of(name: String) -> String:
	var rng := Dice.derive(State.world_seed(), "code " + name)
	var words: Array = LM.game.get("codes", {}).get("words", [])
	var w := str(Dice.pick(rng, words)) if not words.is_empty() else name.to_upper()
	return "%s %d-%d-%d" % [w, rng.randi_range(1, 9), rng.randi_range(1, 9), rng.randi_range(1, 9)]


## `v` (words, or a panel's dictionary of them) with every "{code:<name>}" put as the world's code; anything else as it
## was. A copy only where something was put.
static func fill(v: Variant) -> Variant:
	if v is String:
		var s: String = v
		var at := s.find("{code:")
		while at >= 0:
			var end := s.find("}", at)
			if end < 0:
				break
			s = s.substr(0, at) + WorldCodes.of(s.substr(at + 6, end - at - 6)) + s.substr(end + 1)
			at = s.find("{code:")
		return s
	if v is Array:
		return (v as Array).map(func(x: Variant) -> Variant: return WorldCodes.fill(x))
	if v is Dictionary:
		var out := {}
		for k in v:
			out[k] = WorldCodes.fill(v[k])
		return out
	return v
