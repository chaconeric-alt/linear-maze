extends SelfTestPart
## Pictures in panels (PanelPicture, SPEC.md 4.12): a picture made here and saved where the game keeps the player's
## files (so it is one Godot has never imported, read as it is) is shown at the top of a panel, beside its text and
## under it; an option's own picture shows with its answer in its own place, the panel's staying, and goes again after
## an option with none; a picture that is not there leaves the panel without one, and is reported. Then every picture the
## level's panels name must load.

const FILE := "user://selftest_picture.png"


func run() -> void:
	var img := Image.create(64, 32, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.9, 0.6, 0.2))
	img.save_png(FILE)
	var hud: Hud = Game.hud
	hud.begin_play()
	for at in ["top", "side", "bottom"]:
		hud.repanel(null, _spec({"file": FILE, "at": at}))
		await frames(2)
		var shown_now: Array = hud.panel_pictures()
		var p: TextureRect = shown_now[0] if shown_now.size() == 1 else null
		var shown := p != null and p.texture != null and p.texture.get_size() == Vector2(64, 32) and p.is_visible_in_tree()
		say(shown and _placed(p, at) and hud.menu_fit().get_viewport_rect().grow(0.5).encloses(hud.menu_fit().scroll.get_global_rect()),
			"a panel shows its picture %s (%s)" % ["beside its text" if at == "side" else "at the " + at, "shown" if shown else "missing"])
		hud.close_panel()
	await _options(hud)
	hud.repanel(null, _spec("pictures/no_such_picture.png"))
	await frames(2)
	say(hud.in_panel() and hud.panel_pictures().is_empty() and PanelPicture.named({"picture": "pictures/no_such_picture.png"}).size() == 1,
		"a panel whose picture is not there opens without it, and the missing picture is reported")
	hud.close_panel()
	_level_pictures()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))


func _spec(picture: Variant) -> Dictionary:
	return {"kicker": "Test", "title": "A picture", "text": "Words beside a picture.", "picture": picture,
		"options": [{"label": "Look closer", "result": "Closer.", "picture": {"file": FILE, "at": "bottom", "height": 200}},
			{"label": "Look away", "result": "Away."}]}


## Is the picture where `at` says: first in the panel (top), in a row with the text (side), or after the text (bottom)?
func _placed(p: Control, at: String) -> bool:
	var box: Node = p.get_parent()
	match at:
		"top":
			return box is VBoxContainer and p.get_index() == 0
		"side":
			return box is HBoxContainer and p.get_index() == 0
		_:
			return box is VBoxContainer and p.get_index() > 2


## An option's picture shows with its answer under the text, the panel's own still at the top; after an option with
## none, only the panel's.
func _options(hud: Hud) -> void:
	hud.repanel(null, _spec({"file": FILE, "at": "top"}))
	await frames(2)
	await Game.interaction.choose(0)
	await frames(2)
	var ps: Array = hud.panel_pictures()
	var both: bool = ps.size() == 2 and _placed(ps[0], "top") and _placed(ps[1], "bottom") and ps[1].custom_minimum_size.y == 200.0
	await Game.interaction.choose(1)
	await frames(2)
	ps = hud.panel_pictures()
	say(both and ps.size() == 1 and _placed(ps[0], "top"),
		"an option's picture shows with its answer beside the panel's own, and goes again after an option without one")
	hud.close_panel()


## Every picture named by the level's panels (its things' use and talk, and their options) loads.
func _level_pictures() -> void:
	var named := 0
	var bad: Array = []
	for e in level.data.get("things", []):
		for block in [e.get("use"), e.get("talk")]:
			if not block is Dictionary:
				continue
			named += int(block.has("picture"))
			for o in block.get("options", []):
				named += int(o is Dictionary and o.has("picture"))
			bad.append_array(PanelPicture.named(block))
	if named > 0:
		say(bad.is_empty(), "the %d pictures the level's panels name all load%s" % [named, "" if bad.is_empty() else ": not %s" % [bad]])
