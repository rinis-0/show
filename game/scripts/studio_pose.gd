extends SkeletonModifier3D
## The console and camera operators use different skeletons.
## Resolve the hands after the idle clip and keep the planted foot in room space.

var hands := [Vector3.ZERO, Vector3.ZERO]
var reach := 0.0
var grip := 0.0
var rise := 0.0
var feet := [Vector3.ZERO, Vector3.ZERO]
var stride := 0.0
var _rig: Skeleton3D


func _process_modification() -> void:
	_rig = get_skeleton()
	if _rig.find_bone("RightHand") >= 0:
		for i in 2:
			if feet[i] != Vector3.ZERO:
				var side := "Right" if i == 0 else "Left"
				var foot := _rig.find_bone(side + "Foot")
				var ankle := _rig.get_bone_global_pose(foot)
				_bend(side + "UpperLeg", side + "LowerLeg", foot, _rig.to_local(feet[i]), Vector3.BACK)
				ankle.origin = _rig.get_bone_global_pose(foot).origin
				_rig.set_bone_global_pose(foot, ankle)
		if reach > 0.0:
			_camera_arm("Right", 0, -1.0)
			_camera_arm("Left", 1, 1.0)
		return
	if rise > 0.0:
		var hips := _rig.find_bone("hips")
		var pose := _rig.get_bone_global_pose(hips)
		pose.origin += Vector3(0, 0.36, 0.05) * rise
		pose.origin.y -= absf(stride) * 0.018
		_rig.set_bone_global_pose(hips, pose)
	for i in 2:
		var side := "_R" if i == 0 else "_L"
		var sign_x := -1.0 if i == 0 else 1.0
		if rise > 0.0:
			var foot := _rig.find_bone("foot" + side)
			var ankle := _rig.get_bone_global_pose(foot)
			_bend("thigh" + side, "shin" + side, foot, _rig.to_local(feet[i]), Vector3.BACK)
			ankle.origin = _rig.get_bone_global_pose(foot).origin
			_rig.set_bone_global_pose(foot, ankle)
		if rise > 0.0 or reach > 0.0:
			var hand := _rig.find_bone("hand" + side)
			var at := _rig.get_bone_global_pose(hand).origin
			at = at.lerp(Vector3(0.247 * sign_x, 0.92, 0.08 + sign_x * stride * 0.14), rise)
			_bend("upper_arm" + side, "forearm" + side, hand, at.lerp(hands[i], reach),
					Vector3(0.62 * sign_x, -1.0, -0.5))


func _camera_arm(side: String, index: int, sign_x: float) -> void:
	var hand := _rig.find_bone(side + "Hand")
	var wrist := _rig.get_bone_global_pose(hand).origin
	_bend(side + "UpperArm", side + "LowerArm", hand, wrist.lerp(hands[index], reach),
			Vector3(0.55 * sign_x, -1.0, -0.5))
	if grip > 0.0:
		var palm := _rig.get_bone_global_pose(hand)
		palm.basis = Basis(Vector3.BACK, -sign_x * 0.75 * grip) * palm.basis
		_rig.set_bone_global_pose(hand, palm)


func _bend(upper: String, lower: String, tip: int, target: Vector3, pole: Vector3) -> void:
	var a := _rig.find_bone(upper)
	var b := _rig.find_bone(lower)
	var root := _rig.get_bone_global_pose(a).origin
	var joint := _rig.get_bone_global_pose(b).origin
	var end := _rig.get_bone_global_pose(tip).origin
	var first := root.distance_to(joint)
	var second := joint.distance_to(end)
	var axis := root.direction_to(target)
	var dist := clampf(root.distance_to(target), absf(first - second) + 0.001, first + second - 0.001)
	var along := (first * first - second * second + dist * dist) / (2.0 * dist)
	var bend := pole.slide(axis).normalized() * sqrt(maxf(0.0, first * first - along * along))
	_aim(a, joint - root, axis * along + bend)
	var elbow := _rig.get_bone_global_pose(b).origin
	_aim(b, _rig.get_bone_global_pose(tip).origin - elbow, axis * (dist - along) - bend)


func _aim(bone: int, previous: Vector3, next: Vector3) -> void:
	var pose := _rig.get_bone_global_pose(bone)
	pose.basis = Basis(Quaternion(previous.normalized(), next.normalized())) * pose.basis
	_rig.set_bone_global_pose(bone, pose)
