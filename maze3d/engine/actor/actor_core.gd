extends CharacterBody3D
## ActorCore - how an actor works: its body, its components, animation, waking, the tick that decides what state it is
## in, damage and death. What the rest of the engine asks of an actor, and tells it, is Actor (engine/actor/actor.gd),
## which extends this. An actor is a monster, a robot, anything with a def in "actors" (SPEC.md, "Actors"). What it can do lives in component nodes, each added only when its def
## (or the level, for off duty) asks for it:
##   ActorSenses        seeing and hearing (always)                       engine/actor/senses.gd
##   ActorAware         what it knows: unaware, alerted, hunting, searching (always)  engine/actor/aware.gd
##   ActorLocomotion    on foot, flying, swimming, gait, wandering, paths  engine/actor/locomotion.gd
##   ActorClimb         walls and ceilings ("climb")                       engine/actor/climb.gd
##   ActorAttacks       melee, ranged, pounce, grapple, touch              engine/actor/attacks.gd
##   ActorAimRig        a turret head and gun that turn on their own       engine/actor/aim_rig.gd
##   ActorLooks         screen face, jelly, equaliser, trails, footfalls   engine/actor/looks.gd
##   ActorLounge        slacking off until caught ("lounge")               engine/actor/lounge.gd
##   ActorOffDuty       off duty: talks, wanders, shows what it does        engine/actor/off_duty.gd
##   ActorConversation  what it says, and the panel when you talk to it   engine/actor/conversation.gd
##   ActorFoes          whom it fights, when not just the player (factions) engine/actor/foes.gd
##   ActorPatrol        walking a beat (the entry's "patrol")              engine/actor/patrol.gd
##   ActorWounds        armour by side, splitting, fearing light           engine/actor/wounds.gd
##   ActorMoves         beam, latch, charge, burst                         engine/actor/moves.gd
##   ActorBrood         what it makes, doors it seals, while it fights     engine/actor/brood.gd
##   ActorCloak         a shimmer while it hunts ("cloak")                 engine/actor/cloak.gd
## Who it is after is target(): the player, or, with factions at war in the level, what ActorFoes picks.
class_name ActorCore

enum State { DORMANT, IDLE, ALERT, ATTACKING, STUNNED, CLIMBING, OFF_DUTY, DEAD }
const STATE_NAMES := ["dormant", "idle", "alert", "attacking", "stunned", "climbing", "off duty", "dead"]
const G := 22.0

var level: Level
var rng := RandomNumberGenerator.new()      # its own random numbers (Dice): the Spawner seeds them from its key
var d: Dictionary                 # its def
var e: Dictionary                 # the level entry that placed it
var tag := ""
var hp := 30.0
var max_hp := 30.0
var dead := false
var awake := false
var off_duty := false             # it will talk, and show what it does, but it will not fight (ActorOffDuty)
var state: int = State.IDLE       # what it is doing this tick: set by _physics_process, read by anyone
var seen := false                 # the player has laid eyes on it: it shows on the map
var dock: Node = null             # the Station it is waiting in, switched off (engine/station.gd)
var vis: Node3D
var anim: AnimationPlayer
var senses: ActorSenses           # these components are null when the def does not ask for them
var aware: ActorAware            # what it knows of whom it is after (ActorStartle when it notices)
var move: ActorLocomotion
var remains: ActorRemains          # added when it dies
var climb: ActorClimb
var wary: ActorWary              # flyers and climbers: keeping out of traps
var attacks: ActorAttacks
var aim: ActorAimRig
var looks: ActorLooks
var lounge: ActorLounge
var od: ActorOffDuty
var talker: ActorConversation
var foes: ActorFoes               # factions at war in the level, or not at war with the player
var patrol: ActorPatrol
var wounds: ActorWounds           # armour by side, splitting, fearing light
var moves: ActorMoves             # beam, latch, charge, burst
var brood: ActorBrood             # what it makes and the doors it seals while it fights
var hail: ActorHail               # it speaks before it fights (its entry's "hail")
var cloak: ActorCloak
var mending: ActorMending         # it mends, or gets up again ("regen", "rises")
var steal: ActorSteal             # a thief ("steals"): it takes things lying about home to its nest
var lured: ActorLure              # drawn to a bait (Bait): added the first time one lures it
var aloof: ActorAloof             # keeping its distance from the player ("aloof")
var afflictions: Afflictions      # burning, poisoned, stunned: added the first time it is
var pace: ActorPace               # how often it thinks: every tick, or every few when far off and calm (always)
# shared state the components read and write
var surf := 0                     # 0 floor · 1 on a wall · 2 on the ceiling · 3 falling off · 4 on foot, heading for a wall
var wall_n := Vector3.ZERO        # the wall's normal, pointing into the room
var base_y := 0.0                 # the height of the floor it last stood on
var home := Vector3.ZERO          # where it belongs: wanders near, dances round
var fixed := false                # a turret: it turns, it does not walk
var stun := 0.0                   # startled, or picking itself up: it does nothing else
var roused := false               # off duty or dormant: somebody is here, so it is paying attention
var powered_down := false         # the level's systems it needs are gone (its entry's "needs"): it does nothing, for good
var bark_t := 3.0                 # until it next says something (barks, or a lounger's chatter)
var cs: CollisionShape3D
var _flash_t := 0.0
var _overlay: StandardMaterial3D
var _meshes: Array = []


