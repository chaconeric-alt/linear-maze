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
	return Threat.scale_of(Threat.of(data), kind)


## What threat level `n` does to `kind`.
static func scale_of(n: int, kind: String) -> float:
	var by: Array = LM.game.get("threat", {}).get(kind, [])
	if by.is_empty():
		return 1.0
	return float(by[mini(maxi(1, n), by.size()) - 1])


## The threat level at a cell of a level: the room's own "threat" there (a room of the level's, or of one of its
## floors), else the place's. One place can be Threat 1 at its door and 4 at its vault (the Carbon House).
static func at(lv: Level, p: Vector2i, storey := 0) -> int:
	var name := str(lv.cell_s(p.x, p.y, storey).get("room", ""))
	if name != "":
		var rooms: Array = lv.data.get("rooms", []).duplicate()
		for f in lv.data.get("floors", []):
			rooms.append_array(f.get("rooms", []))
		for r in rooms:
			if str(r.get("name", "")) == name and r.has("threat"):
				return maxi(1, int(r["threat"]))
	return Threat.of(lv.data)


## How much tougher a monster is for where the level put it (its entry's "at" and "level"; the place's, made elsewhere).
static func actor_scale(lv: Level, e: Dictionary) -> float:
	var at: Variant = e.get("at")
	if at is Array and at.size() >= 2:
		return Threat.scale_of(Threat.at(lv, Vector2i(int(at[0]), int(at[1])), int(e.get("level", 0))), "hp")
	return Threat.scale(lv.data, "hp")


## What the level being played does to `kind` where `pos` is (the room's threat there, else the place's); 1 with no
## level.
static func here(kind: String, pos: Variant = null) -> float:
	var lv: Level = Game.level
	if lv == null:
		return 1.0
	if not pos is Vector3:
		return Threat.scale(lv.data, kind)
	return Threat.scale_of(Threat.at(lv, lv.cell_of(pos), floori((pos.y + 0.3) / lv.H)), kind)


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
