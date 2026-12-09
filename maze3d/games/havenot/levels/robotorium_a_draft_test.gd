extends SelfTestPart
## The Robotorium's Concourse A drafted as test bays (Eric, 9 Dec: "create a draft of of Area A for us to try out a
## series of basic stores / bays"; tools/levels/robotorium_a_draft.py, retail_layouts.py), checked by script. It runs
## instead of the standard parts (made for whole levels: nothing here fights, and there is no way out yet), then the
## standard parts that fit: movement, reach, what E names, pictures, the plaques' panels.
##   Every bay is there, laid out its own way, with its plaque, and every shop fixture of the kit stands somewhere (the
##     clothing stores' too: A3 is a clothes shop, A6 and A8 have dress forms, racks and mirrors).
##   Every fixture stands inside its bay, clear of its walls, and no two fixtures overlap (their collision boxes, as
##     placed and turned); every open cell of every bay can be walked to from its door (the diagonal bay through the
##     gaps at its runs' corners).
##   The headers face out both ways (a picture place turned 180 degrees faces the model's back); every end unit faces
##     out along its run, into an aisle, not into the next section.
##   Every bay has somewhere to pay; the big ones (the loop, the department store) more than one.
##   The goods put in cases, cabinets and on plinths sit on their places; the towers' carousels and the
##     fabricators' plates turn.
##   Each shop wears its colour scheme (Eric, 9 Dec: "stores will have different branding and colors"): its fixtures'
##     navy, cream, steel, lights and goods dressed in the scheme's materials, none left in the house's; two shops'
##     gondolas look different; the plaques, not a shop's, stay the house's.

const BAYS := {"a1": "grid", "a2": "loop", "a3": "free_flow", "a4": "herringbone", "a5": "diagonal", "a6": "boutique",
	"a7": "angular", "a8": "mixed"}
const FIXTURES := ["rt_shop_gondola", "rt_shop_gondola_end", "rt_shop_gondola_tall", "rt_shop_gondola_tall_end",
	"rt_shop_gondola_picked", "rt_shop_wall_bay", "rt_shop_wall_bay_short", "rt_shop_wall_bay_picked", "rt_shop_endcap",
	"rt_shop_cabinet", "rt_shop_case", "rt_shop_tower", "rt_shop_table", "rt_shop_plinths", "rt_shop_rail",
	"rt_shop_rail_round", "rt_shop_bin", "rt_shop_marker", "rt_shop_queue", "rt_shop_checkout", "rt_shop_checkout_one",
	"rt_shop_fabricator", "rt_shop_print_bar", "rt_shop_gallery_rail", "rt_shop_arch_rack", "rt_shop_waterfall",
	"rt_shop_dress_forms", "rt_shop_wardrobe", "rt_shop_fitting_room", "rt_shop_mirror", "rt_shop_poster_stand"]


func replaces_standard() -> bool:
	return true


func run() -> void:
	await frames(20)
	_bays()
	_inside_and_apart()
	_walkable()
	_headers()
	_ends()
	_checkouts()
	_goods()
	_schemes()
	await _turning()
	Game.hud.begin_play()
	go(Vector2i(3, 9))
	look_at(level.center(Vector2i(10, 9)))
	await frames(5)
	for p in ["shadows", "movement", "reach", "identify", "pictures", "containers"]:
		await runner.part(p).run()


func _props(tag: String) -> Array:
	return level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return n is Prop)


func _bays() -> void:
	var seen := {}
	for key in BAYS:
		var ps: Array = _props(key)
		for p in ps:
			seen[p.e["prop"]] = true
		var plaque: Array = _props(key + "_plaque")
		var use: Dictionary = plaque[0].e.get("use", {}) if plaque.size() == 1 else {}
		say(ps.size() >= 6 and plaque.size() == 1 and use.get("type", "") == "read",
			"bay %s (%s): %d fixtures, its plaque reads" % [key, BAYS[key], ps.size()])
	var missing: Array = FIXTURES.filter(func(m: String) -> bool: return not seen.has(m))
	say(missing.is_empty(), "every shop fixture of the kit stands in a bay (%d kinds; missing %s)" % [FIXTURES.size(), missing])


