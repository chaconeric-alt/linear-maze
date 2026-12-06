extends RefCounted
## PanelInputs - the two things a list panel can ask for besides a choice, for the engine's own panels (the bunker's
## bed and medical station, its homecoming; Eric's playtesters, 5 Dec: "the bed would ask how many days rest, and they
## could select or type in a number" and a checkbox to "automatically heal all damage with money"):
##   "number": {"label": "Days to rest", "min": 1, "max": 30, "value": 4, "suffix": " days"}
##        a box to type a number in, or step it with its arrows or the mouse wheel; an option's "do" reads it from
##        the open panel (Hud.panel_number)
##   "check": {"label": "Heal with money as I come home", "on": false, "do": Callable(bool)}
##        a box to tick; its "do" is told at once, ticked or not
## Drawn by HudPanels under the panel's text and above its options, in the HUD's style.
class_name PanelInputs


static func number(spec: Dictionary, style: HudStyle) -> Array:
	var row := HBoxContainer.new()
	row.name = "Number"
	row.add_theme_constant_override("separation", 14)
	row.add_child(style.label(str(spec.get("label", "")), 18, Color(0.75, 0.95, 0.9)))
	var box := SpinBox.new()
	box.name = "Count"
	box.min_value = float(spec.get("min", 1))
	box.max_value = maxf(float(spec.get("max", 99)), box.min_value)
	box.step = 1.0
	box.rounded = true
	box.value = clampf(float(spec.get("value", box.min_value)), box.min_value, box.max_value)
	box.suffix = str(spec.get("suffix", ""))
	box.custom_minimum_size = Vector2(150, 0)
	box.add_theme_font_size_override("font_size", 19)
	box.get_line_edit().add_theme_font_override("font", style.font)
	box.get_line_edit().add_theme_font_size_override("font_size", 19)
	row.add_child(box)
	return [row, box]


## The tick box: a button that stays down, "[x]" or "[ ]" before its words (a plain CheckBox's box hardly shows on the
## HUD's dark panels).
static func check(spec: Dictionary, style: HudStyle) -> Button:
	var label := str(spec.get("label", ""))
	var c := style.button("", func(): pass)
	c.name = "Check"
	c.toggle_mode = true
	c.button_pressed = bool(spec.get("on", false))
	c.add_theme_font_size_override("font_size", 17)
	c.text = ("[x]   " if c.button_pressed else "[ ]   ") + label
	var cb: Variant = spec.get("do")
	c.toggled.connect(func(on: bool) -> void:
		c.text = ("[x]   " if on else "[ ]   ") + label
		if cb is Callable:
			(cb as Callable).call(on))
	return c
