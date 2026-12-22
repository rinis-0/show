class_name Music
extends AudioStreamPlayer
## Background music. Quiet while somebody speaks, louder when the hero is left alone.

@export var under_speech_db := -17.0
@export var alone_db := -6.0

const SILENCE_DB := -60.0


func _ready() -> void:
	volume_db = SILENCE_DB
	play()
	stay_under_speech(4.0)


func stay_under_speech(time := 3.0) -> void:
	_fade_to(under_speech_db, time)


func come_forward(time := 6.0) -> void:
	_fade_to(alone_db, time)


func _fade_to(db: float, time: float) -> void:
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT).tween_property(self, "volume_db", db, time)
