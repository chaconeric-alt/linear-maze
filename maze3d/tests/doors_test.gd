extends SelfTestPart
## Doors: every door closes an opening wall to wall; pits drop you, lifts carry you (a lift held by its lock stays
## put; one sent down onto a monster in its shaft waits a moment, then moves it out), and every door opens and can be
## stood in. A door still shut on a flag that a thing of the level sets by its use alone (a gate's release, which no
## other part uses) is tried once that thing is used, as a player would.


var _crush_tried := false


func run() -> void:
	say(level.bad_doors == 0, "every door closes an opening wall to wall (%d do not)" % level.bad_doors)
	for n in level.get_children():                   # pits drop you; lifts take you
		if not is_instance_valid(n):
			continue
		pl.hp = pl.max_hp
		pl.dead = false
		if n is Pit:
			pl.velocity = Vector3.ZERO
			pl.global_position = n.global_position + Vector3(0, 0.05, 0)
			await frames(150)
			say(pl.global_position.y < n.global_position.y - 2.0, "pit at %s drops the player (to y=%.1f)" % [level.cell_of(n.global_position), pl.global_position.y])
		elif n is Lift:
			var was: int = n.at
			pl.velocity = Vector3.ZERO
			pl.global_position = n.global_position + Vector3(0, 0.1, 0)
			await frames(420)
			if n.is_locked():
				say(n.at == was, "lift at %s is held by its lock: it stays put with the player on it" % level.cell_of(n.global_position))
				continue
			say(n.at != was and absf(pl.global_position.y - n.global_position.y) < 0.6, "lift at %s carries the player (stop %d to %d, player y=%.1f, lift y=%.1f)" % [level.cell_of(n.global_position), was, n.at, pl.global_position.y, n.global_position.y])
			if not _crush_tried and n.at > 0 and not n._travel.has("level"):
				_crush_tried = true
				await _not_on_a_monster(n)
	await _released()
	var was_calm := Game.calm
	Game.calm = true                                 # nothing turns on the player at a door: a grab mid-check is not the door
	for dp in level.doors:
		var d: Door = level.doors[dp]
		var side := Vector2i.ZERO
		for q in Level.DIRS:
			if level.is_open(dp.x + q.x, dp.y + q.y):
				side = q
				break
		pl.global_position = level.center(dp, 0.05) + Vector3(side.x, 0, side.y) * 2.7
		await frames(140 if not d.jammed else 420)
		say(d.t > 0.9 and d.is_passable(), "%s at %s opens%s" % [d.meta.get("model", "door"), dp, " (was locked: %s)" % d.is_locked() if d.is_locked() else ""])
		pl.global_position = level.center(dp, 0.05)
		await frames(10)
		say(level.cell_of(pl.global_position) == dp, "  and can be stood in")
	Game.calm = was_calm


## Each thing whose use alone sets a flag that a shut door waits on, used (see the top of this file).
func _released() -> void:
	var waits := {}
	for dp in level.doors:
		var d: Door = level.doors[dp]
		if d.is_locked() and d.flag != null:
			for f in _names(d.flag):
				waits[f] = true
	if waits.is_empty():
		return
	for n in get_tree().get_nodes_in_group("usable"):
		if not is_instance_valid(n) or not (n is Prop) or n.used > 0:
			continue
		var use: Dictionary = n.e.get("use", {}) if n.e.get("use") is Dictionary else {}
		if str(use.get("type", "")) == "effects" and use.get("effects", []).any(func(ef: Variant) -> bool:
				return ef is Dictionary and ef.get("type", "") == "flag" and waits.has(str(ef.get("name", "")))):
			n.use(pl)
			await frames(5)


## Every flag's name in a door's flag: one, a list (any of them) or {"all": [...]}, however nested.
func _names(f: Variant) -> Array:
	if f is Array:
		var out: Array = []
		for x in f:
			out += _names(x)
		return out
	if f is Dictionary:
		return _names(f.get("all", []))
	return [str(f)]


## A lift sent down onto a monster standing in its shaft waits a moment above it, then moves it out beside the
## shaft and goes on down (it used to come down on it and push it through the floor, out of reach:
## Lift._monster_under). The monster is held still meanwhile, so that it does not simply walk out.
func _not_on_a_monster(n: Lift) -> void:
	var a: Actor = null
	for x in level.actors:
		if is_instance_valid(x) and not x.dead and not x.off_duty and x.surf == 0 and not x.d.get("fly", false) and x.dock == null:
			a = x
			break
	if a == null:
		return
	var was_calm := Game.calm
	Game.calm = true
	var home: Vector3 = a.global_position
	var top: float = n.global_position.y
	var below: float = n.stops[n.at - 1]
	pl.global_position = level.center(level.start_cell, 0.05 + level.start_level * level.H)
	a.global_position = Vector3(n.global_position.x, below + 0.05, n.global_position.z)
	a.velocity = Vector3.ZERO
	a.set_physics_process(false)                     # it stays there (it would wander out, and the lift go on down)
	n._go(n.at - 1)
	await frames(40)
	var waited: bool = n.global_position.y > top - 0.05
	var low := a.global_position.y
	for _i in 200:
		await get_tree().physics_frame
		low = minf(low, a.global_position.y)
		if absf(n.global_position.y - below) < 0.05:
			break
	var r: Vector3 = a.global_position - n.global_position
	var out := absf(r.x) > n._half or absf(r.z) > n._half
	say(waited, "  sent down onto a %s in its shaft, it waits above it a moment" % a.d.get("name", "?"))
	say(out and low > below - 0.3 and absf(n.global_position.y - below) < 0.05, "  then moves it out beside the shaft, on its floor, and goes on down (lift y=%.1f, monster at %s, lowest y=%.1f)" % [n.global_position.y, level.cell_of(a.global_position), low])
	a.global_position = home
	a.set_physics_process(true)
	Game.calm = was_calm
