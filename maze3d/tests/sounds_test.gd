extends SelfTestPart
## Sounds (SoundBank, SPEC.md 3.5): a game folder made here, its recordings written as WAV files from synthesised
## sounds, never imported. A recording named for a sound plays in place of its synthesis; numbered ones are its
## variants, each played in turn of chance; one with no def is a sound of its own; a file a def names is used, looped
## when the def says; a name ending in a number that is a sound of its own stays its own; a file named and not there
## is reported and the sound is synthesised; a sound with no recording is synthesised as before. Then the game's own:
## every sound its defs name can be played, and every recording they name is there.

const ROOT := "user://selftest_game/"


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ROOT + "sounds")
	var tone := {"freq": 440.0, "dur": 0.1}
	for f in ["beep", "clank_1", "clank_2", "clank_3", "drip", "hum_take", "alarm_2"]:
		SoundBank.synth(tone).save_to_wav(ROOT + "sounds/%s.wav" % f)
	var table := {"beep": {"freq": 900.0, "volume": -6}, "clank": tone, "hum": {"freq": 55.0, "loop": true, "file": "sounds/hum_take.wav"},
		"buzz": {"freq": 200.0, "file": "sounds/missing.ogg"}, "tone": tone, "alarm": tone, "alarm_2": tone}
	var bank := SoundBank.new(table, ROOT)
	var beep := bank.stream("beep")
	say(bank.recorded.has("beep") and beep is AudioStreamWAV and is_equal_approx(beep.get_length(), 0.1) and bank.volume("beep") == -6.0,
		"a recording named for a sound plays in its place, at its def's volume")
	var heard := {}
	for i in 60:
		heard[bank.stream("clank")] = true
	say(bank.recorded.get("clank", []).size() == 3 and heard.size() == 3, "a sound's numbered recordings are its variants, each played by chance (%d heard)" % heard.size())
	say(bank.has("drip") and bank.recorded.has("drip"), "a recording with no def is a sound of its own")
	var hum := bank.stream("hum")
	say(bank.recorded.get("hum", []) == [ROOT + "sounds/hum_take.wav"] and hum is AudioStreamWAV and hum.loop_mode == AudioStreamWAV.LOOP_FORWARD,
		"a file a def names is the sound's recording, looped when the def says")
	say(bank.recorded.get("alarm_2", []) == [ROOT + "sounds/alarm_2.wav"] and not bank.recorded.has("alarm"),
		"a recording whose name is a sound of its own is not another's variant")
	say(bank.problems.size() == 1 and bank.has("buzz") and not bank.recorded.has("buzz") and bank.has("tone") and not bank.recorded.has("tone"),
		"a file a def names that is not there is reported, and that sound, like one with no recording, is synthesised")
	for f in DirAccess.get_files_at(ROOT + "sounds"):
		DirAccess.remove_absolute(ROOT + "sounds/" + f)
	var missing: Array = []
	for id in LM.defs.get("sounds", {}):
		if not LM.sounds.has(id):
			missing.append(id)
	say(missing.is_empty() and LM.sounds.problems.is_empty(), "every sound the game defines can be played (%d, %d of them recordings)%s" % [
		LM.defs.get("sounds", {}).size(), LM.sounds.recorded.size(), "" if missing.is_empty() and LM.sounds.problems.is_empty() else ": %s %s" % [missing, LM.sounds.problems]])
