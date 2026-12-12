extends RefCounted
## BenchTrials - the diagnose run's changes: one cost taken away at a time, so that the difference each makes to the
## frame time says what limits the game on this computer (the asset modernisation, 2 Dec: "identify the limit using
## controlled toggles"). Each is laid over a level just built, and laid again as measuring starts (for anything built
## late); none is kept: the level is built afresh for the next, and what belongs to the window (its 3D resolution,
## anti-aliasing and shadow atlas) is put back by restore. They are for measuring only: a level played this way is not the game.
class_name BenchTrials

## id, and the words the report gives it. "as_is" is the level as the game draws it, which the rest are held against.
const ALL := [
	["as_is", "As it is"],
	["shadows_full", "Shadows on Full (every shadow, as before 2 Dec)"],
	["shadows_low", "Shadows on Low"],
	["no_shadows", "No shadows at all"],
	["half_shadows", "Half the shadow-casting lights left out"],
	["slots_small", "Shadow store of 256 places, half the detail (8192 atlas, 512 px each)"],
	["slots_big", "Shadow store of 256 places, today's detail (16384 atlas, 1024 px each)"],
	["things_no_shadows", "Furniture and things cast no shadows (walls, floors, monsters still do)"],
	["plain", "One plain material on everything"],
	["half_res", "3D drawn at half resolution"],
	["no_effects", "No ambient occlusion, volumetric fog, glow or anti-aliasing"],
	["frozen", "Monsters frozen (no thinking, no moving)"],
	["no_culling", "Nothing culled (every thing drawn at any distance, and behind walls: as before 10 Dec)"],
	["every_tick", "Every monster thinks every tick, far or near (as before 11 Dec)"],
]


## A level's first run in the diagnose run is played and not counted: the first time a level is drawn costs more than
## the next (the graphics card's pipelines for its materials are still being made), which made every change look better
## than the level as it is, measured first. Eric's third diagnose run showed it: in the Depot, half a dozen changes that
## change nothing there came out alike, 18% better than "as it is".
const PRIME := "prime"


## Whether a change found nothing to act on in this level, so that measuring it would only measure the level as it is
## again: lights to unshadow where no light casts a shadow (the Carbon House as it starts: its lamps cast none). The
## diagnose run leaves such a change out of that level and says why (`idle_why`).
static func idle(id: String, facts: Dictionary) -> bool:
	match id:
		"no_shadows", "half_shadows":
			return int(facts.get("lights", 0)) == 0
	return false


static func idle_why(id: String) -> String:
	match id:
		"no_shadows", "half_shadows":
			return "not tried: no light here casts a shadow"
	return "not tried: nothing here for it to change"


static func words(id: String) -> String:
	if id == PRIME:
		return "Warming the level up (not counted)"
	for t in ALL:
		if t[0] == id:
			return t[1]
	return id


## What the window draws with now, to be put back after a trial that changes it: its 3D scale, anti-aliasing, and its
## shadow atlas (the store every light's shadow is kept in: its size, and how many places each quarter is cut into);
## and whether every monster thinks every tick (Debug.think_always), which "every_tick" turns on for its run.
static func window(vp: Viewport) -> Dictionary:
	var cuts: Array = []
	for q in 4:
		cuts.append(vp.get_positional_shadow_atlas_quadrant_subdiv(q))
	return {"scale": vp.scaling_3d_scale, "msaa": vp.msaa_3d, "atlas": vp.positional_shadow_atlas_size, "cuts": cuts,
		"think_always": Debug.think_always}


static func restore(vp: Viewport, was: Dictionary) -> void:
	vp.scaling_3d_scale = was["scale"]
	vp.msaa_3d = was["msaa"]
	vp.positional_shadow_atlas_size = was["atlas"]
	for q in 4:
		vp.set_positional_shadow_atlas_quadrant_subdiv(q, was["cuts"][q])
	Debug.think_always = was.get("think_always", false)


