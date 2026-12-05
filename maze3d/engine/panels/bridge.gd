extends RefCounted
## PanelBridge - a panel module's only window on the game (the "Rich panel UI" spec): it reads (the level, its systems,
## its tagged places, the actors and traps on a floor, the player) and acts (an action run through the option gates and
## effects, as a list option is: Interaction.run). A module never changes the world itself.
class_name PanelBridge

var style: HudStyle
var _host: Object                 # HudPanels: say and close go back through it


func _init(s: HudStyle, host: Object) -> void:
	style = s
	_host = host


func level() -> Level:
	return Game.level as Level


func player() -> Node3D:
	return Game.player


# ------------------------------------------------------------------ systems
## A system's state now ("active", "off"), or "" if the level has none of that name.
func state(system: String) -> String:
	var lv := level()
	return str(lv.systems.state.get(system, "")) if lv != null else ""


## What the player calls its state now ("ACTIVE").
func state_word(system: String) -> String:
	var lv := level()
	return lv.systems.state_name(system) if lv != null and lv.systems.has(system) else "—"


## The rooms a system serves (its "rooms": every room if it says "*").
func rooms_of(system: String) -> Array:
	var lv := level()
	if lv == null:
		return []
	var r: Variant = lv.systems.spec.get(system, {}).get("rooms", [])
	return r if r is Array else []


## The text with the level's live words put in ({sys:...}, {code:...}).
func fill(text: String) -> String:
	var lv := level()
	return str(WorldCodes.fill(lv.systems.fill(text))) if lv != null else text


# ------------------------------------------------------------------ what is where
## A tagged place's cells (the level's tags: a sector's hub).
func tagged(tag: String) -> Array:
	var lv := level()
	return lv.tags.get(tag, []) if lv != null else []


## The traps on a storey: [{"at": Vector2 in cells, "on": its systems let it work}].
func traps(storey: int) -> Array:
	var out: Array = []
	var lv := level()
	if lv == null:
		return out
	for t in lv.traps:
		if is_instance_valid(t) and lv.floor_of(t.global_position) == storey:
			out.append({"at": Vector2(t.global_position.x, t.global_position.z) / lv.C, "on": lv.systems.ok(t.e.get("needs", {}))})
	return out


## The living actors on a storey: [{"at", "faction", "hunting", "room"}].
func actors(storey: int) -> Array:
	var out: Array = []
	var lv := level()
	if lv == null:
		return out
	for a in lv.actors:
		if not is_instance_valid(a) or a.dead or lv.floor_of(a.global_position) != storey:
			continue
		out.append({"at": Vector2(a.global_position.x, a.global_position.z) / lv.C, "faction": Factions.of(a),
			"hunting": a.aware != null and a.aware.hunting(), "room": lv.room_at(lv.cell_of(a.global_position))})
	return out


# ------------------------------------------------------------------ acting
## Run an action (an option by another name) for the open panel's thing; its answer comes back: {"done", "text"}.
func act(action: Dictionary, id: String) -> Dictionary:
	var r: Dictionary = await Game.interaction.run(action, id)
	var who: Node = Game.interaction.thing
	if r.get("done", false) and action.has("call") and who != null and is_instance_valid(who) and who.has_method(action["call"]):
		who.call(action["call"])
	return r


## Has this action been used (an action with "once")?
func used(id: String) -> bool:
	var t: Node = Game.interaction.thing
	return t != null and Game.interaction.is_used(t, id)


func close() -> void:
	_host.close_requested()
