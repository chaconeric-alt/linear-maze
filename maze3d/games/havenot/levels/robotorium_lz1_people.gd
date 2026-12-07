extends SelfTestPart
## Landing Zone 1's people, played by script (called by robotorium_lz1_test.gd):
##   The turnstiles: their gates locked, walking at them gets nobody into the atrium.
##   A wrong answer at the verification kiosk sounds HUMAN ON PREMISES: the Break Room's card players wake, the
##     Knife Fighters in the Charging Bay sleep on, the gates stay shut.
##   The Break Room, walked into: the card players stand and talk before they fight; the coolant sticks from Lost &
##     Found's bin deal the player in (taken, and the four stood down); a hand won pays the pot, and the Staff Badge
##     slips out.
##   The kiosk answered the cold way (the warranty, the cancellation, the loyalty card): the gates open, and the player
##     walks into the atrium.
##   The Greeter: a Reward Card and a free sample, dropped; told "human", its jingle lets both Knife Fighters out.


func run() -> void:
	await _locked()
	await _wrong_answer()
	await _card_game()
	await _won()
	await _verified()
	await _greeter()
	await _jingle()


## The words of a key in the words file, as the game shows them.
func w(key: String) -> String:
	return Words.text("@rt.lz1." + key)


func _actors(tag: String) -> Array:
	return level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return n is Actor and is_instance_valid(n))


func _stations() -> Array:
	return level.things_by_tag.get("knives", []).filter(func(n: Node) -> bool: return n is Station)


## Choose the open panel's option whose label starts with `label`.
func _choose(label: String) -> bool:
	if not Game.hud.in_panel():
		return false
	for it in Game.interaction.offered():
		if str(it[1]).begins_with(label):
			await Game.interaction.choose(it[0])
			await frames(2)
			return true
	return false


func _pickups(kind: String) -> int:
	return level.get_children().filter(func(c: Node) -> bool:
		return c is Pickup and is_instance_valid(c) and not c.is_queued_for_deletion() and c.d.get("item", "") == kind).size()


func _walk_north(from: Vector2i, n: int) -> Vector2i:
	go(from)
	look_at(level.center(Vector2i(from.x, from.y - 6)))
	await frames(3)
	Input.action_press("move_forward")
	await frames(n)
	Input.action_release("move_forward")
	return level.cell_of(pl.global_position)


func _locked() -> void:
	var c: Vector2i = await _walk_north(Vector2i(15, 16), 150)
	say(c.y >= 13 and not Game.has_flag("rt_lz1_verified"),
		"the turnstiles' gates are locked: walking at them gets nobody into the atrium (stopped at %s)" % c)


func _wrong_answer() -> void:
	await pick(thing("captcha"), w("captcha.q1_a"))
	var woke := false
	var n := 0
	while n < 600 and not woke:
		await frames(10)
		n += 10
		woke = _actors("cards").any(func(a: Actor) -> bool: return a.awake)
	var out := _stations().any(func(s: Station) -> bool: return s.released)
	say(Game.has_flag("rt_lz1_human") and woke and ActorHail.group("cards")["state"] == "fight" and not out
		and not Game.has_flag("rt_lz1_verified"),
		"a wrong answer at the kiosk sounds HUMAN ON PREMISES: the Break Room wakes (%.1f s), the Charging Bay sleeps on" % (n / 60.0))


## Walked into: the card players come up and talk (the HUMAN ON PREMISES above set aside, so the talking can be seen).
func _card_game() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	var bin := thing("lost_found")
	pl.global_position = bin.global_position + bin.global_transform.basis.z * 1.6
	bin.use(pl)
	await frames(30)
	await take("rt_coolant")
	var had := Carrying.carries(pl, "rt_coolant")
	var g := ActorHail.group("cards")
	g["state"] = "coming"
	g["t"] = 0.0
	var n := 0
	while not Game.hud.in_panel() and n < 2400:
		if n % 120 == 0:                             # stood where the four will see them
			var a: Actor = _actors("cards")[0]
			pl.global_position = a.global_position + (level.center(Vector2i(8, 5)) - a.global_position).normalized() * 4.0
			pl.global_position.y = a.global_position.y + 0.05
		await frames(10)
		n += 10
	var hailed: bool = Game.hud.in_panel() and str(Game.interaction.spec.get("kicker", "")) == w("cards.kicker")
	await _choose(w("cards.deal"))
	await frames(30)
	var cards := _actors("cards")
	say(had and hailed and cards.size() == 4 and cards.all(func(a: Actor) -> bool: return a.off_duty)
		and not Carrying.carries(pl, "rt_coolant") and Game.has_flag("rt_lz1_dealt"),
		"walked in on, the card players stand and talk; Lost & Found's coolant sticks deal the player in (%.1f s)" % (n / 60.0))


func _won() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	var dez: Actor = _actors("cards")[0]
	await pick(dez, w("cards.play"))                 # (the runner's pick takes the risk out: the hand is won)
	await frames(20)
	var pot := _pickups("rt_pot")
	dez.use(pl)
	await frames(3)
	var slip := Game.interaction.offered().any(func(it: Array) -> bool: return str(it[1]) == w("cards.badge"))
	say(Game.has_flag("rt_lz1_pot") and pot == 1 and slip and w("cards.badge_r").contains("Staff Badge"),
		"  a hand won pays the pot, and they let slip who stole a spare Staff Badge")
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	await take("rt_pot")


func _verified() -> void:
	var k := thing("captcha")
	for key in ["captcha.q1_b", "captcha.q2_c", "captcha.q3_c"]:
		await pick(k, w(key))
	var c: Vector2i = await _walk_north(Vector2i(15, 16), 200)
	say(Game.has_flag("rt_lz1_verified") and c.y <= 12,
		"the kiosk answered the cold way (the warranty, the cancellation, the loyalty card): the gates open (now at %s)" % c)


func _greeter() -> void:
	var g := thing("greeter")
	var taken: Array = []
	var took := func(p: Dictionary) -> void: taken.append(p.get("item", ""))
	Events.on("item.taken", took)
	await pick(g, w("greeter.card"))
	await frames(20)
	await pick(g, w("greeter.sample"))
	await frames(20)
	Events.off("item.taken", took)
	var card: bool = _pickups("rt_reward_card") == 1 or taken.has("rt_reward_card")
	var sample: bool = _pickups("rt_lubricant") == 1 or taken.has("rt_lubricant")
	say(card and sample and Game.has_flag("rt_lz1_greeter_card") and Game.has_flag("rt_lz1_sample"),
		"the Greeter drops a Reward Card and a free sample of lubricant (%s)" % str(taken))
	await take("rt_lubricant")


func _jingle() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await pick(thing("greeter"), w("greeter.human"))
	var n := 0
	while n < 600 and not _stations().all(func(s: Station) -> bool: return s.released):
		await frames(10)
		n += 10
	say(Game.has_flag("rt_lz1_jingle") and _stations().size() == 2 and _stations().all(func(s: Station) -> bool: return s.released),
		"  told \"human\", its jingle lets both Knife Fighters out of the Charging Bay (%.1f s)" % (n / 60.0))
	for s in _stations():
		if s.bot != null and is_instance_valid(s.bot):
			s.bot.hurt(1.0e9, {"type": "test"})
	await frames(10)
