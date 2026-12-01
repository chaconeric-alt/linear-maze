extends RefCounted
## SchemaSettings - the keys of what writes an installation (SPEC.md 6.4), and the check that the game's defs keep to
## them: settings, clusters, room types and contradictions, and the older archetypes. Beside the keys it checks that
## every id one record names is one the defs have: a setting's clusters, contradictions and rooms, a cluster's rooms.
## Schema runs it with the rest of the defs' checks.
class_name SchemaSettings

const SETTING := ["name", "kit", "style", "systems", "core_lock", "spine", "clusters", "rooms", "occupants", "loot",
	"contradictions", "words", "hub", "gate", "way_round", "containers", "doors", "dressing", "forms", "follow", "look", "shapes", "overlays"]     # defs "settings": what a place was
const SETTING_CLUSTERS := ["count", "always", "list"]
const SETTING_CLUSTER := ["name", "corridor"]                     # a setting's own view of a cluster it has
const SPINE_STEP := ["room"]
const CLUSTER := ["name", "corridor", "rooms"]                    # defs "clusters": rooms that work together
const CLUSTER_ROOM := ["room", "chance", "door_to", "next_to"]
const ROOM_TYPE := ["name", "style", "purpose", "size", "way_in", "empty", "memos", "card", "loot", "trap", "core",
	"generator", "security", "fit", "contents", "density", "features"]      # defs "room_types": what a room is for
const ROOM_FIT := ["size", "storeys"]                            # the room it suits on the rooms generator's geometry
const ROOM_CONTENTS := ["common", "uncommon", "rare", "anomalous"]   # what may stand in it, by how often
const DENSITIES := ["sparse", "normal", "cluttered", "crowded", "crammed"]
const FEATURE := ["name", "kind", "needs", "power", "models"]   # defs "features": grand architecture a room may carry
const FEATURE_NEEDS := ["storeys"]
const FEATURE_KINDS := ["wall", "floor", "row", "ceiling"]
const OVERLAY := ["name", "room_name", "reach", "share", "most", "look", "strip", "tip", "char", "burn_out", "wear", "marks", "dressing",
	"contents", "words"]                                         # (char: the old name of tip)
const OVERLAY_LOOK := ["lights", "water", "fluid"]               # defs "overlays": a layer of history over a place
const OVERLAY_DRESSING := ["prop", "count", "at"]
const OVERLAY_WEAR := ["burn", "water", "growth", "decay", "line", "spill"]       # what it leaves on the surfaces (SPEC 4.14)
const OVERLAY_MARK := ["mark", "count", "size", "at", "strength"]
const OVERLAY_MARK_AT := ["wall", "floor", "middle"]
const OVERLAY_CONTENTS := ["actors", "count", "swap", "loot", "with"]   # with: keys given to everyone it brings
const OVERLAY_WORDS := ["intro", "pa", "memo_title", "memo"]
const OVERLAY_REACHES := ["wing", "place"]
const OVERLAY_PLACES := ["floor", "wall", "corner", "shrine"]
const OVERLAY_LAYERS := ["second"]                               # defs "overlay_rules" "layers"
const NAME_LOOK := ["word", "weight", "look", "strip", "tip", "char", "wear", "marks", "dressing"]    # defs "name_looks": a name that changes the look
const NAME_LOOK_LOOK := ["lights"]
const NAME_CHANCES := ["written", "quiet"]                        # defs "name_rules" "chance"
const ANOMALY_RULES := ["budget", "look", "words"]                # defs "anomaly_rules": the anomaly budget
const ANOMALY_BUDGET := ["first", "second"]
const ANOMALY_WORDS := ["memo_title", "memo"]
const CURIO := ["name", "weight", "rooms", "decor", "again", "threat", "things"]     # defs "curios": the very Have-Not things
const CURIO_THING := ["at", "chance", "back", "lean", "size"]    # where one of its things goes (with a level thing's keys)
const CURIO_AT := ["wall", "hang", "middle", "along", "beside", "same", "next", "elsewhere", "away", "grid", "trapped"]
const CURIO_RULES := ["budget", "neon", "hints", "words", "prices"]   # defs "curio_rules"
const CURIO_BUDGET := ["curios", "decor"]
const CURIO_HINTS := ["monster", "card", "none"]
const CURIO_PRICES := ["armour"]
const CORE_LOCK := ["when", "flag", "need", "color", "interlock"]
const INTERLOCK := ["chance", "keys", "need"]                  # a core shut on two keys turned in two wings, at times
const OCCUPANTS := ["per_room", "empty", "actors"]
const GATE := ["step", "by", "color", "flag", "need"]
const WAY_ROUND := ["name", "corridor"]
const CONTRADICTION := ["mandate", "now", "bias", "words"]        # defs "contradictions"
const ARCHETYPE := ["name", "kit", "style", "systems", "core_lock", "spine", "wings", "roles", "occupants", "loot",
	"contradictions", "words", "hub", "gate", "way_round", "containers"]  # defs "archetypes": the older shape, still read
