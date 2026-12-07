extends RefCounted
## LevelSource - where a level's data comes from as Main loads it: the game's levels (a written programme laid out now,
## ProgrammeGen, from the world's seed), or a generator ("gen:<generator>[:<theme>[:<threat level>]]") with the seed
## given (--seed), a save's, or a new one; --dump=file.json keeps what was generated. Moved out of main.gd (6 Dec).
class_name LevelSource


## {"data": the level's data ({} if there is none), "seed": what a generated one was made from}.
static func make(id: String, back: Dictionary, args: Dictionary) -> Dictionary:
	if not id.begins_with("gen:"):                   # a written programme is laid out now (ProgrammeGen), from the world's seed
		return {"data": ProgrammeGen.entered(LM.levels.get(id, {}).duplicate(true), int(args.get("seed", -1)), str(args.get("dump", "")))}
	var bits := id.substr(4).split(":")            # gen:<generator>[:<theme>[:<threat level>]]
	var g: Object = LM.generators.get(bits[0])
	if g == null:
		return {"data": {}}
	var params: Dictionary = LM.game.get("generator_params", {}).duplicate(true)
	if bits.size() > 1:
		params.merge(LM.game.get("generator_themes", {}).get(bits[1], {}), true)
		params["theme"] = bits[1]                    # (a generator with themes of its own reads which: InstallationGen)
	if bits.size() > 2: params["threat"] = int(bits[2])     # (Threat; a generator that has levels reads it)
	var seed_n := int(back.get("seed", args.get("seed", randi())))      # (randi is drawn either way, as it always was)
	var data: Dictionary = g.generate(seed_n, params)
	if args.has("dump"):                             # --dump=file.json: keep the level that was generated
		var f := FileAccess.open(args["dump"], FileAccess.WRITE)
		if f:
			f.store_string(JSON.stringify(data, " "))
	return {"data": data, "seed": seed_n}
