class_name RoomSounds
extends Node3D
## What is heard in the studio while no show is on: the air of the room, the clock, the drops in the bucket.

## The names of those that are silent today. Nobody says that they are missing.
@export var missing: Array[String] = []

const FADE := 1.5

## Sound: its own level.
var _levels := {}
var _fade: Tween


func _ready() -> void:
	for sound in get_children():
		_levels[sound] = sound.volume_db


func begin() -> void:
	_stop_fading()
	for sound in get_children():
		if not missing.has(String(sound.name)) and not sound.playing:
			sound.volume_db = -60.0
			sound.play()
	_fade = create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	for sound in get_children():
		_fade.tween_property(sound, "volume_db", _levels[sound], FADE)


## At once: the show has a sound of its own.
func end() -> void:
	_stop_fading()
	for sound in get_children():
		sound.stop()


func _stop_fading() -> void:
	if _fade:
		_fade.kill()
