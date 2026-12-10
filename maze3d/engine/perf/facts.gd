extends RefCounted
## PerfFacts - what a performance number was measured on: the computer (processor, memory, graphics card and its
## driver), the way Godot is drawing (the renderer actually running, which on an older card may be the simpler
## Compatibility one rather than the Forward+ the project asks for), and the settings that cost the most (window size,
## anti-aliasing, ambient occlusion, volumetric fog, shadows). Read by the readout (F4) and written at the top of
## every benchmark report, so two reports can be told apart. Never instanced: everything is static.
class_name PerfFacts


## The renderer in a few words: "Forward+ (vulkan)", "Compatibility (opengl3)".
static func renderer() -> String:
	var m := RenderingServer.get_current_rendering_method()
	var names := {"forward_plus": "Forward+", "mobile": "Mobile", "gl_compatibility": "Compatibility"}
	return "%s (%s)" % [names.get(m, m), RenderingServer.get_current_rendering_driver_name()]


## The graphics card, its maker and the version of the API it is driven through, as the driver reports them.
static func card() -> String:
	var n := RenderingServer.get_video_adapter_name()
	if n == "":
		return "none (headless)"
	return "%s (%s) · %s" % [n, RenderingServer.get_video_adapter_vendor(), RenderingServer.get_video_adapter_api_version()]


## The lines that head a report: Godot and the system, the processor and memory, the card, and how it is drawing.
static func machine() -> PackedStringArray:
	var mem: Dictionary = OS.get_memory_info()
	var ram := "%.1f GB RAM" % (float(mem.get("physical", 0)) / 1073741824.0) if mem.get("physical", 0) > 0 else "RAM unknown"
	return PackedStringArray([
		"Godot %s · %s %s" % [Engine.get_version_info().get("string", "?"), OS.get_name(), OS.get_version_alias()],
		"Processor: %s (%d threads) · %s" % [OS.get_processor_name(), OS.get_processor_count(), ram],
		"Graphics card: %s" % card(),
		"Renderer: %s" % renderer(),
	])


## How the picture is being made, for a viewport: its size and scale, anti-aliasing, and the costly screen effects
## of the level's environment (env, if there is a level), with the refresh rate of the screen and whether vsync is on.
static func settings(vp: Viewport, env: Environment) -> String:
	var size := vp.get_visible_rect().size
	var parts: Array = ["%dx%d" % [size.x, size.y]]
	if DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]:
		parts.append("full screen")
	parts.append("3D at %d%%" % roundi(vp.scaling_3d_scale * 100.0))
	parts.append("MSAA %s" % ["off", "2x", "4x", "8x"][clampi(vp.msaa_3d, 0, 3)])
	if env != null:
		parts.append("ambient occlusion %s" % ("on" if env.ssao_enabled else "off"))
		parts.append("volumetric fog %s" % ("on" if env.volumetric_fog_enabled else "off"))
		parts.append("glow %s" % ("on" if env.glow_enabled else "off"))
	parts.append("shadows %s" % Game.shadows)
	parts.append("draw distance %s" % Game.culling)
	parts.append("shadow atlas %d" % int(ProjectSettings.get_setting("rendering/lights_and_shadows/positional_shadow/atlas_size", 4096)))
	var hz := DisplayServer.screen_get_refresh_rate()
	parts.append("screen %d Hz" % roundi(hz) if hz >= 1.0 else "screen refresh unknown")
	parts.append("vsync %s" % ("off" if DisplayServer.window_get_vsync_mode() == DisplayServer.VSYNC_DISABLED else "on"))
	return " · ".join(parts)


## The level's environment, if one is being drawn (the WorldEnvironment the level made), else null.
static func environment_of(level: Node) -> Environment:
	if level == null:
		return null
	for n in level.get_children():
		if n is WorldEnvironment:
			return (n as WorldEnvironment).environment
	return null
