extends PanelModule
## PanelMapBoard - the sector map (kind "map_board", the "Rich panel UI" spec's first module; Eric, 5 Dec): a storey
## of the level drawn whole at the top, every area in its colour and named over it, zoomed and panned on its own
## (PanelZoomPane), with live symbols: the base's devices, its robots and soldiers, the monsters (where its sensors
## see them), the player, and a klaxon's rings. Under it a grid, a row per area: its colour, its name, its system's
## state, and its actions as buttons (switch the security, sound the klaxon), each greyed while it cools down. The
## panel's plain options make a row of buttons under the grid. Every button runs an action through the bridge, so
## gates and effects are the list's own; the rows read the systems again ten times a second, so a change shows at once.
##
## Its data (a `use`'s, with "panel": "map_board"): `map` {"storey", "height", "layers": [{"show": "traps" | "actors",
## "faction", "not_faction", "sensed", "symbol": "device" | "robot" | "monster", "label"}]}; `rows` [{"label", "name"
## (on the map, in big letters: a number), "sub" (on the map once zoomed in: its name), "system", "on" (the state that counts as on), "hub" (a tag: where its klaxon rings), "actions": [an
## option, with "id", "button" (its words), "cooldown" (seconds), "ring" (true: rings at the hub)]}]. A layer with
## "sensed" shows a thing only in an area whose system is on. `status`: a line of live words under the map ("AIR:
## {sys:air}"), filled again each refresh.
class_name PanelMapBoard

const KEYS := ["map", "rows", "status"]
const MAP_H := 380.0

var _view: PanelMapView
var _pane: PanelZoomPane
var _message: Label
var _status: Label
var _options: HBoxContainer
var _footer: HBoxContainer
var _col: VBoxContainer
var _offered := []
var _room_row: Dictionary = {}    # room -> its row
var _cool: Dictionary = {}        # action id -> the physics frame it may run again
var _busy := false
var _storey := 0


func build() -> void:
	var col := VBoxContainer.new()
	_col = col
	col.add_theme_constant_override("separation", 8)
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(col)
	col.minimum_size_changed.connect(update_minimum_size)        # the frame grows with what is in it
	var m: Dictionary = spec.get("map", {})
	_storey = int(m.get("storey", 0))
	_view = PanelMapView.new()
	_view.font = bridge.style.font
	var csize := _view.load_storey(bridge.level(), _storey)
	_pane = PanelZoomPane.new(_view, csize)
	_pane.custom_minimum_size = Vector2(0, float(m.get("height", MAP_H)))
	_pane.tooltip_text = "Mouse wheel or + and − to zoom, drag to move, double-click to see it all"
	col.add_child(_pane)
	_pane.add_buttons(bridge.style, button)
	var line := HBoxContainer.new()                  # the live status on the left, what the symbols mean on the right
	_status = readout("status", "", 16, Color(0.75, 0.95, 0.9))
	_status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(_status)
	line.add_child(_legend(m.get("layers", [])))
	col.add_child(line)
	_message = readout("message", "", 16, bridge.style.accent)
	_message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	col.add_child(_message)
	col.add_child(_grid())
	_footer = HBoxContainer.new()                    # the panel's plain options, then (the host's) Esc
	_footer.add_theme_constant_override("separation", 10)
	_options = HBoxContainer.new()
	_options.add_theme_constant_override("separation", 10)
	_options.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_footer.add_child(_options)
	col.add_child(_footer)
	_place_labels()


func _get_minimum_size() -> Vector2:
	return Vector2(0, _col.get_combined_minimum_size().y) if _col != null else Vector2.ZERO


func _legend(layers: Array) -> Label:
	var marks := {"device": "▲", "robot": "■", "monster": "◆"}
	var bits: Array = []
	for l in layers:
		bits.append("%s %s" % [marks.get(str(l.get("symbol", "")), "·"), str(l.get("label", ""))])
	bits.append("▶ you")
	return bridge.style.label("   ".join(bits), 14, Color(0.7, 0.78, 0.8))


