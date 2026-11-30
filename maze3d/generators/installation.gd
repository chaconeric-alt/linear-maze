extends RefCounted
## InstallationGen - a level's programme written from a setting (the generation review, 25 Nov: "generate a purpose
## before generating a floor plan"; SPEC 6.4). A level file with "setting" (an id, or a list: the seed picks one; the
## older key "archetype" is read too) is written as it is entered, from the same seed the programme is laid out from
## (ProgrammeGen.entered), into an ordinary programme level: then laid out, furnished and proved as any other. From the
## setting (InstallationSettings: defs "settings" with their clusters and room types, put together; the code still names
## the whole an "arch", its clusters "wings" and its room types "roles"): its spine of rooms from the way in to its core
## (a step may list several room types: the seed picks one), its wings (those it must have, and as many more of the rest
## as its count says), each room's name, style, size, purpose and things; who lives there (by weight, a room left empty
## now and then, the way in always); its systems and the state each starts in (power off: the core is shut until the
## generator is started; on: it is locked by a card in one of the rooms that keep cards); a generator panel, a security
## panel (it needs power) and the core's terminal; and its gate, with a way round it (InstallationWriter). From its
## contradiction (defs "contradictions", one of those the setting lists): what it was for and what it does now, which
## monsters it favours, and its words. The words (InstallationWords) give its name, the intro, the memos, the
## announcements heard on entering some rooms, and the core's directive. Laid on the rooms generator's geometry, it
## has a history or two over its purpose (InstallationOverlays: flooded, burned, a cult ...), whose words are among its
## own. Every choice comes from streams of this seed of their own (Dice.derive).
class_name InstallationGen

const FIXED := ["place", "firm", "staff", "core", "name"]      # words chosen once for the whole installation, in order
const PA_ROOMS := 3              # rooms whose entering brings an announcement, at most


## The level written: a programme, its systems, triggers, objectives and words; "installation" says what was chosen.
## The level as it was if its setting is not one of the game's. `on_rooms`: to be laid on the rooms generator's
## geometry (InstallationPlace), so written without the gate and the locked wing a programme's layout gives.
static func write(level: Dictionary, seed_value: int, on_rooms := false) -> Dictionary:
	var pick := Dice.derive(seed_value, "installation")
	var ids: Variant = level.get("setting", level.get("archetype", ""))
	var arch_id := str(Dice.pick(pick, ids) if ids is Array else ids)
	var arch := InstallationSettings.resolve(arch_id)
	if arch.is_empty():
		push_error("level '%s': no setting '%s'" % [level.get("id", ""), arch_id])
		return level
	var contra_id := str(Dice.pick(pick, arch.get("contradictions", [""])))
	var contra: Dictionary = LM.defs.get("contradictions", {}).get(contra_id, {})
	var words := InstallationGen._words(arch, contra, Dice.derive(seed_value, "installation words"))
	var said := Dice.derive(seed_value, "installation said")
	var name := InstallationWords.line("name", words, said)
	var systems := InstallationGen._systems(arch, Dice.derive(seed_value, "installation systems"))
	var w := InstallationWriter.new(arch, contra, words, said, Dice.derive(seed_value, "installation rooms"))
	w.on_rooms = on_rooms
	w.contents.threat = Threat.of(level)          # (its people by the place's threat level)
	w.names = Dice.derive(seed_value, "installation names %s" % arch.get("id", "")) if on_rooms else null
	var prog := w.programme(systems)
	if level.has("threat"):                        # a place at a threat level holds gear of its level (Threat)
		InstallationGen._finds(prog, w.contents, Threat.of(level), Dice.derive(seed_value, "installation finds %s" % arch.get("id", "")))
	var drawn := Dice.derive(seed_value, "installation history %s" % arch.get("id", ""))      # (one setting's, not another's)
	var history: Array = InstallationOverlays.words(InstallationOverlays.choose(arch, drawn), words,
		Dice.derive(seed_value, "installation history words")) if on_rooms else []      # a programme's has none
	var out: Dictionary = level.duplicate(true)
	out.erase("archetype")
	out.erase("setting")
	out["name"] = name
	out["kit"] = arch.get("kit", out.get("kit", ""))
	out["style"] = arch.get("style", out.get("style", "corridor"))
	out["intro"] = "%s. %s" % [name, InstallationWords.line("slogan", words, said)]
	for ow in history:
		out["intro"] += (" " + str(ow["intro"])) if str(ow["intro"]) != "" else ""
	out["systems"] = systems
	out["programme"] = prog
	out["triggers"] = out.get("triggers", []) + w.announcements(PA_ROOMS)
	var core: String = w.core_name if w.core_name.begins_with("The ") else "the " + w.core_name
	out["objectives"] = [{"text": "Find out what %s is doing: reach %s." % [name, core], "done": "core_reached"},
		{"text": "Leave the way you came in."}]
	out["installation"] = {"archetype": arch_id, "contradiction": contra_id, "core_lock": w.core_lock,
		"mandate": words["mandate"][0], "now": words["now"][0], "gate": w.gate, "words": InstallationGen._fixed(words)}
	if not history.is_empty():
		out["installation"]["overlays"] = history
	return out


