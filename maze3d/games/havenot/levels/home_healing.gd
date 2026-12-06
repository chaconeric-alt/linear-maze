extends RefCounted
## What the bunker's test asks of healing (HomeHealing; Eric's playtesters, 5 Dec: healing at home costs time or
## money). With the character 37 hurt of 100 and 500 cr banked:
##   - the medical station asks how much to heal (a number box, at most what is hurt and what is banked): 10 typed costs
##     10 cr and puts 10 back; "heal it all" costs the rest, a credit a point;
##   - the bed asks how many days (4 to be whole, a tenth a day): 2 typed heal 20 and the world's day moves on 2; "rest
##     until whole" does the rest;
##   - coming home hurt, the bunker asks (rest 4 days, pay 37 cr, leave it), and its box ticked heals with money from
##     then on: home hurt again, it is paid at once and nothing is asked;
##   - short of money, the station heals what is banked, and no more.
## (_still_there in the test then checks that wounds go out with the character into a level entered afresh.)

var t: SelfTestPart
var hm: Home


func _init(part: SelfTestPart) -> void:
	t = part
	hm = t.level.home


func run() -> void:
	var h: HomeHealing = hm.healing
	var start_day := State.day()
	_hurt(0.37, 500)
	h.medic()
	await t.frames(2)
	var host: HudPanels = Game.hud.panel_host()
	var box_max := _box_max(host)
	host.set_number(10)
	host.press(1)
	await t.frames(2)
	t.say(Game.hud.in_panel() and box_max == 37 and int(Profile.d["credits"]) == 490 and is_equal_approx(t.pl.hp, 73.0),
		"the medical station asks how much (at most %d): 10 heals 10 for 10 cr (%d cr left, %d health)" % [box_max, int(Profile.d["credits"]), t.pl.hp])
	host.press(2)
	await t.frames(2)
	t.say(int(Profile.d["credits"]) == 463 and Profile.wounds() == 0.0 and is_equal_approx(t.pl.hp, 100.0),
		"  and \"heal it all\" puts the other 27 back for 27 cr (%d cr left, %d health)" % [int(Profile.d["credits"]), t.pl.hp])
	Game.hud.close_panel()
	await _bed(h, start_day)
	await _homecoming(h)
	_hurt(0.37, 20)
	h.medic()
	await t.frames(2)
	host.press(1)
	await t.frames(2)
	t.say(int(Profile.d["credits"]) == 0 and is_equal_approx(t.pl.hp, 83.0),
		"short of money, the station heals what is banked: 20 cr, 20 back (%d health)" % t.pl.hp)
	Game.hud.close_panel()
	_hurt(0.0, 500)
	await t.frames(2)


func _bed(h: HomeHealing, start_day: int) -> void:
	_hurt(0.37, 500)
	h.bed()
	await t.frames(2)
	var host: HudPanels = Game.hud.panel_host()
	var asked := host.number(-1)
	host.set_number(2)
	host.press(1)
	await t.frames(2)
	t.say(asked == 4 and State.day() == start_day + 2 and is_equal_approx(t.pl.hp, 83.0) and not Game.hud.in_panel(),
		"the bed asks how many days (%d to be whole): 2 heal 20, and the world's day moves on 2 (%d health)" % [asked, t.pl.hp])
	h.bed()
	await t.frames(2)
	host.press(2)
	await t.frames(2)
	t.say(Profile.wounds() == 0.0 and State.day() == start_day + 4, "  and \"rest until whole\" takes the other 2 days")
	Game.hud.close_panel()


func _homecoming(h: HomeHealing) -> void:
	_hurt(0.37, 500)
	Profile.come_home(63.0, 100.0)
	h.homecoming()
	await t.frames(2)
	var host: HudPanels = Game.hud.panel_host()
	var labels: Array = Game.interaction.offered(false).map(func(o: Array) -> String: return str(o[1]))
	var box := host.check_box()
	t.say(Game.hud.in_panel() and labels.size() == 3 and str(labels[0]).contains("4") and str(labels[1]).contains("37") and box != null,
		"coming home hurt, the bunker asks: %s, and offers to heal with money from now on" % ", ".join(labels))
	if box != null:
		box.button_pressed = true
	Game.hud.close_panel()
	await t.frames(2)
	_hurt(0.37, 500)
	Profile.come_home(63.0, 100.0)
	h.homecoming()
	await t.frames(2)
	t.say(Profile.auto_heal() and not Game.hud.in_panel() and int(Profile.d["credits"]) == 463 and Profile.wounds() == 0.0,
		"  ticked, coming home hurt again is paid for at once (37 cr) and nothing is asked")
	Profile.set_auto_heal(false)


## The character `share` hurt, the player's health to match, and `credits` banked.
func _hurt(share: float, credits: int) -> void:
	Profile.set_wounds(share)
	t.pl.max_hp = 100.0
	t.pl.hp = 100.0 * (1.0 - share)
	Profile.d["credits"] = credits
	Game.credits = credits


func _box_max(host: HudPanels) -> int:
	host.set_number(1000)
	return host.number()
