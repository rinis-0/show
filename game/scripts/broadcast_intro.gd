class_name BroadcastIntro
extends Node3D
## The opening of the game, seen through the studio camera: a slow zoom to the empty set,
## the host walks in, jokes in close-up, sits down and gets to the news.
## Esc skips the whole opening.

signal finished
signal cue_requested(stream: AudioStream)

## {"off_screen": [...], "greeting": [...], "sitting": [...]}
@export_file("*.json") var speech_file := ""
@export var ui: BroadcastUI
## Off while the audience is watching: only the lamps of the set are left.
@export var room_lights: Array[Light3D] = []
## Stands where the picture is taken from, so it is hidden during the opening.
@export var behind_camera: Array[Node3D] = []

const WIDE := 34.0
const CLOSE := 9.0
const SEATED := 21.0
const OPENING := preload("res://assets/music/broadcast/01_on_air.wav")
const HOST_ENTRANCE := preload("res://assets/music/broadcast/02_host.wav")
const SIT_DOWN := preload("res://assets/music/broadcast/03_desk.wav")

var _speech: Dictionary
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
	ui.line_spoken.connect(func() -> void: _host.talking = false)
	_host.position = _offstage.position
	_host.hide()
	_aim = _wall.position + Vector3(0.1, 0.2, 0.0)
	_set_on_air(true)
	_camera.fov = WIDE
	_play.call_deferred()


func _process(delta: float) -> void:
	_time += delta
	# A tired operator holds the camera: the picture is never quite still.
	var drift := Vector3(sin(_time * 0.7), sin(_time * 0.9 + 1.0), 0.0) * 0.008
	_camera.look_at_from_position(_camera.position, _aim + drift)


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		ui.skipping = true
		get_viewport().set_input_as_handled()


func _play() -> void:
	_camera.make_current()
	cue_requested.emit(OPENING)
	ui.fade(false, 1.5)
	_frame(28.0, _wall.position, 9.0)
	await _wait(7.5)
	await _say("off_screen")
	await _wait(1.0)
	_host.show()
	if not ui.skipping:
		cue_requested.emit(HOST_ENTRANCE)
	_move_host(_stand.position, 2.2)
	_frame(16.0, _stand.position + Vector3.UP * 0.02, 2.2)
	await _wait(2.4)
	_frame(CLOSE, _stand.position + Vector3.UP * 0.05, 5.0)
	await _wait(1.2)
	await _say("greeting")
	_host.sit()
	if not ui.skipping:
		cue_requested.emit(SIT_DOWN)
	_move_host(_seat.position, 1.5)
	_frame(SEATED, _seat.position + Vector3(-0.17, -0.22, 0.0), 2.4)
	await _wait(1.3)
	await _say("sitting")
	ui.fade(true, 0.5)
	await _wait(0.7)
	_finish()


func _finish() -> void:
	set_process(false)
	set_process_input(false)
	_host.hide()
	_set_on_air(false)
	ui.skipping = false
	ui.hide_viewfinder()
	ui.fade(false, 0.8)
	finished.emit()


func _set_on_air(on_air: bool) -> void:
	$Lights.visible = on_air
	for light in room_lights:
		light.visible = not on_air
	for prop in behind_camera:
		prop.visible = not on_air


func _wait(seconds: float) -> void:
	while seconds > 0.0 and not ui.skipping:
		await get_tree().process_frame
		seconds -= get_process_delta_time()


func _say(part: String) -> void:
	for line: String in _speech.get(part, []):
		_host.talking = part != "off_screen"
		await ui.speak(line)
	_host.talking = false
	ui.hide_line()


func _frame(fov: float, aim: Vector3, time: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "fov", fov, time)
	tween.tween_property(self, "_aim", aim, time)


func _move_host(to: Vector3, time: float) -> void:
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_property(_host, "position", to, time)