const ARCH_WINGS := ["count", "always", "list"]
const ARCH_WING := ["name", "corridor", "rooms"]
const ARCH_STEP := ["role", "chance", "door_to", "next_to"]
const KEYS := SETTING + SETTING_CLUSTERS + SETTING_CLUSTER + SPINE_STEP + CLUSTER + CLUSTER_ROOM + ROOM_TYPE + ROOM_FIT + ROOM_CONTENTS + CORE_LOCK + INTERLOCK \
	+ OCCUPANTS + GATE + WAY_ROUND + CONTRADICTION + ARCHETYPE + ARCH_WINGS + ARCH_WING + ARCH_STEP + FEATURE + FEATURE_NEEDS + OVERLAY + OVERLAY_LOOK + OVERLAY_DRESSING + OVERLAY_WEAR + OVERLAY_MARK + OVERLAY_CONTENTS + OVERLAY_WORDS + OVERLAY_LAYERS \
	+ NAME_LOOK + NAME_LOOK_LOOK + NAME_CHANCES + ANOMALY_RULES + ANOMALY_BUDGET + ANOMALY_WORDS + CURIO + CURIO_THING + CURIO_RULES + CURIO_BUDGET \
	+ CURIO_HINTS + CURIO_PRICES


## Problems with what writes an installation: unknown keys, and ids named that the defs do not have.
static func check(defs: Dictionary) -> Array:
	var pairs: Array = []
	var out: Array = []
	for id in defs.get("contradictions", {}):
		pairs.append([defs["contradictions"][id], CONTRADICTION, "contradiction '%s'" % id])
	for id in defs.get("clusters", {}):
		var c: Dictionary = defs["clusters"][id]
		pairs.append([c, CLUSTER, "cluster '%s'" % id])
		out += SchemaSettings._rooms_named(defs, c.get("rooms", []), "cluster '%s'" % id, pairs)
	for id in defs.get("room_types", {}):
		pairs.append([defs["room_types"][id], ROOM_TYPE, "room type '%s'" % id])
		pairs.append([defs["room_types"][id].get("fit", {}), ROOM_FIT, "room type '%s', its fit" % id])
		pairs.append([defs["room_types"][id].get("contents", {}), ROOM_CONTENTS, "room type '%s', its contents" % id])
		var den := str(defs["room_types"][id].get("density", "normal"))
		if not den in DENSITIES:
			out.append("room type '%s': no density '%s' (%s)" % [id, den, ", ".join(DENSITIES)])
		for fid in defs["room_types"][id].get("features", {}):
			if not defs.get("features", {}).has(fid):
				out.append("room type '%s': no feature '%s'" % [id, fid])
	for id in defs.get("features", {}):
		var f: Dictionary = defs["features"][id]
		pairs.append_array([[f, FEATURE, "feature '%s'" % id], [f.get("needs", {}), FEATURE_NEEDS, "feature '%s', its needs" % id]])
		if not str(f.get("kind", "")) in FEATURE_KINDS:
			out.append("feature '%s': no kind '%s' (%s)" % [id, f.get("kind", ""), ", ".join(FEATURE_KINDS)])
	out += SchemaSettings._history(defs, pairs)
	out += SchemaSettings._curios(defs, pairs)
	for id in defs.get("settings", {}):
		out += SchemaSettings._setting(defs, id, pairs)
		for oid in defs["settings"][id].get("overlays", {}):
			if not defs.get("overlays", {}).has(oid):
				out.append("setting '%s': no overlay '%s'" % [id, oid])
	for id in defs.get("archetypes", {}):
		SchemaSettings._archetype(defs["archetypes"][id], "archetype '%s'" % id, pairs)
	for pr in pairs:
		for k in pr[0]:
			if k != "id" and not k in pr[1]:              # LM adds "id" to each entry of a defs file
				out.append("%s: %s" % [pr[2], Schema.unknown(k, pr[1])])
	return out


