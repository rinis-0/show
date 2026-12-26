class_name Player
extends CharacterBody3D
## First person walking. The pace is calm on purpose: this is a drama, not a shooter.

## Emitted when the player starts or stops looking at an object. Null means nothing is in reach.
signal target_changed(target: Interactable)
## Emitted when the player presses the button while sitting and looking at nothing.
signal stand_requested

@export var walk_speed := 2.2
## How fast the player reaches the walking speed and stops, in m/s per second.
@export var acceleration := 9.0
## Degrees of rotation per mouse pixel.
@export var mouse_sensitivity := 0.12
@export var max_look_angle := 80.0
## Soft camera sway while walking, in meters. Set to 0 to turn it off.
@export var sway_height := 0.012
@export var sway_step_length := 1.5
@export var sitting_eye_height := 1.24
## The sound of a step, if the floor is not made of tiles.
@export var floor_steps: AudioStream

## Whoever hurries through the last line presses the button once more. That press must not begin
## the same talk again, so the same object does not hear it for so many milliseconds.
const REST := 350

## Turn off during dialogues and broadcasts.
var can_move := true:
	set(value):
		if value and not can_move:
			_rests_until = Time.get_ticks_msec() + REST
		elif can_move and not value:
			_busy_with = _target
		can_move = value

var _rests_until := 0
## What the player was looking at when they were stopped.
var _busy_with: Interactable
var _sitting := false
var _target: Interactable
var _walked := 0.0
var _sway := 0.0
## How many times a foot has come down.
var _steps_made := 0

## What the player carries.
@onready var hand: InHand = $Head/Camera/InHand
@onready var _head: Node3D = $Head
@onready var _steps: AudioStreamPlayer = $Steps
@onready var _reach: RayCast3D = $Head/Reach
@onready var _head_height := _head.position.y


func _ready() -> void:
	if floor_steps:
		_steps.stream = floor_steps
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and can_move:
		_look(event.screen_relative)
	elif event.is_action_pressed("interact") and _target != null and _target == _busy_with and Time.get_ticks_msec() < _rests_until:
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("interact") and can_move and _target != null:
		get_viewport().set_input_as_handled()
		_target.interact()
		# The object may have a new prompt now, for example a door that was just opened.
		target_changed.emit(_target)
	elif event.is_action_pressed("interact") and can_move and _sitting:
		stand_requested.emit()


func _physics_process(delta: float) -> void:
	if _sitting:
		_update_target()
		return
	var input := Vector2.ZERO
	if can_move:
		input = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var target := basis * Vector3(input.x, 0.0, input.y) * walk_speed
	var flat := Vector3(velocity.x, 0.0, velocity.z).move_toward(target, acceleration * delta)
	velocity.x = flat.x
	velocity.z = flat.z
	if not is_on_floor():
		velocity += get_gravity() * delta
	move_and_slide()
	_update_sway(delta)
	_update_target()


## Puts the player on a seat: they can look around and use objects, but not walk.
func sit(seat: Node3D) -> void:
	_sitting = true
	velocity = Vector3.ZERO
	global_transform = seat.global_transform
	_head.position.y = sitting_eye_height
	_head.rotation = Vector3.ZERO


## Switches the picture back to the player after another camera was used.
func look_through_own_eyes() -> void:
	$Head/Camera.make_current()


## Turns the eyes to a point at once.
func look_at_point(point: Vector3) -> void:
	var to := point - _head.global_position
	rotation = Vector3(0.0, atan2(-to.x, -to.z), 0.0)
	_head.rotation.x = atan2(to.y, Vector2(to.x, to.z).length())


func stand(place: Node3D) -> void:
	_sitting = false
	global_position = place.global_position
	_head.position.y = _head_height


func set_can_move(value: bool) -> void:
	can_move = value


## The object in front of the player has a new prompt.
func look_again() -> void:
	target_changed.emit(_target)


func _update_target() -> void:
	var target := _reach.get_collider() as Interactable
	if target != _target:
		_target = target
		target_changed.emit(_target)


func _look(motion: Vector2) -> void:
	rotate_y(deg_to_rad(-motion.x * mouse_sensitivity * Settings.mouse))
	var pitch := _head.rotation_degrees.x - motion.y * mouse_sensitivity * Settings.mouse
	_head.rotation_degrees.x = clampf(pitch, -max_look_angle, max_look_angle)


func _update_sway(delta: float) -> void:
	var speed := Vector2(velocity.x, velocity.z).length()
	_walked += speed * delta
	_sway = move_toward(_sway, speed / walk_speed, delta * 3.0)
	_head.position.y = _head_height + sin(_walked * TAU / sway_step_length) * sway_height * _sway
	# The foot comes down when the eyes are at the lowest point.
	var made := floori(_walked / sway_step_length + 0.25)
	if made != _steps_made:
		_steps_made = made
		_steps.play()
