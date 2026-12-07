extends RefCounted
## Detention - a side that takes the player in rather than kill them (the Robotorium's Loss Prevention: Eric, 6 Dec,
## "Loss Prevention can hold the player and take their loot"). A level's "detention":
##   {"by": ["mallwatch"], "cell": "holding", "evidence": "evidence_locker", "health": 30, "text": "...", "do": [effects]}
## A hit that would kill the player, by an actor of one of those sides (its blow, its shot, its blast), detains them
## instead (Player.hurt asks first): the screen fades in from black; the player stands in the first cell tagged "cell",
## with at least "health"; every treasure they carry leaves the pack and the run's haul, its worth out of the run's
## credits (as "take" does), and is put in the container tagged "evidence": in its places first, the rest at its foot,
## things made in play that the level remembers; every actor of those sides goes back where it belongs (its station,
## or where it was put), knowing nothing, its attack dropped, and talks again before it fights (ActorHail), and their
## shots still in the air are gone, and for two seconds their hits do nothing (a drone's bolt hit the player in the
## cell, 7 Dec); "text" is said and "do" runs (the cell door shut); "player.detained" goes on the bus. A hit by anything
## else kills as before. SPEC.md 5.20.
class_name Detention

const GRACE := 120                 # physics frames after being taken in when the captors' hits do nothing (2 s)


## The `detain` effect: the player is taken in now, as a lethal hit by the level's detaining side would (a guard's last
## warning ignored). Nothing happens on a level with no detention or no cell.
static func detain(lv: Level) -> void:
	var rules: Dictionary = lv.data.get("detention", {})
	var cells: Array = lv.tags.get(str(rules.get("cell", "")), [])
	if rules.is_empty() or cells.is_empty() or not (Game.player is Player) or Game.player.dead:
		return
	if Game.hud != null and Game.hud.in_panel():
		Game.hud.close_panel()
	Detention._hold(Game.player, lv, rules, cells[0])


## Does this level detain the player for that hit? If so, they are detained, and true.
static func takes(pl: Player, info: Dictionary) -> bool:
	var lv: Level = pl.level
	var rules: Dictionary = lv.data.get("detention", {}) if lv != null else {}
	var by: Variant = info.get("by")
	if rules.is_empty() or not (by is Node and is_instance_valid(by)):
		return false
	var side := Factions.of(by)
	if not (rules.get("by", []) as Array).has(side):
		return false
	var cells: Array = lv.tags.get(str(rules.get("cell", "")), [])
	if cells.is_empty():
		return false
	Detention._hold(pl, lv, rules, cells[0])
	return true


## Is this hit on a player just taken in, by one of the side that took them? Then it does nothing: for GRACE physics
## frames (the fade from black) whatever the captors had already started (a bolt in the air, a burst under way) misses.
static func spares(pl: Player, info: Dictionary) -> bool:
	var lv: Level = pl.level
	if lv == null or not lv.has_meta("detained_at"):
		return false
	if Engine.get_physics_frames() - int(lv.get_meta("detained_at")) > GRACE:
		return false
	var by: Variant = info.get("by")
	return by is Node and is_instance_valid(by) and (lv.data.get("detention", {}).get("by", []) as Array).has(Factions.of(by))


static func _hold(pl: Player, lv: Level, rules: Dictionary, cell: Vector2i) -> void:
	lv.set_meta("detained_at", Engine.get_physics_frames())
	pl.hp = maxf(float(rules.get("health", 30)), 1.0)
	pl.velocity = Vector3.ZERO
	pl.global_position = lv.center(cell, int(rules.get("level", 0)) * lv.H + 0.05)
	var seized := Detention._seize(lv, str(rules.get("evidence", "")))
	for a in lv.actors:
		if is_instance_valid(a) and not a.dead and (rules.get("by", []) as Array).has(Factions.of(a)):
			(a as Actor).send_home()
	for n in lv.get_children():                      # what they had already fired does not follow the player in
		if n is Projectile and is_instance_valid((n as Projectile).by) and (rules.get("by", []) as Array).has(Factions.of((n as Projectile).by)):
			n.queue_free()
	Detention._fade(lv)
	if rules.has("text"):
		Game.say(str(rules["text"]), "warn")
	Game.run_effects(rules.get("do"), {})
	Events.emit("player.detained", {"cell": [cell.x, cell.y], "seized": seized})
	Game.changed.emit()


## Every treasure carried goes into the evidence container: out of the haul, its worth out of the credits. How many.
static func _seize(lv: Level, tag: String) -> int:
	var tagged: Array = lv.things_by_tag.get(tag, [])
	var box: Node3D = tagged[0] if not tagged.is_empty() and is_instance_valid(tagged[0]) else null
	var goods: Array = []
	for id in Game.haul.keys():
		var d: Dictionary = LM.defs.get("items", {}).get(str(id), {})
		if str(d.get("kind", "treasure")) != "treasure":
			continue
		var n := int(Game.haul[id])
		Game.haul.erase(id)
		Game.add_credits(-int(d.get("value", 10)) * n)
		for i in n:
			goods.append(str(id))
	if box == null:
		return goods.size()
	var slots: Array = (box as Prop).meta.get("slots", []) if box is Prop else []
	for i in goods.size():
		var at: Vector3
		if i < slots.size():
			at = box.transform * LM.vec(slots[i])
		else:                                        # at its foot, in a row in front of it
			var k := i - slots.size()
			at = box.global_position + box.global_transform.basis.z * 0.9 \
				+ box.global_transform.basis.x * ((k % 5) - 2) * 0.35 + Vector3(0, 0.15, 0)
		var p := lv.spawn_thing({"item": goods[i], "rest": true, "level": floori((at.y + 1.0) / lv.H)}, lv.cell_of(at))
		if p != null:
			p.global_position = at
	return goods.size()


## The screen comes up from black over a second.
static func _fade(lv: Level) -> void:
	var layer := CanvasLayer.new()
	layer.layer = 50
	var r := ColorRect.new()
	r.color = Color.BLACK
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(r)
	lv.add_child(layer)
	var tw := r.create_tween()
	tw.tween_property(r, "color:a", 0.0, 1.0)
	tw.tween_callback(layer.queue_free)
