extends RefCounted
## MainKeys - the actions the game is played with and the keys and buttons that make them (Main defines them once,
## at boot). Keys that do one thing outside play (F4 the performance readout, F9 and F10 save and restore, the
## lighting tests' F1 to F3) are read by the node they belong to, not defined here.
class_name MainKeys


static func define() -> void:
	var keys := {"move_forward": [KEY_W, KEY_UP], "move_back": [KEY_S, KEY_DOWN], "move_left": [KEY_A], "move_right": [KEY_D],
		"jump": [KEY_SPACE], "dash": [KEY_SHIFT], "use": [KEY_E], "flashlight": [KEY_F], "map": [KEY_TAB],
		"image_prompt": [KEY_P], "inventory": [KEY_I]}
	for a in keys:
		if not InputMap.has_action(a):
			InputMap.add_action(a)
		for k in keys[a]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(a, ev)
	if not InputMap.has_action("fire"):
		InputMap.add_action("fire")
	var mb := InputEventMouseButton.new()
	mb.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("fire", mb)
