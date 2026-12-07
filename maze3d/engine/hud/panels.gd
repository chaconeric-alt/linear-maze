extends RefCounted
## HudPanels - draws the open panel (a terminal, a sign, a conversation, a piece of bunker furniture): its frame, a
## picture if it has one (PanelPicture), the kicker and title, the text, and the options as numbered buttons ending in
## Esc. What a panel offers and what choosing does is Interaction (engine/interaction.gd); when one is up is Hud's.
## The panel host of the "Rich panel UI" spec (5 Dec): a panel whose `panel` names a module (PanelKinds: the sector
## map, "map_board") is drawn by that module inside the same frame. `"world": "runs"` lets the level go on behind a
## panel (the player held where they stand), and a hit then closes it unless `"hurt": "stay"`. A list panel can also ask
## for a number and have a box to tick (`number`, `check`: PanelInputs, engine/panels/kit/inputs.gd).
class_name HudPanels

const BODY_WIDTH := 620.0
const SIDE_GAP := 16
const WIDE := 1120.0         # a panel with "size": "wide" (a module's map), in canvas pixels

var fit: HudFit              # the panel in the middle of the window, scrolled when it has more than the window holds
var module: PanelModule = null   # the open panel's module, or null for the list
var _frame: PanelContainer
var _body: VBoxContainer
var _style: HudStyle
var _close: Callable
var _bridge: PanelBridge
var _hp := 0.0               # the player's health when the panel opened, or after the last tick: a drop is a hit
var _ticks := 0
var _held := false           # the player frozen by this panel (the world running behind it)
var _count: SpinBox = null   # the open panel's number box ("number": PanelInputs), or null


func _init(style: HudStyle, close: Callable) -> void:
	_style = style
	_close = close
	var panel := PanelContainer.new()
	_frame = panel
	_bridge = PanelBridge.new(style, self)
	panel.custom_minimum_size = Vector2(680, 0)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.02, 0.05, 0.055, 0.95)
	sb.border_color = Color(0.2, 0.9, 0.8)
	sb.set_border_width_all(2)
	sb.set_content_margin_all(26)
	panel.add_theme_stylebox_override("panel", sb)
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 12)
	panel.add_child(_body)
	fit = HudFit.new(panel)
	fit.visible = false


## Does this panel let the world run behind it ("world": "runs"), or pause it (the default)?
static func world_runs(spec: Dictionary) -> bool:
	return str(spec.get("world", "paused")) == "runs"


## Show the panel Interaction has just opened: its module, or the list.
func open(spec: Dictionary) -> void:
	_drop_module()
	var kind := str(spec.get("panel", "list"))
	_frame.custom_minimum_size = Vector2(WIDE if str(spec.get("size", "")) == "wide" else 680.0, 0)
	var pl: Node = Game.player
	if world_runs(spec) and pl != null and not _held:
		_held = true
		pl.frozen = true
	_hp = float(pl.hp) if pl != null else 0.0
	if not PanelKinds.is_module(kind):
		fill(Points.fill(str(spec.get("text", ""))))     # "{points}", "{name}" as they are now, as HUD.draw_panel puts them
		return
	_clear()
	_body.add_child(_style.label(str(spec.get("kicker", "TERMINAL")).to_upper(), 13, Color(0.2, 0.9, 0.8)))
	_body.add_child(_style.label(str(spec.get("title", "")), 28, Color.WHITE))
	module = PanelKinds.make(kind)
	module.custom_minimum_size = Vector2(_frame.custom_minimum_size.x - 52.0, 0)
	_body.add_child(module)
	module.open(spec, _bridge)
	var esc := _style.button("Esc   Step away", _close)
	if not module.take_close(esc):
		_body.add_child(esc)


## The panel is going: its module told, and the player let go.
func close() -> void:
	_drop_module()
	if _held and Game.player != null and is_instance_valid(Game.player):
		Game.player.frozen = false
	_held = false


func _drop_module() -> void:
	if module != null and is_instance_valid(module):
		module.close()
	module = null


