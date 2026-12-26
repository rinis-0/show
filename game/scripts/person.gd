class_name Person
extends Figure
## A person with free hands: sits down, takes things, looks at somebody, turns.

## The hips over the seat.
const THIGH := 0.075

## The file with the movements of the body.
@export_file("*.json") var movements := "res://assets/motion/women.json"
## How much the hands work while the person talks, from 0 to 1.
@export var gestures := 0.7
## From the hips to the base of the neck.
@export var torso := 0.6
## The head while looking at somebody: a little turned and tilted, degrees.
@export var turn := 3.0
@export var tilt := -4.0
## How far the head turns to the side, radians.
@export var neck_turn := 1.3

const STEPS := preload("res://assets/sounds/steps_hard.tres")

## Looks at this one while talking and on the way.
var listener: Node3D

var _look := Basis.IDENTITY
## What the hands hold on to, and how firmly: from 0 to 1.
var _taken: Array[Node3D] = [null, null]
var _grasp: Array[float] = [0.0, 0.0]
## From 0 (stands) to 1 (sits).
var _seated := 0.0
var _seat := Vector3.ZERO
## How far a sitting person leans back, radians.
var _lean := 0.1
var _feet: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _stood := Vector3.ZERO
## The movement to a seat or from it, and how much of it is done.
var _changing := ""
var _change := 0.0
var _shoulders: Array[Vector3] = []
var _hip_joints: Array[Vector3] = []
var _steps := AudioStreamPlayer3D.new()
var _steps_made := 0

@onready var _hips := _bones.find("Hips")
@onready var _motion := Motion.of(movements)


func _ready() -> void:
	super()
	for i in 2:
		_shoulders.append(_arms[i].position)
		_hip_joints.append(_legs[i].position)
	# The feet of the movement stay where they step.
	_step_length = _motion.stride()
	_steps.stream = STEPS
	_steps.volume_db = -11.0
	_steps.unit_size = 2.0
	_steps.position.y = -standing_height
	add_child(_steps)


func walk_to(at: Vector3, then: Array[Vector3] = []) -> void:
	super(at, then)
	if is_zero_approx(_stride):
		# Begins from the moment when the feet are next to each other.
		_walked = 0.2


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


func is_sitting() -> bool:
	return _seated > 0.0 or _changing != ""


## Sits down backwards. The seat is the point under the hips.
func sit_down(seat: Vector3, time := 1.3) -> void:
	_stood = position
	_seat = seat
	for i in 2:
		_feet[i] = global_transform * Vector3((-1 if i == 0 else 1) * stance, ankle_height - standing_height, 0.03)
	await _change_seat("sit_down", time)
	_seated = 1.0


## Stands up where the feet are.
func stand_up(time := 1.1) -> void:
	await _change_seat("stand_up", time)
	_seated = 0.0
	position = _stood
	rotation.x = 0.0


func _change_seat(movement: String, time: float) -> void:
	_changing = movement
	_change = 0.0
	await create_tween().tween_property(self, "_change", 1.0, time).finished
	_changing = ""


func _smooth() -> Tween:
	return create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _stop() -> void:
	if listener:
		turn_to(listener.global_position)


## Two steps in every round of the walk.
func _walk(delta: float) -> void:
	super(delta)
	var made := floori(_walked * 2.0)
	if made != _steps_made:
		_steps_made = made
		if visible:
			_steps.play()


func _process(delta: float) -> void:
	super(delta)
	rotation.y = lerp_angle(rotation.y, _facing, 1.0 - exp(-6.0 * delta))
	var pose := _movement()
	_place_on_seat(pose)
	_pose_torso(pose)
	_move_head(delta)
	_bones.turn(_head_bone, _head.basis, _head.position)
	for i in 2:
		_pose_leg(i, pose)
		_pose_free_arm(i, pose)


