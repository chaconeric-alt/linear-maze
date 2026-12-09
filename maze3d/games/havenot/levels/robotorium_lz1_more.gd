extends SelfTestPart
## SVELTE and the High Fashion Monoids in Landing Zone 1 (Eric, 7 Dec), played by script (called by
## robotorium_lz1_test.gd):
##   The booth: its SVELTE sign's picture over its doors; its card reads in the words file's words.
##   The line: the regular Monoids waiting are stood down (off duty) and lined up front first, closer than a cell.
##   The remake: the one at the front goes into the booth and is gone, and out steps a High Fashion Monoid (the
##     bare chassis first), the event saying so; the line moves up; the new one goes off on its promenade.
##   The mannequins: four, each with its look's colour map.
##   Its racks (Eric, 9 Dec: "update Svelt to have some of these fixtures of the appropriate color scheme"): the
##     clothing fixtures in its own scheme, Dusk and Pearl, its clothes in its colours, its signs up, its lookbooks in
##     turn, Eric's luxury windows in lightboxes (9 Dec); the way out of the booth left clear.
##   The High Fashion Monoids: their lamps lit; one looks the player over and walks off when they linger; one runs
##     when the player comes right up to it; neither hurts them; hurt by the player, one fights back.


func run() -> void:
	await _booth()
	await _remake()
	_mannequins()
	_fixtures()
	_lamps()
	await _aloof()
	await _runs()
	await _fights_back()


func _booth() -> void:
	var b := thing("svelte_booth") as Prop
	var pic := b.inst.get_node_or_null("Picture_top") as MeshInstance3D
	say(pic != null and pic.visible, "SVELTE's body booth carries its sign's picture over its doors")
	pl.global_position = b.global_position + b.global_transform.basis.z * 2.4
	b.use(pl)
	await frames(5)
	var spec: Dictionary = Game.interaction.spec
	say(Game.hud.in_panel() and str(spec.get("text", "")).contains("MONOIDS ONLY") and not str(spec).contains("@rt."),
		"  its card reads in the words file's words (%s)" % str(spec.get("title", "")))
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	pl.global_position = level.center(Vector2i(15, 16), 0.05)        # out of the way, in the arrival hall
	await frames(5)


func _remake() -> void:
	var b := thing("svelte_booth") as Prop
	var rm := b.get_node("Remake") as PropRemake
	var line0: Array = rm.line.duplicate()
	var lined: bool = line0.size() == 3 and line0.all(func(a: Actor) -> bool: return a.off_duty)
	await frames(240)                                # they get to their places
	var gaps: Array = []
	for i in range(1, line0.size()):
		gaps.append(snappedf((line0[i] as Actor).global_position.distance_to((line0[i - 1] as Actor).global_position), 0.1))
	say(lined and gaps.all(func(g: float) -> bool: return g < 2.6),
		"three regular Monoids wait in line for SVELTE's booth, stood down, front first (%s m apart)" % str(gaps))
	var made: Array = []
	var heard := func(p: Dictionary) -> void: made.append(p)
	Events.on("robot.remade", heard)
	var first: Actor = line0[0] if not line0.is_empty() else null
	var n := 0
	while made.is_empty() and n < 2400:
		await frames(10)
		n += 10
	Events.off("robot.remade", heard)
	var out: Array = level.actors.filter(func(a: Variant) -> bool:
		return is_instance_valid(a) and not a.dead and str(a.e.get("actor", "")) == "rt_hfm_stylish")
	var near_front := not out.is_empty() and (out[0] as Actor).global_position.distance_to(rm.front()) < 1.5
	say(not made.is_empty() and str(made[0].get("to", "")) == "rt_hfm_stylish" and not is_instance_valid(first) and near_front,
		"  the front one goes in and is gone, and out steps a High Fashion Monoid, the bare chassis (%.1f s; %s)" % [n / 60.0, str(made)])
	await frames(480)
	var left := rm.line.filter(func(a: Variant) -> bool: return is_instance_valid(a))
	var front_d: float = (left[0] as Actor).global_position.distance_to(rm.front()) if not left.is_empty() else INF
	say(left.size() == 2 and front_d < 3.6, "  the line moves up: two left, the front one %.1f m from the booth" % front_d)
	var gone := (out[0] as Actor).global_position.distance_to(rm.front()) if not out.is_empty() else 0.0
	say(gone > 3.0 and (out[0] as Actor).patrol != null, "  and the new one goes off on its promenade (%.1f m off)" % gone)


func _mannequins() -> void:
	var ms: Array = level.things_by_tag.get("mannequin", [])
	var dressed := ms.filter(func(p: Node) -> bool: return _materials(p).any(func(m: BaseMaterial3D) -> bool: return m.albedo_texture != null))
	say(ms.size() == 4 and dressed.size() == 4, "four High Fashion Monoids stand as mannequins, each in its look (%d of %d)" % [dressed.size(), ms.size()])


