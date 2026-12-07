extends Node
## ActorHail - a robot that walks up and speaks before it fights (the Robotorium's Loss Prevention and Safety Officer
## Brace). An actor entry's "hail": {"group": "lp", "reach": 8, "wait": 6, "talk": {a talk block: "kicker", "open",
## "options", "picture"}, "ignored": [effects]}.
## Awake and after the player, it holds its attacks and comes up to them. Within "reach" and in sight, its panel opens
## (the world pauses) with the talk block's words; the options' effects settle it: "pacify" or "park" stand it down,
## "detain" takes the player in, and {"type": "hail", "group": "lp", "to": "fight"} ends the talking. Closed with nothing
## settled ("Step away"), or kept out of reach for "wait" seconds after it first saw them, it runs "ignored" and fights.
## Hurt before the talking is over, it forgets it and fights. A "group" shares one hail: the first in reach speaks for
## all, and all are settled together. Added by ActorCore when the key is there; asked each tick before it hunts.
## SPEC.md 4.11.
class_name ActorHail

static var _groups: Dictionary = {}      # group -> {"state": "coming" | "spoken" | "fight", "t": seconds}
static var _for := -1                    # the level the groups are for (its instance id)

var a: Actor
var h: Dictionary


func setup(actor: Actor) -> void:
	a = actor
	h = a.e.get("hail", {})


## The record of the group, for the level being played.
static func group(name: String) -> Dictionary:
	var lv: Node = Game.level
	var id := lv.get_instance_id() if lv != null and is_instance_valid(lv) else 0
	if id != _for:
		_for = id
		_groups = {}
	if not _groups.has(name):
		_groups[name] = {"state": "coming", "t": 0.0}
	return _groups[name]


## The talking is over for the group: it fights from now on (the "hail" effect's "fight", being hurt, or ignored).
static func end(name: String) -> void:
	ActorHail.group(name)["state"] = "fight"


func _name() -> String:
	return str(h.get("group", "hail:" + a.level.key_of(a)))


## Is it still hailing? Then it has the tick: it comes up to them, speaks, or waits for an answer (true); false: it
## fights as any monster does.
func holds(dt: float, pl: Node3D, flat: Vector3, dist: float) -> bool:
	var g := ActorHail.group(_name())
	if g["state"] == "fight" or a.off_duty or not a.awake or pl != Game.player or a.stun > 0.0:
		return false                                 # (a startled one gets its wits back as usual: it cannot attack)
	if g["state"] == "spoken":
		return _waiting(dt, g, flat)
	var now := Engine.get_physics_frames()
	if a.senses.see and int(g.get("seen_at", -1)) != now:     # the wait counts from when it has seen them, once a tick
		g["seen_at"] = now                           # for the group, however many of it see them
		g["t"] = float(g["t"]) + dt
	if dist <= float(h.get("reach", 8.0)) and a.level.los(a.eye(), pl.global_position + Vector3(0, 1.4, 0)):
		_speak(g)
		return true
	if float(g["t"]) > float(h.get("wait", 6.0)) and float(g["t"]) > 1.0 and dist > float(h.get("reach", 8.0)) * 1.5:
		_ignored()
		return false
	a.state = ActorCore.State.ALERT
	a.move.hunt(dt, pl, flat, dist)
	return true


## It talks again before it fights (sent home: Detention).
func again() -> void:
	ActorHail.group(_name()).merge({"state": "coming", "t": 0.0}, true)


## Hurt before it is settled: the whole group fights.
func hurt() -> void:
	var g := ActorHail.group(_name())
	if g["state"] != "fight":
		ActorHail.end(_name())


## Its words: the talk block's panel, the world paused.
func _speak(g: Dictionary) -> void:
	if Game.hud == null or Game.hud.in_panel():
		return
	g["state"] = "spoken"
	g["t"] = 0.0
	var t: Dictionary = h.get("talk", {})
	var opens: Variant = Words.fill(t.get("open", ["..."]))
	if not opens is Array:
		opens = [opens]
	var spec := {"kicker": t.get("kicker", "HALT"), "title": t.get("title", a.d.get("name", "")),
		"text": opens[a.rng.randi() % maxi(1, opens.size())], "options": t.get("options", [])}
	if t.has("picture"):
		spec["picture"] = t["picture"]
	LM.sound(str(t.get("sound", "")), a.global_position)
	Events.emit("actor.hailed", {"key": a.level.key_of(a), "group": _name()})
	Game.interaction.forget_used(a)
	Game.hud.open_panel(a, spec)


## Spoken, and the panel closed with nothing settled: it stands and watches; after "wait" seconds, it fights.
func _waiting(dt: float, g: Dictionary, flat: Vector3) -> bool:
	if Game.hud != null and Game.hud.in_panel():
		return true
	g["t"] = float(g["t"]) + dt
	a.move.stand(dt)
	a.move.turn_to(flat, dt, 6.0)
	if float(g["t"]) > float(h.get("wait", 6.0)):
		_ignored()
		return false
	return true


func _ignored() -> void:
	var name := _name()
	if ActorHail.group(name)["state"] == "fight":
		return
	ActorHail.end(name)
	Game.run_effects(h.get("ignored"), {"at": a.global_position})
