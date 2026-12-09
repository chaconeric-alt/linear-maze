extends RefCounted
## PropScreen - what is shown on a prop's own faces: the lettering on its display (a prop entry's "screen", where its
## model's "screen" says: "at", "size", "tilt") and the pictures put on it (an entry's "pictures", slot -> file, on the
## places its model's "pictures" name: a kiosk's brand on its top bar and its advert panel, what it sells on its screen;
## a list of them on one place is shown in turn, PropCycle).
## A picture with "glow" lights itself (its own colours at that brightness: 1 as a screen shows them), and goes dark
## with the prop's power (PropPower: its material is "picture_lit", which the model lists among its "dark"). A place
## with "cut" shows only what the picture's alpha keeps (the cut-out cards of a window display that looks deep). A place
## "turn"ed faces another way than the model's front (a shop header's back, a checkout crown's four sides). Moved
## out of Prop (7 Dec) to keep it in its budget. SPEC.md 2.3, 4.5.
class_name PropScreen

const LIT := "picture_lit"       # a picture that lights itself: a model that runs on power lists this among its "dark"


## Dress a prop as its entry says: its pictures, then its display's words (returned, or null without a display).
static func dress(prop: Prop) -> Label3D:
	var slots: Dictionary = prop.meta.get("pictures", {})
	var given: Dictionary = prop.e.get("pictures", {}) if prop.e.get("pictures") is Dictionary else {}
	for slot in given:
		if slots.has(slot) and (given[slot] is Array or given[slot] is Dictionary):
			PropCycle.attach(prop, slot, given[slot])        # a list of them, shown in turn
		elif slots.has(slot):
			PropScreen.picture(prop, slot, str(given[slot]))
		else:
			push_warning("%s has no place for a picture called %s" % [prop.e.get("prop", "?"), slot])
	if prop.e.has("screen") and prop.meta.has("screen"):
		return PropScreen.make(prop, prop.meta["screen"], Words.text(prop.e["screen"]))
	return null


static func make(prop: Node3D, sc: Dictionary, text: String) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font_size = 28
	l.pixel_size = 0.0022
	l.width = sc["size"][0] / 0.0022 * 0.9
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.modulate = Color(0.5, 1.0, 0.9)
	l.shaded = false
	l.position = LM.vec(sc["at"]) + Vector3(0, 0, 0.012)
	l.rotation.x = deg_to_rad(sc.get("tilt", 0.0))
	prop.add_child(l)
	return l


## Put the picture `file` (from the game's folder: "pictures/rt_brand_volt_top.png") on the model's place `slot`, a
## quad of its size a hair in front of it, and return it (null, warned of, if the picture is not there). Put again,
## it replaces what was there.
static func picture(prop: Prop, slot: String, file: String) -> MeshInstance3D:
	var path := file if file.begins_with("res://") else str(LM.game.get("root", "res://")) + file
	if not ResourceLoader.exists(path):
		push_warning("%s: no picture %s" % [prop.e.get("prop", "?"), path])
		return null
	var sp: Dictionary = prop.meta["pictures"][slot]
	var name := "Picture_" + slot
	if prop.inst.has_node(name):
		prop.inst.get_node(name).free()
	var tex := load(path) as Texture2D
	var q := MeshInstance3D.new()
	q.name = name
	var quad := QuadMesh.new()
	quad.size = Vector2(float(sp["size"][0]), float(sp["size"][1]))
	q.mesh = quad
	var glow := float(sp.get("glow", 0.0))
	var m := StandardMaterial3D.new()
	m.resource_name = LIT if glow > 0.0 else "picture"
	m.albedo_texture = tex
	m.roughness = 0.45
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if glow > 0.0:                                   # lit from behind, as a sign or a screen is: its own colours, at
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED      # that brightness, whatever light falls on it
		m.albedo_color = Color(glow, glow, glow)
	if sp.get("cut", false):                         # a cut-out: its alpha is its outline (a card of a deep display)
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.5
	q.set_surface_override_material(0, m)            # (not material_override: PropPower swaps surface materials)
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var b := Basis(Vector3.UP, deg_to_rad(sp.get("turn", 0.0))) * Basis(Vector3.RIGHT, deg_to_rad(sp.get("tilt", 0.0)))
	q.basis = b                                      # "turn": a place on its side or its back (a header's two faces)
	q.position = LM.vec(sp["at"]) + b * Vector3(0, 0, 0.004)
	prop.inst.add_child(q)
	return q
