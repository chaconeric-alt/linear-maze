extends RefCounted
## PanelPicture - a picture in a panel: a .png or .jpg from the game's files (a logo, a schematic, a camera still),
## named by a panel's `picture`, or an option's, shown in its own place with what that option says (the panel's own
## stays, unless the two want the same place) (SPEC.md 4.12, "Pictures"). The
## first control of the panel toolkit of the "Rich panel UI" spec (5 Dec): the panel host lays out what this makes.
##
## `picture` is a file, "pictures/carbon_house.png" (from the game's folder; "res://" or "user://" as written), or
## {"file", "at", "height", "width", "caption"}: `at` "top" (over the kicker: a letterhead, the default), "side" (left of
## the text) or "bottom" (under the text: a schematic, a still); `height` for top and bottom, `width` for side (its height
## follows the picture's shape); `caption`, a line under it.
class_name PanelPicture

const PLACES := ["top", "side", "bottom"]
const HEIGHT := {"top": 120.0, "bottom": 300.0}
const SIDE_WIDTH := 220.0

static var _cache: Dictionary = {}       # path -> Texture2D (or null: looked for and not there)


## What a `picture` value asks for, made whole: a bare file name becomes {"file": it}; anything else, nothing.
static func read(v: Variant) -> Dictionary:
	if v is String and v != "":
		return {"file": v}
	if v is Dictionary and v.has("file"):
		return v
	return {}


## Where it goes in the panel: "top", "side" or "bottom".
static func place(v: Variant) -> String:
	var at := str(read(v).get("at", "top"))
	return at if at in PLACES else "top"


## The pictures to show, by place: the panel's own, and over it in its place the chosen option's.
static func by_place(panel: Variant, answer: Variant) -> Dictionary:
	var out := {}
	for v in [panel, answer]:
		if not read(v).is_empty():
			out[place(v)] = v
	return out


## The path of a picture named in a game's data: from the game's folder unless it says where.
static func path_of(file: String) -> String:
	if file.begins_with("res://") or file.begins_with("user://"):
		return file
	return str(LM.game.get("root", "res://")) + file


## The picture as a texture, or null. One the editor has imported comes through the resource loader (as it will in a
## build of the game); a file dropped into the game's folder and not imported yet is read as it is.
static func texture(file: String) -> Texture2D:
	var p := path_of(file)
	if _cache.has(p):
		return _cache[p]
	var t: Texture2D = null
	if ResourceLoader.exists(p, "Texture2D"):
		t = load(p) as Texture2D
	elif FileAccess.file_exists(p):
		var img := Image.load_from_file(p)
		if img != null and not img.is_empty():
			img.generate_mipmaps()
			t = ImageTexture.create_from_image(img)
	_cache[p] = t
	return t


## A control showing the picture `v` asks for (with its caption, if it has one), sized for its place; null when it
## names nothing that loads. Its picture is the TextureRect named "Picture_" and its place (Picture_top).
static func make(v: Variant, style: HudStyle) -> Control:
	var p := read(v)
	var tex := texture(str(p.get("file", "")))
	if tex == null:
		return null
	var at := place(v)
	var r := TextureRect.new()
	r.name = "Picture_" + at                    # one name per place: two pictures side by side keep theirs
	r.texture = tex
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS    # drawn smaller than it is: keep small lettering clean
	if at == "side":
		var w := clampf(float(p.get("width", SIDE_WIDTH)), 80.0, 320.0)
		r.custom_minimum_size = Vector2(w, minf(w * tex.get_height() / maxf(1.0, tex.get_width()), 420.0))
	else:
		r.custom_minimum_size = Vector2(0, clampf(float(p.get("height", HEIGHT[at])), 32.0, 480.0))
	if not p.has("caption"):
		return r
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	box.add_child(r)
	var cap := style.label(str(p["caption"]), 13, Color(0.6, 0.8, 0.78))
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cap.custom_minimum_size = Vector2(r.custom_minimum_size.x, 0)
	box.add_child(cap)
	return box


## The pictures a level's panels name that are not in the game's files: its things' `use` and `talk`, and their
## options' (the registry reports them with the schema's warnings).
static func missing(lv: Dictionary) -> Array:
	var out: Array = []
	var entries: Array = lv.get("things", []).duplicate()
	entries.append_array((lv.get("objectLegend", {}) as Dictionary).values())
	for e in entries:
		if not e is Dictionary:
			continue
		for block in [e.get("use"), e.get("talk")]:
			for v in named(block):
				out.append("level '%s', thing at %s: no picture '%s'" % [lv.get("id", "?"), e.get("at", e.get("tag", "?")), v])
	return out


## The files a panel block (a `use`, a `talk`) and its options name that do not load.
static func named(block: Variant) -> Array:
	var out: Array = []
	if not block is Dictionary:
		return out
	var asks: Array = [block.get("picture")]
	for o in block.get("options", []):
		if o is Dictionary:
			asks.append(o.get("picture"))
	for v in asks:
		var f := str(read(v).get("file", ""))
		if f != "" and texture(f) == null:
			out.append(f)
	return out
