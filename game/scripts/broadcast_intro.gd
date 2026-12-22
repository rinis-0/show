class_name BroadcastIntro
extends Node3D
## The opening of the game, told like a comic: eight pictures of the studio camera with cuts between them.
## Esc skips the whole opening.

signal finished
signal music_requested(part: AudioStream)

## {"shots": [{"name": "...", "caption": "...", "sound": "...", "hush": "...", "seconds": 5, "line": "..."}]}
@export_file("*.json") var speech_file := ""
@export var on_air: OnAir

## Music that begins with a picture. The one of the desk goes on under the news.
const MUSIC := {
	"empty": preload("res://assets/music/show/opening.ogg"),
	"wide": preload("res://assets/music/show/host.ogg"),
	"desk": preload("res://assets/music/show/news.ogg"),
}

var _shots: Array = []
## E goes to the next picture, also when nobody speaks.
var _next := false

@onready var _backstage: Marker3D = $Backstage
@onready var _entrance: Marker3D = $Entrance
@onready var _way_in: Marker3D = $WayIn
@onready var _chair: Marker3D = $ByTheChair
@onready var _middle: Marker3D = $BehindTheDesk


func _ready() -> void:
	# Esc belongs to the menu until the opening plays.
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
	elif event.is_action_pressed("interact"):
		_next = true


func play() -> void:
	await play_shots()
	_finish()


## A recording begins with the same pictures.
func play_shots(recorded := false) -> void:
	set_process_input(true)
	on_air.start(recorded)
	on_air.host.hide()
	on_air.ui.fade(false, 1.2)
	on_air.ui.warm_up()
	for shot: Dictionary in _shots:
		if on_air.ui.skipping:
			break
		await _show(shot)
	set_process_input(false)
	for sound in ["Hum", "Applause", "Laughter"]:
		on_air.hush(sound, 0.8)


func _show(shot: Dictionary) -> void:
	_stage(shot["name"])
	on_air.ui.show_caption(shot.get("caption", ""))
	if shot.has("hush"):
		on_air.hush(shot["hush"], 2.5)
	if shot.has("sound"):
		on_air.sound(shot["sound"])
	if MUSIC.has(shot["name"]):
		music_requested.emit(MUSIC[shot["name"]])
	if shot.has("line"):
		on_air.host.loud = shot.get("loud", false)
		await on_air.say(shot["line"])
		on_air.host.loud = false
		on_air.ui.hide_line()
	await _wait(shot.get("seconds", 0.0))


## Where everybody is in the picture. Aims are in the middle of what should be seen.
func _stage(shot: String) -> void:
	var host := on_air.host
	var camera := on_air.camera
	match shot:
		"empty":  # The left side of the set, nobody is there.
			camera.cut(Vector3(2.6, 1.3, -1.35), Vector3(1.8, 0.98, -5.6), 38.0)
			camera.zoom(33.0, Vector3(1.75, 1.0, -5.6), 6.0)
		"enter":  # The same picture, the host walks in and waits.
			host.show()
			host.place(_backstage.position)
			host.walk_to(_entrance.position)
		"medium":
			host.place(_entrance.position)
			camera.cut(Vector3(2.0, 1.45, -2.6), _entrance.position + Vector3(0.1, 1.45, 0.0), 23.0)
			camera.zoom(21.0, _entrance.position + Vector3(0.1, 1.48, 0.0), 6.0)
		"close":
			host.place(_entrance.position)
			camera.cut(Vector3(2.0, 1.55, -2.6), _entrance.position + Vector3(0.06, 1.65, 0.0), 12.0)
			camera.zoom(10.4, _entrance.position + Vector3(0.05, 1.67, 0.0), 7.0)
		"walk":
			host.place(_way_in.position)
			host.walk_to(_chair.position)
			camera.cut(Vector3(2.7, 1.35, -1.9), _way_in.position + Vector3(0.35, 1.25, 0.0), 25.0)
			camera.follow(host, Vector3(0.35, 1.25, 0.0))
		"chair":
			host.place(_chair.position, Host.Pose.BY_THE_CHAIR)
			camera.cut(Vector3(3.1, 1.4, -1.7), _chair.position + Vector3(0.2, 1.28, 0.0), 23.5)
			camera.zoom(22.0, _chair.position + Vector3(0.2, 1.31, 0.0), 6.0)
		"wide":
			host.place(_middle.position, Host.Pose.ARMS_WIDE)
			camera.cut(Vector3(3.25, 1.15, -1.2), _middle.position + Vector3(0.1, 1.03, 0.0), 33.0)
			camera.zoom(30.0, _middle.position + Vector3(0.1, 1.07, 0.0), 6.0)
		"desk":
			on_air.show_desk()
			camera.cut(OnAir.SEAT_VIEW, OnAir.SEAT + Vector3(-0.08, -0.08, 0.0), 17.5)
			camera.zoom(16.0, OnAir.SEAT + Vector3(-0.08, -0.05, 0.0), 6.0)


func _finish() -> void:
	on_air.ui.skipping = false
	on_air.ui.show_caption("")
	on_air.ui.fade(false, 0.3)
	finished.emit()


func _wait(seconds: float) -> void:
	_next = false
	while seconds > 0.0 and not _next and not on_air.ui.skipping:
		await get_tree().process_frame
		seconds -= get_process_delta_time()
