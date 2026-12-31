extends CrewMember
## Uses the crew's own speech, face and head tracking. The workstation supplies hand targets.

const POSE = preload("res://scripts/studio_pose.gd")
const STEP := 0.34
const FOOT := Vector3(0.118, 0.11, 0.0)

var pose := POSE.new()
var _step := 0
var _sound := AudioStreamPlayer3D.new()
var _focus := Marker3D.new()


func _ready() -> void:
	super()
	_look.get_skeleton().add_child(pose)
	visibility_changed.connect(_body_visibility)
	_body_visibility()
	_sound.stream = Person.STEPS
	_sound.volume_db = -15.0
	_sound.unit_size = 1.8
	add_child(_sound)
	add_child(_focus)
	work = [_focus]
	look(Vector3(0, 1.25, 0.7))


func _body_visibility() -> void:
	$Body/Shape.set_deferred("disabled", not is_visible_in_tree())


func look(at: Vector3) -> void:
	_focus.position = at


func reach(right: Vector3, left: Vector3, seconds: float) -> void:
	var start := pose.hands.duplicate()
	var move := func(t: float) -> void:
		pose.hands[0] = start[0].lerp(right, t)
		pose.hands[1] = start[1].lerp(left, t)
	if pose.reach == 0.0:
		move.call(1.0)
		await _smooth().tween_property(pose, "reach", 1.0, seconds).finished
	else:
		await _smooth().tween_method(move, 0.0, 1.0, seconds).finished


func release(seconds := 0.6) -> void:
	await _smooth().tween_property(pose, "reach", 0.0, seconds).finished


func leave_console(chair: Node3D, room: Node3D) -> void:
	look(Vector3(0.25, 0.9, 0.6))
	await reach(Vector3(-0.15, 1.16, 0.02), Vector3(0.15, 1.16, 0.02), 0.7)
	var phones: Node3D = $Model/Skeleton/Skeleton3D/GearHolder/GearJoined
	phones.reparent(room)
	var start := phones.global_position
	_smooth().tween_property(phones, "global_position", start + Vector3.UP * 0.21, 0.5)
	await reach(Vector3(-0.14, 1.36, 0.02), Vector3(0.14, 1.36, 0.02), 0.5)
	_smooth().tween_property(phones, "global_position", start + global_basis * Vector3(0, 0.08, 0.32), 0.55)
	await reach(Vector3(-0.13, 1.24, 0.30), Vector3(0.13, 1.24, 0.30), 0.55)
	_smooth().tween_property(phones, "global_position", start + global_basis * Vector3(0.12, -0.37, 0.46), 0.75)
	await reach(Vector3(-0.01, 0.9, 0.41), Vector3(0.25, 0.9, 0.41), 0.75)
	await release()
	for i in 2:
		pose.feet[i] = to_global(FOOT * Vector3(-1 if i == 0 else 1, 1, 1) + Vector3.BACK * 0.35)
	# Roll the chair back and get the feet under the hips before leaving the desk.
	_smooth().tween_property(chair, "position:x", chair.position.x + 0.37, 1.0)
	for i in 2:
		await _step_to(global_transform, 0.28)
	await _smooth().tween_property(pose, "rise", 1.0, 1.1).finished


func walk(to: Vector3, player: Player) -> void:
	var way := global_position.direction_to(to)
	var yaw := atan2(way.x, way.z)
	look(Vector3(0, 1.4, 3.0))
	var turns := ceili(absf(angle_difference(rotation.y, yaw)) / 0.65)
	for i in turns:
		await _step_to(Transform3D(Basis(Vector3.UP, lerp_angle(rotation.y, yaw, 1.0 / (turns - i))), position), 0.24)
	var count := ceili(position.distance_to(to) / STEP)
	for i in count:
		var next := position.lerp(to, 1.0 / (count - i))
		while talking:
			await get_tree().create_timer(0.2, false).timeout
		# Step round a stationary host instead of waiting for him to leave.
		var across := way.cross(Vector3.UP)
		var offset := next - player.global_position
		var distance := absf(offset.dot(way))
		if distance < 0.85 and absf(offset.dot(across)) < 0.62:
			var side := 1.0 if offset.dot(across) >= 0.0 else -1.0
			var space := 0.62 * smoothstep(0.85, 0.1, distance)
			next += across * side * clampf(space - absf(offset.dot(across)), 0.0, STEP)
		await _step_to(Transform3D(basis, next), 0.36)
	await _step_to(transform, 0.27)


func _step_to(destination: Transform3D, seconds: float) -> void:
	var from := transform
	var start: Vector3 = pose.feet[_step]
	var side := -1.0 if _step == 0 else 1.0
	var end := destination * (FOOT * Vector3(side, 1, 1))
	var step := func(t: float) -> void:
		transform = from.interpolate_with(destination, t)
		pose.feet[_step] = start.lerp(end, smoothstep(0, 1, t)) + Vector3.UP * 0.065 * sin(PI * t)
		pose.stride = side * sin(PI * t)
	await create_tween().tween_method(step, 0.0, 1.0, seconds).finished
	_step = 1 - _step
	_sound.play()


func _smooth() -> Tween:
	return create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
