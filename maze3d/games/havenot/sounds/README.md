# HaveNot's recorded sounds

Every sound in the game is synthesised from `defs/sounds.json` unless a recording for it is here. Put a recording in
this folder and it plays instead; take it out and the synthesised sound comes back. Nothing else needs changing.
(The engine's side is `SoundBank`, `engine/sound_bank.gd`; the rules are in `SPEC.md` section 3.5.)

## Naming

- **One recording:** name it after the sound: `shot.ogg` replaces `shot`.
- **Variants:** number them: `step_1.ogg`, `step_2.ogg`, `step_3.ogg` ... One is picked at random each time, which
  stops footsteps, gunfire and hits sounding machine-made. Three to six variants is plenty.
- **A new sound:** a recording with a name the game does not define yet (`pistol.ogg`) is a sound of its own. Point
  something at it by that name, a weapon's `"sound": "pistol"` say, and it plays.
- **A file with another name or folder:** give the sound's def `"file": "sounds/whatever.ogg"`, or
  `"files": [...]` for variants. A named file that is missing is reported at start-up, and the synthesised sound plays.
- **Volume:** a def's `"volume": -6` plays the recording 6 dB quieter (or louder with a positive number).
- **Loops:** a sound whose def says `"loop": true` (`machine_hum`, `fountain`) plays its recording round and round.
  Trim it so the end runs into the start without a click.

Use `.ogg` for anything long (hums, ambience) and `.wav` or `.ogg` for short effects; `.mp3` works too. Godot
imports a new file the next time the editor opens the project; until then it is read as it is.

## The sounds the game has now

| Kind | Names |
| --- | --- |
| Weapons | `shot`, `shotgun`, `bolt`, `plasma`, `rocket`, `zap`, `charge`, `shock_charge`, `swing`, `empty`, `spit` |
| Hits and breaking | `hit`, `hurt`, `bite`, `clang`, `crash`, `break`, `explode`, `squish`, `die` |
| The player | `step`, `dash`, `pickup`, `heal` |
| Terminals and doors | `click`, `use`, `confirm`, `denied`, `terminal`, `hack`, `unlock`, `tick`, `ping`, `alarm`, `door_slide`, `door_heavy`, `door_iris`, `door_vault`, `locker`, `cache` |
| Creatures and machines | `growl`, `chitter`, `rattle`, `squeak`, `servo`, `whine`, `hiss`, `yolk` |
| Loops | `machine_hum`, `fountain` |
| The Artilect Asylum | `aa_horn`, `aa_belt`, `aa_cookie` |

## Credits

Record every recording here when it is added: where it came from and its licence. Prefer CC0 (no credit owed).
Licences that forbid commercial use (CC-BY-NC, the BBC's RemArc) are for trying things out only. Some free libraries
(Sonniss, Pixabay, ZapSplat) allow a recording in a game but not handing out the file as it is, so keep this
repository private while it holds them.

| File | Source (URL) | Author | Licence | Added |
| --- | --- | --- | --- | --- |
| | | | | |
