extends SelfTestPart
## How often monsters think (ActorPace). Every tick near the camera, or with anything going on (aware of someone,
## fighting, stunned, climbing, falling, a thief, a bait, a hail, keeping its distance, a burn); far off and calm, every
## few ticks with the time between, its animation advanced with its thoughts rather than by Godot every frame; and every
## tick, its animation Godot's again, with Debug.think_always (--thinking=all). Near the end of the standard parts: it
## waits a few frames, which would shift every fight after it. It puts the switch back as it found it.


func run() -> void:
	var s := ActorPace.spec()
	var groups := _groups(s)
	var near: Array = groups[0]
	var far: Array = groups[1]
	var busy: Array = groups[2]
	say(near.all(func(a): return a.pace.ticks() == 1) and busy.all(func(a): return a.pace.ticks() == 1)
		and far.all(func(a): return a.pace.ticks() == int(s["far_every"])),
		"monsters think every tick near the camera (%d) or with something going on (%d), every %d ticks far off and calm (%d)" % [
			near.size(), busy.size(), int(s["far_every"]), far.size()])
	await frames(int(s["far_every"]) + 1)          # a tick of each far one's cycle has passed
	groups = _groups(s)
	say(groups[1].all(func(a): return _by_hand(a)) and groups[0].all(func(a): return not _by_hand(a)),
		"a far, calm one's animation plays with its thoughts, a near one's every frame (%d far, %d near)" % [groups[1].size(), groups[0].size()])
	var was := Debug.think_always
	Debug.think_always = true
	await frames(int(s["far_every"]) + 1)
	var all: Array = level.actors.filter(func(a): return is_instance_valid(a) and not a.dead)
	say(all.all(func(a): return a.pace.ticks() == 1 and not _by_hand(a)),
		"with --thinking=all every monster thinks every tick, and Godot plays every animation (%d)" % all.size())
	Debug.think_always = was


## The live monsters: near the camera and calm, far off and calm, and the rest (anything going on, or between).
func _groups(s: Dictionary) -> Array:
	var eye: Camera3D = get_tree().root.get_camera_3d()
	var near: Array = []
	var far: Array = []
	var busy: Array = []
	for a in level.actors:
		if not is_instance_valid(a) or a.dead or eye == null:
			continue
		var d: float = a.global_position.distance_to(eye.global_position)
		if not a.pace.calm():
			busy.append(a)
		elif d < float(s["near"]):
			near.append(a)
		elif d >= float(s["far"]):
			far.append(a)
	return [near, far, busy]


func _by_hand(a: Actor) -> bool:
	return a.anim != null and a.anim.callback_mode_process == AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
