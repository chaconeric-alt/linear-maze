extends RefCounted
## PanelKinds - a panel's `panel` key to the module that draws it (the "Rich panel UI" spec). The engine's own are
## listed here; a game may register its own (register), as it registers nothing else here yet. No `panel`, or "list",
## is today's list of options, which HudPanels draws itself.
class_name PanelKinds

static var _kinds: Dictionary = {"map_board": "res://engine/panels/map_board.gd"}


## A kind of panel and the script of its module (a PanelModule).
static func register(kind: String, script_path: String) -> void:
	_kinds[kind] = script_path


## Is this kind a module (not the list)?
static func is_module(kind: String) -> bool:
	return _kinds.has(kind)


## A new module of that kind, or null.
static func make(kind: String) -> PanelModule:
	if not _kinds.has(kind):
		return null
	var s: Script = load(_kinds[kind])
	return s.new() if s != null else null
