extends SelfTestPart
## The Faces' own test (it runs instead of the standard parts): walls at any angle (SPEC 4.2, "faces"; LevelSlants).
## Every open cell a face crosses is cut: its line on its edges, its closed sides, the open part's middle, at least a
## quarter of it open; the line runs at the face's angle (60 and 30 degrees). The wall stands along the line, its face
## to the open side. The player, pushed into the line for a second, is stopped at it; a path along the face keeps to
## the open side and a robot walks it; nothing is seen through the line from the open part to the closed part of the
## same cell; the map draws only the open part.


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await frames(10)
	_cut()
	await _stopped()
	await _walked()
	_unseen()


## A cut cell of the West Room's face, about half way up it.
func _west() -> Vector2i:
	for x in 8:
		if level.ld.cell(x, 7, 0).has("slant"):
			return Vector2i(x, 7)
	return Vector2i(-1, -1)


## The cut cells on storey 0.
func _slants() -> Array:
	var out: Array = []
	for y in level.h:
		for x in level.w:
			var c: Dictionary = level.ld.cell(x, y, 0)
			if c.has("slant"):
				out.append(Vector2i(x, y))
	return out


func _cut() -> void:
	var cells := _slants()
	var ok := cells.size() >= 12
	var angles := {}
	for p in cells:
		var s: Dictionary = level.ld.cell(p.x, p.y, 0)["slant"]
		var v: Vector2 = (s["b"] as Vector2) - (s["a"] as Vector2)
		angles[roundi(rad_to_deg(atan(absf(v.y) / maxf(absf(v.x), 0.0001))))] = true
		ok = ok and float(s["area"]) >= 0.25 and (s["poly"] as PackedVector2Array).size() >= 3
		var fr := LevelSlants.frame(level.ld, p.x, p.y, 0)
		var n: Vector2 = s["n"]
		ok = ok and fr.basis.z.dot(Vector3(n.x, 0, n.y)) > 0.99      # the wall's face looks to the open side
	say(ok and angles.has(60) and angles.has(30) and angles.size() == 2,
		"%d cells cut by faces at %s degrees, each at least a quarter open, its wall facing in" % [cells.size(), str(angles.keys())])


## Pushed into the line for a second, the player is stopped at it.
func _stopped() -> void:
	var p := _west()
	var s: Dictionary = level.ld.cell(p.x, p.y, 0).get("slant", {})
	if s.is_empty():
		say(false, "the West Room's face crosses row 7")
		return
	var at := LevelSlants.middle(level.ld, p.x, p.y, s, 0.05)
	pl.global_position = at
	pl.velocity = Vector3.ZERO
	var n: Vector2 = s["n"]
	for i in 60:
		pl.velocity.x = -n.x * 8.0
		pl.velocity.z = -n.y * 8.0
		await frames(1)
	var q := Vector2(pl.global_position.x, pl.global_position.z) / level.C - Vector2(p)
	var beyond: float = (q - (s["a"] as Vector2)).dot(n)
	say(beyond > 0.0, "pushed into a 60-degree face, the player stops at it (%.2f m on the open side)" % (beyond * level.C))
	go(Vector2i(9, 9))


## A path along the face keeps to the open side, and a robot walks it.
func _walked() -> void:
	var a := LevelSlants.middle(level.ld, 1, 11, level.ld.cell(1, 11, 0)["slant"], 0.0) if level.ld.cell(1, 11, 0).has("slant") else level.center(Vector2i(2, 11))
	var b := level.center(Vector2i(8, 1))
	var path := level.path(a, b)
	var inside := path.size() >= 8
	for q in path:
		var c := level.cell_of(q)
		inside = inside and level.ld.is_open(c.x, c.y, 0)
	say(inside, "a path along the 60-degree face, %d points, every one in an open cell" % path.size())
	var bot: Actor = thing("walker") as Actor
	bot.global_position = a + Vector3(0, 0.1, 0)
	bot.e["still"] = false
	bot.park(b)                                      # sent there to stand: it finds its own way
	var t := 0
	var near := INF
	while t < 1500 and near > 2.5:
		await frames(10)
		t += 10
		near = Vector2(bot.global_position.x - b.x, bot.global_position.z - b.z).length()
	say(near <= 2.5, "a robot walks the length of the face to the far end (%d frames)" % t)


## From the open part of a cut cell, the closed part behind its wall is not seen.
func _unseen() -> void:
	var p := _west()
	var s: Dictionary = level.ld.cell(p.x, p.y, 0)["slant"]
	var mid: Vector2 = ((s["a"] as Vector2) + (s["b"] as Vector2)) / 2.0
	var n: Vector2 = s["n"]
	var here := (Vector2(p) + mid + n * 0.2) * level.C
	var there := (Vector2(p) + mid - n * 0.15) * level.C
	var plain := level.los(Vector3(here.x, 1.5, here.y), Vector3(here.x + n.x * 2.0, 1.5, here.y + n.y * 2.0))
	say(plain and not level.los(Vector3(here.x, 1.5, here.y), Vector3(there.x, 1.5, there.y)),
		"nothing is seen through the face from the open part of a cell to the part behind it")
	var poly: PackedVector2Array = s["poly"]
	var inside := true
	for q in poly:
		inside = inside and q.x >= -0.001 and q.x <= 1.001 and q.y >= -0.001 and q.y <= 1.001
	say(inside and poly.size() >= 3, "the map draws the open part of a cut cell (%d corners)" % poly.size())
