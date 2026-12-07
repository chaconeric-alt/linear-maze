extends Node
## SignCount - a sign whose number climbs (a sign's "count", E16 of the Robotorium's program spec: Security Control's
## footfall screen). Its words carry "{count}"; the number is "from", plus "per_day" for every day the world has seen
## (so it is higher on every later visit), plus "per_sec" for every second the sign has been watched this visit. It
## is redrawn once a second while the player can see it (in front of them, within "reach" metres, nothing between);
## unwatched, it stands still. LevelSigns adds it to a sign that has a count. SPEC.md 4.8.
class_name SignCount

const EVERY := 1.0                 # seconds between redraws

var level: Node3D
var label: Label3D
var words := ""                    # the sign's words, "{count}" still in them
var cfg: Dictionary = {}
var watched := 0.0                 # seconds the player has watched it this visit
var _t := 0.0


## Its number now.
func value() -> int:
	var per_sec := float(cfg.get("per_sec", 1.0))
	var per_day := float(cfg.get("per_day", per_sec * 28800.0))      # (a mall's day: eight hours of feet)
	return int(cfg.get("from", 0)) + int(per_day * State.day() + per_sec * floorf(watched))


## Its words with the number put in, thousands marked: "41,227,918".
func text() -> String:
	return words.replace("{count}", SignCount.grouped(value()))


static func grouped(n: int) -> String:
	var s := str(absi(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + out


func _process(dt: float) -> void:
	_t += dt
	if _t < EVERY:
		return
	_t -= EVERY
	if _seen():
		watched += EVERY
		label.text = text()


## Can the player see it now: in front of them, near enough, and nothing in the way?
func _seen() -> bool:
	var pl: Node3D = Game.player
	if pl == null or not is_instance_valid(pl) or not label.is_inside_tree():
		return false
	var cam: Node3D = pl.get("cam") if pl.get("cam") is Node3D else pl
	var to := label.global_position - cam.global_position
	if to.length() > float(cfg.get("reach", 20.0)):
		return false
	if (-cam.global_transform.basis.z).dot(to.normalized()) < 0.3:
		return false
	return level.los(cam.global_position, label.global_position - to.normalized() * 0.3)
