extends RefCounted
## HudMessages - the HUD's words over play: messages along the top (Game.say: each fades after a time that grows with
## its length; five at most), the use prompt under the cross hairs ("[E]  Open the locker"), and easy mode's "what is
## that" at the bottom (Game.identified, Identify: a name and its details, gone after nine seconds). Moved out of
## hud.gd (5 Dec) to keep it under its budget.
class_name HudMessages

const KINDS := {"warn": Color(1.0, 0.45, 0.3), "good": Color(0.5, 1.0, 0.6), "key": Color(1.0, 0.9, 0.4),
	"room": Color(0.75, 0.9, 1.0), "broadcast": Color(1.0, 0.6, 0.95)}           # and "loot", the accent

var prompt: Label
var _toasts: VBoxContainer
var _ident: VBoxContainer
var _ident_title: Label
var _ident_detail: Label
var _ident_tw: Tween
var _style: HudStyle


func _init(root: Control, style: HudStyle) -> void:
	_style = style
	_toasts = VBoxContainer.new()
	_toasts.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_toasts.position = Vector2(-360, 70)
	_toasts.custom_minimum_size = Vector2(720, 0)
	_toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_toasts)
	prompt = style.label("", 20, Color.WHITE)
	prompt.set_anchors_preset(Control.PRESET_CENTER)
	prompt.position = Vector2(-300, 70)
	prompt.custom_minimum_size = Vector2(600, 0)
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	root.add_child(prompt)
	_ident = VBoxContainer.new()
	_ident.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_ident.position = Vector2(-460, -190)
	_ident.custom_minimum_size = Vector2(920, 0)
	_ident.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ident.visible = false
	_ident_title = style.label("", 24, style.accent)
	_ident_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_ident.add_child(_ident_title)
	_ident_detail = style.label("", 15, Color(0.92, 0.92, 0.88))
	_ident_detail.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_ident_detail.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ident.add_child(_ident_detail)
	root.add_child(_ident)


func identified(title: String, detail: String) -> void:
	_ident_title.text = title
	_ident_detail.text = detail
	_ident.visible = true
	_ident.modulate.a = 1.0
	if _ident_tw:
		_ident_tw.kill()
	_ident_tw = _ident.create_tween()
	_ident_tw.tween_interval(9.0)
	_ident_tw.tween_property(_ident, "modulate:a", 0.0, 0.8)
	_ident_tw.tween_callback(func(): _ident.visible = false)


func toast(text: String, kind: String) -> void:
	var l := _style.label(text.to_upper() if kind == "room" else text, 26 if kind == "room" else 19, KINDS.get(kind, _style.accent if kind == "loot" else Color.WHITE))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_toasts.add_child(l)
	if _toasts.get_child_count() > 5:
		_toasts.get_child(0).queue_free()
	var tw := l.create_tween()
	tw.tween_interval(2.6 + text.length() * 0.035)
	tw.tween_property(l, "modulate:a", 0.0, 0.6)
	tw.tween_callback(l.queue_free)
