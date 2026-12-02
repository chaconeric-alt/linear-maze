extends SelfTestPart
## What the Artilect Asylum's three floor tests share (asylum_1_test.gd, asylum_2_test.gd, asylum_3_test.gd; the
## levels are tools/levels/asylum_*.py). Each plays its floor by script first, then runs the standard parts that fit a
## floor of an installation, the player made to last them (a garrison's worth of fights, as on the Warlord's Bunker).
## Level 1 runs them all; Levels 2 and 3 have no way out of their own (the way out is Level 1's vault), so not the
## finish, and in place of the standard doors part a door check of their own: every door opens and can be stood in once
## the floor has been played, except the minds' glass on Level 3, sealed for good, which it says is shut.

const PARTS := ["movement", "reach", "traps", "identify", "arches", "actors", "balcony", "trap_victims", "remains",
	"use_key", "containers", "carrying", "pickups", "memory", "save", "unstick"]


func replaces_standard() -> bool:
	return true


## The standard parts that fit, the player made to last them.
func standard(parts: Array = PARTS) -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	Game.calm = false
	for p in parts:
		await runner.part(p).run()


## Every door but those in `sealed_for_good` opens and can be stood in; those stay shut with the player beside them.
func doors_open(sealed_for_good: Array) -> void:
	var was_calm := Game.calm
	Game.calm = true                                 # nothing turns on the player at a door: a grab mid-check is not the door
	var opened := 0
	var bad: Array = []
	for dp in level.doors:
		var d: Door = level.doors[dp]
		var side := Vector2i.ZERO
		for q in Level.DIRS:
			if level.is_open(dp.x + q.x, dp.y + q.y):
				side = q
				break
		pl.global_position = level.center(dp, 0.05) + Vector3(side.x, 0, side.y) * 2.7
		await frames(140 if not d.jammed else 420)
		var stays := sealed_for_good.has(dp)
		if stays != (d.t < 0.1 and not d.is_passable()):
			bad.append(dp)
		elif not stays:
			opened += 1
	say(bad.is_empty() and level.bad_doors == 0, "every door opens, %d of them, and the %d sealed for good stay shut (wrong: %s)" % [
		opened, sealed_for_good.size(), bad])
	Game.calm = was_calm


## Every loose pickup of that item taken, once they are armed (a pickup dropped just now waits half a second; one
## dropped at the player's feet is taken as it arms): true when none is left on the floor.
func collect(kind: String) -> bool:
	await frames(35)
	await take(kind)
	return loose(kind) == 0


## Is the option whose label starts with `label` offered by `n` now (as the panel shows it: a "once" option used is not)?
func offers(n: Node, label: String) -> bool:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	pl.global_position = n.global_position + n.global_transform.basis.z * 1.6
	n.use(pl)
	await frames(2)
	var found := false
	if Game.hud.in_panel():
		for o in Game.interaction.offered():
			found = found or str(o[1]).begins_with(label)
		Game.hud.close_panel()
	await frames(2)
	return found


## How many of that item came out of something at `from`: taken into the haul since it held `before`, or lying within
## 4 m of it, once armed.
func dropped(kind: String, before: int, from: Vector3) -> int:
	await frames(35)
	var n := int(Game.haul.get(kind, 0)) - before
	for it in level.get_children():
		if is_instance_valid(it) and it is Pickup and not it.is_queued_for_deletion() and it.d.get("item", "") == kind \
				and it.global_position.distance_to(from) < 4.0:
			n += 1
	return n


## Loose pickups of that item on the floor now.
func loose(kind: String) -> int:
	var n := 0
	for it in level.get_children():
		if is_instance_valid(it) and it is Pickup and not it.is_queued_for_deletion() and it.d.get("item", "") == kind:
			n += 1
	return n


## The traps with that tag.
func traps(tag: String) -> Array:
	return level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return is_instance_valid(n) and n is Trap)


## Stand in `cellp` for up to `most` frames: what was lost (health), the player made to last it, unarmoured.
func stand_in(cellp: Vector2i, most: int) -> float:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	pl.armor = 0.0
	go(cellp)
	for i in most / 10:
		await frames(10)
		go(cellp)                                    # a belt or a knock does not carry the check away
		if pl.hp < pl.max_hp:
			break
	return pl.max_hp - pl.hp


## Point the test at the level the expedition has moved on to.
func again() -> void:
	level = main.level
	pl = main.player
