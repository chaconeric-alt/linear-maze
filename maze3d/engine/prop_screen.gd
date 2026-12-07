extends RefCounted
## PropScreen - the lettering on a prop's own display (a prop entry's "screen", where its model's "screen" says: "at",
## "size", "tilt"). Moved out of Prop (7 Dec) to keep it in its budget. SPEC.md 4.5.
class_name PropScreen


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
