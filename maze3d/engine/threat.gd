extends RefCounted
## Threat - how dangerous a place is, and how a world earns harder places (SPEC 5.26; the grandeur design's step 7, Eric,
## 30 Nov: "the character finds better armour and weapons and becomes able to fight more powerful monsters"; harder
## places are earned).
##   - A place's threat level is its level data's "threat" ({"level": n, "cleared": the flag that says it was beaten});
##     a place without one is level 1.
##   - The game's "threat" says what a level does: "hp" (the monsters' health times, by level) and "damage" (what the
##     player takes times, by level), "levels" (how many there are), "start" (the level a world opens with).
##   - A world's "threat" is the highest level it has opened. Coming out alive from a place at that level with its
##     "cleared" flag set opens the next (`beaten`), up to "levels"; what is said is the game's "threat" "opened".
class_name Threat


## The place's threat level (its level data's "threat" "level"), 1 without one.
static func of(data: Dictionary) -> int:
	var t: Variant = data.get("threat", {})
	return maxi(1, int(t.get("level", 1))) if t is Dictionary else 1


## A place's find (the game's "threat" "finds"): a "weapon" or an "armor" (a suit) of threat level `n`, or of the next
## at the finds' "up" chance; "" when the game has none of that tier. Draws once (the chance) and, with any to pick
## from, once more. The installation generator's find, and a built level's container that holds "find:weapon".
static func find_item(kind: String, n: int, rng: RandomNumberGenerator) -> String:
	var up := float(LM.game.get("threat", {}).get("finds", {}).get("up", 0.0))
	var t := n + (1 if rng.randf() < up and n < levels() else 0)
	var ids: Array = LM.defs.get("items", {}).keys().filter(func(id: String) -> bool:
		var d: Dictionary = LM.defs["items"][id]
		return int(d.get("tier", 0)) == t and (d.get("kind") == "weapon" if kind == "weapon" else d.get("armor") is Dictionary))
	ids.sort()
	return "" if ids.is_empty() else str(ids[rng.randi() % ids.size()])


## What the place's level does to `kind` ("hp", "damage"): the game's "threat" list at that level (its last past the
## end); 1 without one.
static func scale(data: Dictionary, kind: String) -> float:
	var by: Array = LM.game.get("threat", {}).get(kind, [])
	if by.is_empty():
		return 1.0
	return float(by[mini(Threat.of(data), by.size()) - 1])


## What the level being played does to `kind` (Threat.scale over Game.level's data); 1 with no level.
static func here(kind: String) -> float:
	return Threat.scale(Game.level.data, kind) if Game.level != null else 1.0


## How many threat levels the game has (1 without its "threat").
static func levels() -> int:
	return maxi(1, int(LM.game.get("threat", {}).get("levels", 1)))


## The highest level the world has opened (the game's "threat" "start" for a new world).
static func opened() -> int:
	return clampi(int(State.world().get("threat", LM.game.get("threat", {}).get("start", 1))), 1, Threat.levels())


## The place was left alive: if it was at the highest level opened and its "cleared" flag is set, the next is opened,
## and said. What was said ("" for nothing).
static func beaten(data: Dictionary) -> String:
	var t: Variant = data.get("threat", {})
	if not t is Dictionary or str(t.get("cleared", "")) == "" or not Game.has_flag(str(t["cleared"])):
		return ""
	var n := Threat.of(data)
	if n < Threat.opened() or n >= Threat.levels():
		return ""
	State.world()["threat"] = n + 1
	var said := str(LM.game.get("threat", {}).get("opened", "Threat level %d is open to you now.")) % (n + 1)
	Game.say(said, "good")
	return said
