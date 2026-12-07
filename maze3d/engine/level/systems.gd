extends RefCounted
## LevelSystems - what runs through a whole level: its power, its security, its air (the generation review, 25 Nov:
## "treat infrastructure as a gameplay mechanic ... shared systems, not isolated switches"). Each is a named system in
## one of its states.
##   The game's `systems` say what each kind is: its name, and its states in order, each with its name, what it says
##   and sounds as the system comes to it, and what it does: to the lights of the rooms the system serves ("lights":
##   {"energy", "color"}), to how long a cloud hangs ("clouds": times as long), what a thing it stops says ("refuse").
##   A level's `systems` say which it has: the state each starts in ("start", else its first), the rooms it serves
##   ("rooms": names, or "*", the default), and what happens as it comes to a state ("do": {state: [effects]}). Several
##   of one kind each name it ("kind": "defenses") and may have their own "name" ("Sector 3 defenses").
## A thing whose entry `needs` systems in states ({"power": "on"}, {"security": ["normal", "alert"]}) works only while
## they are: a door opens, a lift runs, a trap fires, a station lets its robot out, a maker makes, a terminal answers
## (set_working, else set_enabled); a monster that needs them powers down for good when they go. A panel option that needs them says so and is refused without them. The `system`
## effect changes a state; `system.changed` says it did; the level's memory keeps the states. Every change shows: the
## lights of the rooms it serves, a line on the screen, a sound, and "{sys:<name>}" in a terminal's words.
class_name LevelSystems

var level: Level
var kinds: Dictionary = {}        # the game's: name -> {"name", "states": {state: {...}}}
var spec: Dictionary = {}         # the level's: name -> {"start", "rooms", "do", "kind", "name"}
var state: Dictionary = {}        # name -> its state now
var _watch: Array = []            # [node, needs]: everything whose entry needs a system
var changing := false             # telling the things that need a system of a change made in play (set_state), not of
                                  # the level being laid out or laid back as it was: a trap's "pulse" fires only then


func _init(lv: Level) -> void:
	level = lv
	kinds = LM.game.get("systems", {})
	var given: Dictionary = lv.data.get("systems", {})
	for n in given:
		spec[n] = given[n] if given[n] is Dictionary else {"start": str(given[n])}
		var all := states(n)
		state[n] = str(spec[n].get("start", all[0] if not all.is_empty() else ""))


## Does the level have this system?
func has(name: String) -> bool:
	return state.has(name)


## Its states, in order.
func states(name: String) -> Array:
	return _kind(name).get("states", {}).keys()


## What the player calls it ("Main power"): the level's own name for it, else its kind's.
func display(name: String) -> String:
	return str(spec.get(name, {}).get("name", _kind(name).get("name", name.capitalize())))


## What the player calls its state now ("ON"): the level's own name for it first ("names": {"on": "IN SERVICE"}).
func state_name(name: String) -> String:
	var own: Dictionary = spec.get(name, {}).get("names", {})
	if own.has(state.get(name, "")):
		return Words.text(str(own[state[name]]))
	return str(_now(name).get("name", str(state.get(name, "")).to_upper()))


## Every system `needs` names is in one of the states it lists (a state, or a list of them). A system the level does not
## have stands in nobody's way.
func ok(needs: Dictionary) -> bool:
	for n in needs:
		if state.has(n) and not LevelSystems._wanted(needs[n]).has(state[n]):
			return false
	return true


## What stands in the way of `needs`, said plainly ("No power."), or "" if nothing does.
func refusal(needs: Dictionary) -> String:
	for n in needs:
		if state.has(n) and not LevelSystems._wanted(needs[n]).has(state[n]):
			return str(_now(n).get("refuse", "%s is %s." % [display(n), state_name(n)])).replace("{name}", display(n))
	return ""


## What `needs` asks for, as a label says it ("Main power ON").
func wanted(needs: Dictionary) -> String:
	var out: Array = []
	for n in needs:
		if state.has(n):
			var names: Array = LevelSystems._wanted(needs[n]).map(func(s: String) -> String:
				return str(_kind(n).get("states", {}).get(s, {}).get("name", s.to_upper())))
			out.append("%s %s" % [display(n), "/".join(names)])
	return ", ".join(out)


## A thing that needs systems: told now whether it works, and again at every change.
func watch(n: Node, needs: Dictionary) -> void:
	_watch.append([n, needs])
	LevelSystems._tell(n, ok(needs))


## The system comes to `to`: the things that need it are told, the lights it serves change, it says so and sounds,
## `system.changed` is announced and the level's `do` for that state is run. Nothing happens if it is there already.
## A state the level's spec `requires` other systems for, none of whose sets holds, trips: it says so and stays put; and
## after every change, anything that no longer has what it requires drops back to its first state (a breaker).
func set_state(name: String, to: String) -> void:
	if not state.has(name) or to == state[name] or not states(name).has(to):
		return
	if not allowed(name, to):
		_trip(name, to)
		return
	var was: String = state[name]
	state[name] = to
	changing = true
	_apply()
	changing = false
	var now := _now(name)
	if now.has("say"):
		Game.say(str(now["say"]).replace("{name}", display(name)), str(now.get("kind", "info")))
	LM.sound(str(now.get("sound", "")))
	Events.emit("system.changed", {"system": name, "state": to, "was": was})
	Game.run_effects(spec[name].get("do", {}).get(to, []), {})
	_recheck()


