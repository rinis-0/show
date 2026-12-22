class_name Reporter
extends Figure
## Lera, the reporter of the channel and a friend of the host. In reports she has a microphone,
## in the studio her hands are free for other things.

enum Thing { NOTHING, MIC, ZUCCHINI }

## Where the held thing is, from the base of the neck: raised as in the reference picture, and on the way.
const HAND_UP := Vector3(0.033, -0.133, 0.2)
const HAND_DOWN := Vector3(-0.17, -0.42, 0.14)
## From the held thing to the wrist.
const WRIST := Vector3(-0.106, -0.144, -0.01)
## A free hand, on the right of the picture. The other one is a mirror.
const FREE_HAND := Vector3(0.21, -0.585, 0.03)
## The pose of the head in the reference picture: a little turned and tilted, the eyes on the viewer.
const TURN := 19.0
const TILT := -10.2
## From the hips to the base of the neck.
const TORSO := 0.6
## The hips over the seat.
const THIGH := 0.075
## The hands at the edges of the newspaper, in its space.
const PAPER_EDGES: Array[Vector3] = [Vector3(-0.2, -0.13, -0.05), Vector3(0.2, -0.13, -0.05)]

## Looks at this one while talking and on the way.
var listener: Node3D
var holding := Thing.NOTHING:
	set(value):
		holding = value
		$Grip.visible = value != Thing.NOTHING
		$Grip/Mic.visible = value == Thing.MIC
		$Grip/Zucchini.visible = value == Thing.ZUCCHINI
		$ArmLeft/End/Hand.visible = value == Thing.NOTHING
## Sits with an open newspaper.
var reading := false:
	set(value):
		reading = value
		$Paper.visible = value

var _look := Basis.IDENTITY
## What the hands hold on to, and how firmly: from 0 to 1.
var _taken: Array[Node3D] = [null, null]
var _grasp: Array[float] = [0.0, 0.0]
## From 0 (stands) to 1 (sits).
var _seated := 0.0
var _seat := Vector3.ZERO
var _feet: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _stood := Vector3.ZERO

@onready var _grip: Node3D = $Grip
@onready var _paper: Node3D = $Paper


func _ready() -> void:
	super()
	_grip.position = HAND_DOWN
	# The collar is almost flat on the coat: its shadow would be a black spot.
	for part in $Model.get_children():
		if part.name.contains("lapel") or part.name.contains("collar"):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holding = Thing.NOTHING
	reading = false
	$Lap.hide()


## The thing in the hand goes up to the face or down.
func raise_hand(up: bool, time := 0.7) -> void:
	move_hand(HAND_UP if up else HAND_DOWN, time)


func move_hand(to: Vector3, time: float) -> void:
	await _smooth().tween_property(_grip, "position", to, time).finished


## The hand goes to the marker and stays with it, also when the marker moves. 0 is the hand on the left of the picture.
func take(side: int, marker: Node3D, time := 0.7) -> void:
	_taken[side] = marker
	await _smooth().tween_method(func(value: float) -> void: _grasp[side] = value, _grasp[side], 1.0, time).finished


func let_go(side: int, time := 0.7) -> void:
	await _smooth().tween_method(func(value: float) -> void: _grasp[side] = value, _grasp[side], 0.0, time).finished
	_taken[side] = null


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
	var hips := _seat + Vector3.UP * (THIGH + TORSO * cos(rotation.x))
	var back := global_basis.y.slide(Vector3.UP) * TORSO
	position = _stood.lerp(hips + back, _seated)
	for i in 2:
		_legs[i].reach(global_transform.affine_inverse() * _feet[i], Vector3.BACK)
		_legs[i].turn_foot(-rotation.x)


func _move_arms() -> void:
	# The arm goes against the leg of the same side.
	var swing := cos((_walked + 0.5) * TAU) * 0.2 if _walking else 0.0
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var hand := Vector3(FREE_HAND.x * side, FREE_HAND.y + absf(swing) * 0.15, FREE_HAND.z + swing * -side)
		var bend := Vector3(0.2 * side, 0.0, -1.0)
		if i == 0 and holding != Thing.NOTHING:
			hand = _grip.position + WRIST
			bend = Vector3(-0.55, -1.0, -0.35)
		elif reading:
			hand = _paper.transform * PAPER_EDGES[i]
			bend = Vector3(0.6 * side, -1.0, -0.4)
		if _taken[i]:
			hand = hand.lerp(to_local(_taken[i].global_position), _grasp[i])
			bend = bend.lerp(Vector3(0.5 * side, -1.0, -0.4), _grasp[i])
		_arms[i].reach(hand, bend)
		_arms[i].turn_palm(Vector3(-side, 0.0, 0.0))


func _move_head(delta: float) -> void:
	var wanted := Basis.IDENTITY
	if listener:
		var to := to_local(listener.global_position) - _head.position
		var side := atan2(to.x, to.z)
		# Does not look back over the shoulder.
		if absf(side) < 1.3:
			var up := atan2(to.y - 0.1, Vector2(to.x, to.z).length())
			var pose := 0.35 if _walking else 1.0
			wanted = (Basis(Vector3.UP, side) * Basis(Vector3.RIGHT, -up)
				* Basis(Vector3.BACK, deg_to_rad(TILT * pose + sin(_time * 1.7) * 1.8 * _energy))
				* Basis(Vector3.UP, deg_to_rad(TURN * pose + sin(_time * 1.1) * 4.0 * _energy)))
	elif reading:
		# The eyes go along the lines.
		# Looks up from the page for a sip.
		var down := lerpf(0.42, -0.02, _grasp[0])
		wanted = Basis(Vector3.UP, sin(_time * 0.8) * 0.1 * (1.0 - _grasp[0])) * Basis(Vector3.RIGHT, down)
	wanted *= Basis(Vector3.RIGHT, deg_to_rad(sin(_time * 4.3) * 1.6 * _energy + sin(_time * 0.9) * 0.5))
	_look = _look.slerp(wanted, 1.0 - exp(-5.0 * delta)).orthonormalized()
	_head.basis = _look
