class_name BroadcastIntro
extends Node3D
## The opening of the game, seen through the studio camera: a slow zoom to the empty set,
## the host walks in, jokes in close-up, sits down and gets to the news.
## E shows the next line at once, Esc skips the whole opening.

signal finished

## {"off_screen": [...], "greeting": [...], "sitting": [...]}
@export_file("*.json") var speech_file := ""
@export var ui: BroadcastUI
@export var letters_per_second := 26.0
## Pause after a finished line, plus a bit more for long lines.
@export var line_pause := 1.1

const WIDE := 58.0
const CLOSE := 11.5

var _speech: Dictionary
var _next := false
var _skip := false
var _aim := Vector3.ZERO
var _time := 0.0

@onready var _camera: Camera3D = $Camera
@onready var _host: Host = $Host
@onready var _offstage: Marker3D = $Offstage
@onready var _stand: Marker3D = $StandPlace
@onready var _seat: Marker3D = $Seat
@onready var _wall: Marker3D = $WallAim


func _ready() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(speech_file))
	if data is Dictionary:
		_speech = data
	else:
		push_error("Bad or missing speech: " + speech_file)
	_host.position = _offstage.position
	_host.hide()
	_aim = _wall.position + Vector3(-0.3, -0.35, 0.0)
	_camera.fov = WIDE
	_play.call_deferred()


func _process(delta: float) -> void:
	_time += delta
	# A tired operator holds the camera: the picture is never quite still.
	var drift := Vector3(sin(_time * 0.7), sin(_time * 0.9 + 1.0), 0.0) * 0.008
	_camera.look_at_from_position(_camera.position, _aim + drift)
	ui.viewfinder.zoom = inverse_lerp(WIDE, CLOSE, _camera.fov)


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("interact"):
		_next = true
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_cancel"):
		_skip = true
		get_viewport().set_input_as_handled()


func _play() -> void:
	_camera.make_current()
	ui.fade(false, 1.5)
	_frame(21.0, _wall.position, 9.0)
	await _wait(7.5)
	await _say("off_screen")
	await _wait(1.0)
	_host.show()
	_move_host(_stand.position, 2.2)
	_frame(21.0, _stand.position + Vector3.UP * 0.02, 2.2)
	await _wait(2.4)
	_frame(CLOSE, _stand.position + Vector3.UP * 0.05, 5.0)
	await _wait(1.2)
	await _say("greeting")
	_host.get_node("Legs").hide()
	_move_host(_seat.position, 1.5)
	_frame(24.0, _seat.position + Vector3.DOWN * 0.08, 2.2)
	await _wait(1.3)
	await _say("sitting")
	ui.fade(true, 0.5)
	await _wait(0.7)
	_finish()


func _finish() -> void:
	set_process(false)
	set_process_input(false)
	_host.hide()
	ui.hide_camera_picture()
	ui.fade(false, 0.8)
	finished.emit()


func _wait(seconds: float) -> void:
	while seconds > 0.0 and not _skip:
		await get_tree().process_frame
		seconds -= get_process_delta_time()


func _say(part: String) -> void:
	for line: String in _speech.get(part, []):
		if _skip:
			break
		ui.show_line(line)
		_host.talking = part != "off_screen"
		_next = false
		var shown := 0.0
		while shown < line.length() and not _next and not _skip:
			await get_tree().process_frame
			shown += letters_per_second * get_process_delta_time()
			ui.reveal(int(shown))
		ui.reveal(-1)
		_host.talking = false
		_next = false
		var pause := line_pause + line.length() * 0.02
		while pause > 0.0 and not _next and not _skip:
			await get_tree().process_frame
			pause -= get_process_delta_time()
	ui.hide_line()


func _frame(fov: float, aim: Vector3, time: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "fov", fov, time)
	tween.tween_property(self, "_aim", aim, time)


func _move_host(to: Vector3, time: float) -> void:
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_property(_host, "position", to, time)
