extends Node
## PropFuse - a prop that may go off on its own (its entry's "unstable": {"near": 3, "chance": 0.08, "fuse": 1.5};
## the Carbon House's fizzing fuel drums, 4 Dec; SPEC 4.5): every second the player is within "near" metres of it, a
## "chance" that it starts to hiss; "fuse" seconds later it breaks as if shot to nothing, so a prop with "explode" goes
## up. Shot first, it goes at once, as any prop with "hp". Its rolls are the level's "unstable" stream.
class_name PropFuse

var p: Prop
var _roll := 1.0                  # seconds to the next roll
var _fuse := -1.0                 # seconds left once it has started to hiss; -1 while it only fizzes


func setup(prop: Prop) -> void:
	p = prop
	_roll = 1.0


## Hissing: it will go off.
func lit() -> bool:
	return _fuse >= 0.0


func _process(dt: float) -> void:
	if p.hp <= 0.0 or not is_instance_valid(Game.player):
		return
	var u: Dictionary = p.e["unstable"] if p.e["unstable"] is Dictionary else {}
	if _fuse >= 0.0:
		_fuse -= dt
		if randf() < dt * 12.0:
			Fx.sparks(p.level, p.global_position + Vector3(0, 1.0, 0), Color(1.0, 0.7, 0.3), 3, 2.5, 0.25, 0.03)
		if _fuse < 0.0:
			p.hurt(p.hp + 1.0, {"type": "fire"})
		return
	_roll -= dt
	if _roll > 0.0:
		return
	_roll = 1.0
	if Game.player.global_position.distance_to(p.global_position) > float(u.get("near", 3.0)):
		return
	if p.level.dice("unstable").randf() < float(u.get("chance", 0.08)):
		_fuse = float(u.get("fuse", 1.5))
		LM.sound("hiss", p.global_position)
		Game.say(str(u.get("say", "")), "warn") if str(u.get("say", "")) != "" else null
