class_name Broadcast
extends Node3D
## The news on air, seen by the host from the desk. The same fragment is read twice:
## calm at first, then again under stress, when a third answer appears.

## What the host said at every choice, in order: "read", "joke" or "snap".
signal finished(said: Array[String])
signal cue_requested(stream: AudioStream)

## {"fragment": [{"prompter": "...", "takes": [{...}, {...}]}], "jam": [...], "ending": [...],
## "reaction": {"snap": [...], "joke": [...], "read": [...], "after": [...]}}
@export_file("*.json") var script_file := ""
@export var ui: BroadcastUI
@export var prompter: PrompterUI
## Lit while the studio is on air.
@export var tally: Node3D

const TAKES := 2
const ON_AIR := 42.0
const OPERATOR := 30.0
const OWN_EYES := 60.0
const NEWS := preload("res://assets/music/broadcast/04_news.wav")
const JAM := preload("res://assets/music/broadcast/05_jam.wav")
const OFF_AIR := preload("res://assets/music/broadcast/06_off_air.wav")
const SPEECH_HINT := "[E] дальше     [Esc] меню"
const CHOICE_HINT := "Мышь: выбрать ответ     Клик или [E]: сказать"

var _script: Dictionary
var _said: Array[String] = []

@onready var _camera: Camera3D = $Camera


func _ready() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(script_file))
	if data is Dictionary:
		_script = data
	else:
		push_error("Bad or missing broadcast: " + script_file)


func play() -> void:
	_camera.fov = ON_AIR
	_camera.make_current()
	ui.show_hint(SPEECH_HINT)
	prompter.open()
	cue_requested.emit(NEWS)
	await _wait(1.2)
	for take in TAKES:
		if take > 0:
			prompter.jam()
			cue_requested.emit(JAM)
			await _wait(JAM.get_length())
			await _say(_script.get("jam", []))
		for beat: Dictionary in _script.get("fragment", []):
			await _play_beat(beat, take)
	prompter.close()
	await _say(_script.get("ending", []))
	tally.hide()
	cue_requested.emit(OFF_AIR)
	await _wait(0.8)
	await _react()
	ui.show_hint("")
	_look(OWN_EYES, 0.0, 1.0)
	await _wait(1.0)
	finished.emit(_said)


func _play_beat(beat: Dictionary, take: int) -> void:
	var line: String = beat["prompter"]
	prompter.show_text(line)
	if beat.has("takes"):
		var answers: Dictionary = beat["takes"][take]
		ui.show_hint(CHOICE_HINT)
		var kind: String = await prompter.choose(answers)
		ui.show_hint(SPEECH_HINT)
		_said.append(kind)
		line = answers.get(kind, line)
	await ui.speak(line)
	ui.hide_line()
	# Nobody in the studio laughs. The silence after a joke is a part of it.
	await _wait(0.5)


## The operator looks up from the camera and says what he thinks.
func _react() -> void:
	var reaction: Dictionary = _script.get("reaction", {})
	var mood := "read"
	if _said.has("snap"):
		mood = "snap"
	elif _said.has("joke"):
		mood = "joke"
	_look(OPERATOR, 4.5, 1.6)
	await _wait(0.8)
	await _say(reaction.get(mood, []))
	await _say(reaction.get("after", []))


func _say(lines: Array) -> void:
	for line: String in lines:
		await ui.speak(line)
	ui.hide_line()


func _look(fov: float, pitch: float, time: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "fov", fov, time)
	tween.tween_property(_camera, "rotation_degrees:x", pitch, time)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout
