class_name HeadLook
extends SkeletonModifier3D
## Turns the head of a person towards a point and opens the jaw, on top of the played animation.
## The bones are "neck", "head" and "jaw", the person looks along Z.

## How far the head turns and nods, degrees.
const TURN := 72.0
const NOD := 28.0
## The neck takes this part of the turn.
const NECK := 0.4

## In the space of the world.
var target := Vector3.ZERO
## How fast the head follows.
var quickness := 4.0
## Degrees.
var jaw := 0.0

var _turn := 0.0
var _nod := 0.0


func _process_modification() -> void:
	var skeleton := get_skeleton()
	var neck := skeleton.find_bone("neck")
	var head := skeleton.find_bone("head")
	var chin := skeleton.find_bone("jaw")
	if neck < 0:
		neck = skeleton.find_bone("Neck")
		head = skeleton.find_bone("Head")
	# Asks for the whole skeleton only once in a frame, the rest is counted here.
	var chest := skeleton.get_bone_global_pose(skeleton.get_bone_parent(neck))
	var low := chest * skeleton.get_bone_pose(neck)
	var pose := low * skeleton.get_bone_pose(head)
	var way := skeleton.to_local(target) - pose.origin
	# The eyes are higher than the joint.
	way.y -= 0.09
	var follow := 1.0 - exp(-quickness * get_process_delta_time())
	_turn = lerpf(_turn, clampf(atan2(way.x, way.z), -deg_to_rad(TURN), deg_to_rad(TURN)), follow)
	_nod = lerpf(_nod, clampf(-atan2(way.y, Vector2(way.x, way.z).length()), -deg_to_rad(NOD), deg_to_rad(NOD)), follow)
	var turned_low := Transform3D(_turned(NECK) * low.basis, low.origin)
	# The joints follow the neck, the turn of the head does not add to it.
	var turned_head := Transform3D(_turned(1.0) * pose.basis, turned_low * (low.affine_inverse() * pose.origin))
	_put(skeleton, neck, chest, turned_low)
	_put(skeleton, head, turned_low, turned_head)
	if chin >= 0:
		var open := turned_head * skeleton.get_bone_pose(chin)
		open.basis = Basis(_turned(1.0).x, deg_to_rad(jaw)) * open.basis
		_put(skeleton, chin, turned_head, open)


func _put(skeleton: Skeleton3D, bone: int, parent: Transform3D, place: Transform3D) -> void:
	skeleton.set_bone_pose_rotation(bone, (parent.basis.inverse() * place.basis).get_rotation_quaternion())


func _turned(part: float) -> Basis:
	return Basis(Vector3.UP, _turn * part) * Basis(Vector3.RIGHT, _nod * part)