## One setting's keys (into `pairs`), and the ids it names that the defs do not have.
static func _setting(defs: Dictionary, id: String, pairs: Array) -> Array:
	var s: Dictionary = defs["settings"][id]
	var at := "setting '%s'" % id
	var out: Array = []
	var cl: Dictionary = s.get("clusters", {})
	pairs.append_array([[s, SETTING, at], [cl, SETTING_CLUSTERS, at + ", clusters"],
		[s.get("core_lock", {}), CORE_LOCK, at + ", core_lock"], [s.get("occupants", {}), OCCUPANTS, at + ", occupants"],
		[s.get("gate", {}), GATE, at + ", gate"], [s.get("way_round", {}), WAY_ROUND, at + ", way_round"],
		[s.get("core_lock", {}).get("interlock", {}), INTERLOCK, at + ", core_lock, interlock"]])
	for cid in cl.get("list", {}):
		pairs.append([cl["list"][cid], SETTING_CLUSTER, "%s, cluster %s" % [at, cid]])
		if not defs.get("clusters", {}).has(cid):
			out.append("%s: no cluster '%s'" % [at, cid])
	for cid in cl.get("always", []):
		if not cl.get("list", {}).has(cid):
			out.append("%s: it must have cluster '%s', which is not in its list" % [at, cid])
	for st in s.get("spine", []):
		var step: Dictionary = st if st is Dictionary else {"room": st}
		pairs.append([step, SPINE_STEP, at + ", a spine step"])
		var named: Variant = step.get("room", "")
		out += SchemaSettings._rooms_named(defs, named if named is Array else [named], at, [])
	for rid in s.get("rooms", {}):
		pairs.append([s["rooms"][rid], ROOM_TYPE, "%s, its room %s" % [at, rid]])
		if not defs.get("room_types", {}).has(rid):
			out.append("%s: no room type '%s'" % [at, rid])
	for cid in s.get("contradictions", []):
		if not defs.get("contradictions", {}).has(cid):
			out.append("%s: no contradiction '%s'" % [at, cid])
	return out


## The rooms a cluster or a spine step names: each one a room type the defs have (each entry's keys into `pairs`).
static func _rooms_named(defs: Dictionary, rooms: Array, at: String, pairs: Array) -> Array:
	var out: Array = []
	for e in rooms:
		if e is Dictionary:
			pairs.append([e, CLUSTER_ROOM, at + ", a room"])
		var rid := str(e.get("room", "") if e is Dictionary else e)
		if not defs.get("room_types", {}).has(rid):
			out.append("%s: no room type '%s'" % [at, rid])
	return out


## An archetype of the older shape: its keys into `pairs`.
static func _archetype(a: Dictionary, at: String, pairs: Array) -> void:
	pairs.append_array([[a, ARCHETYPE, at], [a.get("wings", {}), ARCH_WINGS, at + ", wings"],
		[a.get("core_lock", {}), CORE_LOCK, at + ", core_lock"], [a.get("occupants", {}), OCCUPANTS, at + ", occupants"],
		[a.get("gate", {}), GATE, at + ", gate"], [a.get("way_round", {}), WAY_ROUND, at + ", way_round"]])
	for r in a.get("roles", {}):
		pairs.append([a["roles"][r], ROOM_TYPE, "%s, role %s" % [at, r]])
	var steps: Array = a.get("spine", []).duplicate()
	for w in a.get("wings", {}).get("list", {}):
		pairs.append([a["wings"]["list"][w], ARCH_WING, "%s, wing %s" % [at, w]])
		steps += a["wings"]["list"][w].get("rooms", [])
	for st in steps:
		if st is Dictionary:
			pairs.append([st, ARCH_STEP, at + ", a room"])


## An overlay's keys, its reach, where its dressing goes, and that who it brings is one of the game's actors.
static func _overlay(defs: Dictionary, id: String, pairs: Array) -> Array:
	var o: Dictionary = defs["overlays"][id]
	var at := "overlay '%s'" % id
	var out: Array = []
	pairs.append_array([[o, OVERLAY, at], [o.get("look", {}), OVERLAY_LOOK, at + ", look"],
		[o.get("contents", {}), OVERLAY_CONTENTS, at + ", contents"], [o.get("words", {}), OVERLAY_WORDS, at + ", words"]])
	if not str(o.get("reach", "wing")) in OVERLAY_REACHES:
		out.append("%s: no reach '%s' (%s)" % [at, o["reach"], ", ".join(OVERLAY_REACHES)])
	out += SchemaSettings._dressing(o, at, pairs)
	for e in o.get("contents", {}).get("actors", []):
		if not defs.get("actors", {}).has(str(e[0])):
			out.append("%s: no actor '%s'" % [at, e[0]])
	for k in o.get("contents", {}).get("with", {}):
		if not k in Schema.THING + Schema.THING_KINDS["actor"]:
			out.append("%s, contents, with: '%s' is not a key an actor's entry takes" % [at, k])
	return out


