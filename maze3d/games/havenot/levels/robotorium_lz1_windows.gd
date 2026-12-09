extends SelfTestPart
## SVELTE's shop windows in Landing Zone 1 and the display that looks deep behind them (Eric, 7 Dec: his flat picture
## of a window display, "turned into something that looks 3d"), checked by script (called by robotorium_lz1_test.gd):
##   The windows run across their cells, wall one side and the shop's doorway the other, the glass between the
##     promenade and the shop.
##   The west display shows all eight cards of the picture, the east seven (its mannequin is one of the shop's own);
##     every card but the back wall is cut out along its outline.
##   The cards stand in order behind the glass, the cubes nearest and the back wall furthest; seen from where the
##     display is made to be seen from (6 m out, at eye height) every card lies within the back wall's outline, and
##     the ones that reach the picture's edges reach the back wall's.
##   The case is solid; the east window's mannequin stands in it, on its floor.
##   The signs over the doors (Eric, 7 Dec: "signs over the doors to the rooms"): every one on the side it is read
##     from, in front of its door's frame, above the opening; SVELTE's branded fascia, its wordmark and its line lit.
##   SVELTE's centrepiece (Eric, 9 Dec: mannequins in evening wear on a lit plate, "visible from the outside and be
##     center in the store"): seen through the doorway from the promenade, its hats' lamps lit. Its two shelving walls
##     (Eric, 9 Dec: "a shelving unit ... that could stand on the side walls", "another shelf for the opposite wall"):
##     one on each, its back to the wall.

const EYE_D := 6.0                     # (kits_robotorium_vitrine.py: EYE_D, EYE)
const EYE := 1.62
const ORDER := ["front", "near_b", "near_a", "figure", "far_c", "far_b", "far_a", "back"]


func run() -> void:
	var cases: Array = level.things_by_tag.get("vitrine", [])
	say(cases.size() == 2, "SVELTE has two window displays (%d)" % cases.size())
	if cases.size() != 2:
		return
	cases.sort_custom(func(a: Node3D, b: Node3D) -> bool: return a.global_position.x < b.global_position.x)
	_windows()
	_cards(cases[0] as Prop, cases[1] as Prop)
	_order(cases[0] as Prop)
	_lined_up(cases[0] as Prop)
	_solid(cases[0] as Prop)
	_mannequin(cases[1] as Prop)
	_over_doors()
	_fascia()
	_centrepiece()
	_shelves()


func _windows() -> void:
	var across := 0
	for c in level.get_children():
		if c is Node3D and str(c.scene_file_path).ends_with("rt_shopfront.glb") and absf(wrapf(c.rotation.y, -PI, PI)) < 0.01:
			across += 1
	say(across == 2, "SVELTE's two windows run across their cells, beside its doorway, glass between the promenade and the shop (%d)" % across)


func _pics(p: Prop) -> Dictionary:
	var out := {}
	for c in p.inst.get_children():
		if str(c.name).begins_with("Picture_"):
			out[str(c.name).trim_prefix("Picture_")] = c
	return out


func _cards(west: Prop, east: Prop) -> void:
	var w := _pics(west)
	var e := _pics(east)
	say(w.size() == 8 and e.size() == 7 and not e.has("figure"), "the west display shows all eight cards, the east seven, without the picture's mannequin (%d, %d)" % [w.size(), e.size()])
	var cut := 0
	for k in w:
		var m := (w[k] as MeshInstance3D).get_surface_override_material(0) as BaseMaterial3D
		if (m.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR) == (k != "back"):
			cut += 1
	say(cut == 8, "  every card but the back wall is cut out along its outline (%d of 8)" % cut)


## How far behind the glass a card stands.
func _depth(p: Prop, q: Node3D) -> float:
	return (p.global_position - q.global_position).dot(p.global_transform.basis.z)


func _order(p: Prop) -> void:
	var pics := _pics(p)
	var ok := true
	var ds: Array = []
	for i in ORDER.size():
		var d := _depth(p, pics[ORDER[i]])
		ds.append("%s %.2f" % [ORDER[i], d])
		ok = ok and d > 0.2 and (i == 0 or d > _depth(p, pics[ORDER[i - 1]]))
	say(ok, "  the cards stand in order behind the glass, the cubes nearest, the back wall furthest (%s)" % ", ".join(ds))


## Where a card's corner, seen from the eye, falls on the back wall: in the back card's own metres from its middle.
func _on_back(eye: Vector3, corner: Vector3, back: MeshInstance3D) -> Vector2:
	var n := back.global_transform.basis.z
	var t := (back.global_position - eye).dot(n) / (corner - eye).dot(n)
	var hit := back.global_transform.affine_inverse() * (eye + (corner - eye) * t)
	return Vector2(hit.x, hit.y)