## May the system come to `to`? Its spec's "requires": {state: [set, set, ...]}: any one set holding (every system in
## the set in a state it lists, as `needs` reads) lets it; a state with no sets needs nothing.
func allowed(name: String, to: String) -> bool:
	var sets: Array = spec.get(name, {}).get("requires", {}).get(to, [])
	if sets.is_empty():
		return true
	for s in sets:
		if s is Dictionary and ok(s):
			return true
	return false


## It tried and could not: its spec's "trip" said (or a plain line), its "trip_sound", and `system.tripped`.
func _trip(name: String, to: String) -> void:
	var words: String = str(spec[name].get("trip", "%s trips: it needs something else on first." % display(name)))
	Game.say(Words.text(words).replace("{name}", display(name)), "warn")
	LM.sound(str(spec[name].get("trip_sound", "")))
	Events.emit("system.tripped", {"system": name, "wanted": to})


## Anything that no longer has what its state requires drops to its first state, tripping as it goes. At most as many
## rounds as there are systems, so two that require each other cannot keep one another going.
func _recheck() -> void:
	for _round in spec.size():
		var dropped := false
		for n in spec:
			if state.has(n) and not allowed(n, state[n]):
				var first: String = states(n)[0]
				var was: String = state[n]
				_trip(n, was)
				state[n] = first
				changing = true
				_apply()
				changing = false
				Events.emit("system.changed", {"system": n, "state": first, "was": was, "tripped": true})
				Game.run_effects(spec[n].get("do", {}).get(first, []), {})
				dropped = true
		if not dropped:
			return


## The next of its states, in order (a switch of two flips).
func cycle(name: String) -> void:
	var all := states(name)
	if state.has(name) and not all.is_empty():
		set_state(name, all[(all.find(state[name]) + 1) % all.size()])


## How much longer than it would a cloud hangs now (every system's state's "clouds", multiplied).
func factor(key: String) -> float:
	var f := 1.0
	for n in state:
		f *= float(_now(n).get(key, 1.0))
	return f


## A terminal's words with "{sys:<name>}" put as the system's state now ("Main power: {sys:power}").
func fill(text: String) -> String:
	for n in state:
		text = text.replace("{sys:%s}" % n, state_name(n))
	return text


## The level's memory (LevelMemory): every system's state.
func remember() -> Dictionary:
	return state.duplicate()


## Back as it was left: the states, the things and the lights as they say, quietly (what came of a change then has
## been remembered with what it changed).
func recall(r: Dictionary) -> void:
	for n in r:
		if state.has(n) and states(n).has(str(r[n])):
			state[n] = str(r[n])
	_apply()


## Everything told again, and the lights.
func _apply() -> void:
	for w in _watch:
		if is_instance_valid(w[0]):
			LevelSystems._tell(w[0], ok(w[1]))
	_lights()


## The lights of each room served by a system whose states change its lights: as built, then dimmed (energy) and
## tinted (color) by each such system's state (power off: the emergency lights; security on alert: red).
func _lights() -> void:
	var touching: Array = state.keys().filter(func(n: String) -> bool:
		return _kind(n).get("states", {}).values().any(func(s: Dictionary) -> bool: return s.has("lights")))
	if touching.is_empty():
		return
	for room in level.lights_by_room:
		var mine: Array = touching.filter(func(n: String) -> bool: return _serves(n, room))
		if mine.is_empty():
			continue
		var energy := 1.0
		var color: Variant = null
		for n in mine:
			var li: Dictionary = _now(n).get("lights", {})
			energy *= float(li.get("energy", 1.0))
			if li.has("color"):
				color = LM.col(li["color"])
		for l in level.lights_by_room[room]:
			if not is_instance_valid(l) or l.get_meta("off", false):
				continue
			if not l.has_meta("built_color"):
				l.set_meta("built_color", l.light_color)
			l.light_energy = float(l.get_meta("base", l.light_energy)) * energy
			l.light_color = color if color != null else l.get_meta("built_color")


## Does the system serve that room ("rooms": names, or "*", the default)?
func _serves(name: String, room: String) -> bool:
	var rooms: Variant = spec.get(name, {}).get("rooms", "*")
	return str(rooms) == "*" or (rooms is Array and rooms.has(room))


## Its state now, as the game describes it.
func _now(name: String) -> Dictionary:
	return _kind(name).get("states", {}).get(state.get(name, ""), {})


## The game's kind of system it is: its "kind" (several of one kind, the seven sectors' defenses), else its own name.
func _kind(name: String) -> Dictionary:
	return kinds.get(str(spec.get(name, {}).get("kind", name)), {})


static func _wanted(v: Variant) -> Array:
	return (v as Array).map(func(s: Variant) -> String: return str(s)) if v is Array else [str(v)]


static func _tell(n: Node, on: bool) -> void:
	if n.has_method("set_working"):
		n.set_working(on)
	elif n.has_method("set_enabled"):
		n.set_enabled(on)
