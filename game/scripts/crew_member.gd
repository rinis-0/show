class_name CrewMember
extends RetroModel
## Crew face and attention. A workstation can drive the hands independently.
## The model has a skeleton with the animations "idle" and "talk".

const BLEND := 0.45
## After an answer the eyes stay on the person for a moment.
const ATTENTION := 2.4

## The name in the lines of the dialogue files: "Витя: ...".
@export var person := ""
## Material of the face: its texture is changed while talking and blinking.
@export var face := ""
@export var mouth_open: Texture2D
@export var mouth_wide: Texture2D
@export var eyes_shut: Texture2D
## The things this person looks at while working, one after another.
@export var work: Array[Node3D] = []
## Lines of the show that are said aloud.
@export var on_air: OnAir
## Lines the player asks for.
@export var remark: Remark

var talking := false:
	set(value):
		if talking != value:
			talking = value
			if _player.has_animation("talk"):
				_player.play("talk" if value else "idle", BLEND)

var _listener: Node3D
var _attention := 0.0
## Seconds until the answer to the player ends.
var _answer_left := 0.0
var _looks_at := 0
var _next_look := 0.0
var _next_blink := 2.0
var _next_mouth := 0.0
var _calm: Texture2D
var _look := HeadLook.new()

@onready var _player: AnimationPlayer = $Model/AnimationPlayer
@onready var _material: ShaderMaterial


func _init() -> void:
	_wear = 0.0


func _ready() -> void:
	super()
	var skeleton: Skeleton3D = find_children("*", "Skeleton3D", true, false)[0]
	# The portrait model has a single skinned face, without expression textures.
	if not face.is_empty():
		_material = material_named(face)
		_calm = _material.get_shader_parameter("albedo_tex")
		BodyParts.join(skeleton, func(part: MeshInstance3D) -> String: return part.name)
	skeleton.add_child(_look)
	_look.target = to_global(Vector3(0.0, 1.4, 3.0))
	for animation in _player.get_animation_list():
		_player.get_animation(animation).loop_mode = Animation.LOOP_LINEAR
	_player.play("idle")
	if on_air:
		on_air.speaker_changed.connect(_on_speaker_changed)
	if remark:
		remark.remark_requested.connect(_answer)


func _on_speaker_changed(who: String) -> void:
	_listener = get_viewport().get_camera_3d()
	talking = who == person
	if talking:
		_attention = ATTENTION


func _answer(line: String) -> void:
	_listener = get_viewport().get_camera_3d()
	_attention = ATTENTION
	talking = true
	_answer_left = clampf(line.length() * 0.05, 1.0, 3.2)


func _process(delta: float) -> void:
	if _answer_left > 0.0:
		_answer_left -= delta
		if _answer_left <= 0.0:
			talking = false
	if not talking:
		_attention -= delta
	_choose_look(delta)
	if _material:
		_move_face(delta)


func _choose_look(delta: float) -> void:
	if (talking or _attention > 0.0) and is_instance_valid(_listener):
		_look.target = _listener.global_position
		_look.quickness = 5.0
		return
	_look.quickness = 2.2
	_next_look -= delta
	if _next_look <= 0.0 and not work.is_empty():
		_next_look = randf_range(3.0, 7.0)
		_looks_at = (_looks_at + 1) % work.size()
	if not work.is_empty():
		_look.target = work[_looks_at].global_position


## Another picture of the face every moment, like in old games.
func _move_face(delta: float) -> void:
	_next_blink -= delta
	_next_mouth -= delta
	if talking:
		if _next_mouth > 0.0:
			return
		_next_mouth = randf_range(0.07, 0.13)
		var chance := randf()
		_show(mouth_wide if chance < 0.14 else mouth_open if chance < 0.68 else _calm)
		_look.jaw = 7.0 if chance < 0.14 else 3.5 if chance < 0.68 else 0.0
		return
	_look.jaw = 0.0
	_show(eyes_shut if _next_blink < 0.0 else _calm)
	if _next_blink < -0.13:
		_next_blink = randf_range(2.0, 6.0)


func _show(picture: Texture2D) -> void:
	_material.set_shader_parameter("albedo_tex", picture)
