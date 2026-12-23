class_name Figure
extends RetroModel
## A person who walks and talks. The origin is at the base of the neck.
## Left and right are the sides of the picture, not of the person.

## The end of a walk.
signal arrived

@export var standing_height := 1.55
@export var walk_speed := 0.95
## How far a foot travels on the floor in one step.
@export var step := 0.52
## From the floor to the ankle.
@export var ankle_height := 0.08
## Half of the distance between the feet.
@export var stance := 0.115
## Material of the head: its texture is changed while talking.
@export var head_material := ""
@export var mouth_open: Texture2D
@export var mouth_wide: Texture2D

var talking := false
## Shouts over the applause.
var loud := false

var _time := 0.0
## From 0 (silent) to 1 (in the middle of a talk).
var _energy := 0.0
var _walking := false
var _path: Array[Vector3] = []
## Counts double steps.
var _walked := 0.0
var _stride := 0.0
var _facing := 0.0
var _face: ShaderMaterial
var _mouth_closed: Texture2D
var _next_mouth := 0.0
## The meshes of the body, by the names from _group_of.
var _parts := {}

@onready var _skeleton: Skeleton3D = $Model.find_children("*", "Skeleton3D", true, false)[0]
@onready var _bones := BonePose.new(_skeleton)
@onready var _head_bone := _bones.find("Head")
@onready var _spine := _bones.find("Spine")
@onready var _head: Node3D = $Head
@onready var _arms: Array[Limb] = [$ArmLeft, $ArmRight]
@onready var _legs: Array[Limb] = [$LegLeft, $LegRight]


func _ready() -> void:
	super()
	for limb: Limb in _arms + _legs:
		limb.bind(_bones)
	_face = material_named(head_material)
	_mouth_closed = _face.get_shader_parameter("albedo_tex")
	_parts = BodyParts.join(_skeleton, _group_of)
	_parts["head"].material_override = _face


## Parts of one group become one mesh. What has to hide or to look different needs a group of its own.
func _group_of(part: MeshInstance3D) -> String:
	var texture: Texture2D = part.get_active_material(0).get_shader_parameter("albedo_tex")
	return "head" if texture == _mouth_closed and part.name != "neck" else "body"


## Walks there step by step, through the other points if there are any.
func walk_to(at: Vector3, then: Array[Vector3] = []) -> void:
	_path = [_on_floor(at)]
	for point in then:
		_path.append(_on_floor(point))
	_facing = _direction_to(_path[0])
	_walking = true


func _on_floor(at: Vector3) -> Vector3:
	return Vector3(at.x, standing_height, at.z)


func _direction_to(point: Vector3) -> float:
	return atan2(point.x - position.x, point.z - position.z)


func _process(delta: float) -> void:
	_time += delta
	_energy = move_toward(_energy, 1.0 if talking else 0.0, delta * 4.0)
	if _walking:
		_walk(delta)
	_stride = move_toward(_stride, 1.0 if _walking else 0.0, delta * 6.0)
	if is_zero_approx(_stride):
		_walked = 0.0
	_move_mouth(delta)


## A small breath and a counterturn of the chest on each step.
func _pose_body() -> void:
	var turn := sin(_walked * TAU) * 0.05 * _stride
	var breath := sin(_time * 1.65) * 0.009
	_bones.turn(_spine, Basis(Vector3.UP, turn) * Basis(Vector3.RIGHT, breath))
	_bones.turn(_head_bone, _head.basis)


func _walk(delta: float) -> void:
	_walked += walk_speed * delta / (step * 2.0)
	var next := _on_floor(position).move_toward(_path[0], walk_speed * delta)
	if next == _path[0]:
		_path.pop_front()
		if _path.is_empty():
			_walking = false
			position = next
			_stop()
			arrived.emit()
			return
		position = next
		_facing = _direction_to(_path[0])
	position = next + Vector3.DOWN * 0.022 * _stride * cos(_walked * TAU) ** 2


## What the person does at the end of the way.
func _stop() -> void:
	pass


func _move_legs() -> void:
	var ground := standing_height - position.y
	var ankle := ankle_height - standing_height + ground
	for i in 2:
		var side := -stance if i == 0 else stance
		if is_zero_approx(_stride):
			_legs[i].reach(Vector3(side, ankle, 0.02), Vector3.BACK)
			_legs[i].turn_foot(0.0)
			continue
		var phase := fposmod(_walked + i * 0.5, 1.0)
		var foot := Vector3(side * 0.61, ankle, 0.0)
		var pitch := 0.0
		if phase < 0.5:
			# On the floor: goes back exactly as fast as the body goes forward.
			foot.z = lerpf(step / 2.0, -step / 2.0, phase * 2.0)
			pitch = -0.22 * (1.0 - smoothstep(0.0, 0.13, phase))
			pitch += 0.48 * smoothstep(0.35, 0.5, phase)
			foot.y += maxf(0.0, pitch) * 0.11
		else:
			var swing := phase * 2.0 - 1.0
			foot.z = lerpf(-step / 2.0, step / 2.0, smoothstep(0.0, 1.0, swing))
			foot.y += 0.053 * (1.0 - swing) + sin(swing * PI) * 0.066
			pitch = lerpf(0.48, -0.22, smoothstep(0.06, 0.94, swing))
		foot = Vector3(side, ankle, 0.02).lerp(foot, _stride)
		pitch *= _stride
		_legs[i].reach(foot, Vector3.BACK)
		_legs[i].turn_foot(pitch)


## Another picture of the mouth every moment, like in old games.
func _move_mouth(delta: float) -> void:
	_next_mouth -= delta
	if talking and _next_mouth > 0.0:
		return
	_next_mouth = randf_range(0.07, 0.13)
	var mouth := _mouth_closed
	if talking:
		var chance := randf()
		if chance < (0.7 if loud else 0.12):
			mouth = mouth_wide
		elif chance < (0.9 if loud else 0.68):
			mouth = mouth_open
	_face.set_shader_parameter("albedo_tex", mouth)
