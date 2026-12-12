extends Node
## LM - the registry. Everything the engine knows about a game comes through here:
## kits (tile sets and their models and materials), definitions (weapons, actors, items)
## and levels. The engine has no game content of its own. See SPEC.md.

var game: Dictionary = {}
var kits: Dictionary = {}        # id -> { cell, height, tiles, models, styles, materials }
var defs: Dictionary = {}        # kind -> { id -> def }   (weapons, actors, items, sounds ...)
var levels: Dictionary = {}      # id -> level dictionary
var generators: Dictionary = {}  # id -> script with generate(seed, params) -> level dictionary
var prompts: Dictionary = {}     # the game's prompts.json: wording for easy mode's image prompts (engine/imageprompt.gd)
var _mat_cache: Dictionary = {}
var _mesh_cache: Dictionary = {}
var sounds: SoundBank = null       # the game's sounds: recordings where it has them, the rest synthesised


func read_json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	var txt := FileAccess.get_file_as_string(path)
	var j := JSON.new()
	if j.parse(txt) != OK:
		push_error("%s line %d: %s" % [path, j.get_error_line(), j.get_error_message()])
		return null
	return j.data


func boot(game_id: String) -> void:
	var root := "res://games/%s/" % game_id
	game = read_json(root + "game.json")
	assert(game != null, "No game at " + root)
	game["root"] = root
	for k in game.get("kits", []):
		load_kit(k)
	for f in game.get("defs", []):
		var d: Variant = read_json(root + f)
		if d == null:
			continue
		for kind in d:
			if not defs.has(kind):
				defs[kind] = {}
			for id in d[kind]:
				defs[kind][id] = d[kind][id]
				defs[kind][id]["id"] = id
	for f in game.get("levels", []):
		var lv: Variant = read_json(root + f)
		if lv != null:
			levels[lv["id"]] = lv
	for g in game.get("generators", []):
		var s: Variant = load("res://generators/%s.gd" % g)
		if s != null:
			generators[g] = s.new()
	var pr: Variant = read_json(root + "prompts.json")
	prompts = pr if pr is Dictionary else {}
	sounds = SoundBank.new(defs.get("sounds", {}), root)
	Words.load_game(root)                            # the game's lines of text, by key (SPEC 3.8) ...
	defs = Words.fill(defs)                          # ... put in place in the defs and levels at once, so every part that
	levels = Words.fill(levels)                      # reads one (a bark, a talk block) has its words, not their key
	_check_schema()


## Report keys in the defs and level files that SPEC.md does not list (Schema): a misspelt key is otherwise ignored.
func _check_schema() -> void:
	var problems := Schema.check_defs(defs)
	problems += Schema.check_culling("game.json", game.get("culling", {}))
	problems += Schema.check_thinking(game.get("thinking", {}))
	for id in levels:
		problems += Schema.check_level(levels[id])
		problems += PanelPicture.missing(levels[id])        # a panel's picture that is not in the game's files
	problems += sounds.problems                              # a recording a sound's def names that is not there
	for w in problems:
		push_warning("Schema: " + w)


func load_kit(id: String) -> void:
	if kits.has(id):
		return
	var root := "res://kits/%s/" % id
	var kit := {"id": id, "root": root, "cell": 4.0, "height": 4.0, "tiles": {}, "models": {}, "styles": {}, "materials": {}}
	for f in ["generated.json", "kit.json"]:      # kit.json is hand-written and wins
		var d: Variant = read_json(root + f)
		if d == null:
			continue
		for key in d:
			if d[key] is Dictionary and kit.has(key) and kit[key] is Dictionary:
				for k in d[key]:
					kit[key][k] = d[key][k]
			else:
				kit[key] = d[key]
	var m: Variant = read_json(root + "materials.json")
	if m != null:
		kit["materials"] = m
	var pj: Variant = read_json(root + "prompt.json")       # how to describe this kit's look to an image generator (its own; never borrowed)
	kit["prompt"] = pj if pj is Dictionary else {}
	kits[id] = kit
	for other in kit.get("uses", []):          # a kit can borrow another's models and materials
		load_kit(other)
		for key in ["tiles", "models", "materials", "styles"]:
			for k in kits[other][key]:
				if not kit[key].has(k):
					var v: Dictionary = kits[other][key][k].duplicate()
					if v.has("model") and not str(v["model"]).begins_with("res://"):
						v["model"] = kits[other]["root"] + v["model"]
					if v.has("texture") and not str(v["texture"]).begins_with("res://"):     # a material's picture stays its kit's
						v["texture"] = kits[other]["root"] + v["texture"]
					if key == "tiles" or key == "models":
						v["_kit"] = v.get("_kit", other)      # a borrowed model keeps its own kit's materials,
						if kit.get("reskins", []).has(v["_kit"]):     # unless this kit re-skins that kit's (the Carbon
							v["_kit"] = id                         # House: the War Bunker's models, burned)
					kit[key][k] = v


