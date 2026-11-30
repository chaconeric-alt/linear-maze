extends RefCounted
## InstallationNames - room names that change the look (SPEC 6.4; the grandeur design's step 6: "room names that
## sometimes change the look: 'Crimson' tints the lights, 'Abandoned' adds decay"). The game's name looks
## (`defs/overlays.json` `name_looks`: id -> its "word"s and an overlay's look in small: "look" "lights", "strip",
## "char", "dressing"), and how often a room has one ("name_rules" "chance": "written", "quiet").
##   - A written room, not the way in or the core, may have one as it is written (`written`, from the writer's own
##     stream for names): its word in its name and the look's id as its "look", so all that is said of the room
##     (announcements, memos, the gate's name) says it.
##   - Laid (`lay`, after the histories, from a stream of its own): a written room with a look gets it; a quiet room
##     under a history that names its rooms ("room_name") is named for it ("Flooded Archive"); any other quiet room
##     may have a look of its own, its word in its name. A room under a history keeps its word but shows the history's
##     look, which came after.
class_name InstallationNames


## A written room's name with a look in it, if the seed's draw gives it one: [name, look id] (look "" for none).
static func written(name: String, rng: RandomNumberGenerator) -> Array:
	var id := InstallationNames._pick("written", rng)
	return [InstallationNames._worded(name, id, rng), id] if id != "" else [name, ""]


## The names and looks laid on the rooms (see the top of this file). `history`: InstallationOverlays.lay's.
static func lay(ctx: GenContext, history: Array) -> void:
	ctx.stage("installation names")
	var under := {}                               # room index -> the history over it
	for o in history:
		for i in o["rooms"]:
			under[i] = str(o["id"])
	var done := {}
	for a in ctx.areas:
		var i: int = a["room"]
		var e: Dictionary = ctx.rooms[i]
		if done.has(i):
			continue
		done[i] = true
		if under.has(i):
			var named: Array = LM.defs["overlays"][under[i]].get("room_name", [])
			if e.get("quiet", false) and not named.is_empty():
				e["name"] = InstallationNames.named_for(str(e.get("name", "")), str(Dice.pick(ctx.rng, named)))
			continue
		if e.get("quiet", false) and int(a["unit"]) != 0 and int(a["unit"]) != ctx.last:
			var id := InstallationNames._pick("quiet", ctx.rng)
			if id != "":
				e["name"] = InstallationNames._worded(str(e.get("name", "")), id, ctx.rng)
				e["look"] = id
		if str(e.get("look", "")) != "":
			InstallationOverlays.over(ctx, a, LM.defs["name_looks"].get(e["look"], {}))


## A room's name in a history's words for it: "#room#" its own name ("Flooded #room#": "Flooded Archive"); a word put
## before a name that starts "The " goes after it ("The Flooded Quiet Room").
static func named_for(name: String, said: String) -> String:
	if name.begins_with("The ") and said.contains("#room#") and not said.begins_with("#room#"):
		return "The " + said.replace("#room#", name.substr(4))
	return said.replace("#room#", name)


## A name look for a room of that kind ("written", "quiet"), at the rules' chance, by weight; "" for none.
static func _pick(kind: String, rng: RandomNumberGenerator) -> String:
	var looks: Dictionary = LM.defs.get("name_looks", {})
	if looks.is_empty() or rng.randf() >= float(LM.defs.get("name_rules", {}).get("chance", {}).get(kind, 0.0)):
		return ""
	var ids: Array = looks.keys()
	ids.sort()                                    # (the draw must not hang on the order the file was read in)
	return InstallationContents.weighted(ids.map(func(id: String) -> Array: return [id, float(looks[id].get("weight", 1.0))]), {}, rng)


## The name with one of the look's words before it ("Crimson Boardroom"; "The Abandoned Quiet Room").
static func _worded(name: String, id: String, rng: RandomNumberGenerator) -> String:
	var word := str(Dice.pick(rng, LM.defs["name_looks"][id].get("word", [id.capitalize()])))
	return InstallationNames.named_for(name, word + " #room#")
