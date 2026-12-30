class_name Host
extends Person
## The TV host as the audience sees him.

enum Pose { WAIT, BY_THE_CHAIR, ARMS_WIDE }

const STANDING_HEIGHT := 1.55

## Where the hands are and where the palms look: left hand, right hand, left palm, right palm.
const HANDS := {
	Pose.BY_THE_CHAIR: [Vector3(-0.31, -0.4, 0.33), Vector3(0.56, -0.5, -0.12), Vector3(0.4, 1.0, 0.1), Vector3.DOWN],
	Pose.ARMS_WIDE: [Vector3(-0.71, -0.24, 0.2), Vector3(0.71, -0.24, 0.2), Vector3(0.0, 0.6, 1.0), Vector3(0.0, 0.6, 1.0)],
}
const ELBOWS := {
	Pose.BY_THE_CHAIR: [Vector3(-0.6, -1, -0.4), Vector3(0.5, -1, -0.6)],
	Pose.ARMS_WIDE: [Vector3(0, -1, -0.3), Vector3(0, -1, -0.3)],
}
## The right hand on the script, in the space of the desk: the wrist and where the fingers go.
## The curled hand in the model is made for this place, see limbs.py.
const DESK_WRIST := Vector3(0.188, -0.362, 0.53)
const DESK_FINGERS := Vector3(-0.06, 0.017, 0.125)

var pace := 1.0
var _pose := Pose.WAIT
var _at_desk := false
var _tilt := 0.0
## Degrees, up.
var _raised := 0.0


func _process(delta: float) -> void:
	super(delta * pace)


func _ready() -> void:
	super()
	_lean = 0.0
	place(position)


## The curled hands at the desk are not the hands he walks with.
func _group_of(part: MeshInstance3D) -> String:
	if part.name.ends_with("Desk"):
		return "desk_hands"
	if part.name.ends_with("Palm"):
		return "hands"
	return super(part)


## A new picture: the host is already there, nothing glides.
func place(at: Vector3, pose := Pose.WAIT) -> void:
	_go_to_desk(false)
	_pose = pose
	position = _on_floor(at)
	_cut()


## In a new picture he is already walking.
func walk_to(at: Vector3, then: Array[Vector3] = []) -> void:
	super(at, then)
	_stride = 1.0


## Elbows on the desk, the script in both hands, the head a little to one side.
func sit(at: Vector3) -> void:
	_go_to_desk(true)
	position = at
	rotation = Vector3.ZERO
	_seat = at + Vector3.DOWN * (THIGH + torso)
	for i in 2:
		_feet[i] = global_transform * Vector3((-1 if i == 0 else 1) * stance, -1.1, 0.37)
	_cut()


## A glance at the ceiling, or back to the audience.
func look_up(up: bool) -> void:
	var angle := 27.0 if up else 0.0
	if _raised != angle:
		create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_property(self, "_raised", angle, 0.45)


func _go_to_desk(seated: bool) -> void:
	_at_desk = seated
	_seated = 1.0 if seated else 0.0
	_tilt = _seated
	$DeskArms.visible = seated
	_parts["desk_hands"].visible = seated
	_parts["hands"].visible = not seated


func _cut() -> void:
	_walking = false
	_stride = 0.0
	_facing = 0.0
	rotation = Vector3.ZERO
	_process(0.0)


## Turns to the audience and waits.
func _stop() -> void:
	_facing = 0.0


## Small nods while talking, almost still while silent. The eyes stay with the audience.
func _move_head(_delta: float) -> void:
	_head.rotation_degrees = Vector3(
		sin(_time * 5.1) * 2.2 * _energy + sin(_time * 0.9) * 0.6 + _tilt * 1.5 - _raised,
		sin(_time * 1.3) * 5.0 * _energy + _tilt * 7.0 - rad_to_deg(rotation.y) * 0.72,
		sin(_time * 2.3) * 1.6 * _energy - _tilt * 9.0)


func _busy_hand(arm: int, side: float) -> Array[Vector3]:
	if _pose == Pose.WAIT:
		return super(arm, side)
	var live := Vector3(sin(_time * 2.1 + arm), sin(_time * 3.7 + arm * 2.0), sin(_time * 2.9)) * 0.016 * _energy
	return [HANDS[_pose][arm] + live, ELBOWS[_pose][arm]]


func _palm_to(arm: int, side: float) -> Vector3:
	return super(arm, side) if _pose == Pose.WAIT else HANDS[_pose][arm + 2]


func _pose_free_arm(i: int, pose: PackedFloat32Array) -> void:
	if _at_desk:
		_hold_script(i)
	else:
		super(i, pose)


## Both wrists stay on the paper while he speaks.
func _hold_script(i: int) -> void:
	var side := -1.0 if i == 0 else 1.0
	var mirror := Vector3(side, 1.0, 1.0)
	$DeskArms.position.y = sin(_time * 2.4) * (0.002 + 0.005 * _energy)
	_arms[i].reach($DeskArms.position + DESK_WRIST * mirror, Vector3(side * 1.6, -1.0, -0.1))
	var up := -(DESK_FINGERS * mirror).normalized()
	var out := Vector3.RIGHT.slide(up).normalized()
	_arms[i].turn_hand(Basis(out, up, out.cross(up)))
