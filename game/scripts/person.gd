class_name Person
extends Figure
## A person with free hands: sits down, takes things, looks at somebody, turns.

## The hips over the seat.
const THIGH := 0.075

## A free hand, on the right of the picture. The other one is a mirror.
@export var free_hand := Vector3(0.21, -0.585, 0.03)
## From the hips to the base of the neck.
@export var torso := 0.6
## The head while looking at somebody: a little turned and tilted, degrees.
@export var turn := 3.0
@export var tilt := -4.0
## How far the head turns to the side, radians.
@export var neck_turn := 1.3

## Looks at this one while talking and on the way.
var listener: Node3D

var _look := Basis.IDENTITY
## What the hands hold on to, and how firmly: from 0 to 1.
var _taken: Array[Node3D] = [null, null]
var _grasp: Array[float] = [0.0, 0.0]
## From 0 (stands) to 1 (sits).
var _seated := 0.0
var _seat := Vector3.ZERO
var _feet: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _stood := Vector3.ZERO


func _ready() -> void:
	super()
	$Lap.hide()


## The hand goes to the marker and stays with it, also when the marker moves. 0 is the hand on the left of the picture.
func take(side: int, marker: Node3D, time := 0.7) -> void:
	_taken[side] = marker
	await _smooth().tween_method(func(value: float) -> void: _grasp[side] = value, _grasp[side], 1.0, time).finished


func let_go(side: int, time := 0.7) -> void:
	await _smooth().tween_method(func(value: float) -> void: _grasp[side] = value, _grasp[side], 0.0, time).finished
	_taken[side] = null


## Where the hand ends up: the wrist, the fingers go along -Y.
func hand(side: int) -> Node3D:
	return _arms[side].get_node("End")


func turn_to(point: Vector3) -> void:
	_facing = _direction_to(point)


## Sits down backwards. The seat is the point under the hips.
func sit_down(seat: Vector3, time := 1.1) -> void:
	_stood = position
	_seat = seat
	for i in 2:
		_feet[i] = global_transform * Vector3((-1 if i == 0 else 1) * stance, ankle_height - standing_height, 0.03)
	$Lap.show()
	await _smooth().tween_property(self, "_seated", 1.0, time).finished


## Stands up where the feet are.
func stand_up(time := 0.9) -> void:
	await _smooth().tween_property(self, "_seated", 0.0, time).finished
	rotation.x = 0.0
	$Lap.hide()


func _smooth() -> Tween:
	return create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _stop() -> void:
	if listener:
		turn_to(listener.global_position)


func _process(delta: float) -> void:
	super(delta)
	rotation.y = lerp_angle(rotation.y, _facing, 1.0 - exp(-6.0 * delta))
	if _seated > 0.0:
		_sit()
	else:
		_move_legs()
	_move_head(delta)
	_move_arms()


func _sit() -> void:
	# Leans forward on the way down and back in the end.
	rotation.x = sin(_seated * PI) * 0.35 - _seated * 0.1
	var hips := _seat + Vector3.UP * (THIGH + torso * cos(rotation.x))
	var back := global_basis.y.slide(Vector3.UP) * torso
	position = _stood.lerp(hips + back, _seated)
	for i in 2:
		_legs[i].reach(global_transform.affine_inverse() * _feet[i], Vector3.BACK)
		_legs[i].turn_foot(-rotation.x)


func _move_arms() -> void:
	# The arm goes against the leg of the same side.
	var swing := cos((_walked + 0.5) * TAU) * 0.2 if _walking else 0.0
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var pose := _pose_arm(i, side, swing)
		var hand: Vector3 = pose[0]
		var bend: Vector3 = pose[1]
		if _taken[i]:
			hand = hand.lerp(to_local(_taken[i].global_position), _grasp[i])
			bend = bend.lerp(Vector3(0.5 * side, -1.0, -0.4), _grasp[i])
		_arms[i].reach(hand, bend)
		_arms[i].turn_palm(Vector3(-side, 0.0, 0.0))


## Where the hand is when it holds nothing, and where the elbow looks.
func _pose_arm(_arm: int, side: float, swing: float) -> Array[Vector3]:
	return [Vector3(free_hand.x * side, free_hand.y + absf(swing) * 0.15, free_hand.z + swing * -side),
		Vector3(0.2 * side, 0.0, -1.0)]


func _move_head(delta: float) -> void:
	var wanted := _look_down()
	if listener:
		var to := to_local(listener.global_position) - _head.position
		var side := atan2(to.x, to.z)
		# Does not look back over the shoulder.
		if absf(side) < neck_turn:
			var up := atan2(to.y - 0.1, Vector2(to.x, to.z).length())
			var pose := 0.35 if _walking else 1.0
			wanted = (Basis(Vector3.UP, side) * Basis(Vector3.RIGHT, -up)
				* Basis(Vector3.BACK, deg_to_rad(tilt * pose + sin(_time * 1.7) * 1.8 * _energy))
				* Basis(Vector3.UP, deg_to_rad(turn * pose + sin(_time * 1.1) * 4.0 * _energy)))
	wanted *= Basis(Vector3.RIGHT, deg_to_rad(sin(_time * 4.3) * 1.6 * _energy + sin(_time * 0.9) * 0.5))
	_look = _look.slerp(wanted, 1.0 - exp(-5.0 * delta)).orthonormalized()
	_head.basis = _look


## The head when there is nobody to look at.
func _look_down() -> Basis:
	return Basis.IDENTITY