func setup(lv: Level, def: Dictionary, entry: Dictionary) -> void:
	level = lv
	d = def
	e = entry
	pace = ActorPace.new(self)
	tag = e.get("tag", "")
	hp = d.get("hp", 30.0) * e.get("hp_mul", 1.0) * Threat.actor_scale(lv, e)      # (tougher at a higher threat level)
	max_hp = hp
	fixed = d.get("behavior", "chaser") == "turret"
	_body()
	base_y = position.y
	if d.get("mount", "") == "ceiling":
		var mcc := lv.cell_of(position)
		position.y = lv.ceiling_y(mcc.x, mcc.y, floori((position.y + 0.9) / lv.H))
	var m := LevelLooks.actor_model(str(e.get("actor", "")), d)      # its model, or the one a look turned on dresses it in
	var path: String = m.get("model", "")
	vis = LM.spawn_scene(path if path.begins_with("res://") else "res://" + path, "" if m.get("own_materials", false) else m.get("kit", lv.kit_id))      # own_materials: a textured model keeps what it came with
	vis.scale = Vector3.ONE * m.get("scale", 1.0)
	add_child(vis)
	anim = LM.find_type(vis, "AnimationPlayer") as AnimationPlayer
	_collect(vis)
	_overlay = StandardMaterial3D.new()
	_overlay.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_overlay.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_overlay.albedo_color = Color(0.9, 0.5, 0.4)
	home = position
	ActorParts.add_all(self)
	vis.rotation.y = deg_to_rad(m.get("model_yaw", 0.0))      # models from elsewhere do not always face our way
	vis.position.y = m.get("model_y", 0.0)
	var climb_t := rng.randf_range(1.0, 3.0)         # drawn for every kind, so its stream is the same whatever it can do
	if climb:
		climb.next_t = climb_t
	if not e.get("alert", false):
		if lounge and e.get("lounge", "") != "none":
			lounge.start.call_deferred()             # after the level's furniture is in
		elif climb:
			climb.start_perch()
	_play("idle")
	if anim:
		anim.seek(randf() * 2.0)
	if e.get("off_duty", lv.data.get("off_duty", false)):      # nothing on this floor fights, whatever let it out
		off_duty = true
		add_to_group("usable")
		_add_off_duty()
		od.remember_post.call_deferred()
	elif e.get("alert", false):
		alert()
	if ActorConversation.neutral(self):          # a neutral with words of its own: talked to as one off duty is
		talker = add_part(ActorConversation.new())


func _body() -> void:
	collision_layer = 4
	collision_mask = 1 | 2 | 4 | Level.GLASS
	platform_floor_layers = 1         # it rides lifts, never another body (Godot's push for leaving one moved at once)
	var r: float = d.get("radius", 0.5)
	var hgt: float = d.get("height", 1.6)
	cs = CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = r
	cap.height = max(hgt, r * 2.0)
	cs.shape = cap
	cs.position.y = d.get("center", hgt / 2)
	add_child(cs)


## Add a component, named for its class, and set it up (ActorParts, and as the level asks: off duty, foes).
func add_part(c: Node) -> Node:
	c.name = c.get_script().get_global_name().trim_prefix("Actor")
	add_child(c)
	c.setup(self)
	return c


