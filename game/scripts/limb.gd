class_name Limb
extends Node3D
## Two-bone IK in character space. End remains a socket for hand-held props.

## How far the back of the hem goes up to the leg of a sitting person.
const HEM_LIFT := 0.11

@export var upper_length := 0.3
@export var lower_length := 0.27

var _pose: BonePose
var _upper: int
var _lower: int
var _tip: int
## The back of a skirt, only people in skirts and coats have it.
var _hem: int
var _forearm := Basis.IDENTITY
@onready var _end: Node3D = $End


func bind(pose: BonePose) -> void:
	_pose = pose
	_upper = pose.find(name)
	_lower = pose.find(name + "Bend")
	_tip = pose.find(name + "End")
	_hem = pose.find(name + "Hem")


## Bend towards the pole, keeping the sleeve untwisted as the elbow opens.
func reach(target: Vector3, bend: Vector3) -> void:
	var to := target - position
	var far := clampf(to.length(), absf(upper_length - lower_length) + 0.01, upper_length + lower_length - 0.001)
	var way := to.normalized() if not to.is_zero_approx() else Vector3.DOWN
	var side := bend.slide(way).normalized()
	if side.is_zero_approx():
		side = way.cross(Vector3.RIGHT if absf(way.x) < 0.9 else Vector3.UP).normalized()
	var along := (upper_length ** 2 + far ** 2 - lower_length ** 2) / (2.0 * far)
	var joint := way * along + side * sqrt(maxf(0.0, upper_length ** 2 - along ** 2))
	_end.position = way * far
	var upper := Basis(Quaternion(Vector3.DOWN, joint.normalized()))
	_forearm = Basis(Quaternion(joint.normalized(), (_end.position - joint).normalized())) * upper
	_pose.turn(_upper, upper, position)
	_pose.turn(_lower, _forearm, position + joint)
	if _hem >= 0:
		# When the leg is raised to sit, the cloth under it lies close to the leg and does not hang.
		var lift := HEM_LIFT * smoothstep(0.55, 0.95, joint.normalized().z)
		_pose.turn(_hem, upper, position + upper * Vector3(0.0, 0.0, lift))


func turn_palm(to: Vector3) -> void:
	var y := _forearm.y
	var x := to.slide(y).normalized()
	if x.is_zero_approx():
		x = _forearm.x
	_end.basis = Basis(x, y, x.cross(y))
	# Both sockets use +X for the palm. The meshes are mirror images.
	_pose.turn(_tip, _end.basis * Basis(Vector3.UP, PI if position.x > 0 else 0.0), position + _end.position)


## How the hand is turned now, from the hand that hangs down.
func palm() -> Basis:
	return _end.basis * Basis(Vector3.UP, PI if position.x > 0 else 0.0)


## The hand as it is turned in a movement, from the hand that hangs down.
func turn_hand(turned: Basis) -> void:
	_end.basis = turned * Basis(Vector3.UP, PI if position.x > 0 else 0.0)
	_pose.turn(_tip, turned, position + _end.position)


func turn_whole_foot(turned: Basis) -> void:
	_end.basis = turned
	_pose.turn(_tip, turned, position + _end.position)


func turn_foot(pitch: float) -> void:
	_end.rotation = Vector3(pitch, 0.0, 0.0)
	_pose.turn(_tip, _end.basis, position + _end.position)
