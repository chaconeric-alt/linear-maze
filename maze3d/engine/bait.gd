extends Node
## Bait - a thrown bait lying where it landed (an item's "bait", E11 of the Robotorium's program spec: the cookies):
## {"for": the kinds of monster it lures (actor ids), "reach": metres it is smelled from (15), "secs": seconds it lasts
## once one is feeding on it (8)}. As it lands every monster of those kinds within reach, on its own floor, alive and
## not off duty, drops what it was doing and goes to it (ActorLure: off a wall or ceiling too); there they feed, and
## take no notice of the player, until it is eaten or they are hurt. Eaten, it is gone. A child of the bait's Pickup,
## which the player can still take back. SPEC.md 5.17.
class_name Bait

var level: Level
var cfg: Dictionary = {}
var left := 0.0                    # seconds of it left once something feeds on it
var feeding := false


static func lure(lv: Level, pickup: Node3D, b: Dictionary) -> Bait:
	var bt := Bait.new()
	bt.name = "Bait"
	bt.level = lv
	bt.cfg = b
	bt.left = float(b.get("secs", 8.0))
	pickup.add_child(bt)
	var kinds: Array = b.get("for", [])
	var reach := float(b.get("reach", 15.0))
	var n := 0
	for a in lv.actors:
		if not is_instance_valid(a) or a.dead or a.off_duty or not kinds.has(str(a.e.get("actor", ""))):
			continue
		if a.global_position.distance_to(pickup.global_position) <= reach and lv.floor_of(a.global_position) == lv.floor_of(pickup.global_position):
			a.lure(bt)
			n += 1
	Events.emit("bait.landed", {"key": lv.key_of(pickup), "lured": n})
	return bt


## Where it lies.
func spot() -> Vector3:
	return (get_parent() as Node3D).global_position


## One of them is at it: it starts to go.
func fed(dt: float) -> void:
	feeding = true
	left -= dt


func _physics_process(_dt: float) -> void:
	if feeding and left <= 0.0:
		Events.emit("bait.eaten", {"key": level.key_of(get_parent())})
		get_parent().queue_free()
	feeding = false                                 # (said again each frame by whatever is feeding on it)
