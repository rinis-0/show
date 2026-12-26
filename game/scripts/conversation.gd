class_name Conversation
extends Node3D
## A talk with somebody in the middle of a free walk: the player stands at a good place, the eyes
## come nearer to the face, and after the last line the player is free again.

signal finished(part: String)

const TIME := 0.9
## Where the eyes rest, from the base of the neck.
const FACE := Vector3(0.0, 0.02, 0.0)

@export var person: Person
## The name in the lines of the talk.
@export var who := ""
@export var talk: Talk
@export var player: Player
@export var hud: InteractionUI
## How near the eyes come, as an angle of the camera.
@export var near := 34.0
## Where the player is after the talk, if he has been sitting at a table for it.
@export var stands_up_at: Marker3D

var _playing := false

## The place of the player. The camera is his eyes.
@onready var _place: Marker3D = $Place
@onready var _camera: Camera3D = $Camera


func _ready() -> void:
	talk.line_started.connect(_on_line_started)
	talk.line_spoken.connect(_on_line_spoken)


func play(part: String) -> void:
	if _playing:
		return
	_playing = true
	player.can_move = false
	player.velocity = Vector3.ZERO
	hud.hide()
	var eyes := get_viewport().get_camera_3d()
	_camera.global_transform = eyes.global_transform
	_camera.fov = eyes.fov
	_camera.make_current()
	person.listener = _camera
	if not person.is_sitting():
		person.turn_to(_place.global_position)
	await _move(near)
	await talk.play(part)
	person.talking = false
	player.global_position = (stands_up_at if stands_up_at else _place).global_position
	player.look_at_point(person.global_position + FACE)
	await _widen()
	player.look_through_own_eyes()
	person.listener = null
	_playing = false
	player.can_move = true
	hud.show()
	finished.emit(part)


func _on_line_started(line: String) -> void:
	if _playing:
		person.talking = OnAir.speaker_of(line) == who


func _on_line_spoken() -> void:
	person.talking = false


func _move(angle: float) -> void:
	var from := _place.global_position + Vector3.UP * (player.get_node("Head") as Node3D).position.y
	var to := Transform3D(Basis.IDENTITY, from).looking_at(person.global_position + FACE)
	await _tween(to, angle)


## Only the angle: the player looks at the same face already.
func _widen() -> void:
	var own: Camera3D = player.get_node("Head/Camera")
	await _tween(own.global_transform, own.fov)


func _tween(to: Transform3D, angle: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "global_transform", to, TIME)
	tween.tween_property(_camera, "fov", angle, TIME)
	await tween.finished
