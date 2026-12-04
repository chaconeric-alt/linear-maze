extends RefCounted
## HomeLift - the bunker's lift (SPEC.md 5.19, 5.26): where it goes, built places by name and the generators' places
## (GeneratedPlaces) at the threat level chosen, any the world has opened (Threat). Its words are the game's
## (defs/home.json: lift_*); the threat level's is the game's "threat" "label".
class_name HomeLift

var home: Home
var threat := 0                         # the threat level chosen at the lift (0: the highest opened)


func _init(h: Home) -> void:
	home = h


## Where the lift goes: "built", the game's menu (an installation once, by its name), and "wild", every generator and
## theme, at the threat level chosen. Each is [label, what to start]; a built place with a "blurb" (the line the outside
## map will show when the mouse is over it) has it third, and its button says it under the mouse (Eric, 4 Dec).
func destinations() -> Dictionary:
	var built: Array = []
	for id in LM.game.get("menu", []):
		if not _open_to(id):
			continue
		if Installations.has(id):
			built.append([Installations.name_of(id), id, Installations.blurb_of(id)])
		elif id != home.level.data.get("id", "home") and LM.levels.has(id):
			built.append([LM.levels[id].get("name", id), id])
	var wild: Array = []
	for gid in LM.generators:                        # each generator's places, as the title screen offers them
		wild += GeneratedPlaces.of(gid, "", home.word("lift_unnamed"), chosen())["places"]
	return {"built": built, "wild": wild}


## A built place above the threat level the world has opened stays off the lift until it is (its first level's "threat").
func _open_to(id: String) -> bool:
	var lid: String = Installations.split(Installations.start_of(id))[0] if Installations.has(id) else id
	return Threat.of(LM.levels.get(lid, {})) <= Threat.opened()


## The threat level the lift's generated places are at: the one chosen, else the highest opened.
func chosen() -> int:
	return threat if threat > 0 and threat <= Threat.opened() else Threat.opened()


## The lift's panel: places on record, or unsurveyed.
func open() -> void:
	home.say_panel("lift", home.word("lift_text"), [{"label": home.word("lift_built"), "do": _built},
		{"label": home.word("lift_wild"), "do": wild}])


func _built() -> void:
	_list(home.word("lift_built_title"), destinations()["built"], [])


## The unsurveyed places, at the threat level chosen; with more than one level open, a line first to change it.
func wild() -> void:
	var first: Array = []
	if Threat.opened() > 1:
		first.append({"label": str(LM.game.get("threat", {}).get("change", "Threat level %d: change it")) % chosen(), "do": _next})
	_list(home.word("lift_wild_title"), destinations()["wild"], first)


func _list(title: String, places: Array, first: Array) -> void:
	var opts: Array = first.duplicate()
	for it in places:
		opts.append({"label": it[0], "do": go.bind(it[1]), "hint": it[2] if it.size() > 2 else ""})
	opts.append({"label": home.word("lift_back"), "do": open})
	home.panel(home.word("lift_kicker"), title, home.word("lift_waiting"), opts)


## The next threat level opened (back to 1 after the highest), and the unsurveyed places again.
func _next() -> void:
	threat = chosen() % Threat.opened() + 1
	wild()


## Go there: a level, or an installation by its way in (asked which, when it has more than one).
func go(id: String) -> void:
	if Installations.has(id):
		var ways := Installations.entrances(id)
		if ways.size() <= 1:
			leave(Installations.start_of(id))
			return
		var opts: Array = []
		for i in ways.size():
			opts.append({"label": str(ways[i].get("name", "")), "do": leave.bind(Installations.start_of(id, i))})
		opts.append({"label": home.word("lift_back"), "do": open})
		home.panel(home.word("lift_kicker"), Installations.name_of(id), home.word("lift_which_way"), opts)
		return
	leave(id)


## Take the lift to a level ("<level>" or "<level>@<way in>"). Never asks again whether it is an installation: one may
## have the same id as its level (the Carbon House), and asking again went round for ever.
func leave(target: String) -> void:
	Profile.sortie = true
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.start_requested.emit(target)