## The rows: colour, name, state, and the actions' buttons.
func _grid() -> GridContainer:
	var g := GridContainer.new()
	g.columns = 4
	g.add_theme_constant_override("h_separation", 16)
	g.add_theme_constant_override("v_separation", 4)
	var lv := bridge.level()
	for r in spec.get("rows", []):
		var rooms := bridge.rooms_of(str(r.get("system", "")))
		for room in rooms:
			_room_row[room] = r
		var sw := ColorRect.new()
		sw.custom_minimum_size = Vector2(18, 18)
		sw.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		sw.color = _row_color(r, lv, rooms)
		g.add_child(sw)
		var name_l := bridge.style.label(str(r.get("label", "")), 16, Color.WHITE)
		name_l.custom_minimum_size = Vector2(380, 0)
		g.add_child(name_l)
		var st := readout(str(r.get("system", "")) + ".state", "", 16, Color.WHITE)
		st.custom_minimum_size = Vector2(110, 0)
		g.add_child(st)
		var acts := HBoxContainer.new()
		acts.add_theme_constant_override("separation", 8)
		for a in r.get("actions", []):
			var b := _compact(button(str(a.get("id", "")), str(a.get("button", a.get("label", ""))), _act.bind(a, r)))
			b.custom_minimum_size = Vector2(130, 0)
			b.set_meta("words", b.text)
			acts.add_child(b)
		g.add_child(acts)
	return g


## A row's button, smaller than a menu's, so seven rows and the map fit the screen.
static func _compact(b: Button) -> Button:
	b.add_theme_font_size_override("font_size", 15)
	for st in ["normal", "hover", "pressed", "disabled", "focus"]:
		var sb: StyleBox = b.get_theme_stylebox(st)
		if sb != null:
			sb = sb.duplicate()
			sb.content_margin_top = 3
			sb.content_margin_bottom = 3
			b.add_theme_stylebox_override(st, sb)
	return b


func _row_color(r: Dictionary, lv: Level, rooms: Array) -> Color:
	if r.has("color"):
		var c: Array = r["color"]
		return Color(c[0], c[1], c[2])
	for room in rooms:
		var t := lv.trim_color(str(room))
		if t.a > 0.0:
			return Color(t.r, t.g, t.b)
	return Color(0.4, 0.4, 0.4)


## Each row's name over the middle of its area on the map.
func _place_labels() -> void:
	var lv := bridge.level()
	var sums: Dictionary = {}
	for y in lv.h:
		for x in lv.w:
			if not lv.is_open(x, y, _storey):
				continue
			var r: Variant = _room_row.get(lv.cell(x, y, _storey)["room"])
			if r == null:
				continue
			var k := str(r.get("label", ""))
			var s: Array = sums.get_or_add(k, [Vector2.ZERO, 0, r])
			s[0] += Vector2(x, y) + Vector2(0.5, 0.5)
			s[1] += 1
	for k in sums:
		var s: Array = sums[k]
		var r: Dictionary = s[2]
		_view.labels.append({"at": s[0] / s[1], "text": str(r.get("name", r.get("label", ""))), "sub": str(r.get("sub", "")), "color": Color.WHITE})


func refresh() -> void:
	if _view == null:
		return
	var now := Engine.get_physics_frames()
	_status.text = bridge.fill(str(spec.get("status", "")))
	for r in spec.get("rows", []):
		var sys := str(r.get("system", ""))
		var st: Label = _readouts.get(sys + ".state")
		if st != null:
			st.text = bridge.state_word(sys)
			st.add_theme_color_override("font_color", Color(1.0, 0.6, 0.2) if _on(r) else Color(0.55, 0.6, 0.6))
		for a in r.get("actions", []):
			_cooling(str(a.get("id", "")), a, now)
	_symbols()
	var pl := bridge.player()
	if pl != null:
		_view.set_you(pl.global_position, pl.rotation.y)
	_view.queue_redraw()
	_refresh_options()


