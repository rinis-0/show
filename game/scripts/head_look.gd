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
	var head := skeleton.find_bone("head")
	var pose := skeleton.get_bone_global_pose(head)
	var way := skeleton.to_local(target) - pose.origin
	# The eyes are higher than the joint.
	way.y -= 0.09
	var follow := 1.0 - exp(-quickness * get_process_delta_time())
	_turn = lerpf(_turn, clampf(atan2(way.x, way.z), -deg_to_rad(TURN), deg_to_rad(TURN)), follow)
	_nod = lerpf(_nod, clampf(-atan2(way.y, Vector2(way.x, way.z).length()), -deg_to_rad(NOD), deg_to_rad(NOD)), follow)
	var neck := skeleton.find_bone("neck")
	var low := skeleton.get_bone_global_pose(neck)
	low.basis = _turned(NECK) * low.basis
	skeleton.set_bone_global_pose(neck, low)
	pose.origin = skeleton.get_bone_global_pose(head).origin
	pose.basis = _turned(1.0) * pose.basis
	skeleton.set_bone_global_pose(head, pose)
	var chin := skeleton.find_bone("jaw")
	var open := skeleton.get_bone_global_pose(chin)
	open.basis = Basis(_turned(1.0).x, deg_to_rad(jaw)) * open.basis
	skeleton.set_bone_global_pose(chin, open)


func _turned(part: float) -> Basis:
	return Basis(Vector3.UP, _turn * part) * Basis(Vector3.RIGHT, _nod * part)
