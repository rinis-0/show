class_name Limb
extends Node3D
## An arm or a leg from two stiff bones. The origin is the shoulder or the hip.
## Every bone hangs down from its joint along -Y. End is the hand or the shoe.

@export var upper_length := 0.3
@export var lower_length := 0.27

@onready var _upper: Node3D = $Upper
@onready var _lower: Node3D = $Lower
@onready var _end: Node3D = $End


## Puts the end of the limb at the target, in the space of the parent. The joint bends towards bend.
func reach(target: Vector3, bend: Vector3) -> void:
	var to := target - position
	var far := clampf(to.length(), absf(upper_length - lower_length) + 0.01, upper_length + lower_length - 0.001)
	var way := to.normalized()
	var side := (bend - way * bend.dot(way)).normalized()
	var along := (upper_length ** 2 + far ** 2 - lower_length ** 2) / (2.0 * far)
	var joint := way * along + side * sqrt(maxf(0.0, upper_length ** 2 - along ** 2))
	_upper.transform = _bone(Vector3.ZERO, joint, side)
	_lower.transform = _bone(joint, way * far, side)
	_end.position = way * far


## The hand goes on from the arm, the palm looks where told.
func turn_palm(to: Vector3) -> void:
	var y := _lower.basis.y
	var x := (to - y * to.dot(y)).normalized()
	_end.basis = Basis(x, y, x.cross(y))


func turn_foot(pitch: float) -> void:
	_end.rotation = Vector3(pitch, 0.0, 0.0)


func _bone(from: Vector3, to: Vector3, side: Vector3) -> Transform3D:
	var y := (from - to).normalized()
	var z := (side - y * side.dot(y)).normalized()
	return Transform3D(Basis(y.cross(z), y, z), from)
