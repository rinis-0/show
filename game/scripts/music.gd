class_name Music
extends AudioStreamPlayer
## All music of the episode. The show has its own: every part begins with a short cue and goes on
## until the next one. The theme of the studio is heard only when no show is on.
## The theme goes on during a pause, so the volume can be set by ear.

@export var under_speech_db := -22.0
@export var alone_db := -11.0
@export var show_db := -4.0

const SILENCE_DB := -60.0
## One part of the show gives way to the next.
const CROSSFADE := 0.35

## Optional replacement cues keyed by the original looping part.
var cues: Dictionary = {}
var _part: AudioStream
var _fade: Tween
## One for the part that plays, one for the part that fades out.
var _show_fade: Tween
var _last_fade: Tween

@onready var _show: AudioStreamPlayer = $Show
## The part before, while it fades out.
@onready var _last: AudioStreamPlayer = $Last


func _ready() -> void:
	_show.finished.connect(_after_cue.bind(_show))
	_last.finished.connect(_after_cue.bind(_last))
	volume_db = SILENCE_DB
	# Silent at first: the opening has its own music.
	play()


## The music of the next part of the show. The same part goes on without a new start.
func play_show(part: AudioStream) -> void:
	_fade_to(SILENCE_DB, 0.1)
	if _show.playing and _part == part:
		return
	end_show(CROSSFADE)
	_part = part
	_show.stream = cues.get(part, part)
	_show.volume_db = show_db
	_show.play()


func _after_cue(source: AudioStreamPlayer) -> void:
	if source != _show or not cues.has(_part) or source.stream != cues[_part]:
		return
	source.stream = _part
	source.play((_part as AudioStreamOggVorbis).loop_offset)


func end_show(time := 1.0) -> void:
	_part = null
	for fade: Tween in [_show_fade, _last_fade]:
		if fade:
			fade.kill()
	var ending := _show
	_show = _last
	_last = ending
	_show.stop()
	_last_fade = create_tween()
	_last_fade.tween_property(ending, "volume_db", SILENCE_DB, time)
	_last_fade.tween_callback(ending.stop)


## Quieter for a while, for example when the studio has only its own noise. 0 is as before.
func set_show_level(db: float) -> void:
	if _show_fade:
		_show_fade.kill()
	_show_fade = create_tween()
	_show_fade.tween_property(_show, "volume_db", maxf(show_db + db, SILENCE_DB), 0.5)


func stay_under_speech(time := 3.0) -> void:
	_fade_to(under_speech_db, time)


func come_forward(time := 6.0) -> void:
	_fade_to(alone_db, time)


func leave(time := 0.6) -> void:
	_fade_to(SILENCE_DB, time)


func _fade_to(db: float, time: float) -> void:
	if _fade:
		_fade.kill()
	_fade = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_fade.tween_property(self, "volume_db", db, time)
