extends RefCounted
## Adapt the reporter's existing IK sockets to the new coat, hands and portrait.
const MODEL = preload("res://assets/lera/lera.glb")
const FACE = preload("res://assets/lera/portrait.gdshader")
const SPEECH = [0,1,2,1,0,1,0,2,1,1,0,1]
const SCALE := 0.96
const HEIGHT := 1.42
var face := ShaderMaterial.new()
var hand: MeshInstance3D
var bones: BonePose
var source: Skeleton3D
var ids := {}
var rest := {}
var parts := {}


func _init(actor: Node3D, driver: Skeleton3D) -> void:
	source = driver
	for i in driver.get_bone_count():
		var key := driver.get_bone_name(i)
		ids[key] = i
		rest[key] = driver.get_bone_global_rest(i).basis.inverse()
	var model = MODEL.instantiate()
	actor.add_child(model)
	model.scale = Vector3.ONE*SCALE
	model.position.y = -HEIGHT
	var rig: Skeleton3D = model.get_node("Lera_Rig/Skeleton3D")
	bones = BonePose.new(rig)
	for i in rig.get_bone_count():
		parts[rig.get_bone_name(i)] = i
	hand = rig.get_node("Hand_R")
	var head: MeshInstance3D = rig.get_node("Lera_Head_V5")
	face.shader = FACE
	face.set_shader_parameter("skin",head.mesh.surface_get_material(0).albedo_texture)
	face.set_shader_parameter("half_lid",preload("res://assets/lera/E1.png"))
	face.set_shader_parameter("shut",preload("res://assets/lera/E2.png"))
	face.set_shader_parameter("smile",preload("res://assets/lera/M4.png"))
	head.material_override = face

func _turn(key: String) -> Basis:
	return source.get_bone_global_pose(ids[key]).basis * rest[key]

func _point(key: String) -> Vector3:
	return (source.get_bone_global_pose(ids[key]).origin + Vector3.UP*HEIGHT)/SCALE

func _put(key: String, rotation: Basis, location: Vector3) -> void:
	bones.turn(parts[key],rotation.orthonormalized(),location)

func _joint(key: String) -> Vector3:
	return bones.joint(parts[key])

func update(time: float, talking: bool, grip: bool, reading: bool, smiling: bool) -> void:
	hand.visible = not grip
	var hip := _turn("Hips")
	var chest := _turn("Spine")
	var head := _turn("Head")
	var center := _point("Hips") + Vector3.UP*0.055
	_put("Hips",hip,center)
	var spine := center + hip*(_joint("Spine")-_joint("Hips"))
	var neck := spine + chest*(_joint("Neck")-_joint("Spine"))
	for key in ["Spine","Chest","UpperChest","LeftShoulder","RightShoulder"]:
		_put(key,chest,spine+chest*(_joint(key)-_joint("Spine")))
	var throat := chest.slerp(head,0.3)
	_put("Neck",throat,neck)
	_put("Head",head,neck+throat*(_joint("Head")-_joint("Neck")))
	# The original sockets use screen left. The GLB uses anatomical left.
	for side: String in ["Left","Right"]:
		var other := "Right" if side=="Left" else "Left"
		var arm := "Arm"+other
		var leg := "Leg"+other
		var shoulder := spine+chest*(_joint(side+"UpperArm")-_joint("Spine"))
		var elbow := _point(arm+"Bend")
		var wrist := _point(arm+"End")
		var upper := _turn(arm)
		var lower := _turn(arm+"Bend")
		_put(side+"UpperArm",_align(upper,_joint(side+"LowerArm")-_joint(side+"UpperArm"),elbow-shoulder),shoulder)
		_put(side+"LowerArm",_align(lower,_joint(side+"Hand")-_joint(side+"LowerArm"),wrist-elbow),elbow)
		_put(side+"Hand",_turn(arm+"End"),wrist)
		var thigh := center+hip*(_joint(side+"UpperLeg")-_joint("Hips"))
		var ankle := _point(leg+"End")+Vector3(0,0.025,-0.035)
		var knee := _point(leg+"Bend")+Vector3.UP*0.006
		var leg_turn := _turn(leg)
		_put(side+"UpperLeg",leg_turn,thigh)
		var coat := "Coat."+side.left(1)
		_put(coat,leg_turn,thigh+leg_turn*(_joint(coat)-_joint(side+"UpperLeg")))
		_put(side+"LowerLeg",_turn(leg+"Bend"),knee)
		_put(side+"Foot",_turn(leg+"End"),ankle)
	var blink := fposmod(time,3.83)
	var lid := 0
	if blink>2.12 and blink<2.31:
		lid = 2 if blink>2.17 and blink<2.26 else 1
	face.set_shader_parameter("eyelid",lid)
	face.set_shader_parameter("friendly",not reading and (grip or talking or smiling))
	face.set_shader_parameter("mouth",SPEECH[int(time*8.0)%SPEECH.size()] if talking else 0)

func _align(turn: Basis, axis: Vector3, to: Vector3) -> Basis:
	return Basis(Quaternion((turn*axis).normalized(),to.normalized()))*turn
