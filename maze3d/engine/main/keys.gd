extends RefCounted
## MainKeys - the actions the game is played with and the keys and buttons that make them (Main defines them once,
## at boot). Keys that do one thing outside play (F4 the performance readout, F9 and F10 save and restore, the
## lighting tests' F1 to F3) are read by the node they belong to, not defined here. The pause screen's Controls list
## (HudScreens.controls) reads the keys from here, so it says what the keys are now.
class_name MainKeys

const KEYS := {"move_forward": [KEY_W, KEY_UP], "move_back": [KEY_S, KEY_DOWN], "move_left": [KEY_A], "move_right": [KEY_D],
	"jump": [KEY_SPACE], "dash": [KEY_SHIFT], "use": [KEY_E], "flashlight": [KEY_F], "map": [KEY_TAB],
	"image_prompt": [KEY_P], "inventory": [KEY_I], "keyring": [KEY_K], "mute": [KEY_M], "tool": [KEY_G]}


static func define() -> void:
	for a in KEYS:
		if not InputMap.has_action(a):
			InputMap.add_action(a)
		for k in KEYS[a]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(a, ev)
	if not InputMap.has_action("fire"):
		InputMap.add_action("fire")
	var mb := InputEventMouseButton.new()
	mb.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("fire", mb)


## The keys and buttons that make an action, as words: "W", "Up", "Left mouse button".
static func names(action: String) -> Array:
	var out: Array = []
	if not InputMap.has_action(action):
		return out
	for ev in InputMap.action_get_events(action):
		if ev is InputEventKey:
			out.append(OS.get_keycode_string(ev.physical_keycode if ev.physical_keycode != KEY_NONE else ev.keycode))
		elif ev is InputEventMouseButton:
			out.append({MOUSE_BUTTON_LEFT: "Left mouse button", MOUSE_BUTTON_RIGHT: "Right mouse button"}.get(ev.button_index, "Mouse button %d" % ev.button_index))
	return out