## The words chosen once for the whole place (FIXED, its mandate and what it does now), for what is written into it as
## it is laid (InstallationCurios): its name, its firm.
static func _fixed(words: Dictionary) -> Dictionary:
	var out := {}
	for k in FIXED + ["mandate", "now"]:
		if words.has(k):
			out[k] = words[k]
	return out


## The place's find (the game's "threat" "finds"): a weapon and a suit of armour of its threat level ("tier"; now and
## then, at "up", the next), in one container ("box") against a wall of one of its rooms that is always written (not
## the way in): the seed's pick, from a stream of its own.
static func _finds(prog: Dictionary, contents: InstallationContents, n: int, rng: RandomNumberGenerator) -> void:
	var rules: Dictionary = LM.game.get("threat", {}).get("finds", {})
	var rooms: Array = prog.get("rooms", []).slice(1)
	for wg in prog.get("wings", []):
		rooms += wg.get("rooms", []).filter(func(r: Dictionary) -> bool: return not r.has("chance"))
	if rules.is_empty() or rooms.is_empty():
		return
	var got: Array = []
	for kind in ["weapon", "armor"]:
		var t := n + (1 if rng.randf() < float(rules.get("up", 0.0)) and n < Threat.levels() else 0)
		var ids: Array = LM.defs.get("items", {}).keys().filter(func(id: String) -> bool:
			var d: Dictionary = LM.defs["items"][id]
			return int(d.get("tier", 0)) == t and (d.get("kind") == "weapon" if kind == "weapon" else d.get("armor") is Dictionary))
		ids.sort()
		if not ids.is_empty():
			got.append(ids[rng.randi() % ids.size()])
	var room: Dictionary = rooms[rng.randi() % rooms.size()]
	var box := contents.container("box")
	room["things"] = room.get("things", []) + ([{"prop": box, "holds": got, "blocks": false, "at": "wall", "find": true}] if box != "" \
		else got.map(func(id: String) -> Dictionary: return {"item": id, "rest": true, "find": true}))


# ------------------------------------------------------------------ as a generator (game.json "generators")
## A random installation (the title screen and the bunker's lift): written from one of the game's settings, the
## theme's ("gen:installation:<setting>") or any (the seed's pick), and laid on the rooms generator's geometry from
## the seed (InstallationPlace), with the game's `params` for it; {} if the game has no settings, or no layout came of
## it. Its level has no test of its own, so the self-test plays the standard parts.
func generate(seed_value: int, params: Dictionary) -> Dictionary:
	var ids: Array = InstallationSettings.ids()
	if ids.is_empty():
		return {}
	var theme := str(params.get("theme", ""))
	var level := {"id": "written-%d" % seed_value, "setting": [theme] if ids.has(theme) else ids, "style": "corridor",
		"legend": {}, "things": [], "objectives": [], "triggers": []}
	if params.has("threat"):                       # a place at a threat level (Threat): beaten once its core is reached
		level["threat"] = {"level": clampi(int(params["threat"]), 1, Threat.levels()), "cleared": "core_reached"}
	return InstallationPlace.make(InstallationGen.write(level, seed_value, true), seed_value, params)


## What the title screen and the bunker's lift offer of it (GeneratedPlaces): a heading, the place that leaves the
## setting to the seed, and one per setting, by its name, all at a threat level (GeneratedPlaces). The heading and
## that place's name are the game's words (game.json "words": "written_title", "written_any").
func menu() -> Dictionary:
	var words: Dictionary = LM.game.get("words", {})
	var themes: Array = []
	for id in InstallationSettings.ids():
		themes.append([InstallationSettings.name_of(id), id])
	return {"title": str(words.get("written_title", "WRITTEN INSTALLATIONS")), "any": str(words.get("written_any", "Any")),
		"themes": themes, "threat": true}           # (its places are made at a threat level: Threat)


## The setting's words with its contradiction's, and the few chosen once for the whole place (its name, its core's,
## what it calls its people) fixed, so that every line says the same.
static func _words(arch: Dictionary, contra: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var words: Dictionary = arch.get("words", {}).duplicate(true)
	words.merge(contra.get("words", {}).duplicate(true), true)
	for k in FIXED:
		if words.has(k):
			words[k] = [InstallationWords.line(k, words, rng)]
	for k in ["mandate", "now"]:                   # what it was for and what it does now, as its words put them
		words[k] = [InstallationWords.expand(str(contra.get(k, "")), words, rng)]
	return words


## The level's systems: each the setting names, starting in its state, or one of its states (the seed's pick), with
## what it does as it comes to a state ("do").
static func _systems(arch: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var out := {}
	var given: Dictionary = arch.get("systems", {})
	for n in given:
		var start: Variant = given[n].get("start", "")
		out[n] = {"start": str(Dice.pick(rng, start) if start is Array else start)}
		if given[n].has("do"):
			out[n]["do"] = given[n]["do"].duplicate(true)
	return out
