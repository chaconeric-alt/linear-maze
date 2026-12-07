extends RefCounted
## ActorParts - which components an actor gets, as it is set up: each only if its def (or its entry) asks for it (Looks
## for any of its keys). The order is the order they were made in before the split, so the random choices they make (a
## face's first line, a tail's sway) come out the same. Moved out of ActorCore (6 Dec) to keep it in its budget.
class_name ActorParts


static func add_all(a: ActorCore) -> void:
	a.senses = a.add_part(ActorSenses.new())
	a.aware = a.add_part(ActorAware.new())
	a.move = a.add_part(ActorLocomotion.new())
	if a.d.has("aim"):
		a.aim = a.add_part(ActorAimRig.new())
	if ActorLooks.wanted(a.d):
		a.looks = a.add_part(ActorLooks.new())
	if a.d.has("climb"):
		a.climb = a.add_part(ActorClimb.new())
	if a.d.has("attacks") or a.d.has("touch"):
		a.attacks = a.add_part(ActorAttacks.new())
	if a.d.has("lounge"):
		a.lounge = a.add_part(ActorLounge.new())
	if a.d.get("fly", false) or a.d.has("climb"):
		a.wary = a.add_part(ActorWary.new())
	if ActorFoes.wanted(a):
		a.foes = a.add_part(ActorFoes.new())
	if a.e.has("patrol"):
		a.patrol = a.add_part(ActorPatrol.new())
	if ActorWounds.wanted(a.d):
		a.wounds = a.add_part(ActorWounds.new())
	if ActorMoves.wanted(a.d):
		a.moves = a.add_part(ActorMoves.new())
	if a.d.has("makes") or a.d.get("seals_doors", false):
		a.brood = a.add_part(ActorBrood.new())
	if a.d.has("cloak"):
		a.cloak = a.add_part(ActorCloak.new())
	if a.e.has("hail"):
		a.hail = a.add_part(ActorHail.new())
	if a.d.has("regen") or a.d.has("rises"):
		a.mending = a.add_part(ActorMending.new())
	if a.d.get("steals") is Dictionary:
		a.steal = a.add_part(ActorSteal.new())
	if a.d.get("aloof") is Dictionary:
		a.aloof = a.add_part(ActorAloof.new())