## A fixture's collision box as four corners on the floor (x, z), as placed and turned.
func _corners(p: Prop) -> Array:
	var s: Array = p.meta.get("solid", [0, 0, 0])
	var out: Array = []
	for c in [Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(1, 0, 1), Vector3(-1, 0, 1)]:
		var w: Vector3 = p.global_transform * Vector3(c.x * s[0] / 2.0, 0, c.z * s[2] / 2.0)
		out.append(Vector2(w.x, w.z))
	return out


## Do two convex outlines overlap by more than `slack` metres (separating axes)?
func _overlap(a: Array, b: Array, slack := 0.03) -> bool:
	for poly in [a, b]:
		for i in poly.size():
			var edge: Vector2 = poly[(i + 1) % poly.size()] - poly[i]
			var ax := Vector2(-edge.y, edge.x).normalized()
			var amin := INF
			var amax := -INF
			var bmin := INF
			var bmax := -INF
			for q in a:
				amin = minf(amin, ax.dot(q))
				amax = maxf(amax, ax.dot(q))
			for q in b:
				bmin = minf(bmin, ax.dot(q))
				bmax = maxf(bmax, ax.dot(q))
			if amax - slack <= bmin or bmax - slack <= amin:
				return false
	return true


func _inside_and_apart() -> void:
	for key in BAYS:
		var cells: Array = level.data.get("tags", {}).get(key + "_cells", [])
		var lo := Vector2(INF, INF)
		var hi := Vector2(-INF, -INF)
		for c in cells:
			lo = Vector2(minf(lo.x, c[0] * 4.0), minf(lo.y, c[1] * 4.0))
			hi = Vector2(maxf(hi.x, c[0] * 4.0 + 4.0), maxf(hi.y, c[1] * 4.0 + 4.0))
		var ps: Array = _props(key) + _props(key + "_plaque")
		var out: Array = []
		var hits: Array = []
		for i in ps.size():
			var a: Array = _corners(ps[i])
			for q in a:
				if q.x < lo.x + 0.02 or q.y < lo.y + 0.02 or q.x > hi.x - 0.02 or q.y > hi.y - 0.02:
					out.append("%s at %s" % [ps[i].e["prop"], ps[i].e["at"]])
					break
			for j in range(i + 1, ps.size()):
				if _overlap(a, _corners(ps[j])):
					hits.append("%s/%s at %s, %s" % [ps[i].e["prop"], ps[j].e["prop"], ps[i].e["at"], ps[j].e["at"]])
		say(out.is_empty() and hits.is_empty(), "bay %s: every fixture inside it, clear of its walls, none overlapping (outside %s; overlapping %s)" % [key, out, hits])


func _walkable() -> void:
	for key in BAYS:
		var cells: Array = level.data.get("tags", {}).get(key + "_cells", [])
		var door: Array = level.data.get("tags", {}).get(key + "_door", [])[0]
		var from: Vector3 = level.center(Vector2i(door[0], door[1]))
		var bad: Array = []
		var open := 0
		for c in cells:
			var p := Vector2i(c[0], c[1])
			if level.is_blocked(p):
				continue
			open += 1
			if level.path(from, level.center(p)).is_empty():
				bad.append(p)
		say(open > 0 and bad.is_empty(), "bay %s: all %d open cells can be walked to from its door (not %s)" % [key, open, bad])


func _headers() -> void:
	var n := 0
	var bad: Array = []
	for key in BAYS:
		for p in _props(key):
			if not str(p.e["prop"]).begins_with("rt_shop_gondola"):
				continue
			var a: Node3D = p.inst.get_node_or_null("Picture_top")
			var b: Node3D = p.inst.get_node_or_null("Picture_top_b")
			n += 1
			if a == null or b == null:
				bad.append(p.e["at"])
				continue
			var na: Vector3 = a.global_transform.basis.z
			var nb: Vector3 = b.global_transform.basis.z
			var mid: Vector3 = p.global_position
			if na.dot(nb) > -0.99 or na.dot(a.global_position - mid) <= 0.0 or nb.dot(b.global_position - mid) <= 0.0:
				bad.append(p.e["at"])
	say(n > 20 and bad.is_empty(), "every gondola's header shows its category both ways, each face looking out (%d; wrong at %s)" % [n, bad])


