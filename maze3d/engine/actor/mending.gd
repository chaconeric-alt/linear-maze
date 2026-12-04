extends Node
## ActorMending - how a thing keeps going (SPEC.md 3.3; the Carbon House, 4 Dec):
##   "regen": {"rate": 12, "after": 3, "stop": 10, "by": ["fire", "explosive"]}: once nothing has hurt it for "after"
##     seconds it mends "rate" health a second, up to its most; a hurt of a kind in "by" stops that for "stop" seconds
##     (a Snorg: a barrel's blast is worth more against it than its damage says).
##   "rises": {"after": 3, "health": 0.5, "unless": ["fire", "explosive"], "times": 1}: the blow that would kill it
##     drops it instead, unless that blow was of a kind in "unless"; it lies "after" seconds and gets up with "health"
##     of its most, "times" times. Hurt again while it lies there, it dies for good (an Alpha Soldier).
class_name ActorMending

const GET_UP := 0.9               # seconds of its startle (or hurt) clip as it gets up, doing nothing else

var a: Actor
var unhurt := 0.0                 # seconds since anything last hurt it
var stopped := 0.0                # seconds before it may mend again
var down := false                 # lying there after a blow that would have killed it
var rises_left := 0
var _down_t := 0.0


func setup(actor: Actor) -> void:
	a = actor
	rises_left = int(a.d.get("rises", {}).get("times", 1)) if a.d.get("rises") is Dictionary else 0


## Hurt: the clock starts again, and a hurt of the kinds that stop mending stops it.
func hurt(info: Dictionary) -> void:
	unhurt = 0.0
	var rg: Variant = a.d.get("regen")
	if rg is Dictionary and _of(str(info.get("type", "")), rg.get("by", [])):
		stopped = float(rg.get("stop", 10.0))


## The blow that would kill it: does it go down instead? (ActorCore._die asks.)
func rise(info: Dictionary) -> bool:
	var r: Variant = a.d.get("rises")
	if down or rises_left <= 0 or not r is Dictionary or _of(str(info.get("type", "")), r.get("unless", [])):
		return false
	rises_left -= 1
	down = true
	_down_t = float(r.get("after", 3.0))
	a.hp = 1.0                                       # one more blow while it lies there and it is dead
	if a.attacks:
		a.attacks.drop_attack()
	a.stun = _down_t + GET_UP
	a.play("die")
	return true


func _physics_process(dt: float) -> void:
	if a.dead:
		return
	if down:
		_down_t -= dt
		a.stun = maxf(a.stun, GET_UP if _down_t <= 0.0 else _down_t + GET_UP)
		if _down_t <= 0.0:
			down = false
			a.hp = a.max_hp * float(a.d.get("rises", {}).get("health", 0.5))
			a.stun = GET_UP
			if not a.play("startle"):
				a.play("hurt")
		return
	var rg: Variant = a.d.get("regen")
	if not rg is Dictionary:
		return
	unhurt += dt
	stopped -= dt
	if stopped <= 0.0 and unhurt >= float(rg.get("after", 3.0)) and a.hp < a.max_hp:
		a.hp = minf(a.max_hp, a.hp + float(rg.get("rate", 10.0)) * dt)


## Is a hurt of this kind one of those (by their types: "blast" is explosive)?
static func _of(kind: String, kinds: Variant) -> bool:
	var c := DamageTypes.canon(kind)
	for k in (kinds if kinds is Array else [kinds]):
		if DamageTypes.canon(str(k)) == c:
			return true
	return false