## Every frame while a panel is open (Hud._process): a module's tick ten times a second; with the world running, a hit
## on the player closes the panel (unless "hurt": "stay").
func tick() -> void:
	_ticks += 1
	if module != null and _ticks % 6 == 0:
		module.tick()
	var pl: Node = Game.player
	if pl == null or not is_instance_valid(pl) or not world_runs(Game.interaction.spec):
		return
	if float(pl.hp) < _hp - 0.01 and str(Game.interaction.spec.get("hurt", "close")) != "stay":
		_close.call()
		return
	_hp = float(pl.hp)


## A module asks for the panel to close (an action with "close").
func close_requested() -> void:
	_close.call()


func _clear() -> void:
	for c in _body.get_children():
		_body.remove_child(c)
		c.queue_free()


## Draw the open panel: `text` as its body, then what it offers (or `working` while a hack runs; `final`: that was an
## answer, so only what may follow it). With a module open, the module shows it (a refusal, a result).
func fill(text: String, working := "", final := false) -> void:
	if module != null:
		module.say(text, working)
		return
	_clear()
	var ia: Interaction = Game.interaction
	var pics := {}
	var asked := PanelPicture.by_place(ia.spec.get("picture"), ia.answer_picture)
	for at in asked:
		var c := PanelPicture.make(asked[at], _style)
		if c != null:
			pics[at] = c
	if pics.has("top"):
		_body.add_child(pics["top"])
	_body.add_child(_style.label(str(ia.spec.get("kicker", "TERMINAL")).to_upper(), 13, Color(0.2, 0.9, 0.8)))
	_body.add_child(_style.label(ia.spec.get("title", ""), 28, Color.WHITE))
	_add_text(text, pics.get("side"))
	if pics.has("bottom"):
		_body.add_child(pics["bottom"])
	_inputs(ia.spec, final)
	if working != "":
		_body.add_child(_style.label(working, 18, _style.accent))
		return
	var n := 0
	for it in ia.offered(final):
		n += 1
		var b := _style.button("%d   %s" % [n, it[1]], ia.choose.bind(it[0]), n == 1)
		b.tooltip_text = it[2]                   # an option's "hint": a place's line on the lift, say
		_body.add_child(b)
	_body.add_child(_style.button("Esc   Step away", _close))


## A number to choose and a box to tick, where the panel asks for them (PanelInputs; not under an answer).
func _inputs(spec: Dictionary, final: bool) -> void:
	_count = null
	if final:
		return
	if spec.get("number") is Dictionary:
		var made: Array = PanelInputs.number(spec["number"], _style)
		_body.add_child(made[0])
		_count = made[1]
	if spec.get("check") is Dictionary:
		_body.add_child(PanelInputs.check(spec["check"], _style))


## The number in the open panel's number box (its "number"), or `otherwise` if it has none. What is typed counts as
## soon as it is a number, before Enter.
func number(otherwise := 0) -> int:
	if _count == null or not is_instance_valid(_count):
		return otherwise
	var typed := _count.get_line_edit().text.trim_suffix(_count.suffix).strip_edges()
	if typed.is_valid_int():
		_count.value = clampf(float(typed.to_int()), _count.min_value, _count.max_value)
	return int(_count.value)


## Set the open panel's number box (the self-test, as if typed).
func set_number(n: int) -> void:
	if _count != null and is_instance_valid(_count):
		_count.value = n
		_count.get_line_edit().text = str(int(_count.value)) + _count.suffix


## The open panel's tick box, or null (the self-test ticks it).
func check_box() -> Button:
	return _body.find_child("Check", true, false) as Button


## The body text; with a picture at its side, the two in a row.
func _add_text(text: String, side: Control) -> void:
	var body := _style.label(text, 18, Color(0.75, 0.95, 0.9))
	body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if side == null:
		body.custom_minimum_size = Vector2(BODY_WIDTH, 0)
		_body.add_child(body)
		return
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", SIDE_GAP)
	side.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(side)
	body.custom_minimum_size = Vector2(BODY_WIDTH - side.get_combined_minimum_size().x - SIDE_GAP, 0)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(body)
	_body.add_child(row)


## The number key `n` (1 to 9): the option with that number, as if its button were pressed.
func press(n: int) -> void:
	for c in _body.get_children():
		if c is Button and c.text.begins_with("%d " % n):
			c.pressed.emit()
			return


## The pictures showing now, top to bottom (the self-test asks).
func pictures() -> Array:
	return _body.find_children("Picture_*", "TextureRect", true, false)