func _add_off_duty() -> void:
	if od == null:
		od = add_part(ActorOffDuty.new())
		talker = add_part(ActorConversation.new())


func _collect(n: Node) -> void:
	if n is MeshInstance3D:
		_meshes.append(n)
	for c in n.get_children():
		_collect(c)


func meshes() -> Array:
	return _meshes


## Play one of its clips (by our name; the def's "clips" maps it to the model's): ActorClips. False if the model has
## no such clip.
func _play(clip: String, speed := 1.0, loop := false) -> bool:
	return ActorClips.play(self, clip, speed, loop)


func play(clip: String, speed := 1.0, loop := false) -> bool:
	return _play(clip, speed, loop)


# ------------------------------------------------------------------ who it is after, and waking up
## What it hunts: the player; or, when its faction is at war with others in the level or not with the player, what
## ActorFoes has picked. Off duty and showing its attacks, it fights its Target instead (ActorOffDuty).
func target() -> Node3D:
	return foes.target() if foes else Game.player


## An off-duty thing stops being off duty (the effect "anger"): it is a monster again, and it knows where you are.
func anger() -> void:
	if dead or not off_duty:
		return
	off_duty = false
	od.stop()
	remove_from_group("usable")
	if Game.hud and Game.hud.in_panel():
		Game.hud.close_panel()
	Game.run_effects(e.get("on_anger"))
	alert()
	awake = true


## It wakes: how it noticed ("saw", "hurt", "heard", "call", or "told": a spawn, an alarm, a station, a neighbour) and
## the place that told of, if any (ActorAware.wake: it startles, sounds, and wakes the others near it).
func alert(how := "told", at: Variant = null) -> void:
	aware.wake(how, at)


func eye() -> Vector3:
	if surf == 1 or surf == 2:
		return global_position + global_transform.basis.y * d.get("eye", d.get("height", 1.6) * 0.7)
	return global_position + Vector3(0, d.get("eye", d.get("height", 1.6) * 0.7) * (-1.0 if d.get("mount", "") == "ceiling" else 1.0), 0)


# ------------------------------------------------------------------ every tick
func _physics_process(dt: float) -> void:
	dt = pace.due(dt)                                # far off and calm, it thinks every few ticks (ActorPace)
	if dt <= 0.0:
		return
	if _flash_t > 0.0:
		_flash_t -= dt
		if _flash_t <= 0.0:
			for m in _meshes:
				m.material_overlay = null
	if looks:
		looks.trail_tick(dt)
	if dead:
		state = State.DEAD
		remains.dead_tick(dt)
		return
	_body_tick(dt)
	if powered_down:
		state = State.DORMANT
		return
	var pl: Node3D = target()
	if off_duty:
		pl = od.tick(dt, pl)                         # its own doings, or the Target it is showing its attacks on
		if pl == null:
			if not od.drilling():
				state = State.OFF_DUTY
			return
	if pl == null or not is_instance_valid(pl) or pl.dead:
		state = State.IDLE
		aware.no_target(dt)
		if foes or patrol:                           # nothing to fight: it goes about its business (its beat, pottering),
			if attacks:                              # and an attack on what has gone is over
				attacks.drop_attack()
			move.idle_tick(dt)
		else:
			_play("idle")
		return
	var to: Vector3 = pl.global_position - global_position
	var flat := Vector3(to.x, 0, to.z)
	var dist := flat.length()
	senses.look(dt, pl, flat, dist)
	aware.tick(dt, pl)
	if attacks:
		attacks.cool(dt)
	state = _decide()
	if (lured and lured.holds(dt)) or (steal and steal.holds(dt)):      # a bait, or something to steal, comes first
		return
	if hail and hail.holds(dt, pl, flat, dist):
		return
	match state:
		State.DORMANT, State.IDLE:
			move.idle_tick(dt)
		State.STUNNED:
			move.stunned_tick(dt)
		_:
			_hunt(dt, pl, to, flat, dist)


## What it is doing, from what has happened to it. Hunting (alert, attacking, climbing) is refined in _hunt.
func _decide() -> int:
	if not awake:
		return State.DORMANT if d.has("dormant_clip") and not roused else State.IDLE
	if stun > 0.0:
		return State.STUNNED
	if attacks and attacks.busy():
		return State.ATTACKING
	return State.CLIMBING if surf != 0 else State.ALERT