## The game's bunker: its level with "home"; "" if it has none.
func home_level() -> String:
	for id in levels:
		if levels[id].get("home", false):
			return id
	return ""


func get_def(kind: String, id: String) -> Dictionary:
	if defs.has(kind) and defs[kind].has(id):
		return defs[kind][id]
	push_warning("No %s called '%s'" % [kind, id])
	return {}


func col(v: Variant, fallback := Color.WHITE) -> Color:
	if v is Array and v.size() >= 3:
		return Color(v[0], v[1], v[2], v[3] if v.size() > 3 else 1.0)
	if v is String:
		return Color(v)
	return fallback


func vec(v: Variant, fallback := Vector3.ZERO) -> Vector3:
	if v is Array and v.size() >= 3:
		return Vector3(v[0], v[1], v[2])
	return fallback


## The material a kit gives to a material NAME. Models only carry names; looks live in materials.json.
func material(kit_id: String, name: String, world_space := true) -> Material:
	var key := "%s/%s/%s" % [kit_id, name, world_space]
	if _mat_cache.has(key):
		return _mat_cache[key]
	var kit: Dictionary = kits.get(kit_id, {})
	var p: Variant = kit.get("materials", {}).get(name)
	if p == null:
		_mat_cache[key] = null
		return null
	if p.has("texture") and not str(p["texture"]).begins_with("res://"):     # a picture, named from the kit's folder
		p = (p as Dictionary).duplicate()
		p["texture"] = kit["root"] + str(p["texture"])
	var mat := KitMaterials.make(p, kit.get("grime", 1.0), world_space)
	mat.resource_name = name
	_mat_cache[key] = mat
	return mat


func model_path(kit_id: String, model_id: String) -> String:
	var kit: Dictionary = kits.get(kit_id, {})
	var m: Variant = _model(kit, model_id)
	if m == null:
		m = kit.get("tiles", {}).get(model_id)
	if m == null:
		return ""
	var path: String = m["model"]
	return path if path.begins_with("res://") else kit["root"] + path


func model_meta(kit_id: String, model_id: String) -> Dictionary:
	var m: Variant = _model(kits.get(kit_id, {}), model_id)
	return {} if m == null else m


## A kit's model; one it has not got may have a stand-in (the game's "stand_ins": id -> the models to use instead,
## the first the kit has), so a game's data can name a piece of furniture before it is made, and gets the real one
## the day it is added to the kit without changing.
func _model(kit: Dictionary, model_id: String) -> Variant:
	var models: Dictionary = kit.get("models", {})
	if models.has(model_id):
		return models[model_id]
	var alts: Variant = game.get("stand_ins", {}).get(model_id, [])
	for alt in (alts if alts is Array else [alts]):
		if models.has(alt):
			return models[alt]
	return null


## Swap every surface whose material name the kit knows for the kit's material.
func dress(node: Node, kit_id: String, world_space := false, overrides := {}) -> void:
	if node is MeshInstance3D and node.mesh != null:
		for s in node.mesh.get_surface_count():
			var m: Material = node.mesh.surface_get_material(s)
			if m == null:
				continue
			var nm := m.resource_name
			if overrides.has(nm):
				node.set_surface_override_material(s, overrides[nm])
			else:
				var k := material(kit_id, nm, world_space)
				if k != null:
					node.set_surface_override_material(s, k)
	for c in node.get_children():
		dress(c, kit_id, world_space, overrides)


## A placement's colour scheme (its "scheme", SPEC 2.3): the kit's `schemes` map the model's material names to the
## kit's materials it wears instead (one shop fixture in every shop's colours), as the overrides `dress` takes. The
## scheme is looked for in the level's kit, then the model's own; an unknown one leaves the model as it is.
func scheme(kit_id: String, model_id: String, name: String) -> Dictionary:
	var out := {}
	if name == "":
		return out
	var home := home_kit(kit_id, model_id)
	var map: Variant = kits.get(kit_id, {}).get("schemes", {}).get(name, kits.get(home, {}).get("schemes", {}).get(name))
	if map is Dictionary:
		for from in map:
			var m := material(home, str(map[from]), false)
			if m != null:
				out[from] = m
	return out


