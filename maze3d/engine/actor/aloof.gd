extends Node
## ActorAloof - keeping its distance from the player (a def's "aloof": the Robotorium's High Fashion Monoids, Eric 7 Dec:
## too cool to fight; they sneer, pose and talk down to you, and walk or run off if you get close). While it is going
## about its business (not after anybody, not off duty), it stops and looks the player over once they come within
## `near` metres, saying one of its talk's `eye`; when they have stood there `patience` seconds, or come within `run`,
## it says one of `shoo` and goes: to a place `off` metres from them, along the way most away from them that it can
## walk, at `pace` of its speed, or at `run_pace` (running: its def's "run" clip) when they came that close. There it
## stands, and goes about its business again. Hurt by the player it is at war with them (ActorFoes) and none of this
## applies. Asked first by ActorLocomotion.idle_tick. SPEC.md 3.3.
##   "aloof": {"near": 3.5, "patience": 2.5, "run": 1.6, "off": 9, "pace": 0.45, "run_pace": 1.0}
class_name ActorAloof

const GIVE_UP := 10.0              # seconds: a place it cannot get to is given up
const TRIES := 12                  # ways looked at for somewhere to go

var a: Actor
var g: Dictionary
var near_t := 0.0                  # how long the player has stood near it
var _to := Vector3.INF             # where it is going; INF while it is not
var _pace := 0.45
var _go_t := 0.0
var _eyed := false                 # it has looked them over (said its `eye` line) since they came near


func setup(actor: Actor) -> void:
	a = actor
	g = actor.d["aloof"]


## On its way somewhere away from the player.
func going() -> bool:
	return _to != Vector3.INF


## Running from the player, not strutting.
func running() -> bool:
	return going() and _pace >= float(g.get("run_pace", 1.0))


## Does keeping its distance have the tick? (Not awake, not lounging.)
func holds(dt: float) -> bool:
	var pl: Node3D = Game.player
	if pl == null or not is_instance_valid(pl) or pl.dead or a.off_duty or a.dead:
		return false
	if going():
		return _on_way(dt)
	var flat := Vector3(pl.global_position.x - a.global_position.x, 0, pl.global_position.z - a.global_position.z)
	var dist := flat.length() if absf(pl.global_position.y - a.global_position.y) < 2.5 else INF
	if dist >= float(g.get("near", 3.5)):
		near_t = maxf(0.0, near_t - dt)
		_eyed = false
		return false
	near_t += dt
	var close := dist < float(g.get("run", 1.6))
	if close or near_t > float(g.get("patience", 2.5)):
		leave(close)
		return true
	if not _eyed and a.talker:
		_eyed = true
		a.talker.say("eye")
	a.move.turn_to(flat, dt, 4.0)                    # it looks them over
	a.move.stand(dt)
	return true


## Off it goes, from wherever the player is: running if `run`.
func leave(run: bool) -> void:
	var pl: Node3D = Game.player
	if pl == null:
		return
	_pace = float(g.get("run_pace", 1.0)) if run else float(g.get("pace", 0.45))
	_to = _away(pl.global_position)
	_go_t = 0.0
	near_t = 0.0
	if a.talker:
		a.talker.say("shoo")


func _on_way(dt: float) -> bool:
	_go_t += dt
	var left := Vector2(_to.x - a.global_position.x, _to.z - a.global_position.z).length()
	if left < 0.9 or _go_t > GIVE_UP:
		_to = Vector3.INF
		_eyed = false
		return false
	a.move.go(dt, _to, _pace)
	return true


## Somewhere `off` metres from `from` that it can walk to, the most nearly straight away from it.
func _away(from: Vector3) -> Vector3:
	var off := float(g.get("off", 9.0))
	var base := Vector3(a.global_position.x - from.x, 0, a.global_position.z - from.z)
	var ang0 := atan2(base.x, base.z) if base.length() > 0.1 else a.rng.randf() * TAU
	var best := a.global_position
	var best_score := -INF
	for i in TRIES:
		var ang := ang0 + (i / 2 + i % 2) * (PI / TRIES) * (1 if i % 2 == 0 else -1)
		var spot := from + Vector3(sin(ang), 0, cos(ang)) * off
		var c := a.level.cell_of(spot)
		if not a.level.is_open(c.x, c.y) or a.level.is_blocked(c) or a.route(a.global_position, a.level.center(c, a.global_position.y)).size() < 2:
			continue
		var score := spot.distance_to(from) - absf(angle_difference(ang, ang0)) * 2.0
		if score > best_score:
			best_score = score
			best = a.level.center(c, a.global_position.y)
	return best
