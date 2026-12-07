extends RefCounted
## Points - a character's own score of points, kept on the character's record ("points"), not the run's or the bunker's
## (HaveNot: the Robotorium's Reward Points). A new character has none. Got from an item that carries "points" (taken),
## or the "points" effect ({"amount": 25}, or minus); spent at a panel option's "points" price (OptionGates). A death
## takes back what was got on the expedition, as it takes back everything else (State.after_death).
## The game names them: game.json "points": {"name": "Reward Points", "short": "RP"}. They show beside the credits in
## every level of an installation written "points": true, and always on the inventory screen; the bunker says nothing
## of them. "{points}" and "{name}" (the character's) in a panel's words are put as they are now.
## SPEC.md 5.28.
class_name Points


## The points the character being played has.
static func held() -> int:
	return int(State.character().get("points", 0))


## Add n (or take, with n below nought; never below nought). Says so, unless `quiet`.
static func add(n: int, quiet := false) -> void:
	var c := State.character()
	if c.is_empty() or n == 0:
		return
	c["points"] = maxi(0, int(c.get("points", 0)) + n)
	if not quiet:
		Game.say("%s%d %s" % ["+" if n > 0 else "", n, Points.title()], "loot" if n > 0 else "info")
	Events.emit("points.changed", {"amount": n, "total": c["points"]})
	Game.changed.emit()


## What the game calls them ("Reward Points"), and for short ("RP").
static func title() -> String:
	return str(LM.game.get("points", {}).get("name", "Points"))


static func short() -> String:
	return str(LM.game.get("points", {}).get("short", "pts"))


## "25 RP".
static func label(n: int) -> String:
	return "%d %s" % [n, Points.short()]


## Are they shown on the HUD here: a level of an installation written "points": true?
static func shown_here() -> bool:
	if not (Game.level is Level):
		return false
	var inst := Installations.of_level(str((Game.level as Level).data.get("id", "")))
	return inst != "" and bool(Installations.all().get(inst, {}).get("points", false))


## `s` with "{points}" and "{name}" put as they are now.
static func fill(s: String) -> String:
	if s.contains("{points}"):
		s = s.replace("{points}", str(Points.held()))
	if s.contains("{name}"):
		var nm := str(State.character().get("name", ""))
		s = s.replace("{name}", nm if nm != "" else "Scavenger")
	return s