## The kit whose materials a model wears: its own, even when another kit borrows it.
func home_kit(kit_id: String, model_id: String) -> String:
	var kit: Dictionary = kits.get(kit_id, {})
	var m: Variant = _model(kit, model_id)
	if m == null:
		m = kit.get("tiles", {}).get(model_id)
	return kit_id if m == null else m.get("_kit", kit_id)


## An instance of a kit model (door, machine, pickup ...) wearing the kit's materials.
func spawn_model(kit_id: String, model_id: String, overrides := {}) -> Node3D:
	var path := model_path(kit_id, model_id)
	return spawn_scene(path, home_kit(kit_id, model_id), overrides)


func spawn_scene(path: String, kit_id: String, overrides := {}) -> Node3D:
	if path == "" or not ResourceLoader.exists(path):
		push_warning("Missing model: " + path)
		var n := Node3D.new()
		return n
	var ps: PackedScene = load(path)
	var inst: Node3D = ps.instantiate()
	dress(inst, kit_id, false, overrides)
	return inst


## One mesh for a tile, with the kit's materials on it, for MultiMesh batches.
func tile_mesh(kit_id: String, tile_id: String) -> Mesh:
	var key := kit_id + "/" + tile_id
	if _mesh_cache.has(key):
		return _mesh_cache[key]
	var path := model_path(kit_id, tile_id)
	var out: Mesh = null
	if path != "" and ResourceLoader.exists(path):
		var inst: Node = (load(path) as PackedScene).instantiate()
		var mi := _first_mesh(inst)
		if mi != null:
			out = mi.mesh.duplicate()
			var home := home_kit(kit_id, tile_id)
			for s in out.get_surface_count():
				var m: Material = out.surface_get_material(s)
				if m != null:
					var k := material(home, m.resource_name, true)
					if k != null:
						out.surface_set_material(s, k)
		inst.free()
	else:
		push_warning("Missing tile: %s (%s)" % [tile_id, path])
	_mesh_cache[key] = out
	return out


func _first_mesh(n: Node) -> MeshInstance3D:
	if n is MeshInstance3D:
		return n
	for c in n.get_children():
		var r := _first_mesh(c)
		if r != null:
			return r
	return null


func find_node(root: Node, name: String) -> Node3D:
	if root.name == name:
		return root as Node3D
	for c in root.get_children():
		var r := find_node(c, name)
		if r != null:
			return r
	return null


func find_type(root: Node, type: String) -> Node:
	if root.is_class(type):
		return root
	for c in root.get_children():
		var r := find_type(c, type)
		if r != null:
			return r
	return null


# ------------------------------------------------------------------ sound (SoundBank: a recording, or synthesised)
## A player for a looping sound (one whose def says "loop"), to put on what makes it and play; null headless or if
## there is no such sound.
func loop(id: String, volume_db := 0.0) -> AudioStreamPlayer3D:
	if sounds == null or not sounds.has(id) or DisplayServer.get_name() == "headless":
		return null
	var p := AudioStreamPlayer3D.new()
	p.stream = sounds.stream(id)
	p.volume_db = volume_db + sounds.volume(id)
	p.unit_size = 6.0
	p.max_distance = 40.0
	return p


func sound(id: String, at: Variant = null, volume_db := 0.0, pitch := 1.0) -> void:
	if sounds == null or not sounds.has(id) or DisplayServer.get_name() == "headless":
		return
	volume_db += sounds.volume(id)
	if at is Vector3:
		var p := AudioStreamPlayer3D.new()
		p.stream = sounds.stream(id)
		p.volume_db = volume_db
		p.pitch_scale = pitch * randf_range(0.95, 1.05)
		p.unit_size = 6.0
		p.max_distance = 60.0
		get_tree().current_scene.add_child(p)
		p.global_position = at
		p.finished.connect(p.queue_free)
		p.play()
	else:
		var p2 := AudioStreamPlayer.new()
		p2.stream = sounds.stream(id)
		p2.volume_db = volume_db
		p2.pitch_scale = pitch
		add_child(p2)
		p2.finished.connect(p2.queue_free)
		p2.play()
