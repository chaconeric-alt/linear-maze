extends RefCounted
## HomeHealing - getting well in the bunker costs time or money (Eric's playtesters, 5 Dec: "Healing by going back to
## the bunker should have some cost--not a huge one ... a monetary and a time cost"). Wounds come home with the
## character and go out with them again until healed (Profile.wounds, a share of their health; Arrival). Two ways:
##   - rest, at the bed: each day heals a share of their health (the bunker's "healing" "rest_day", 0.1: a tenth),
##     more with Medicine (CharacterSheet "heal"); the days go by in the world (State.pass_days), and the places left
##     behind catch up on them as they are visited again (Restock, Regrow: what was killed may come back);
##   - money, at the medical station: "per_credit" health a credit (1), out of the credits banked.
## The bed asks how many days (a number to type or step: PanelInputs), or offers to rest until whole; the station asks
## how much to heal, or offers it all. Coming home hurt, the bunker asks at once (homecoming): rest it off, pay for it,
## or leave it; and a box to tick has it heal with money every time from now on, without asking (Profile.auto_heal).
## Its words are the bunker's (defs "home" ... "words": bed_*, medic_*, homecoming_*, auto_*).
class_name HomeHealing

const MOST_DAYS := 60            # the most days the bed's box offers

var home: Home


func _init(h: Home) -> void:
	home = h


func _cfg() -> Dictionary:
	return home.cfg.get("healing", {})


func _pl() -> Player:
	return Game.player as Player if Game.player != null and is_instance_valid(Game.player) else null


## Health at full, and now (the player in the bunker).
func most() -> float:
	return _pl().max_hp if _pl() != null else 100.0


func health() -> float:
	return most() * (1.0 - Profile.wounds())


## The health to put back to be whole, in whole points.
func hurt() -> int:
	return int(ceil(most() * Profile.wounds() - 0.001))


## How much a day's rest puts back.
func per_day() -> float:
	return most() * float(_cfg().get("rest_day", 0.1)) * (1.0 + CharacterSheet.gives(CharacterSheet.current(), "heal"))


func days_to_heal() -> int:
	return int(ceil(hurt() / maxf(per_day(), 0.01) - 0.001)) if hurt() > 0 else 0


## What healing `points` costs at the medical station, in credits; and what is banked.
func cost(points: int) -> int:
	return int(ceil(points / maxf(float(_cfg().get("per_credit", 1.0)), 0.01) - 0.001))


func banked() -> int:
	return int(Profile.d["credits"])


# ------------------------------------------------------------------ doing it
## Rest `days`: the days go by, and a share of health comes back for each. The health put back.
func rest(days: int) -> float:
	days = clampi(days, 1, MOST_DAYS)
	var back := minf(most() * Profile.wounds(), per_day() * days)
	_heal(back)
	State.pass_days(days)
	Profile.save()
	Game.say(home.word("bed_said") % [days, _state_words()], "good")
	LM.sound("heal")
	return back


## Heal `points` at the medical station, as far as the credits banked go. The credits spent.
func buy(points: int) -> int:
	points = mini(points, hurt())
	var per: float = float(_cfg().get("per_credit", 1.0))
	points = mini(points, int(floor(banked() * per + 0.001)))
	if points <= 0:
		return 0
	var spent := cost(points)
	Profile.d["credits"] = banked() - spent
	Game.credits = banked()
	_heal(float(points))
	Profile.save()
	Game.changed.emit()
	LM.sound("heal")
	return spent


func _heal(points: float) -> void:
	Profile.set_wounds(Profile.wounds() - points / maxf(most(), 1.0))
	if _pl() != null:
		_pl().hp = health()
	Game.changed.emit()


func _state_words() -> String:
	return home.word("whole") if hurt() <= 0 else home.word("at") % [int(ceil(health())), int(most())]


# ------------------------------------------------------------------ the panels
## The bed: how many days to rest (to be whole, at first), or rest until whole.
func bed() -> void:
	var to_whole := days_to_heal()
	var opts: Array = [{"label": home.word("bed_rest"), "do": func(): _rested(Game.hud.panel_host().number(1))}]
	if to_whole > 1:
		opts.append({"label": home.word("bed_whole") % to_whole, "do": _rested.bind(to_whole)})
	var text: String = home.word("bed_text") % [int(ceil(health())), int(most()), int(round(per_day())),
		home.word("bed_to_whole") % to_whole if to_whole > 0 else home.word("whole")]
	_panel("bed", text, opts, {"number": {"label": home.word("bed_days"), "min": 1, "max": MOST_DAYS, "value": maxi(1, to_whole)}})


## The medical station: how much to heal, at what price, or all of it.
func medic() -> void:
	var h := hurt()
	var can := mini(h, int(floor(banked() * float(_cfg().get("per_credit", 1.0)) + 0.001)))
	var opts: Array = []
	if can > 0:
		opts.append({"label": home.word("medic_heal"), "do": func(): _bought(buy(Game.hud.panel_host().number(can)))})
	if h > 0 and can >= h:
		opts.append({"label": home.word("medic_all") % cost(h), "do": func(): _bought(buy(h))})
	var text: String = home.word("medic_text") % [int(ceil(health())), int(most()), cost(1), banked()]
	if h > 0 and can < h:
		text += "\n\n" + home.word("medic_short") % [cost(h), banked()]
	var extra := {"check": _auto_check()}
	if can > 0:
		extra["number"] = {"label": home.word("medic_points"), "min": 1, "max": can, "value": can}
	_panel("medic", text, opts, extra)


func _rested(days: int) -> void:
	rest(days)
	Game.hud.close_panel()


func _paid() -> void:
	var spent := buy(hurt())
	Game.say(home.word("medic_said") % [spent, _state_words()], "good")
	Game.hud.close_panel()


func _bought(spent: int) -> void:
	Game.say(home.word("medic_said") % [spent, _state_words()], "good")
	medic()


## Home from an expedition (Home.setup, once the player is made): healed with money at once if they asked for that,
## or asked how to heal. Nothing if they came home whole.
func homecoming() -> void:
	if not Profile.take_homecoming() or hurt() <= 0:
		return
	if Profile.auto_heal():
		var before := hurt()
		var spent := buy(before)
		Game.say((home.word("auto_said") if hurt() <= 0 else home.word("auto_short")) % [before - hurt(), spent, _state_words()], "good")
		return
	var opts: Array = [{"label": home.word("homecoming_rest") % days_to_heal(), "do": _rested.bind(days_to_heal())}]
	if cost(hurt()) <= banked():
		opts.append({"label": home.word("homecoming_pay") % cost(hurt()), "do": _paid})
	opts.append({"label": home.word("homecoming_later"), "do": Game.hud.close_panel})
	var text: String = home.word("homecoming_text") % [int(ceil(health())), int(most()), days_to_heal(), cost(hurt()), banked()]
	_panel("homecoming", text, opts, {"check": _auto_check()})


func _auto_check() -> Dictionary:
	return {"label": home.word("auto_label"), "on": Profile.auto_heal(), "do": _auto}


func _auto(on: bool) -> void:
	Profile.set_auto_heal(on)
	Profile.save()


func _panel(key: String, text: String, options: Array, extra: Dictionary) -> void:
	var spec := {"kicker": home.word(key + "_kicker"), "title": home.word(key + "_title"), "text": text, "options": options}
	spec.merge(extra)
	Game.hud.repanel(home, spec)
