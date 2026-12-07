extends RefCounted
## Broadcasts - what comes over the character's radio unasked, wherever they are, the bunker too (HaveNot: the
## Robotorium's Rewards spam, for the scavenger who gave the kiosk their address). The game's "broadcasts":
##   {"rt_rewards": {"when": "char:rt_subscribed", "unless": "char:rt_unsubscribed", "every": [240, 480], "noise": 15,
##                   "sound": "rt_chime", "kicker": "ROBOTORIUM REWARDS", "lines": ["...", "..."], "do": [effects]}}
## While its when and unless allow (flags of any scope; a "char:" one goes with the character), a wait drawn from
## "every" counts down in play; at nought it shows its next line as a message under its kicker, plays its sound, makes
## a noise of "noise" metres at the player (it wakes what sleeps near them) and runs "do". The lines go in order, then
## at random; "{sent}" in them is how many this character has been sent, kept on their record ("sent": id -> count).
## Lines may be "@key" (Words). Draws from a stream of the character's own. Ticked by the Level (every level, and home).
## SPEC.md 5.29.
class_name Broadcasts

static var _rng: RandomNumberGenerator
static var _who := ""                    # the character the stream and the waits are for
static var _left: Dictionary = {}        # broadcast id -> seconds to its next


## Time passes in `level`, in play.
static func tick(level: Level, dt: float) -> void:
	var all: Dictionary = LM.game.get("broadcasts", {})
	if all.is_empty():
		return
	var who := str(State.character().get("id", ""))
	if who == "":
		return
	if who != _who:
		_who = who
		_rng = Dice.derive(Dice.base, "broadcasts " + who)
		_left = {}
	for id in all:
		var b: Dictionary = all[id]
		if not Broadcasts.on_air(b):
			_left.erase(id)
			continue
		if not _left.has(id):
			_left[id] = Broadcasts._wait(b)
		_left[id] = float(_left[id]) - dt
		if float(_left[id]) <= 0.0:
			_left[id] = Broadcasts._wait(b)
			Broadcasts.send(level, str(id))


## Do its when and unless allow it now?
static func on_air(b: Dictionary) -> bool:
	return (not b.has("when") or Game.has_flag(b["when"])) and not (b.has("unless") and Game.has_flag(b["unless"]))


## How many of that broadcast the character being played has been sent.
static func sent(id: String) -> int:
	return int(State.character().get("sent", {}).get(id, 0))


## Send it now (the tick, or a test): its next line, its sound, its noise, its effects.
static func send(level: Level, id: String) -> void:
	var b: Dictionary = LM.game.get("broadcasts", {}).get(id, {})
	var lines: Variant = Words.fill(b.get("lines", []))
	if lines is String:
		lines = [lines]
	var c := State.character()
	if not lines is Array or (lines as Array).is_empty() or c.is_empty():
		return
	if _rng == null:
		_rng = Dice.derive(Dice.base, "broadcasts " + str(c.get("id", "")))
	var n := Broadcasts.sent(id)
	var line := str(lines[n] if n < lines.size() else lines[_rng.randi() % lines.size()])
	var counts: Dictionary = c.get("sent", {})
	counts[id] = n + 1
	c["sent"] = counts
	line = line.replace("{sent}", str(n + 1))
	var kicker := Words.text(b.get("kicker", ""))
	Game.say("%s  ·  %s" % [kicker, line] if kicker != "" else line, "broadcast")
	LM.sound(str(b.get("sound", "")))
	var pl: Node3D = Game.player
	if float(b.get("noise", 0.0)) > 0.0 and pl != null and is_instance_valid(pl) and level.perception != null:
		level.perception.noise(pl.global_position, float(b["noise"]), "radio")
	Events.emit("broadcast.sent", {"id": id, "count": n + 1})
	Game.run_effects(b.get("do"), {})


static func _wait(b: Dictionary) -> float:
	var e: Variant = b.get("every", 300.0)
	if e is Array and (e as Array).size() >= 2:
		return _rng.randf_range(float(e[0]), float(e[1]))
	return maxf(1.0, float(e))
