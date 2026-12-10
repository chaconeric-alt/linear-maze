extends RefCounted
## HudSettings - the title screen's settings, a button each that says what its choice does and takes the next with each
## press: easy mode, Shadows (LevelShadows), Draw distance (LevelCulling) and each of the game's alternative looks
## (LevelLooks). Each is kept by Game, between sessions. Moved out of HudScreens (10 Dec) as Draw distance came in.
class_name HudSettings

var style: HudStyle


func _init(s: HudStyle) -> void:
	style = s


## The easy-mode switch, which says what it does to the numbers.
func easy_button(ez: Dictionary) -> Button:
	var eb := style.button("", func(): pass)
	var name_it := func() -> void:
		eb.text = "Easy mode: %s   (your weapons ×%s, you take ÷%s)" % ["ON" if Game.easy else "off", String.num(ez.get("deal", 3), 0 if is_equal_approx(ez.get("deal", 3), roundf(ez.get("deal", 3))) else 1), String.num(ez.get("take", 3), 0 if is_equal_approx(ez.get("take", 3), roundf(ez.get("take", 3))) else 1)]
	name_it.call()
	eb.pressed.connect(func():
		Game.set_easy(not Game.easy)
		name_it.call())
	return eb


## The Shadows setting (LevelShadows), saying what each does; each press the next.
func shadows_button() -> Button:
	var sb := style.button("", func(): pass)
	var words := {"full": "every shadow, as before 2 Dec: the slowest",
		"balanced": "monsters cast shadows only near you, spinning things none: as designed",
		"low": "as Balanced, monsters nearer still, small things none: for a slow computer"}
	var name_it := func() -> void:
		sb.text = "Shadows: %s   (%s)" % [Game.shadows.capitalize(), words.get(Game.shadows, "")]
	name_it.call()
	sb.pressed.connect(func():
		var order := ["balanced", "low", "full"]
		Game.set_shadows(order[(order.find(Game.shadows) + 1) % order.size()])
		name_it.call())
	return sb


## The Draw distance setting (LevelCulling), saying what each does; each press the next.
func culling_button() -> Button:
	var cb := style.button("", func(): pass)
	var words := {"normal": "small things drawn near, big ones far, nothing behind walls: as designed",
		"near": "everything drawn nearer still: for a slow computer",
		"far": "everything drawn further off",
		"all": "everything drawn, at any distance and behind walls, as before 10 Dec: the slowest"}
	var name_it := func() -> void:
		cb.text = "Draw distance: %s   (%s)" % [Game.culling.capitalize(), words.get(Game.culling, "")]
	name_it.call()
	cb.pressed.connect(func():
		var order := ["normal", "near", "far", "all"]
		Game.set_culling(order[(order.find(Game.culling) + 1) % order.size()])
		name_it.call())
	return cb


## One of the game's alternative looks (LevelLooks), on or off, saying what it changes; each press turns it over.
func look_button(id: String, look: Dictionary) -> Button:
	var lb := style.button("", func(): pass)
	var name_it := func() -> void:
		lb.text = "%s: %s   (%s)" % [look.get("name", id), "On" if Game.looks.has(id) else "Off", look.get("says", "")]
	name_it.call()
	lb.pressed.connect(func():
		Game.set_look(id, not Game.looks.has(id))
		name_it.call())
	return lb