## A bigger shadow store: each quarter of the atlas cut into 64 places (256 in all, against the game's 16 a quarter, 64),
## so that a level with more shadow-casting lights than places need not throw shadows out and draw them again as the
## view turns. At the same atlas size each place has half the detail; at twice the size, the same.
static func _slots(vp: Viewport, size: int) -> Dictionary:
	vp.positional_shadow_atlas_size = size
	for q in 4:
		vp.set_positional_shadow_atlas_quadrant_subdiv(q, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_64)
	return {"slots": 256, "atlas": vp.positional_shadow_atlas_size}


## Lay a trial over the level; what it changed, counted (the test checks each did something).
static func apply(id: String, level: Level, vp: Viewport) -> Dictionary:
	match id:
		"shadows_full", "shadows_low":
			level.shadows.force(id.trim_prefix("shadows_"))
			return {"tier": level.shadows.tier}
		"no_shadows", "half_shadows":
			return {"lights": _shadows(level, id == "half_shadows")}
		"slots_small", "slots_big":
			return _slots(vp, 16384 if id == "slots_big" else 8192)
		"things_no_shadows":
			return {"things": _things_dark(level)}
		"plain":
			return {"plain": _plain(level)}
		"half_res":
			vp.scaling_3d_scale = 0.5
			return {"scale": 0.5}
		"no_effects":
			var env := PerfFacts.environment_of(level)
			if env != null:
				env.ssao_enabled = false
				env.volumetric_fog_enabled = false
				env.glow_enabled = false
			vp.msaa_3d = Viewport.MSAA_DISABLED
			return {"effects": 1 if env != null else 0}
		"no_culling":
			var before := level.culling.limited()
			level.culling.force("all")
			return {"limited": before, "after": level.culling.limited(), "occluders": level.culling.occluding()}
		"every_tick":
			Debug.think_always = true
			return {"monsters": level.actors.filter(func(x): return is_instance_valid(x) and not x.dead).size()}
		"frozen":
			var n := 0
			for a in level.actors:
				if is_instance_valid(a) and a.process_mode != Node.PROCESS_MODE_DISABLED:
					a.process_mode = Node.PROCESS_MODE_DISABLED
					n += 1
			return {"frozen": n}
	return {}


## Every light's shadow off, or every other one of those the level made to cast one (in the order they were made).
## The level's own choosing (LevelShadows) is told to leave them out, so it does not turn them back on.
static func _shadows(level: Level, half: bool) -> int:
	var out: Array = []
	for i in level.shadows.lights.size():
		if not half or i % 2 == 0:
			out.append(level.shadows.lights[i])
	level.shadows.exclude(out)
	var n := out.size()
	if not half:                                  # and any other light's (the player's lamp)
		for l in level.find_children("*", "Light3D", true, false):
			if (l as Light3D).shadow_enabled:
				(l as Light3D).shadow_enabled = false
				n += 1
	return n


## Everything drawn but the shell (walls, floors, ceilings: the MultiMeshes) and the monsters stops casting shadows.
static func _things_dark(level: Level) -> int:
	var n := 0
	for g in level.find_children("*", "GeometryInstance3D", true, false):
		if g is MultiMeshInstance3D or _in_actor(level, g):
			continue
		var gi := g as GeometryInstance3D
		if gi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n += 1
	return n


static func _in_actor(level: Level, n: Node) -> bool:
	for a in level.actors:
		if is_instance_valid(a) and (a as Node).is_ancestor_of(n):
			return true
	return false


## One grey material over every surface of everything drawn, the wear's overlay taken off: what the kits' shaders
## cost, held against the same shapes drawn the plainest way.
static func _plain(level: Level) -> int:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.55, 0.55, 0.55)
	m.roughness = 0.8
	var n := 0
	for g in level.find_children("*", "GeometryInstance3D", true, false):
		var gi := g as GeometryInstance3D
		if gi.material_override != m:
			gi.material_override = m
			gi.material_overlay = null
			n += 1
	return n
