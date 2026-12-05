extends Control
## PanelMapView - a whole storey of the level as a security console sees it (the "Rich panel UI" spec's MapView):
## every room in its trim colour (a sector's colour), the doors, each area's name over it, and symbols drawn fresh
## each refresh: the base's devices (lit while their systems let them work), its robots and soldiers, the monsters
## (only where the base's sensors see them, if the layer says so), the player, and a klaxon's rings spreading from
## where it sounded. Drawn to a view (zoom, offset) from a PanelZoomPane, so the words and symbols stay their size.
class_name PanelMapView

const CELL := 16.0                # a cell's size at zoom 1, in the content's own pixels
const RING_FRAMES := 150          # how long a klaxon's rings spread (physics frames)

var zoom := 1.0
var offset := Vector2.ZERO
var font: Font
var accent := Color(0.2, 0.9, 0.8)
var symbols: Array = []           # [{"at": Vector2 cells, "symbol": "device"|"robot"|"monster", "on", "hunting"}]
var labels: Array = []            # [{"at": Vector2 cells, "text" (always), "sub" (once zoomed in far enough), "color"}]
var _cells: Array = []            # [[Vector2i, Color], ...]: the storey, worked out once
var _rings: Array = []            # [[Vector2 cells, first frame], ...]
var _you := Vector3.ZERO
var _storey := 0


## The storey to draw, read from the level once: each open cell's colour (its room's trim, darkened, so the symbols
## stand out; a door lighter).
func load_storey(lv: Level, storey: int) -> Vector2:
	_storey = storey
	_cells.clear()
	for y in lv.h:
		for x in lv.w:
			if not lv.is_open(x, y, storey):
				continue
			var p := Vector2i(x, y)
			var tr := lv.trim_color(lv.cell(x, y, storey)["room"])
			var col := Color(0.32, 0.36, 0.38) if tr.a <= 0.0 else Color(tr.r * 0.55, tr.g * 0.55, tr.b * 0.55)
			var dk: Variant = p if storey == 0 else Vector3i(x, y, storey)
			if (lv.doors if storey == 0 else lv.doors_up).has(dk):
				col = col.lightened(0.45)
			_cells.append([p, col])
	return Vector2(lv.w, lv.h) * CELL


func view_changed(z: float, o: Vector2) -> void:
	zoom = z
	offset = o
	queue_redraw()


## Where the player is (a world position), for the arrow.
func set_you(pos: Vector3, facing: float) -> void:
	_you = Vector3(pos.x, pos.z, facing)


## A klaxon sounded at these cells: rings spread from each.
func ring(cells: Array) -> void:
	for c in cells:
		_rings.append([Vector2(c) + Vector2(0.5, 0.5), Engine.get_physics_frames()])


## A point in cells, on the pane.
func to_pane(p: Vector2) -> Vector2:
	return offset + p * CELL * zoom


func _draw() -> void:
	var u := CELL * zoom
	var gap := 1.0 if u > 10.0 else 0.0
	for c in _cells:
		draw_rect(Rect2(to_pane(Vector2(c[0])), Vector2(u - gap, u - gap)), c[1])
	_draw_rings()
	for s in symbols:
		_draw_symbol(s)
	for l in labels:
		_word(str(l["text"]), to_pane(l["at"]), 22, l["color"])
		if u >= 13.0 and str(l.get("sub", "")) != "":           # the name too, once there is room for it
			_word(str(l["sub"]), to_pane(l["at"]) + Vector2(0, 20), 14, l["color"])
	_draw_you()


## Words centred on a point, outlined so they read over any colour.
func _word(text: String, at: Vector2, sz: int, c: Color) -> void:
	var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
	var p := at - Vector2(w / 2, -sz * 0.35)
	draw_string_outline(font, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 5, Color(0, 0, 0, 0.9))
	draw_string(font, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c)


func _draw_symbol(s: Dictionary) -> void:
	var at := to_pane(s["at"])
	match s["symbol"]:
		"device":
			var c := Color(1.0, 0.7, 0.15) if s.get("on", true) else Color(0.45, 0.45, 0.45)
			draw_colored_polygon(PackedVector2Array([at + Vector2(0, -5), at + Vector2(5, 4), at + Vector2(-5, 4)]), c)
		"robot":
			draw_rect(Rect2(at - Vector2(4, 4), Vector2(8, 8)), Color(0.35, 0.75, 1.0))
			draw_rect(Rect2(at - Vector2(4, 4), Vector2(8, 8)), Color(0, 0, 0, 0.8), false, 1.0)
		"monster":
			var red := Color(1.0, 0.18, 0.12)
			if s.get("hunting", false):
				var beat := float(Engine.get_physics_frames() % 72) / 72.0
				draw_arc(at, 4.0 + beat * 9.0, 0, TAU, 18, Color(red.r, red.g, red.b, 0.9 * (1.0 - beat)), 2.0)
			draw_colored_polygon(PackedVector2Array([at + Vector2(0, -6), at + Vector2(6, 0), at + Vector2(0, 6), at + Vector2(-6, 0)]), red)


func _draw_rings() -> void:
	var now := Engine.get_physics_frames()
	var keep: Array = []
	for r in _rings:
		var age := float(now - int(r[1])) / RING_FRAMES
		if age > 1.0:
			continue
		keep.append(r)
		for k in 3:
			var t := fmod(age * 2.0 + k / 3.0, 1.0)
			draw_arc(to_pane(r[0]), 6.0 + t * 90.0 * maxf(zoom, 0.5), 0, TAU, 40, Color(1.0, 0.85, 0.2, (1.0 - t) * (1.0 - age)), 2.0)
	_rings = keep


func _draw_you() -> void:
	var at := to_pane(Vector2(_you.x, _you.y) / (Game.level as Level).C) if Game.level != null else Vector2.ZERO
	var fwd := Vector2(-sin(_you.z), -cos(_you.z))
	var side := Vector2(-fwd.y, fwd.x)
	draw_colored_polygon(PackedVector2Array([at + fwd * 9, at - fwd * 6 + side * 6, at - fwd * 6 - side * 6]), Color.WHITE)
