extends Node
## LevelCulling - what a level does not draw, by the player's Draw distance setting (Game.culling): Concourse A's area
## spec, engine need 1 (a 112 m hall, and about a thousand things in the level; Eric plays on an old computer; 10 Dec,
## "Go ahead and do the culling"). Two ways, both left to the renderer, so they cost no script time a frame:
##
##   Draw distance. Every thing (a prop, a pickup, a monster, a door, a station, a trap, a sign, a target) is drawn only
##   within a distance of the camera, set on each of its meshes (`visibility_range_end`, with a margin so it does not
##   flicker at the edge): a monster within `actors` metres; anything else within `per_metre` metres for each metre of
##   its longest side, so a thing is drawn while it is big enough on the screen to matter (a 1.2 m crate to 30 m, a
##   2.4 m shelf run to 60 m: the spec's numbers), never nearer than `least` (a pickup never nearer than `pickups`), and
##   a thing that would be drawn beyond `most` always. The small lights things carry (a pickup's glow, a door's lamp, a
##   trap's) fade out short of that distance; the room lights already fade at 38 to 48 m (LevelLights).
##
##   Occlusion. The level's shell is made into occluders (LevelOccluders): what is wholly behind a wall, a floor or a
##   slab is not drawn, things and chunks of the shell alike.
##
## The game's "culling" (game.json) gives the numbers; a level's own "culling" may change any of them. The setting
## scales the distances: Near 0.7, Normal 1, Far 1.6; All draws everything, as before 10 Dec (no distances, the
## occluders off). It is laid on every thing as it comes into the level (made in play too), and again when the setting
## changes; a thing's size is measured once.
class_name LevelCulling

const DEFAULTS := {"per_metre": 25.0, "least": 20.0, "most": 150.0, "pickups": 30.0, "actors": 90.0, "margin": 2.0,
	"occlusion": true}
const SCALE := {"near": 0.7, "normal": 1.0, "far": 1.6, "all": 0.0}
const FADE := 6.0                # metres over which a thing's own light fades out, ending where the thing stops being drawn

var level: Level
var spec: Dictionary = {}        # the numbers: DEFAULTS, the game's "culling", the level's "culling", in that order
var occluders: OccluderInstance3D
var setting := ""
var _forced := ""                # a setting held whatever the player's (the diagnose run's "Nothing culled")


func setup(lv: Level) -> void:
	level = lv
	name = "LevelCulling"
	spec = DEFAULTS.duplicate()
	spec.merge(LM.game.get("culling", {}), true)
	spec.merge(lv.data.get("culling", {}), true)
	occluders = LevelOccluders.build(lv.ld) if spec["occlusion"] else null
	if occluders != null:
		lv.add_child(occluders)
	lv.child_entered_tree.connect(func(n: Node) -> void: _settle.call_deferred(n))
	lv.get_tree().node_added.connect(_added)        # a mesh or light a thing grows later (a monster's floating words)
	apply(Game.culling)


func _process(_dt: float) -> void:
	var want: String = _forced if _forced != "" else Game.culling
	if want != setting:
		apply(want)


## Take up a setting: every thing's distance, and the occluders on or off.
func apply(s: String) -> void:
	setting = s if SCALE.has(s) else "normal"
	if occluders != null:
		occluders.visible = setting != "all"
	for n in level.get_children():
		_settle(n)


## Hold a setting whatever the player's is ("" lets the player's rule again).
func force(s: String) -> void:
	_forced = s
	apply(s if s != "" else Game.culling)


## How many things are drawn only within a distance now.
func limited() -> int:
	var n := 0
	for t in level.get_children():
		if LevelCulling.culled(t) and LevelCulling.drawn_to(t) > 0.0:
			n += 1
	return n


## Whether the shell's occluders are hiding what is behind them now.
func occluding() -> bool:
	return occluders != null and occluders.visible


## How far off a thing is drawn now: the distance set on its first mesh (0: at any distance, or it has no mesh).
static func drawn_to(t: Node) -> float:
	var g := t.find_children("*", "GeometryInstance3D", true, false)
	return (g[0] as GeometryInstance3D).visibility_range_end if not g.is_empty() else 0.0


## How far away the camera may be and a thing still be drawn, on this setting (0: at any distance).
func reach(n: Node) -> float:
	var k: float = SCALE[setting]
	if k == 0.0:
		return 0.0
	if n is Actor:
		return float(spec["actors"]) * k
	var r := maxf(float(spec["least"]), LevelCulling.size_of(n) * float(spec["per_metre"]))
	if n is Pickup:
		r = maxf(r, float(spec["pickups"]))
	if r > float(spec["most"]):
		return 0.0
	return r * k


## Is this one of the things culled by distance? (Not the shell, the lights, the player, nor what flies or flashes.)
static func culled(n: Node) -> bool:
	return n is Prop or n is Pickup or n is Actor or n is Door or n is Station or n is Trap or n is SignBoard or n is Target


## Its longest side in metres, measured the first time it is asked (LevelShadows.longest) and kept on it.
static func size_of(n: Node) -> float:
	if not n.has_meta("cull_size"):
		n.set_meta("cull_size", LevelShadows.longest(n))
	return float(n.get_meta("cull_size"))


func _settle(n: Node) -> void:
	if not is_instance_valid(n) or not LevelCulling.culled(n):
		return
	var r := reach(n)
	n.set_meta("culled", true)
	for g in n.find_children("*", "GeometryInstance3D", true, false):
		_lay(g, r)
	for l in n.find_children("*", "Light3D", true, false):
		_lay(l, r)


## A mesh drawn to the distance r (0: any), or a thing's own light fading out short of it.
func _lay(g: Node, r: float) -> void:
	if g is GeometryInstance3D:
		var gi := g as GeometryInstance3D
		gi.visibility_range_end = r
		gi.visibility_range_end_margin = float(spec["margin"]) if r > 0.0 else 0.0
		gi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	elif g is Light3D and not g.has_meta("base"):     # (a light LevelLights made fades on its own)
		var li := g as Light3D
		li.distance_fade_enabled = r > 0.0
		if r > 0.0:
			li.distance_fade_begin = maxf(1.0, r - FADE)
			li.distance_fade_length = minf(FADE, r)


## A node come into the tree anywhere: if it is a mesh or a light inside one of the level's things already settled (one
## still being made is settled whole, and measured, once it is), the thing's distance.
func _added(n: Node) -> void:
	if not (n is GeometryInstance3D or n is Light3D) or level == null:
		return
	var t := n.get_parent()
	while t != null and t.get_parent() != level:
		t = t.get_parent()
	if t != null and t != n and t.has_meta("culled"):
		_lay(n, reach(t))
