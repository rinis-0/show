class_name Replay
extends Node3D
## The tape with the show in the booth of the director: the whole show once more, from the opening
## to the credits, with the answers the player gave. Esc turns the tape off.

signal started
## The picture is gone, the player still leans over to the monitor.
signal tape_stopped
signal finished
signal remark_requested(text: String)

const HINT := "[E] дальше     [Esc] выключить запись"
const LEAN_TIME := 0.9
const FADE := 0.35

@export var on_air: OnAir
@export var intro: BroadcastIntro
@export var broadcast: Broadcast
## Was not there when the show was on.
@export var later: Array[Node3D] = []
## What the director says when the tape is over: {"key": ["...", "..."]}.
@export_file("*.json") var text_file := ""
@export var key := ""

var _next_remark := 0

## The eyes of the player on the way to the monitor.
@onready var _camera: Camera3D = $Camera
@onready var _near: Transform3D = $Near.global_transform


func _ready() -> void:
	set_process_input(false)


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		on_air.ui.skipping = true
		get_viewport().set_input_as_handled()


func watch() -> void:
	if is_processing_input():
		return
	set_process_input(true)
	started.emit()
	var ui := on_air.ui
	var eyes := get_viewport().get_camera_3d()
	_camera.global_transform = eyes.global_transform
	_camera.fov = eyes.fov
	_camera.make_current()
	await _move(_near)
	await _fade(true)
	ui.show_hint(HINT)
	_show_later(false)
	await intro.play_shots(true)
	await broadcast.play_recording()
	ui.show_hint("")
	await _fade(true)
	on_air.stop()
	_show_later(true)
	ui.skipping = false
	_camera.make_current()
	# The studio hums on.
	on_air.sound("Hum")
	tape_stopped.emit()
	ui.fade(false, FADE)
	await _move(eyes.global_transform)
	eyes.make_current()
	set_process_input(false)
	finished.emit()
	_say_something()


func _show_later(yes: bool) -> void:
	for thing in later:
		thing.visible = yes


func _say_something() -> void:
	var data = JSON.parse_string(FileAccess.get_file_as_string(text_file))
	if not data is Dictionary or not data.get(key) is Array or data[key].is_empty():
		push_error("No remark \"%s\" in %s" % [key, text_file])
		return
	remark_requested.emit(data[key][_next_remark % data[key].size()])
	_next_remark += 1


func _move(to: Transform3D) -> void:
	await create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_property(
			_camera, "global_transform", to, LEAN_TIME).finished


func _fade(to_black: bool) -> void:
	on_air.ui.fade(to_black, FADE)
	await get_tree().create_timer(FADE + 0.05, false).timeout