## A place's later life (SPEC 6.4): the overlays and their rules, the name looks and theirs, the anomaly budget's rules.
static func _history(defs: Dictionary, pairs: Array) -> Array:
	var out: Array = []
	for id in defs.get("overlays", {}):
		out += SchemaSettings._overlay(defs, id, pairs)
	pairs.append([defs.get("overlay_rules", {}).get("layers", {}), OVERLAY_LAYERS, "overlay_rules, layers"])
	for id in defs.get("name_looks", {}):
		var nl: Dictionary = defs["name_looks"][id]
		pairs.append_array([[nl, NAME_LOOK, "name look '%s'" % id], [nl.get("look", {}), NAME_LOOK_LOOK, "name look '%s', look" % id]])
		out += SchemaSettings._dressing(nl, "name look '%s'" % id, pairs)
	pairs.append([defs.get("name_rules", {}).get("chance", {}), NAME_CHANCES, "name_rules, chance"])
	var ar: Dictionary = defs.get("anomaly_rules", {})
	pairs.append_array([[ar, ANOMALY_RULES, "anomaly_rules"], [ar.get("budget", {}), ANOMALY_BUDGET, "anomaly_rules, budget"],
		[ar.get("look", {}), NAME_LOOK_LOOK, "anomaly_rules, look"], [ar.get("words", {}), ANOMALY_WORDS, "anomaly_rules, words"]])
	return out


## The keys of a look's dressing (an overlay's, a name look's) and that each goes somewhere there is; of its wear,
## and that each of its marks is one the engine makes, somewhere there is.
static func _dressing(o: Dictionary, at: String, pairs: Array) -> Array:
	var out: Array = []
	for d in o.get("dressing", []):
		pairs.append([d, OVERLAY_DRESSING, at + ", dressing"])
		if not str(d.get("at", "floor")) in OVERLAY_PLACES:
			out.append("%s: dressing at '%s' (%s)" % [at, d["at"], ", ".join(OVERLAY_PLACES)])
	pairs.append([o.get("wear", {}), OVERLAY_WEAR, at + ", wear"])
	for m in o.get("marks", []):
		pairs.append([m, OVERLAY_MARK, at + ", marks"])
		if not LevelWear.MARKS.has(str(m.get("mark", ""))) or not str(m.get("at", "floor")) in OVERLAY_MARK_AT:
			out.append("%s: mark '%s' at '%s' (marks %s; at %s)" % [at, m.get("mark", ""), m.get("at", "floor"),
				", ".join(LevelWear.MARKS.keys()), ", ".join(OVERLAY_MARK_AT)])
	return out


## The curios' rules, and each curio: the rooms it fits are purposes the game has ("quiet": a quiet room, "*": any),
## each of its things goes somewhere there is, and its first needs no other to go by.
static func _curios(defs: Dictionary, pairs: Array) -> Array:
	var out: Array = []
	var cr: Dictionary = defs.get("curio_rules", {})
	pairs.append_array([[cr, CURIO_RULES, "curio_rules"], [cr.get("budget", {}), CURIO_BUDGET, "curio_rules, budget"],
		[cr.get("hints", {}), CURIO_HINTS, "curio_rules, hints"], [cr.get("prices", {}), CURIO_PRICES, "curio_rules, prices"]])
	for id in defs.get("curios", {}):
		var c: Dictionary = defs["curios"][id]
		pairs.append([c, CURIO, "curio '%s'" % id])
		for r in c.get("rooms", []):
			if r != "quiet" and r != "*" and not defs.get("purposes", {}).has(r):
				out.append("curio '%s': no room purpose '%s'" % [id, r])
		var things: Array = c.get("things", [])
		for i in things.size():
			var at := str(things[i].get("at", "wall"))
			if not at in CURIO_AT or (i == 0 and at in ["along", "beside", "same", "next"]):
				out.append("curio '%s', thing %d: at '%s' (%s; the first not by another)" % [id, i, at, ", ".join(CURIO_AT)])
	return out