func _ends() -> void:
	var runs := {}
	for key in BAYS:
		for p in _props(key):
			if str(p.e["prop"]).begins_with("rt_shop_gondola"):
				runs[level.cell_of(p.global_position)] = true
	var n := 0
	var bad: Array = []
	for key in BAYS:
		for p in _props(key):
			if not str(p.e["prop"]).ends_with("_end"):
				continue
			n += 1
			var pic: Node3D = p.inst.get_node_or_null("Picture_end")
			if pic == null:
				bad.append(p.e["at"])
				continue
			var out: Vector3 = pic.global_transform.basis.z
			var next: Vector2i = level.cell_of(p.global_position + Vector3(out.x, 0, out.z).normalized() * 4.0)
			if runs.has(next) or out.dot(pic.global_position - p.global_position) <= 1.0:
				bad.append(p.e["at"])
	say(n >= 8 and bad.is_empty(), "every end unit faces out along its run into an aisle (%d; wrong at %s)" % [n, bad])


func _checkouts() -> void:
	var places := {}
	for key in BAYS:
		places[key] = _props(key).filter(func(p: Prop) -> bool: return str(p.e["prop"]).begins_with("rt_shop_checkout")).size()
	var every: bool = places.values().all(func(v: int) -> bool: return v >= 1)
	say(every and places["a2"] >= 2 and places["a8"] >= 3, "every bay has somewhere to pay, the big ones more than one (%s)" % places)


func _goods() -> void:
	var want := 0
	for key in BAYS:
		for p in _props(key):
			want += mini(p.e.get("holds", []).size(), p.meta.get("slots", []).size())
	var got := 0
	for c in level.get_children():
		if c is Pickup:
			got += 1
	say(want > 20 and got >= want, "the goods put in cases, cabinets and on plinths are on their places (%d of %d)" % [got, want])


func _turning() -> void:
	var parts: Array = []
	for key in BAYS:
		for p in _props(key):
			for part in ["carousel", "plate"]:
				var nd: Node3D = p.inst.find_child(part, true, false)
				if nd != null:
					parts.append([nd, nd.global_transform.basis])
	await frames(30)
	var still: Array = parts.filter(func(q: Array) -> bool: return (q[0] as Node3D).global_transform.basis.is_equal_approx(q[1]))
	say(parts.size() >= 10 and still.is_empty(), "the towers' carousels and the fabricators' plates turn (%d turning, %d still)" % [parts.size(), still.size()])


## The names of the materials a prop's surfaces wear (an override where there is one).
func _worn(n: Node, out: Dictionary) -> Dictionary:
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var m: Material = mi.get_surface_override_material(i)
			if m == null:
				m = mi.mesh.surface_get_material(i)
			if m != null:
				out[m.resource_name] = true
	for c in n.get_children():
		_worn(c, out)
	return out


func _schemes() -> void:
	var house := ["rt_navy", "rt_cream", "rt_steel", "glow_cyan", "rt_goods"]
	var looks := {}
	for key in BAYS:
		var n := 0
		var bad: Array = []
		var scheme := ""
		for p in _props(key):
			scheme = str(p.e.get("scheme", ""))
			var worn := _worn(p.inst, {})
			var left: Array = house.filter(func(m: String) -> bool: return worn.has(m))
			if scheme == "" or not worn.has("rt_sc_%s_base" % scheme) or not left.is_empty():
				bad.append("%s at %s (%s)" % [p.e["prop"], p.e["at"], left])
			n += 1
			if str(p.e["prop"]) == "rt_shop_gondola" or str(p.e["prop"]) == "rt_shop_wall_bay":
				looks[scheme] = worn.keys()
		say(n > 5 and bad.is_empty(), "bay %s wears its scheme, %s: %d fixtures, none in the house's colours (wrong: %s)" % [key, scheme, n, bad])
	var plaque: Prop = _props("a1_plaque")[0]
	say(looks.size() >= 6 and looks.get("custodial", []) != looks.get("coolant", []) and _worn(plaque.inst, {}).has("rt_navy"),
		"two shops' shelves look different (%d schemes seen); the plaques stay the house's" % looks.size())
