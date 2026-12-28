class_name BroadcastIntro
extends Node3D
## Studio cold open. The tape uses the same blocking and cuts.

signal finished
signal music_requested(part: AudioStream)

@export_file("*.json") var speech_file := ""
@export var on_air: OnAir

const PRESENTER = preload("res://scripts/seated_anton.gd")
const STOP = preload("res://assets/photos/stop86.svg")
const NEWS = preload("res://assets/music/show/news.ogg")
var _shots: Array = []
var _anton: PRESENTER

func _ready() -> void:
	set_process_input(false)
	var data = JSON.parse_string(FileAccess.get_file_as_string(speech_file))
	if data is Dictionary:
		_shots = data.get("shots", [])
	else:
		push_error("Bad or missing speech: " + speech_file)

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		on_air.ui.skipping = true
		get_viewport().set_input_as_handled()

func play() -> void:
	await play_shots()
	on_air.ui.skipping = false
	on_air.ui.fade(false, 0.3)
	finished.emit()

func play_shots(recorded := false) -> void:
	set_process_input(true)
	if not _anton:
		_anton = PRESENTER.new()
		on_air.host.add_child(_anton)
	on_air.start(recorded)
	on_air.show_desk()
	on_air.ui.fade(false, 0.45)
	music_requested.emit(NEWS)
	for shot: Dictionary in _shots:
		if on_air.ui.skipping:
			break
		await _show(shot)
	set_process_input(false)
	on_air.hush("Laughter", 0.35)
	on_air.ui.show_caption("")
	on_air.ui.show_photo(null)
	_anton.perform("news")

func perform(beat: String) -> void:
	if _anton:
		_anton.perform(beat)


func _show(shot: Dictionary) -> void:
	var camera := on_air.camera
	match shot.get("view",""):
		"desk":
			camera.cut(OnAir.SEAT_VIEW, OnAir.SEAT+Vector3(-0.02,-0.048,0),13.3)
			camera.zoom(12.3, OnAir.SEAT+Vector3(-0.02,-0.025,0),4.0)
		"bulletin":
			camera.cut(OnAir.SEAT_VIEW, OnAir.SEAT+Vector3(-0.218,0.055,0),9.2)
		"close":
			camera.cut(OnAir.SEAT_VIEW, OnAir.SEAT+Vector3(-0.01,0.079,0),7.8)
			camera.zoom(7.4,OnAir.SEAT+Vector3(-0.01,0.084,0),8.0)
	if shot.has("photo"):
		on_air.ui.show_photo(STOP if shot["photo"] else null, shot.get("place", ""))
	_anton.perform(shot["beat"])
	on_air.ui.show_caption(shot.get("caption",""))
	if shot.has("hush"):
		on_air.hush(shot["hush"],0.45)
	if shot.has("sound"):
		on_air.sound(shot["sound"])
	if shot.has("line"):
		await on_air.say(shot["line"])
		on_air.ui.hide_line()
	if shot.has("seconds"):
		await on_air.ui.wait(shot["seconds"])
