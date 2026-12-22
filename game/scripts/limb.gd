class_name Limb
extends Node3D
## Two-bone IK in character space. End remains a socket for hand-held props.

@export var upper_length := 0.3
@export var lower_length := 0.27

var _rig: Skeleton3D
var _upper: int
var _lower: int
var _tip: int
var _forearm := Basis.IDENTITY
@onready var _end: Node3D = $End


func bind(rig: Skeleton3D) -> void:
	_rig = rig
	_upper = rig.find_bone(name)
	_lower = rig.find_bone(name + "Bend")
	_tip = rig.find_bone(name + "End")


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
	_turn(_upper, upper, position)
	_turn(_lower, _forearm, position + joint)


func turn_palm(to: Vector3) -> void:
	var y := _forearm.y
	var x := to.slide(y).normalized()
	if x.is_zero_approx():
		x = _forearm.x
	_end.basis = Basis(x, y, x.cross(y))
	# Both sockets use +X for the palm. The meshes are mirror images.
	_turn(_tip, _end.basis * Basis(Vector3.UP, PI if position.x > 0 else 0.0), position + _end.position)


func turn_foot(pitch: float) -> void:
	_end.rotation = Vector3(pitch, 0.0, 0.0)
	_turn(_tip, _end.basis, position + _end.position)


func _turn(index: int, rotation_in_body: Basis, at: Vector3) -> void:
	var pose := _rig.get_bone_global_rest(index)
	pose.basis = rotation_in_body * pose.basis
	pose.origin = at
	_rig.set_bone_global_pose(index, pose)
