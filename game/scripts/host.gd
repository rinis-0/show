class_name Host
extends Figure
## The TV host as the audience sees him.

enum Pose { WAIT, BY_THE_CHAIR, ARMS_WIDE }

const STANDING_HEIGHT := 1.55

## Where the hands are and where the palms look: left hand, right hand, left palm, right palm.
const HANDS := {
	Pose.WAIT: [Vector3(-0.23, -0.7, 0.05), Vector3(0.23, -0.7, 0.05), Vector3.RIGHT, Vector3.LEFT],
	Pose.BY_THE_CHAIR: [Vector3(-0.31, -0.4, 0.33), Vector3(0.56, -0.5, -0.12), Vector3(0.4, 1.0, 0.1), Vector3.DOWN],
	Pose.ARMS_WIDE: [Vector3(-0.71, -0.24, 0.2), Vector3(0.71, -0.24, 0.2), Vector3(0.0, 0.6, 1.0), Vector3(0.0, 0.6, 1.0)],
}
const ELBOWS := {
	Pose.WAIT: [Vector3(-0.08, 0, -1), Vector3(0.08, 0, -1)],
	Pose.BY_THE_CHAIR: [Vector3(-0.6, -1, -0.4), Vector3(0.5, -1, -0.6)],
	Pose.ARMS_WIDE: [Vector3(0, -1, -0.3), Vector3(0, -1, -0.3)],
}

var _pose := Pose.WAIT
var _seated := false
var _tilt := 0.0
## Degrees, up.
var _raised := 0.0
var _hands: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]


func _ready() -> void:
	super()
	place(position)


## A new picture: the host is already there, nothing glides.
func place(at: Vector3, pose := Pose.WAIT) -> void:
	_show_body(false)
	_walking = false
	_stride = 0.0
	_pose = pose
	_facing = 0.0
	position = _on_floor(at)
	_hands.assign([HANDS[pose][0], HANDS[pose][1]])
	_process(0.0)


## Elbows on the desk, the script in both hands, the head a little to one side.
func sit(at: Vector3) -> void:
	_show_body(true)
	_walking = false
	_stride = 0.0
	_facing = 0.0
	position = at
	_process(0.0)


## A glance at the ceiling, or back to the audience.
func look_up(up: bool) -> void:
	var angle := 27.0 if up else 0.0
	if _raised != angle:
		create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_property(self, "_raised", angle, 0.45)


func _show_body(seated: bool) -> void:
	_seated = seated
	_tilt = 1.0 if seated else 0.0
	$DeskArms.visible = seated


func _process(delta: float) -> void:
	super(delta)
	# A cut turns him at once, a stop takes a moment.
	rotation.y = _facing if _walking or delta == 0.0 else lerp_angle(rotation.y, 0.0, 1.0 - exp(-7.0 * delta))
	# Small nods while talking, almost still while silent. The eyes stay with the audience.
	_head.rotation_degrees = Vector3(
		sin(_time * 5.1) * 2.2 * _energy + sin(_time * 0.9) * 0.6 + _tilt * 1.5 - _raised,
		sin(_time * 1.3) * 5.0 * _energy + _tilt * 7.0 - rad_to_deg(rotation.y) * 0.72,
		sin(_time * 2.3) * 1.6 * _energy - _tilt * 9.0)
	_pose_body()
	if _seated:
		_read_script()
	else:
		_move_legs()
		_move_arms(delta)


## Keep both wrists on the paper while speaking.
func _read_script() -> void:
	$DeskArms.position.y = sin(_time * 2.4) * (0.002 + 0.005 * _energy)
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var wrist: Vector3 = $DeskArms.position + Vector3(side * 0.176, -0.36, 0.54)
		_arms[i].reach(wrist, Vector3(side * 0.9, -1.0, -0.2))
		_arms[i].turn_palm(Vector3(-side, 0.0, -0.4))
		_legs[i].reach(Vector3(side * 0.115, -1.1, 0.37), Vector3.BACK)
		_legs[i].turn_foot(0.0)


## Turns to the audience and waits.
func _stop() -> void:
	_facing = 0.0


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
