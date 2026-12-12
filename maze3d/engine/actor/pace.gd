extends RefCounted
## ActorPace - how often a monster thinks. Near the camera, or with anything going on (it knows of someone, it is
## fighting, stunned, climbing, falling, hurt by a burn, carrying, talking, lured, keeping its distance), it thinks every
## physics tick, as it always has. Far off and calm it thinks every few ticks, with all the time since its last thought:
## it walks its beat as fast, in longer steps (slide), its timers run as long, and its animation plays on as far, only
## less often. Eric (11 Dec) ran the Carbon House on an old laptop: its 93 monsters' thinking and animation were most of
## each frame's work, and nearly all of them were far off, doing nothing much. The distances and how often are the
## game's "thinking" (game.json); Debug.think_always has every monster think every tick (--thinking=all, and the diagnose
## run's "every_tick"). The camera, not the player, is what is near: the benchmark's tour walks the camera round.
class_name ActorPace

const DEFAULTS := {"near": 20.0, "far": 40.0, "mid_every": 2, "far_every": 4}

var a: ActorCore
var steps := 1.0                 # ticks of time this thought carries: slide moves it that far
var _held := 0.0                 # time since its last thought
var _phase := -1                 # its own place in the cycle, from its key's seed, so the far ones do not all think at once
var _manual := false             # its animation is advanced with its thoughts, not by Godot every frame
var _mode := AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE

static var _spec := {}


func _init(actor: ActorCore) -> void:
	a = actor


## The game's "thinking", over the defaults (read once).
static func spec() -> Dictionary:
	if _spec.is_empty():
		_spec = DEFAULTS.duplicate()
		_spec.merge(LM.game.get("thinking", {}), true)
	return _spec


## The time to think with this tick, or 0.0: a tick it rests.
func due(dt: float) -> float:
	_held += dt
	var every := ticks()
	if _phase < 0:
		_phase = int(absi(a.rng.seed) % 12)
	if every > 1 and (Engine.get_physics_frames() + _phase) % every != 0:
		_hand_anim(true)
		return 0.0
	var t := _held
	_held = 0.0
	steps = t / dt
	if _manual:
		a.anim.advance(t if every > 1 else t - dt)  # this tick's own time Godot plays, once it has the animation back
		_hand_anim(every > 1)
	return t


## How many ticks apart its thoughts are now: 1 near the camera or with anything going on.
func ticks() -> int:
	if Debug.think_always or not calm():
		return 1
	var eye := _eye()
	if eye == null:
		return 1
	var s := spec()
	var dd := a.global_position.distance_squared_to(eye.global_position)
	if dd < float(s["near"]) * float(s["near"]):
		return 1
	return int(s["mid_every"]) if dd < float(s["far"]) * float(s["far"]) else int(s["far_every"])


## Nothing going on that a tick's time matters to: unaware, not fighting anyone, on its feet (or flying, or a turret),
## and none of the things that keep their own close time (a thief, a bait, a hail, keeping its distance, a burn).
func calm() -> bool:
	if a.dead or a.stun > 0.0 or a.surf != 0 or a.roused:
		return false
	if a.steal or a.lured or a.hail or a.aloof or a.afflictions:
		return false
	if a.aware and a.aware.state != ActorAware.UNAWARE:
		return false
	if a.attacks and a.attacks.busy():
		return false
	if a.target() != Game.player:                   # fighting another faction's
		return false
	return a.fixed or a.is_on_floor() or (a.move != null and a.move.fly)


## move_and_slide over the time this thought carries: as far as it would have gone, tick by tick.
func slide() -> void:
	if steps == 1.0:
		a.move_and_slide()
		return
	var k := steps
	a.velocity *= k
	a.move_and_slide()
	a.velocity /= k


func _eye() -> Node3D:
	var cam := a.get_viewport().get_camera_3d() if a.is_inside_tree() else null
	if cam != null:
		return cam
	return Game.player if Game.player != null and is_instance_valid(Game.player) else null


## Its animation advanced by hand, with its thoughts (on), or by Godot every frame as before (off).
func _hand_anim(on: bool) -> void:
	if on == _manual or a.anim == null:
		return
	if on:
		_mode = a.anim.callback_mode_process
		a.anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	else:
		a.anim.callback_mode_process = _mode
	_manual = on
