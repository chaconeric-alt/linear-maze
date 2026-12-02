extends Node
## PerfProbe - how long the game's own scripts took in the last frame: the monsters' thinking, the player, the doors,
## traps and the rest, in their physics ticks and their frame. Two markers run before every other node and two after
## (by process priority), and the time between them is the scripts' work; Godot's own physics simulation and drawing
## are not in it (the readout gives drawing as the processor's and graphics card's times). It reads the real clock,
## as a stopwatch must; what it measures is only shown, never acted on, so the game plays the same either way.
class_name PerfProbe

const FIRST := -1000000
const LAST := 1000000

var last_ms := 0.0               # the scripts' time in the last whole frame
var _t0 := 0
var _sum := 0


class Edge extends Node:
	var probe: PerfProbe
	var opens := false

	func _process(_dt: float) -> void:
		probe.mark(false, opens)

	func _physics_process(_dt: float) -> void:
		probe.mark(true, opens)


func _init() -> void:
	name = "PerfProbe"
	process_mode = Node.PROCESS_MODE_ALWAYS
	for opens in [true, false]:
		var e := Edge.new()
		e.probe = self
		e.opens = opens
		e.process_mode = Node.PROCESS_MODE_ALWAYS
		e.process_priority = FIRST if opens else LAST
		e.process_physics_priority = FIRST if opens else LAST
		add_child(e)
	running(false)


## Measure or not (it costs four calls a frame, so it runs only while the numbers are shown).
func running(on: bool) -> void:
	for e in get_children():
		e.set_process(on)
		e.set_physics_process(on)


## An edge of the scripts' work: opening, the clock is read; closing, the time since is added. The frame's own
## (non-physics) closing comes last in a frame, so it hands on the frame's total.
func mark(physics: bool, opens: bool) -> void:
	var now := Time.get_ticks_usec()
	if opens:
		_t0 = now
		return
	_sum += now - _t0
	if not physics:
		last_ms = _sum / 1000.0
		_sum = 0
