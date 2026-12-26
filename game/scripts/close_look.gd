class_name CloseLook
extends Node3D
## The player bends over one thing and works on it with the hands. The child Camera is where the eyes go.
## Esc straightens up again. What the hands do is in the scripts that extend this one.

signal closed

const TIME := 0.7

@export var player: Player
@export var hud: InteractionUI
## The keys for this thing, at the bottom of the screen.
@export var keys := ""

var is_open := false
var _moving := false

@onready var _camera: Camera3D = $Camera
@onready var _near := _camera.global_transform
@onready var _angle := _camera.fov


func _input(event: InputEvent) -> void:
	if is_open and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func open() -> void:
	if is_open or _moving:
		return
	_moving = true
	player.can_move = false
	player.velocity = Vector3.ZERO
	var eyes := _own_eyes()
	_camera.global_transform = eyes.global_transform
	_camera.fov = eyes.fov
	_camera.make_current()
	hud.look_closely(keys)
	await _move(_near, _angle)
	_moving = false
	is_open = true


func close() -> void:
	if not is_open:
		return
	is_open = false
	_moving = true
	hud.look_closely("")
	await _move(_own_eyes().global_transform, _own_eyes().fov)
	player.look_through_own_eyes()
	_moving = false
	player.can_move = true
	player.look_again()
	closed.emit()


func _own_eyes() -> Camera3D:
	return player.get_node("Head/Camera")


func _move(to: Transform3D, angle: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "global_transform", to, TIME)
	tween.tween_property(_camera, "fov", angle, TIME)
	await tween.finished
