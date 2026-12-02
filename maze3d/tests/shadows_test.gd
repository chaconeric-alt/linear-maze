extends SelfTestPart
## The Shadows setting (LevelShadows). As designed it is "balanced": every light the level made to cast a shadow still
## casts one, as on "full" (they keep each room's light in the room), but a monster casts a shadow only within 12 m of
## the camera, and pickups and props that never stop turning cast none; on "full" everything casts as it was made to;
## on "low" every light still casts as on "full", monsters only within 6 m and small things none. It waits no frames and puts the setting back as it found it, so no fight after it moves.


func run() -> void:
	var sh: LevelShadows = level.shadows
	var eye: Vector3 = pl.cam.global_position
	say(Game.shadows == "balanced" and sh.tier == "balanced", "as designed, shadows are balanced")
	print("INFO  shadows: %d lights made to cast them, %d monsters" % [sh.lights.size(), level.actors.size()])
	sh.apply("full")
	sh.update(eye)
	say(_lights_as_made(sh) and _monsters(sh, eye, 0.0) and _things(true, true), "on full, every light, monster and thing casts as it was made to")
	sh.apply("balanced")
	sh.update(eye)
	say(_lights_as_made(sh) and _monsters(sh, eye, 12.0) and _things(false, true), "on balanced, every light casts as on full; monsters cast only within 12 m; pickups and restless things none")
	sh.apply("low")
	sh.update(eye)
	say(_lights_as_made(sh) and _monsters(sh, eye, 6.0) and _things(false, false), "on low, every light casts as on full; monsters cast only within 6 m; pickups, restless and small things none")
	sh.apply(Game.shadows)
	sh.update(eye)
	print("INFO  shadows: %d lights and %d monsters casting on %s from the player's eye" % [sh.casting().size(), sh.monsters_casting().size(), sh.tier])


## Every light made to cast does, with the fade it was made with (22 m, over 10), and the cube shadow.
func _lights_as_made(sh: LevelShadows) -> bool:
	for l in sh.lights:
		var li := l as Light3D
		if not li.shadow_enabled or not is_equal_approx(li.distance_fade_shadow, 22.0) or li.distance_fade_length != 10.0:
			return false
		if l is OmniLight3D and (l as OmniLight3D).omni_shadow_mode != OmniLight3D.SHADOW_CUBE:
			return false
	return true


## Monsters within `reach` of the eye (0: anywhere) cast as made, those past it (and the stickiness) none.
func _monsters(sh: LevelShadows, eye: Vector3, reach: float) -> bool:
	for a in level.actors:
		if not is_instance_valid(a):
			continue
		var d: float = (a as Node3D).global_position.distance_to(eye)
		var expect: bool = reach == 0.0 or d <= reach
		if reach > 0.0 and absf(d - reach) <= LevelShadows.STICK:
			continue                                 # at the edge it may be either, by where it was
		if a.get_meta("casting", true) != expect or not _casts_as(a, expect):
			return false
	return true


## Pickups and restless props cast as made (restless) or none; other props cast as made, but small ones on "low" none.
func _things(restless: bool, small: bool) -> bool:
	for n in level.get_children():
		if not (n is Pickup or n is Prop):
			continue
		var moving: bool = n is Pickup or (n as Prop).moves()
		var expect: bool = (restless or not moving) and (small or LevelShadows.longest(n) >= LevelShadows.SMALL)
		if not _casts_as(n, expect):
			return false
	return true


func _casts_as(n: Node, made: bool) -> bool:
	for g in n.find_children("*", "GeometryInstance3D", true, false):
		var c := (g as GeometryInstance3D).cast_shadow
		if made and g.has_meta("casts") and c != g.get_meta("casts"):
			return false
		if not made and c != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			return false
	return true