func _lined_up(p: Prop) -> void:
	var pics := _pics(p)
	var back := pics["back"] as MeshInstance3D
	var half := ((back.mesh as QuadMesh).size / 2.0)
	var eye := p.global_position + p.global_transform.basis.z * EYE_D + Vector3.UP * EYE
	var inside := true
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for k in pics:
		var q := pics[k] as MeshInstance3D
		var s: Vector2 = (q.mesh as QuadMesh).size / 2.0
		for c in [Vector3(-s.x, -s.y, 0), Vector3(s.x, -s.y, 0), Vector3(s.x, s.y, 0), Vector3(-s.x, s.y, 0)]:
			var at := _on_back(eye, q.global_transform * c, back)
			inside = inside and absf(at.x) <= half.x + 0.01 and absf(at.y) <= half.y + 0.01
			if k != "back":
				lo = Vector2(minf(lo.x, at.x), minf(lo.y, at.y))
				hi = Vector2(maxf(hi.x, at.x), maxf(hi.y, at.y))
	var edges := absf(lo.x + half.x) < 0.01 and absf(hi.x - half.x) < 0.01 and absf(lo.y + half.y) < 0.01 and absf(hi.y - half.y) < 0.01
	say(inside and edges, "  seen from 6 m out at eye height the cards line up into the picture: all within the back wall, and the cubes, the sill and the top sphere at its edges (%.3f..%.3f, %.3f..%.3f of ±%.3f, ±%.3f)" % [lo.x, hi.x, lo.y, hi.y, half.x, half.y])


func _solid(p: Prop) -> void:
	var q := PhysicsPointQueryParameters3D.new()
	q.position = p.global_position - p.global_transform.basis.z * 0.9 + Vector3.UP * 1.2
	var hits := pl.get_world_3d().direct_space_state.intersect_point(q)
	say(hits.any(func(h: Dictionary) -> bool: return h["collider"] == p), "  the display case is solid (nobody walks into it from the shop)")


func _mannequin(east: Prop) -> void:
	var ms: Array = level.things_by_tag.get("mannequin", []).filter(func(m: Node3D) -> bool: return m.global_position.distance_to(east.global_position) < 1.5)
	var m: Node3D = ms[0] if ms.size() == 1 else null
	var d := _depth(east, m) if m != null else 0.0
	var y := m.global_position.y if m != null else -1.0
	say(m != null and d > 0.5 and d < 1.2 and absf(y - 0.48) < 0.03, "  the east window's mannequin stands in its case, on its floor (%.2f m behind the glass, %.2f m up)" % [d, y])


func _over_doors() -> void:
	var signs: Array = level.get_children().filter(func(n: Node) -> bool: return n is SignBoard and (n as SignBoard).e.get("over", false))
	var ok: Array = []
	for n in signs:
		var b := n as SignBoard
		var front := b.global_transform.basis.z                     # its face, towards whoever reads it
		var out := (b.global_position - level.center(b.cell)).dot(front)
		var reader := b.cell + Vector2i(roundi(front.x), roundi(front.z))
		if out > 0.38 and out < 0.6 and b.global_position.y > 3.25 and level.is_open(reader.x, reader.y) and level.cell(reader.x, reader.y)["door"] == "":
			ok.append(b.words)
	say(signs.size() == 9 and ok.size() == 9, "a sign over every door, read from the hall: in front of its frame, above the opening (%d of %d: %s)" % [ok.size(), signs.size(), ", ".join(ok)])


func _fascia() -> void:
	var f := thing("svelte_fascia") as Prop
	var lit := 0
	for k in ["logo", "left", "right"]:
		var q := f.inst.get_node_or_null("Picture_" + k) as MeshInstance3D if f != null else null
		var m := q.get_surface_override_material(0) as BaseMaterial3D if q != null else null
		if m != null and m.albedo_texture != null and m.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED:
			lit += 1
	say(lit == 3, "SVELTE's branded fascia: its wordmark over the doorway and its line over each window, lit (%d of 3)" % lit)


func _centrepiece() -> void:
	var g := thing("svelte_gala") as Prop
	if g == null:
		say(false, "SVELTE's centrepiece is there")
		return
	var from := level.center(Vector2i(22, 9)) + Vector3(0, 1.6, 0)          # on the promenade, facing the doorway
	var q := PhysicsRayQueryParameters3D.create(from, g.global_position + Vector3(0, 1.4, 0))
	var hit := pl.get_world_3d().direct_space_state.intersect_ray(q)
	var lamps := 0
	for mi in g.inst.find_children("*", "MeshInstance3D", true, false):
		for i in (mi as MeshInstance3D).mesh.get_surface_count():
			var m := (mi as MeshInstance3D).mesh.surface_get_material(i) as BaseMaterial3D
			if m != null and m.emission_enabled and m.emission_texture != null and m.albedo_texture != null:
				lamps += 1
	say(not hit.is_empty() and hit["collider"] == g and lamps == 1, "SVELTE's evening-wear centrepiece stands in the middle of the shop, seen from the promenade through the doorway, its hats' lamps lit (in sight %.1f m in from the promenade)" % from.distance_to(hit.get("position", from)))


func _shelves() -> void:
	var walls: Array = []
	for n in level.things_by_tag.get("svelte_shelves", []):
		var p := n as Prop
		var into := p.global_transform.basis.z                       # its front, into the shop
		var wall := level.center(level.cell_of(p.global_position + into * 0.5)) - into * 2.0
		if absf((p.global_position - wall).dot(into)) < 0.05 and absf(into.x) > 0.99:
			walls.append("west" if into.x > 0 else "east")
	walls.sort()
	say(walls == ["east", "west"], "SVELTE's two shelving walls stand one down each side wall, backs to it, facing into the shop (%s)" % ", ".join(walls))
