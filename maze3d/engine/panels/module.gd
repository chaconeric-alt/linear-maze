extends Control
## PanelModule - a panel that is more than a list of options (the "Rich panel UI" spec, 5 Dec): the sector map, and
## later a keypad, a wiring cabinet, a game. The host (HudPanels) frames it, opens and closes it, and says whether the
## world runs behind it; the module draws inside the frame and acts only through the bridge (PanelBridge), so every
## change it makes is an action run through the option gates and effects. A module is chosen by a panel's `panel` key
## (PanelKinds); no `panel` is today's list, drawn by HudPanels itself.
##
## A kind extends this and fills in build (its controls, from the spec), refresh (redraw from the world as it is now),
## and say (a line from an action or a gate). The host calls tick ten times a second. Every control a test can press
## has an id (press, shows).
class_name PanelModule

var spec: Dictionary = {}
var bridge: PanelBridge
var _buttons: Dictionary = {}     # id -> Button: what press(id) presses
var _readouts: Dictionary = {}    # id -> Label: what shows(id) reads


## Called once by the host, before the module is shown.
func open(s: Dictionary, b: PanelBridge) -> void:
	spec = s
	bridge = b
	build()
	refresh()


## Make the controls. A kind's own.
func build() -> void:
	pass


## Draw again from the world as it is now (a system switched, a door opened, a monster moved). A kind's own.
func refresh() -> void:
	pass


## Ten times a second while open, the world running or not.
func tick() -> void:
	refresh()


## The host's Esc button: a module may put it in a row of its own (true), or leave it to go under the module.
func take_close(_b: Button) -> bool:
	return false


## Show what an action or a gate said: a refusal, "Bypassing…", a result.
func say(_text: String, _working := "") -> void:
	pass


## The host is closing the panel.
func close() -> void:
	pass


## A button the module made, remembered by id for the self-test.
func button(id: String, text: String, act: Callable) -> Button:
	var b := bridge.style.button(text, act)
	b.name = id.validate_node_name()
	_buttons[id] = b
	return b


## A label the module keeps up to date, remembered by id.
func readout(id: String, text: String, size_px: int, color: Color) -> Label:
	var l := bridge.style.label(text, size_px, color)
	_readouts[id] = l
	return l


# ------------------------------------------------------------------ test hooks (the self-test has no mouse)
## Press the button with that id, as a click would. False if there is none, or it is greyed out.
func press(id: String) -> bool:
	var b: Button = _buttons.get(id)
	if b == null or b.disabled:
		return false
	b.pressed.emit()
	return true


## What the readout (or button) with that id says now.
func shows(id: String) -> String:
	if _readouts.has(id):
		return (_readouts[id] as Label).text
	if _buttons.has(id):
		return (_buttons[id] as Button).text
	return ""


## The ids a test can press.
func ids() -> Array:
	return _buttons.keys()


## Run the action whose label starts so (the self-test's pick, which knows panels by their options' words). A kind
## with actions of its own overrides it; false here.
func choose_label(_label: String) -> bool:
	return false
