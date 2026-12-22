class_name Host
extends ModelParts
## The TV host as the audience sees him. The origin is at the base of the neck.
## Left and right are the sides of the picture, not of the host.

enum Pose { WAIT, BY_THE_CHAIR, ARMS_WIDE }

const STANDING_HEIGHT := 1.55
const WALK_SPEED := 0.95
## How far a foot travels on the floor in one step.
const STEP := 0.52
const ANKLE := -1.47

## Where the hands are and where the palms look: left hand, right hand, left palm, right palm.
const HANDS := {
	Pose.WAIT: [Vector3(-0.27, -0.7, 0.05), Vector3(0.27, -0.7, 0.05), Vector3.RIGHT, Vector3.LEFT],
	Pose.BY_THE_CHAIR: [Vector3(-0.31, -0.4, 0.33), Vector3(0.56, -0.5, -0.12), Vector3(0.4, 1.0, 0.1), Vector3.DOWN],
	Pose.ARMS_WIDE: [Vector3(-0.71, -0.24, 0.2), Vector3(0.71, -0.24, 0.2), Vector3(0.0, 0.6, 1.0), Vector3(0.0, 0.6, 1.0)],
}
const ELBOWS := {
	Pose.WAIT: [Vector3(-0.2, 0, -1), Vector3(0.2, 0, -1)],
	Pose.BY_THE_CHAIR: [Vector3(-0.6, -1, -0.4), Vector3(0.5, -1, -0.6)],
	Pose.ARMS_WIDE: [Vector3(0, -1, -0.3), Vector3(0, -1, -0.3)],
}

@export var mouth_open: Texture2D
@export var mouth_wide: Texture2D

var talking := false
## Shouts over the applause.
var loud := false

var _pose := Pose.WAIT
var _seated := false
var _tilt := 0.0
var _time := 0.0
var _energy := 0.0
var _walking := false
var _goal := Vector3.ZERO
## Counts double steps.
var _walked := 0.0
var _facing := 0.0
var _hands: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _face: ShaderMaterial
var _mouth_closed: Texture2D
var _next_mouth := 0.0

@onready var _head: Node3D = $Head
@onready var _arms: Array[Limb] = [$ArmLeft, $ArmRight]
@onready var _legs: Array[Limb] = [$LegLeft, $LegRight]


func _ready() -> void:
	super()
	_face = material_named("host_head")
	_mouth_closed = _face.get_shader_parameter("albedo_tex")
	place(position)


## A new picture: the host is already there, nothing glides.
func place(at: Vector3, pose := Pose.WAIT) -> void:
	_show_body(false)
	_walking = false
	_pose = pose
	_facing = 0.0
	position = Vector3(at.x, STANDING_HEIGHT, at.z)
	_hands.assign([HANDS[pose][0], HANDS[pose][1]])
	_process(0.0)


## Walks there step by step, then turns to the camera and waits.
func walk_to(at: Vector3) -> void:
	_goal = Vector3(at.x, STANDING_HEIGHT, at.z)
	_facing = atan2(_goal.x - position.x, _goal.z - position.z)
	_walking = true


## Elbows on the desk, the script in both hands, the head a little to one side.
func sit(at: Vector3) -> void:
	_show_body(true)
	_walking = false
	_facing = 0.0
	position = at
	_process(0.0)


func _show_body(seated: bool) -> void:
	_seated = seated
	_tilt = 1.0 if seated else 0.0
	$DeskArms.visible = seated
	for limb: Limb in _arms + _legs:
		limb.visible = not seated


func _process(delta: float) -> void:
	_time += delta
	_energy = move_toward(_energy, 1.0 if talking else 0.0, delta * 4.0)
	if _walking:
		_walk(delta)
	# A cut turns him at once, a stop takes a moment.
	rotation.y = _facing if _walking or delta == 0.0 else lerp_angle(rotation.y, 0.0, 1.0 - exp(-7.0 * delta))
	# Small nods while talking, almost still while silent. The eyes stay with the audience.
	_head.rotation_degrees = Vector3(
		sin(_time * 5.1) * 2.2 * _energy + sin(_time * 0.9) * 0.6 + _tilt * 1.5,
		sin(_time * 1.3) * 5.0 * _energy + _tilt * 7.0 - rad_to_deg(rotation.y) * 0.72,
		sin(_time * 2.3) * 1.6 * _energy - _tilt * 9.0)
	_move_mouth(delta)
	if not _seated:
		_move_legs()
		_move_arms(delta)


func _walk(delta: float) -> void:
	_walked += WALK_SPEED * delta / (STEP * 2.0)
	var next := Vector3(position.x, STANDING_HEIGHT, position.z).move_toward(_goal, WALK_SPEED * delta)
	_walking = next != _goal
	if not _walking:
		_facing = 0.0
		_walked = 0.0
	position = next + Vector3.DOWN * 0.022 * absf(cos(_walked * TAU)) * (1.0 if _walking else 0.0)


func _move_legs() -> void:
	for i in 2:
		var side := -0.1 if i == 0 else 0.1
		var ground := STANDING_HEIGHT - position.y
		if not _walking:
			_legs[i].reach(Vector3(side * 1.15, ANKLE + ground, 0.02), Vector3.BACK)
			_legs[i].turn_foot(0.0)
			continue
		var phase := fposmod(_walked + i * 0.5, 1.0)
		var foot := Vector3(side * 0.7, ANKLE + ground, 0.0)
		var pitch := 0.0
		if phase < 0.5:
			# On the floor: goes back exactly as fast as the body goes forward.
			foot.z = lerpf(STEP / 2.0, -STEP / 2.0, phase * 2.0)
			pitch = lerpf(-0.3, 0.0, minf(phase * 8.0, 1.0))
		else:
			var swing := phase * 2.0 - 1.0
			foot.z = lerpf(-STEP / 2.0, STEP / 2.0, smoothstep(0.0, 1.0, swing))
			foot.y += sin(swing * PI) * 0.09
			pitch = lerpf(0.7, -0.3, swing)
		_legs[i].reach(foot, Vector3.BACK)
		_legs[i].turn_foot(pitch)


func _move_arms(delta: float) -> void:
	for i in 2:
		var hand: Vector3 = HANDS[_pose][i]
		var palm: Vector3 = HANDS[_pose][i + 2]
		if _walking:
			# The arm goes against the leg of the same side.
			hand += Vector3(0.0, 0.03, -cos((_walked + i * 0.5) * TAU) * 0.24)
		elif talking:
			hand += Vector3(sin(_time * 2.1 + i), sin(_time * 3.7 + i * 2.0), sin(_time * 2.9)) * 0.012 * _energy
		_hands[i] = _hands[i].lerp(hand, 1.0 if delta == 0.0 else 1.0 - exp(-12.0 * delta))
		_arms[i].reach(_hands[i], ELBOWS[_pose][i])
		_arms[i].turn_palm(palm)


## Another picture of the mouth every moment, like in old games.
func _move_mouth(delta: float) -> void:
	_next_mouth -= delta
	if talking and _next_mouth > 0.0:
		return
	_next_mouth = randf_range(0.07, 0.13)
	var mouth := _mouth_closed
	if talking:
		var chance := randf()
		if chance < (0.7 if loud else 0.12):
			mouth = mouth_wide
		elif chance < (0.9 if loud else 0.68):
			mouth = mouth_open
	_face.set_shader_parameter("albedo_tex", mouth)
