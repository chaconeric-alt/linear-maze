extends RefCounted
## KitMaterials - a kit's material made from its entry in the kit's materials.json (SPEC 2.4): a shader the engine has
## (worn metal and paint, flesh, a screen, an advert, a glow, glass, glass lit from behind, a wall of screens, water) with
## the entry's colours and numbers, or a plain one. LM caches them and gives them out by name.
class_name KitMaterials

const SHADERS := {
	"worn": preload("res://engine/shaders/worn.gdshader"),
	"screen": preload("res://engine/shaders/screen.gdshader"),
	"glow": preload("res://engine/shaders/glow.gdshader"),
	"glass": preload("res://engine/shaders/glass.gdshader"),
	"flesh": preload("res://engine/shaders/flesh.gdshader"),
	"ad": preload("res://engine/shaders/ad.gdshader"),
	"stained": preload("res://engine/shaders/stained.gdshader"),     # grand architecture: tall windows
	"feed": preload("res://engine/shaders/feed.gdshader"),           # grand architecture: walls of screens
	"water": preload("res://engine/shaders/water.gdshader"),         # grand architecture: fountains
}


## The material for entry `p`; `grime` is the kit's (how dirty its worn surfaces are), `world_space` whether its worn
## pattern follows the world (tiles) or the model (things that move).
static func make(p: Dictionary, grime: float, world_space: bool) -> Material:
	var sh: String = p.get("shader", "")
	if SHADERS.has(sh):
		var sm := ShaderMaterial.new()
		sm.shader = SHADERS[sh]
		match sh:
			"worn":
				sm.set_shader_parameter("albedo", LM.col(p.get("color")))
				sm.set_shader_parameter("metallic", p.get("metal", 0.2))
				sm.set_shader_parameter("roughness", p.get("rough", 0.5))
				sm.set_shader_parameter("grime", p.get("grime", 0.5) * grime)
				sm.set_shader_parameter("world_space", world_space)
			"flesh":
				sm.set_shader_parameter("albedo", LM.col(p.get("color")))
				sm.set_shader_parameter("metallic", p.get("metal", 0.0))
				sm.set_shader_parameter("roughness", p.get("rough", 0.3))
			"screen", "ad":
				sm.set_shader_parameter("albedo", LM.col(p.get("color")))
				sm.set_shader_parameter("emission", LM.col(p.get("emit")))
				sm.set_shader_parameter("energy", p.get("energy", 1.6))
			"glow":
				sm.set_shader_parameter("emission", LM.col(p.get("emit", p.get("color"))))
				sm.set_shader_parameter("energy", p.get("energy", 4.0))
				sm.set_shader_parameter("pulse", p.get("pulse", 0.08))
				sm.set_shader_parameter("flicker", p.get("flicker", 0.0))
			"glass":
				var c := LM.col(p.get("color"))
				c.a = p.get("alpha", 0.22)
				sm.set_shader_parameter("albedo", c)
			"stained", "feed", "water":
				KitMaterials._grand(sm, sh, p)
		return sm
	else:
		var st := StandardMaterial3D.new()
		st.albedo_color = LM.col(p.get("color"))
		st.metallic = p.get("metal", 0.0)
		st.roughness = p.get("rough", 0.6)
		if p.has("emit"):
			st.emission_enabled = true
			st.emission = LM.col(p["emit"])
			st.emission_energy_multiplier = p.get("energy", 2.0)
		if p.has("texture"):
			KitMaterials._picture(st, p)
		return st


## A material that shows a picture from the kit's folder on the model's UVs (posters, labels, a sign's face; Marco's
## guides put graphics first). One picture serves every piece that shows a part of it, so it is in video memory once.
## `lit`: the picture is its own light (a screen, a sign), `energy` times as bright.
static func _picture(st: StandardMaterial3D, p: Dictionary) -> void:
	st.albedo_color = Color.WHITE
	st.albedo_texture = load(str(p["texture"]))
	if p.get("lit", false):
		st.emission_enabled = true
		st.emission = Color.BLACK                     # added to the picture: black leaves the picture's own colours
		st.emission_texture = st.albedo_texture
		st.emission_energy_multiplier = p.get("energy", 1.2)


## The grand architecture's shaders' numbers: glass lit from behind, a wall of screens, a fountain's water.
static func _grand(sm: ShaderMaterial, sh: String, p: Dictionary) -> void:
	match sh:
		"stained":                                   # glass lit from behind: its look and its four colours
			sm.set_shader_parameter("look", int(p.get("look", 0)))
			for k in ["c1", "c2", "c3", "c4", "lead"]:
				if p.has(k):
					sm.set_shader_parameter(k, LM.col(p[k]))
			sm.set_shader_parameter("energy", p.get("energy", 1.6))
		"feed":                                      # a wall of screens: its panels' size and colours
			sm.set_shader_parameter("albedo", LM.col(p.get("color")))
			sm.set_shader_parameter("signal", LM.col(p.get("emit", [0.15, 0.9, 0.8])))
			sm.set_shader_parameter("advert", LM.col(p.get("advert", [1.0, 0.25, 0.6])))
			var pn: Array = p.get("panel", [1.95, 1.6])
			sm.set_shader_parameter("panel", Vector2(pn[0], pn[1]))
			var po: Array = p.get("offset", [0.0, 0.0])
			sm.set_shader_parameter("offset", Vector2(po[0], po[1]))
			sm.set_shader_parameter("energy", p.get("energy", 1.5))
		"water":                                     # a fountain's: still in its basin, or falling
			var w := LM.col(p.get("color"))
			w.a = p.get("alpha", 0.6)
			sm.set_shader_parameter("albedo", w)
			sm.set_shader_parameter("flow", p.get("flow", 0.0))
			sm.set_shader_parameter("energy", p.get("energy", 0.35))
