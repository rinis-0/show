class_name Music
extends AudioStreamPlayer
## Background music. Quiet while somebody speaks, louder when the hero is left alone.
## It goes on during a pause, so the volume can be set by ear.

@export var under_speech_db := -22.0
@export var alone_db := -11.0

const SILENCE_DB := -60.0

var _fade: Tween
## Where the theme returns after a cue. Silence until somebody asks for the theme.
var _level_db := SILENCE_DB

@onready var _cue: AudioStreamPlayer = $Cue


func _ready() -> void:
	_cue.finished.connect(func() -> void: _fade_to(_level_db, 0.5))
	volume_db = SILENCE_DB
	# Silent at first: the opening has its own sounds.
	play()


## One pausable player for all cues. Skipping the intro replaces its cue with the news.
func play_cue(clip: AudioStream) -> void:
	_fade_to(SILENCE_DB, 0.1)
	_cue.stream = clip
	_cue.play()


func stay_under_speech(time := 3.0) -> void:
	_level_db = under_speech_db
	_fade_to(_level_db, time)


func come_forward(time := 6.0) -> void:
	_level_db = alone_db
	_fade_to(_level_db, time)


func _fade_to(db: float, time: float) -> void:
	if _fade:
		_fade.kill()
	_fade = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_fade.tween_property(self, "volume_db", db, time)
