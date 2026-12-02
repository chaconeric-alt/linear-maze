extends Node
## LevelShadows - how much shadow work a level asks of the computer, by the player's Shadows setting (Game.shadows).
## Eric's diagnose run (2 Dec) found shadows nearly all of a busy frame's work. Every ceiling light casts omni shadows
## out to 22 m (fading to 32), and Godot draws a light's shadow again whenever anything that casts a shadow moves within
## its reach: so every walking monster, and every spinning pickup, had a dozen lights at a time drawing their shadows
## again, every frame, most of them far from the player.
##
## The lights' shadows are also what keeps a room's light in the room (a light without one shines through walls), so
## no setting touches them: "balanced" (as designed) takes away the moving casters instead. A monster casts a shadow
## only while it is within `monsters` metres of the camera (where its shadow is seen, and the lights it stirs are the
## ones near the player), and pickups and props that never stop turning cast none. "full" is the game as it was. "low",
## for a slow computer, brings the monsters' reach closer and has small things cast none. Ending lights' shadows sooner
## and the cheaper dual-paraboloid shadow (two renders, not six) were both tried for "low": with each, screenshots
## showed lights in the next room shining bright patches through the walls (the paraboloid most likely bends a big flat
## wall of two triangles, and light gets past it). It chooses again every EVERY seconds, from wherever the camera is; a monster already casting counts a
## little nearer (STICK), so one at the edge does not flicker.
class_name LevelShadows

const EVERY := 0.2               # seconds between choosings
const STICK := 1.0               # metres a monster already casting counts nearer by
const SMALL := 0.9               # on "low", a thing no longer than this (metres, its longest side) casts no shadow
## per setting: how near the camera a monster casts (metres; 0: anywhere); whether pickups and restless props cast;
## whether small things cast
const TIERS := {
	"full": {"monsters": 0.0, "restless": true, "small": true},
	"balanced": {"monsters": 12.0, "restless": false, "small": true},
	"low": {"monsters": 6.0, "restless": false, "small": false},
}

var level: Level
var lights: Array = []           # the lights the level made to cast shadows (kept so; exclude can leave some out)
var tier := ""
var _out: Dictionary = {}        # lights never to cast (the diagnose run's changes: exclude)
var _forced := ""                # a setting held whatever the player's (the diagnose run's: force)
var _wait := 0.0


func setup(lv: Level) -> void:
	level = lv
	name = "LevelShadows"
	for l in lv.find_children("*", "Light3D", true, false):
		if (l as Light3D).shadow_enabled:
			lights.append(l)
	lv.child_entered_tree.connect(func(n: Node) -> void: _settle.call_deferred(n))
	apply(Game.shadows)


## Take up a setting: the things that cast, then the choice from the camera.
func apply(t: String) -> void:
	tier = t if TIERS.has(t) else "balanced"
	for n in level.get_children():
		_settle(n)
	update(_eye())


func _process(dt: float) -> void:
	var want: String = _forced if _forced != "" else Game.shadows
	if want != tier:
		apply(want)
	_wait -= dt
	if _wait > 0.0:
		return
	_wait = EVERY
	update(_eye())


## Choose, seen from `at`, which monsters cast (and keep the lights left out by exclude dark).
func update(at: Vector3) -> void:
	var s: Dictionary = TIERS[tier]
	for l in lights:
		# only when it changes: Godot takes any setting of a light's shadow, even to what it was, as a new light, and
		# draws its shadow again (setting all of them five times a second, as this did at first, cost a hitch each time)
		if is_instance_valid(l) and (l as Light3D).shadow_enabled == _out.has(l):
			(l as Light3D).shadow_enabled = not _out.has(l)
	for a in level.actors:
		if not is_instance_valid(a):
			continue
		var was: bool = a.get_meta("casting", true)
		var reach: float = s["monsters"] + (STICK if was else 0.0)
		var now: bool = s["monsters"] == 0.0 or (a as Node3D).global_position.distance_to(at) <= reach
		if now != was or not a.has_meta("casting"):
			a.set_meta("casting", now)
			_cast(a, now)


## The lights casting now, and the monsters.
func casting() -> Array:
	return lights.filter(func(l): return is_instance_valid(l) and (l as Light3D).shadow_enabled)


func monsters_casting() -> Array:
	return level.actors.filter(func(a): return is_instance_valid(a) and a.get_meta("casting", true))


## Hold a setting whatever the player's is ("" lets the player's rule again): the diagnose run's "full" and "low".
func force(t: String) -> void:
	_forced = t
	apply(t if t != "" else Game.shadows)


## Lights that are never to cast, whatever the setting (the diagnose run's "no shadows" and "half"); [] for none.
func exclude(these: Array) -> void:
	_out.clear()
	for l in these:
		_out[l] = true
	update(_eye())


func _eye() -> Vector3:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	return cam.global_position if cam != null else Vector3.ZERO


## A thing at the level's top: a pickup or a prop that never stops turning casts no shadow off "full", nor a small thing
## on "low"; otherwise as it was made to. (Monsters are chosen in update.)
func _settle(n: Node) -> void:
	if not is_instance_valid(n) or not (n is Pickup or n is Prop):
		return
	var s: Dictionary = TIERS[tier]
	var restless: bool = n is Pickup or (n as Prop).moves()
	_cast(n, (s["restless"] or not restless) and (s["small"] or longest(n) >= SMALL))


## Every mesh of a thing casts as it was made to, or not at all (what it was made with kept on it the first time).
static func _cast(n: Node, on: bool) -> void:
	for g in n.find_children("*", "GeometryInstance3D", true, false):
		if not g.has_meta("casts"):
			g.set_meta("casts", (g as GeometryInstance3D).cast_shadow)
		(g as GeometryInstance3D).cast_shadow = g.get_meta("casts") if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The longest side of what a thing draws, in metres.
static func longest(n: Node) -> float:
	var box := AABB()
	var first := true
	for g in n.find_children("*", "GeometryInstance3D", true, false):
		var b: AABB = (g as GeometryInstance3D).global_transform * (g as GeometryInstance3D).get_aabb()
		box = b if first else box.merge(b)
		first = false
	return maxf(box.size.x, maxf(box.size.y, box.size.z))
