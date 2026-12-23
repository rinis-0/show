class_name BonePose
extends RefCounted
## Puts the bones of a skeleton to places in its own space, parents before children.
## Skeleton3D.set_bone_global_pose counts the whole skeleton again after every bone.
## This one remembers where the parents are, so the skeleton is counted once in a frame.

var _skeleton: Skeleton3D
var _rests: Array[Transform3D] = []
var _places: Array[Transform3D] = []
var _parents: PackedInt32Array = []


func _init(skeleton: Skeleton3D) -> void:
	_skeleton = skeleton
	for bone in skeleton.get_bone_count():
		_rests.append(skeleton.get_bone_global_rest(bone))
		_parents.append(skeleton.get_bone_parent(bone))
	_places = _rests.duplicate()


func find(bone: String) -> int:
	return _skeleton.find_bone(bone)


## Where the joint of the bone is at rest.
func joint(bone: int) -> Vector3:
	return _rests[bone].origin


## Turns the bone from its rest. Without a place its joint stays where it is at rest.
func turn(bone: int, turned: Basis, at := _rests[bone].origin) -> void:
	var place := Transform3D(turned * _rests[bone].basis, at)
	_places[bone] = place
	var parent := _parents[bone]
	var local := _places[parent].affine_inverse() * place if parent >= 0 else place
	_skeleton.set_bone_pose_position(bone, local.origin)
	_skeleton.set_bone_pose_rotation(bone, local.basis.get_rotation_quaternion())
