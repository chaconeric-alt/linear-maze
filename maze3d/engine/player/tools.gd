extends RefCounted
## PlayerTools - things the player sets down or throws (E10 and E11 of the Robotorium's program spec; Eric, 6 Dec: "G
## throws or sets down the last bait or tool used; the inventory screen does both"). An item with "place"
## ({"tag": "wet_floor"}: the Wet Floor sign) is set down a metre in front of the player, standing, and taken up again
## with E (a Pickup that is "placed"); monsters whose def "avoids" its tag keep out of its cell and go round it. An
## item with "bait" ({"for": ["roach"], "secs": 8, "reach": 15}: the cookies) is thrown in an arc as far as BAIT_RANGE
## metres ahead (Toss); where it lands, monsters of those kinds go to it and feed (Bait). Either comes from what is worn
## (gear) or, failing that, the pack. SPEC.md 5.17.
class_name PlayerTools

const AHEAD := 1.0                 # metres in front of the player a tool is set down
const BAIT_RANGE := 8.0            # metres a bait can be thrown

static var _last := ""             # the last tool or bait used this run: what G uses again


## "place" (set down), "bait" (thrown), or "" (neither).
static func kind(item_id: String) -> String:
	var d: Dictionary = LM.defs.get("items", {}).get(item_id, {})
	return "place" if d.get("place") is Dictionary else ("bait" if d.get("bait") is Dictionary else "")


## The tools and baits the player has with them, each once: worn first, then the pack.
static func carried(pl: Player) -> Array:
	var out: Array = []
	for id in pl.gear + Game.haul.keys():
		if PlayerTools.kind(str(id)) != "" and not out.has(str(id)) and (pl.gear.has(id) or int(Game.haul.get(id, 0)) > 0):
			out.append(str(id))
	return out


## G: the last one used again, if it is still carried; else the first carried. False with none.
static func use_last(pl: Player) -> bool:
	var have := PlayerTools.carried(pl)
	if have.is_empty():
		Game.say(PlayerTools._words("tool_none", "Nothing to set down or throw."), "info")
		return false
	return PlayerTools.use(pl, _last if have.has(_last) else str(have[0]))


## Set it down or throw it, as it is.
static func use(pl: Player, item_id: String) -> bool:
	_last = item_id
	match PlayerTools.kind(item_id):
		"place":
			return PlayerTools.set_down(pl, item_id)
		"bait":
			return PlayerTools.throw(pl, item_id)
	return false


## Set a tool down AHEAD metres in front, on the floor there, facing the player; refused against a wall.
static func set_down(pl: Player, item_id: String) -> bool:
	var fwd := PlayerTools._flat_forward(pl)
	var at := pl.global_position + fwd * AHEAD
	var lv: Level = pl.level
	var c := lv.cell_of(at)
	if not lv.los(pl.global_position + Vector3(0, 0.5, 0), at + Vector3(0, 0.5, 0)) or not lv.is_open(c.x, c.y, lv.floor_of(at)):
		Game.say(PlayerTools._words("tool_no_room", "No room to set it down there."), "info")
		return false
	at.y = lv.floor_y(at)
	var d: Dictionary = LM.defs["items"][item_id]
	PlayerTools._give_up(pl, item_id)
	var n := lv.spawn_thing({"item": item_id, "placed": true, "rest": true, "tag": str(d["place"].get("tag", ""))}, lv.cell_of(at))
	if n != null:
		n.global_position = at
		n.rotation.y = atan2(-fwd.x, -fwd.z)
	Game.say(PlayerTools._words("tool_set", "%s: set down.") % str(d.get("name", item_id)), "info")
	Events.emit("item.placed", {"item": item_id, "at": [snappedf(at.x, 0.01), snappedf(at.z, 0.01)]})
	return true


## Throw a bait: in an arc to where the eye's line meets something within BAIT_RANGE metres (a little short of it), or
## that far; it lands on the floor there and lures (Bait).
static func throw(pl: Player, item_id: String) -> bool:
	var lv: Level = pl.level
	var from := pl.cam.global_position
	var dir := -pl.cam.global_transform.basis.z
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * BAIT_RANGE, 1 | Level.GLASS, [pl.get_rid()])
	var hit := pl.get_world_3d().direct_space_state.intersect_ray(q)
	var land: Vector3 = (hit["position"] - dir * 0.4) if not hit.is_empty() else from + dir * BAIT_RANGE
	land.y = lv.floor_y(Vector3(land.x, minf(land.y, from.y), land.z))
	PlayerTools._give_up(pl, item_id)
	Toss.launch(lv, item_id, pl.global_position + Vector3(0, 1.3, 0) + dir * 0.4, land)
	Game.say(PlayerTools._words("tool_thrown", "%s: thrown.") % str(LM.defs["items"][item_id].get("name", item_id)), "info")
	return true


## Out of what the player has: worn gear first, else one from the pack (a treasure's worth goes with it from the run's
## credits, as it came with it when taken).
static func _give_up(pl: Player, item_id: String) -> void:
	if pl.gear.has(item_id):
		pl.gear.erase(item_id)
	else:
		var d: Dictionary = LM.defs["items"].get(item_id, {})
		Game.haul[item_id] = int(Game.haul.get(item_id, 0)) - 1
		if int(Game.haul[item_id]) <= 0:
			Game.haul.erase(item_id)
		if str(d.get("kind", "treasure")) == "treasure":
			Game.add_credits(-int(d.get("value", 10)))
	Game.changed.emit()


static func _flat_forward(pl: Player) -> Vector3:
	var f := -pl.cam.global_transform.basis.z
	f.y = 0.0
	return f.normalized() if f.length() > 0.01 else Vector3(0, 0, -1)


## The inventory screen's buttons: set down or throw each tool and bait carried (G's marked).
static func buttons(pl: Player, style: HudStyle, after: Callable) -> Array:
	var out: Array = []
	var have := PlayerTools.carried(pl)
	var g: String = _last if have.has(_last) else (str(have[0]) if not have.is_empty() else "")
	for id in have:
		var verb := PlayerTools._words("tool_place", "Set down") if PlayerTools.kind(id) == "place" else PlayerTools._words("tool_throw", "Throw")
		var label := "%s: %s" % [verb, str(LM.defs["items"][id].get("name", id))]
		out.append(style.button(label + ("   (G)" if id == g else ""), func() -> void:
			after.call()
			PlayerTools.use(pl, id)))
	return out


## The game's words for it (game.json "words"), else these.
static func _words(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
