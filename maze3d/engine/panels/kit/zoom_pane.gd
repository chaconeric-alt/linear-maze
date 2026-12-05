extends Control
## PanelZoomPane - a pane whose content zooms and pans on its own while the rest of the panel stays put (the "Rich
## panel UI" spec, Eric 5 Dec: the map zooms and scrolls, the switches and klaxons beside it do not move). The mouse
## wheel zooms about the pointer, a drag pans, double-click (or Fit) shows it whole; + and − buttons in its corner.
## Content that draws itself to a view (view_changed(zoom, offset), as PanelMapView does, so its words stay their
## size) is told the view; any other is scaled and moved. Its own zoom is kept while the panel is open.
class_name PanelZoomPane

const MIN := 0.6                  # times the zoom that shows it whole
const MAX := 6.0

var content: Control
var zoom := 1.0
var offset := Vector2.ZERO
var _fit := 1.0
var _drag := false


func _init(c: Control, content_size: Vector2) -> void:
	content = c
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.custom_minimum_size = content_size
	c.size = content_size
	add_child(c)
	resized.connect(fit)


## Add the +, − and Fit buttons (their style from the panel's), in the top right corner.
func add_buttons(style: HudStyle, ids: Callable) -> void:
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	row.position = Vector2(-150, 6)
	row.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	for b in [["+", func(): zoom_by(1.4, size / 2)], ["−", func(): zoom_by(1.0 / 1.4, size / 2)], ["Fit", fit]]:
		var btn: Button = ids.call("zoom_" + {"+": "in", "−": "out", "Fit": "fit"}[b[0]], b[0], b[1])
		btn.add_theme_font_size_override("font_size", 15)
		btn.custom_minimum_size = Vector2(40, 0)
		row.add_child(btn)
	add_child(row)


## The whole content in view, centred.
func fit() -> void:
	var cs := content.custom_minimum_size
	if cs.x <= 0 or cs.y <= 0 or size.x <= 0 or size.y <= 0:
		return
	_fit = minf(size.x / cs.x, size.y / cs.y)
	zoom = _fit
	offset = (size - cs * zoom) / 2
	_apply()


## Zoom by `f` about a point of the pane (the pointer, or its middle): that point stays where it is.
func zoom_by(f: float, about: Vector2) -> void:
	var z := clampf(zoom * f, _fit * MIN, _fit * MAX)
	offset = about - (about - offset) * (z / zoom)
	zoom = z
	_apply()


func pan_by(d: Vector2) -> void:
	offset += d
	_apply()


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.pressed:
		match ev.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				zoom_by(1.15, ev.position)
			MOUSE_BUTTON_WHEEL_DOWN:
				zoom_by(1.0 / 1.15, ev.position)
			MOUSE_BUTTON_LEFT, MOUSE_BUTTON_MIDDLE:
				if ev.double_click:
					fit()
				_drag = true
		accept_event()
	elif ev is InputEventMouseButton and not ev.pressed:
		_drag = false
	elif ev is InputEventMouseMotion and _drag:
		pan_by(ev.relative)
		accept_event()


func _apply() -> void:
	if content.has_method("view_changed"):
		content.position = Vector2.ZERO
		content.size = size
		content.view_changed(zoom, offset)
	else:
		content.scale = Vector2(zoom, zoom)
		content.position = offset
