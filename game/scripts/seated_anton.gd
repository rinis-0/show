extends Node3D
## Seated presenter. Each cue starts with the subtitle, including during replay.
const MODEL = preload("res://assets/anton/anton.glb")
const FACE = preload("res://assets/anton/portrait.gdshader")
# Pitch, yaw, roll in degrees, eye frame, gaze, smile, forward lean in degrees.
const POSES := {
	"notes": [-17, 4, -3, 0, 7, false, 5],
	"welcome": [1, -2, -3, 2, 0, true, 1],
	"read": [-2, 0, 1, 0, 0, false, 2],
	"quote": [3, -3, -3, 1, 0, false, 0],
	"aside": [-4, -8, 3, 0, 1, false, 4],
	"check": [1, -1, 5, 1, 0, false, 5],
	"deadpan": [-1, -1, 0, 0, 0, false, 3],
	"stress": [-4, -3, -4, 1, 0, false, 5],
	"smile": [3, 6, -5, 2, 4, true, 0],
	"reset": [-6, 3, 1, 0, 7, false, 2],
	"wry": [0, -3, 5, 2, 0, true, 1],
	"wait": [-3, -5, 0, 0, 1, false, 2],
	"listen": [0, 13, -2, 1, 5, false, 1],
	"frustrated": [-2, 10, 2, 1, 4, false, 6],
	"news": [0, -2, -2, 0, 0, false, 2],
}
const SPEECH = [1, 3, 2, 0, 1, 4, 3, 7, 0, 2, 1, 3, 0]
const GRIN = [8, 9, 10, 9, 8, 9, 8]
var host: Host
var rig: Skeleton3D
var face := ShaderMaterial.new()
var cue := "notes"
var elapsed := 0.0
var clock := 0.0
var angles := Vector3(-17,4,-3)
var lean := 5.0
var blink_time := 0.0
var blink_in := 2.8
var bones := {}

func _ready() -> void:
	host = get_parent() as Host
	host.get_node("Model").hide()
	host.get_node("DeskArms/Sheet").hide()
	var actor = MODEL.instantiate()
	add_child(actor)
	position.y = -1.51
	rig = actor.get_node("Anton_Rig/Skeleton3D")
	for i in rig.get_bone_count():
		bones[rig.get_bone_name(i)] = i
	var head: MeshInstance3D = rig.get_node("Anton_Head")
	face.shader = FACE
	face.set_shader_parameter("skin",head.mesh.surface_get_material(0).albedo_texture)
	face.set_shader_parameter("eyes",preload("res://assets/anton/Gaze8.png"))
	face.set_shader_parameter("blink",preload("res://assets/anton/Anton_frames.png"))
	face.set_shader_parameter("lips",preload("res://assets/anton/Mouth_v5.png"))
	head.material_override = face
	for side in ["Left","Right"]:
		_aim(side+"UpperLeg",Vector3(0,-0.14,1))
		_aim(side+"LowerLeg",Vector3(0,-1,-0.08))
	_process(0.0)

func perform(next: String) -> void:
	cue = next
	elapsed = 0.0
	if cue in ["welcome","reset","wry","aside"]:
		blink_in = 0.04

func _aim(bone: String, direction: Vector3, roll := 0.0) -> void:
	var i: int = bones[bone]
	var rest := rig.get_bone_global_rest(i).basis
	var pose := rig.get_bone_global_pose(i)
	pose.basis = Basis(direction.normalized(), roll) * Basis(Quaternion(rest.y.normalized(),direction.normalized())) * rest
	rig.set_bone_global_pose(i,pose)

func _turn(bone: String, degrees: Vector3) -> void:
	var i: int = bones[bone]
	var q := Quaternion.from_euler(degrees*PI/180.0)
	rig.set_bone_pose_rotation(i,q*rig.get_bone_rest(i).basis.get_rotation_quaternion())

func _process(delta: float) -> void:
	delta *= host.pace
	clock += delta
	elapsed += delta
	var pose: Array = POSES[cue]
	var turn := Vector3(-pose[0],pose[1],pose[2])
	var gaze: int = pose[4]
	if cue in ["aside","reset","smile"] and elapsed > 0.62:
		turn = Vector3(1,-2,pose[2])
		gaze = 0
	if cue == "wait":
		gaze = [1, 7, 0, 1, 0][int(elapsed * 1.15) % 5]
		turn.y = -1.5 if gaze == 0 else -5.0
	if cue == "news":
		turn.x -= host._raised
		turn.z += 2.1*sin(clock*1.1)
	angles = angles.lerp(turn,1.0-exp(-8.0*delta))
	lean = lerpf(lean,pose[6],1.0-exp(-5.0*delta))
	var nod := 3.2*exp(-pow((elapsed-0.32)/0.15,2.0)) if cue in ["stress","welcome","quote"] else 0.0
	var live := Vector3(nod+sin(clock*4.2)*host._energy*0.9,sin(clock*1.65)*1.1,0.55*sin(clock*2.15))
	_turn("Chest",Vector3(lean+0.38*sin(clock*2.0),angles.y*0.21,0))
	_turn("Neck",angles*0.3)
	_turn("Head",angles*0.7+live+Vector3(-lean,0,0))
	for side in ["Left","Right"]:
		var sign_x := 1.0 if side=="Left" else -1.0
		var lift := 0.0
		if side=="Right" and cue in ["quote","check","stress"]:
			lift = 0.27*exp(-pow((elapsed-0.49)/0.34,2.0))
		_aim(side+"UpperArm",Vector3(sign_x*0.33,-1,0.33))
		_aim(side+"LowerArm",Vector3(-0.33*sign_x,-0.155+lift,1))
		_aim(side+"Hand",Vector3(-sign_x*0.85,-0.095+lift,1),sign_x*(1.34-lift*1.6))
	blink_in -= delta
	if blink_in<=0:
		blink_time = 0.17
		blink_in = 3.25+0.5*sin(clock)
	blink_time = maxf(0,blink_time-delta)
	var eye: int = pose[3]
	if blink_time>0:
		eye = [3,4,5,5,4,3][mini(5,int(blink_time*35))]
	var mouth := 8 if pose[5] else 0
	if host.talking:
		var frames: Array = GRIN if pose[5] else SPEECH
		mouth = frames[int(elapsed*8.0)%frames.size()]
	face.set_shader_parameter("frame",Vector3(mouth,eye,gaze))