func _fixtures() -> void:
	var ps: Array = level.things_by_tag.get("svelte_fixtures", []).filter(func(n: Node) -> bool: return n is Prop)
	var house := ["rt_navy", "rt_cream", "rt_steel", "glow_cyan", "rt_goods"]
	var bad: Array = []
	var clothes := 0
	var kinds := {}
	for p in ps:
		var worn: Array = _names(p)
		kinds[p.e["prop"]] = true
		clothes += 1 if worn.has("rt_goods_svelte") else 0
		if p.e.get("scheme", "") != "svelte" or not worn.has("rt_sc_svelte_base") or house.any(func(m: String) -> bool: return worn.has(m)):
			bad.append(p.e["prop"])
	say(kinds.size() == 9 and bad.is_empty() and clothes >= 4,
		"SVELTE's floor: %d clothing fixtures in its own colours, Dusk and Pearl, %d hung with its clothes (wrong: %s)" % [ps.size(), clothes, bad])
	var shown: Array = []
	for want in [["rt_shop_gallery_rail", "top"], ["rt_shop_fitting_room", "top"], ["rt_shop_poster_stand", "poster"],
			["rt_shop_waterfall", "top_b"], ["rt_shop_lightbox", "art"]]:
		for p in ps:
			var pic: Node3D = p.inst.get_node_or_null("Picture_" + want[1]) if p.e["prop"] == want[0] else null
			if pic != null and pic.visible:
				shown.append(want[0])
	var poster: Array = ps.filter(func(p: Prop) -> bool: return p.e["prop"] == "rt_shop_poster_stand")
	var cycle: PropCycle = poster[0].get_node_or_null("Cycle_poster") if poster.size() == 1 else null
	var clear := [Vector2i(22, 14), Vector2i(22, 15), Vector2i(23, 12), Vector2i(23, 14)].all(func(c: Vector2i) -> bool: return not level.is_blocked(c))
	say(shown.size() == 6 and cycle != null and cycle.textures.size() == 3 and clear,
		"  its evening wear header, fitting room sign, promotion, Eric's two luxury windows in lightboxes and its three lookbooks in turn up (%s); the way out of the booth clear" % [shown])


func _lamps() -> void:
	var hf := thing("hfm_catwalk") as Actor
	var lit := _materials(hf.vis).any(func(m: BaseMaterial3D) -> bool: return m.emission_enabled and m.emission_texture != null)
	say(lit, "a High Fashion Monoid's red lamps are lit (its material gives light from its lamp map)")


## The names of every material drawn under `root`, shader materials too (a scheme's worn panels are).
func _names(root: Node) -> Array:
	var out: Array = []
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		stack.append_array(n.get_children())
		var mi := n as MeshInstance3D
		if mi != null and mi.mesh != null:
			for s in mi.mesh.get_surface_count():
				var m := mi.get_active_material(s)
				if m != null:
					out.append(m.resource_name)
	return out


## Every material drawn on the meshes under `root`.
func _materials(root: Node) -> Array:
	var out: Array = []
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		stack.append_array(n.get_children())
		var mi := n as MeshInstance3D
		if mi != null and mi.mesh != null:
			for s in mi.mesh.get_surface_count():
				var m := mi.get_active_material(s) as BaseMaterial3D
				if m != null:
					out.append(m)
	return out


## Stand by one on the catwalk: it looks them over, and when they linger, walks off.
func _aloof() -> void:
	var hf := thing("hfm_catwalk") as Actor
	var hp0: float = pl.hp
	var to := Vector3(hf.global_position.x - pl.global_position.x, 0, hf.global_position.z - pl.global_position.z)
	pl.global_position = hf.global_position - to.normalized() * 2.6 + Vector3(0, 0.05, 0)
	var stopped := false
	var n := 0
	while not hf.aloof.going() and n < 360:
		stopped = stopped or hf.aloof.near_t > 0.5
		await frames(5)
		n += 5
	var at := pl.global_position
	await frames(420)
	var off := Vector2(hf.global_position.x - at.x, hf.global_position.z - at.z).length()
	say(stopped and off > 5.0 and pl.hp >= hp0 and not hf.awake,
		"one on the catwalk looks the player over, then walks off when they linger (%.1f s, now %.1f m off), hurting nobody" % [n / 60.0, off])


## Walk right up to one in the hall: it runs.
func _runs() -> void:
	var hf := thing("hfm_hall") as Actor
	pl.global_position = hf.global_position + Vector3(0.9, 0.05, 0)
	var ran := false
	for i in 90:
		await frames(1)
		ran = ran or (hf.aloof.running() and hf.anim != null and hf.anim.current_animation == "run")
	say(ran, "  one in the hall runs off, holding its disc on, when the player comes right up to it")


## Hurt by the player, it fights back (it is at war with them from then on), with its glare.
func _fights_back() -> void:
	var hf := thing("hfm_hall") as Actor
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	pl.global_position = hf.global_position + Vector3(6.0, 0.05, 0)
	await frames(30)
	hf.hurt(5.0, {"by": pl, "type": "bullet", "from": pl.global_position})
	var shots := 0
	var n := 0
	while n < 600 and shots == 0:
		await frames(5)
		n += 5
		shots = level.get_children().filter(func(c: Node) -> bool: return c is Projectile and is_instance_valid((c as Projectile).by) and (c as Projectile).by == hf).size()
	say(hf.target() == pl and shots > 0, "  hurt by the player, a High Fashion Monoid fights back with its glare (%.1f s)" % (n / 60.0))
	hf.hurt(1.0e9, {"type": "test"})                 # (so it does not go on shooting through the rest)
	await frames(10)