## What the body does now: stands or sits, talks, walks, or something between these.
func _movement() -> PackedFloat32Array:
	# The hands do not work all the time while the person talks.
	var gesture := _energy * smoothstep(-0.5, 0.6, sin(_time * 1.3) + 0.4 * sin(_time * 2.9)) * gestures
	if _changing != "":
		return _motion.moment(_changing, _change)
	if _seated > 0.0:
		return Motion.blend(_motion.passing("sit", _time), _motion.passing("sit_talk", _time), gesture)
	var pose := Motion.blend(_motion.passing("stand", _time), _motion.passing("talk", _time), gesture)
	return Motion.blend(pose, _motion.moment("walk", fposmod(_walked, 1.0)), smoothstep(0.0, 1.0, _stride))


## The hips go to the seat by the way that the movement tells.
func _place_on_seat(pose: PackedFloat32Array) -> void:
	if _seated <= 0.0 and _changing == "":
		return
	var done := Vector2.ONE
	if _changing != "":
		done = Vector2(pose[Motion.HIPS + 1], pose[Motion.HIPS + 2])
	rotation.x = -_lean * done.x
	var to := _seat + Vector3.UP * (THIGH + torso * cos(rotation.x))
	to += global_basis.y.slide(Vector3.UP) * torso
	position = Vector3(lerpf(_stood.x, to.x, done.y), lerpf(_stood.y, to.y, done.x), lerpf(_stood.z, to.z, done.y))


func _pose_torso(pose: PackedFloat32Array) -> void:
	var on_seat := _seated > 0.0 or _changing != ""
	var hips := Transform3D(Motion.turn(pose, Motion.HIPS + 3), _bones.joint(_hips))
	if not on_seat:
		hips.origin += Motion.point(pose, Motion.HIPS)
	_bones.turn(_hips, hips.basis, hips.origin)
	var chest := Transform3D(Motion.turn(pose, Motion.CHEST), hips * (_bones.joint(_spine) - _bones.joint(_hips)))
	_bones.turn(_spine, chest.basis, chest.origin)
	for i in 2:
		_arms[i].position = chest * (_shoulders[i] - _bones.joint(_spine))
		_legs[i].position = hips * (_hip_joints[i] - _bones.joint(_hips))
	_head.position = chest * (_bones.joint(_head_bone) - _bones.joint(_spine))


func _pose_leg(i: int, pose: PackedFloat32Array) -> void:
	if _seated > 0.0 or _changing != "":
		_legs[i].reach(global_transform.affine_inverse() * _feet[i], Vector3.BACK)
		_legs[i].turn_foot(-rotation.x)
		return
	var from := Motion.LEGS + i * Motion.LIMB
	var ankle := Motion.point(pose, from)
	ankle.y += ankle_height - Motion.ANKLE - standing_height
	_legs[i].reach(ankle, Motion.point(pose, from + 3))
	_legs[i].turn_whole_foot(Motion.turn(pose, from + 6))


func _pose_free_arm(i: int, pose: PackedFloat32Array) -> void:
	var side := -1.0 if i == 0 else 1.0
	var from := Motion.ARMS + i * Motion.LIMB
	var chest := Motion.turn(pose, Motion.CHEST)
	var hand := _arms[i].position + chest * Motion.point(pose, from)
	var bend := chest * Motion.point(pose, from + 3)
	var busy := _busy_hand(i, side)
	var hold := 0.0
	if not busy.is_empty():
		hand = busy[0]
		bend = busy[1]
		hold = 1.0
	if _taken[i]:
		hand = hand.lerp(to_local(_taken[i].global_position), _grasp[i])
		bend = bend.lerp(Vector3(0.5 * side, -1.0, -0.4), _grasp[i])
		hold = maxf(hold, _grasp[i])
	_arms[i].reach(hand, bend)
	var palm := chest * Motion.turn(pose, from + 6)
	_arms[i].turn_palm(_palm_to(i, side))
	if hold < 1.0:
		var holding := _arms[i].palm()
		_arms[i].turn_hand(palm.slerp(holding, hold).orthonormalized())


## Where a hand holds something of the person's own, and where the elbow looks. Empty if it is free.
func _busy_hand(_arm: int, _side: float) -> Array[Vector3]:
	return []


## Where the palm of a holding hand looks.
func _palm_to(_arm: int, side: float) -> Vector3:
	return Vector3(-side, 0.0, 0.0)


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