## What goes on whatever it is doing: wading, its lights, its burning skin, flying, its face, swimming.
func _body_tick(dt: float) -> void:
	move.wet = surf == 0 and level.fluid_at(global_position)
	if looks:
		looks.eq_tick(dt)
	if attacks:
		attacks.touch_tick(dt)
	move.fly_tick()
	if looks:
		looks.face_idle_tick(dt)
	move.swim_tick(dt)


## Awake and after its target: shout, aim, hold on, strike or choose a strike, climb, or go after it. Not in contact
## (ActorAware: alerted by a noise, or searching where it lost them), it goes to look instead.
func _hunt(dt: float, pl: Node3D, to: Vector3, flat: Vector3, dist: float) -> void:
	if not off_duty and not aware.hunting() and not attacking():
		aware.seek(dt)
		return
	if looks:
		looks.bark(dt)
	if aim:
		aim.tick(dt, pl)
	if attacks:
		if not attacks.tick(dt, pl, to, flat, dist):  # an attack in progress, or one just begun, has the whole tick
			state = State.ATTACKING
			return
		if attacks.busy():
			state = State.ATTACKING
	if surf != 0:
		state = State.CLIMBING
		climb.tick(dt, pl, flat, dist)
		return
	if climb and climb.consider(dt, dist):          # on the floor, thinking about the walls
		state = State.CLIMBING
		return
	move.hunt(dt, pl, flat, dist)


func attacking() -> bool:
	return attacks != null and attacks.busy()


# ------------------------------------------------------------------ being hurt, and dying
func hurt(amount: float, info: Dictionary = {}) -> void:
	if dead:
		return
	amount *= DamageTypes.taken(d.get("takes", {}), str(info.get("type", "")))
	amount *= 1.0 - (wounds.armor(info) if wounds else d.get("armor", 0.0))     # by the side it is hit on, or plain
	hp -= amount
	Afflictions.on_hurt(self, info)
	if lured:
		lured.hurt()                                 # hurt, it forgets the bait
	if mending:
		mending.hurt(info)
	if foes:
		foes.hurt_by(info.get("by"))
	var someone: bool = info.get("by") is Node and is_instance_valid(info.get("by"))   # not a trap, a fall, a cloud:
	if not awake:                                    # those tell it nothing of anyone (it wakes in pain, and looks round)
		alert("hurt" if someone else "pain", null if someone else global_position)
	if someone:
		aware.hurt()
		if hail:
			hail.hurt()                              # it was talking; now it fights
	if off_duty and e.get("provoke", false) and info.get("from_player", info.get("type", "") != "trap"):
		anger()                                      # this one was only being polite
	if off_duty:
		od.hurt(amount)
	elif dock == null:
		awake = true
	if (surf == 1 or surf == 2) and hp > 0.0 and (amount > max_hp * 0.25 or rng.randf() < 0.4):
		climb.drop()                                 # knocked off
	_flash_t = 0.08
	for m in _meshes:
		m.material_overlay = _overlay
	var pt: Vector3 = info.get("point", eye())
	Fx.sparks(level, pt, LM.col(d.get("blood"), Color(1.0, 0.7, 0.3)), 8, 4.0)
	if hp <= 0.0:
		_die(info)
		return
	if wounds:
		wounds.after_hurt()                          # it may come apart
	if brood:
		brood.hurt()                                 # it may shed young
	if cloak:
		cloak.hurt()                                 # it shows itself a moment
	if dead:
		return
	LM.sound(d.get("sounds", {}).get("hurt", "hit"), global_position, -3.0)
	if not attacking() and amount > max_hp * 0.12:
		_play("hurt")
		if anim:
			anim.seek(0.0)
	if info.has("from") and not fixed:                # thrown back: by the hit's own "knock" (a blast's), else by how hard it was
		var k: Vector3 = (global_position - info["from"])
		k.y = 0
		velocity += k.normalized() * float(info.get("knock", min(6.0, amount * 0.25))) / d.get("mass", 1.0)
		velocity.y += float(info.get("lift", 0.0)) / d.get("mass", 1.0)


func _die(info: Dictionary) -> void:
	if mending and mending.rise(info):
		return
	if moves:
		moves.on_death()
	if brood:
		brood.on_death()
	if steal:
		steal.dropped()                              # what it was carrying falls where it does
	remains = add_part(ActorRemains.new())
	remains.die(info)