## A button cooling down shows the seconds left and cannot be pressed; one used for good ("once") stays grey.
func _cooling(id: String, a: Dictionary, now: int) -> void:
	var b: Button = _buttons.get(id)
	if b == null:
		return
	var left := int(_cool.get(id, 0)) - now
	var spent: bool = a.get("once", false) and bridge.used(id)
	b.disabled = left > 0 or spent or _busy
	b.text = "%s  %d" % [b.get_meta("words"), ceili(left / float(Engine.physics_ticks_per_second))] if left > 0 else str(b.get_meta("words"))


func _on(r: Dictionary) -> bool:
	return bridge.state(str(r.get("system", ""))) == str(r.get("on", "on"))


func _symbols() -> void:
	_view.symbols.clear()
	for l in spec.get("map", {}).get("layers", []):
		match str(l.get("show", "")):
			"traps":
				for t in bridge.traps(_storey):
					_view.symbols.append({"at": t["at"], "symbol": str(l.get("symbol", "device")), "on": t["on"]})
			"actors":
				for a in bridge.actors(_storey):
					if l.has("faction") and a["faction"] != str(l["faction"]):
						continue
					if l.has("not_faction") and a["faction"] == str(l["not_faction"]):
						continue
					if l.get("sensed", false) and not _sensed(str(a["room"])):
						continue
					_view.symbols.append({"at": a["at"], "symbol": str(l.get("symbol", "monster")), "hunting": a["hunting"]})


## Do the base's sensors see this room: is it in an area whose system is on?
func _sensed(room: String) -> bool:
	var r: Variant = _room_row.get(room)
	return r != null and _on(r)


## The panel's plain options as a row of buttons, made again when what is offered changes.
func _refresh_options() -> void:
	var now: Array = Game.interaction.offered()
	if now == _offered:
		return
	_offered = now
	for c in _options.get_children():
		c.queue_free()
	for it in now:
		_options.add_child(_compact(button("option.%d" % it[0], it[1], _plain.bind(int(it[0])))))


# ------------------------------------------------------------------ acting
func _act(a: Dictionary, r: Dictionary) -> void:
	if _busy:
		return
	_busy = true
	var id := str(a.get("id", ""))
	var res: Dictionary = await bridge.act(a, id)
	_busy = false
	if res.get("done", false):
		if a.has("cooldown"):
			_cool[id] = Engine.get_physics_frames() + int(float(a["cooldown"]) * Engine.physics_ticks_per_second)
		if a.get("ring", false):
			_view.ring(bridge.tagged(str(r.get("hub", ""))))
		say(bridge.fill(str(res.get("text", ""))))
	if is_instance_valid(self):
		refresh()


func _plain(i: int) -> void:
	if _busy:
		return
	var o: Dictionary = Game.interaction.spec.get("options", [])[i]
	_busy = true
	var res: Dictionary = await bridge.act(o, str(i))
	_busy = false
	if not res.get("done", false) or not is_instance_valid(self):
		return
	if o.get("close", false):
		bridge.close()
		return
	say(bridge.fill(str(res.get("text", ""))))
	refresh()


## How many symbols of a kind the map shows now ("monster": what the sensors see; the self-test asks).
func count(symbol: String) -> int:
	return _view.symbols.filter(func(s: Dictionary) -> bool: return s["symbol"] == symbol).size()


func take_close(b: Button) -> bool:
	_footer.add_child(_compact(b))
	return true


func say(text: String, working := "") -> void:
	if _message != null:
		_message.text = working if working != "" else text.strip_edges()


func choose_label(label: String) -> bool:
	for r in spec.get("rows", []):
		for a in r.get("actions", []):
			if str(a.get("label", "")).begins_with(label):
				await _act(a, r)
				return true
	for it in Game.interaction.offered():
		if str(it[1]).begins_with(label):
			await _plain(int(it[0]))
			return true
	return false
