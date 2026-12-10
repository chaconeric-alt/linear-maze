extends RefCounted
## LevelStages - how a Level is made from its data, stage by stage: the data read, the shell, collision and the
## walking graph, the things (in chunks), and what comes after them (water, environment, triggers, memory, shadows,
## the bunker). all() runs them one after another, at once, as Level.build always did (the tests, the benchmark, the
## title screen); staged() lets a frame go by between them and between every CHUNK things, so a travel show
## (TravelShow) keeps moving while the next level is made (Eric, 6 Dec: "movement between maps should show some kind of
## animation with loading behind it"). Either way the same steps run in the same order, so the level is the same.
## Moved out of level.gd (6 Dec), which keeps build() and build_staged().
class_name LevelStages

const CHUNK := 40                # things made between two frames, built in stages


## Every stage at once.
static func all(lv: Level, level_data: Dictionary, memory: Dictionary) -> void:
	LevelStages.data(lv, level_data)
	LevelStages.shell(lv)
	LevelStages.bodies(lv)
	LevelStages.before_things(lv, memory)
	lv.spawner.build_things()
	LevelStages.after(lv, memory)


## Every stage, a frame between them.
static func staged(lv: Level, level_data: Dictionary, memory: Dictionary) -> void:
	var tree := lv.get_tree()
	LevelStages.data(lv, level_data)
	await tree.process_frame
	LevelStages.shell(lv)
	await tree.process_frame
	LevelStages.bodies(lv)
	await tree.process_frame
	LevelStages.before_things(lv, memory)
	var steps: Array = lv.spawner.plan()
	for i in range(0, steps.size(), CHUNK):
		lv.spawner.build_steps(steps.slice(i, i + CHUNK))
		await tree.process_frame
	LevelStages.after(lv, memory)
	await tree.process_frame


## The data read into cells, and the place's effects registered.
static func data(lv: Level, level_data: Dictionary) -> void:
	var ld := LevelData.new(level_data)
	lv.ld = ld
	lv.data = ld.data
	lv.kit = ld.kit
	lv.kit_id = ld.kit_id
	lv.C = ld.C
	lv.H = ld.H
	lv.place_effects = LevelEffects.new(lv)
	lv.place_effects.register(Game.effects)
	ld.parse()
	lv.w = ld.w
	lv.h = ld.h
	lv.cells = ld.cells
	lv.floors = ld.floors
	lv.f_min = ld.f_min
	lv.f_max = ld.f_max
	lv.rooms = ld.rooms
	lv.tags = ld.tags


## Lights, the walls, floors and ceilings, the ways home, the trim.
static func shell(lv: Level) -> void:
	var ld := lv.ld
	lv.lights = LevelLights.new(lv, ld)
	lv.lights_by_room = lv.lights.by_room
	lv.builder = LevelBuilder.new(lv, ld, lv.lights)
	lv.tiles_at = lv.builder.tiles_at
	lv.builder.make_bodies()
	lv.perception = LevelPerception.new(lv)
	lv.systems = LevelSystems.new(lv)
	ld.hung = LevelHung.find(ld)
	var homes := LevelWayHome.find(ld)
	for on in homes:
		for k in on:
			lv.way_home[k] = true
	lv.way_marks = LevelWayHome.mark(lv, homes)
	lv.builder.build_shell()
	var trim := Node3D.new()                       # rooms' coloured bands (a room's "trim": LevelTrim)
	trim.name = "Trim"
	lv.add_child(trim)
	LevelTrim.new(ld).build(trim)


## What stops bodies, and the walking graph.
static func bodies(lv: Level) -> void:
	lv.builder.build_collision()
	lv.nav_graph = lv.builder.build_nav()
	lv.nav = lv.nav_graph.astar


## The spawner, the memory's catching up (Restock), the wear.
static func before_things(lv: Level, memory: Dictionary) -> void:
	lv.spawner = Spawner.new(lv, lv.ld)
	lv.restocked = LevelMemory.prepare(lv, memory)
	lv.wear = LevelWear.new(lv, lv.ld)


## Wear laid on, water, the environment, triggers, what is remembered, shadows, culling, the bunker's workings.
static func after(lv: Level, memory: Dictionary) -> void:
	lv.wear.apply()                                # (before the water: it is not worn)
	lv.builder.build_fluid()
	lv.builder.build_environment()
	var ldb := LightingDebug.new()
	ldb.name = "LightingDebug"
	ldb.setup(lv.builder.env, lv.lights)
	lv.add_child(ldb)
	lv.triggers = Triggers.new(lv, lv.ld)
	lv.explored = lv.triggers.explored
	LevelMemory.lay(lv, memory)
	lv.shadows = LevelShadows.new()                # last: it chooses among the lights and things made above
	lv.add_child(lv.shadows)
	lv.shadows.setup(lv)
	lv.culling = LevelCulling.new()                # ... and what is not drawn, of the same
	lv.add_child(lv.culling)
	lv.culling.setup(lv)
	Game.flag_set.connect(lv.on_flag)
	if lv.data.get("home", false):
		lv.home = Home.new()
		lv.home.name = "Home"
		lv.add_child(lv.home)
		lv.home.setup(lv)
