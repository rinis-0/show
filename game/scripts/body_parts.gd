class_name BodyParts
extends RefCounted
## Puts the many parts of a person together when the person appears. The video card bends every
## surface of a body in its own pass, and forty small passes cost more than the whole cafe around.
## What hangs on one bone, like the head, is not bent at all: it only follows this bone.

const BODY_SHADER := preload("res://assets/shaders/retro_body.gdshader")
## The body shader has this many textures.
const LAYERS := 8


## group_of gets a part and says the name of its group. Returns the new meshes by the names of the groups.
static func join(skeleton: Skeleton3D, group_of: Callable) -> Dictionary:
	var groups := {}
	for part: MeshInstance3D in skeleton.find_children("*", "MeshInstance3D", true, false):
		if part.skin:
			var group: String = group_of.call(part)
			if not groups.has(group):
				groups[group] = []
			groups[group].append(part)
	var joined := {}
	for group: String in groups:
		joined[group] = _join_group(skeleton, group, groups[group])
	return joined


static func _join_group(skeleton: Skeleton3D, group: String, parts: Array) -> MeshInstance3D:
	var first: MeshInstance3D = parts[0]
	var layers: Array[Texture2D] = []
	var pieces: Array[Array] = []
	var bones := {}
	for part: MeshInstance3D in parts:
		for surface in part.mesh.get_surface_count():
			var material := part.get_active_material(surface) as ShaderMaterial
			var texture: Texture2D = material.get_shader_parameter("albedo_tex")
			if not layers.has(texture):
				layers.append(texture)
			var arrays := part.mesh.surface_get_arrays(surface)
			_collect_bones(arrays, bones)
			pieces.append([arrays, layers.find(texture)])
	var is_stiff := bones.size() == 1
	if layers.size() > LAYERS or (pieces.size() == 1 and not is_stiff):
		return first
	var result := MeshInstance3D.new()
	result.name = group.to_pascal_case() + "Joined"
	result.mesh = _build(pieces, not is_stiff)
	result.cast_shadow = first.cast_shadow
	result.material_override = first.get_active_material(0) if layers.size() == 1 else _layered(layers)
	if is_stiff:
		var holder := BoneAttachment3D.new()
		var bind: int = bones.keys()[0]
		holder.name = group.to_pascal_case() + "Holder"
		skeleton.add_child(holder)
		holder.bone_name = _bone_name(skeleton, first.skin, bind)
		holder.add_child(result)
		result.transform = first.skin.get_bind_pose(bind)
	else:
		skeleton.add_child(result)
		result.skin = first.skin
		result.skeleton = NodePath("..")
	for part: MeshInstance3D in parts:
		part.get_parent().remove_child(part)
		part.queue_free()
	return result


## The bones that really move something: the others have no weight.
static func _collect_bones(arrays: Array, bones: Dictionary) -> void:
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	for i in weights.size():
		if weights[i] > 0.001:
			bones[indices[i]] = true


static func _bone_name(skeleton: Skeleton3D, skin: Skin, bind: int) -> String:
	var bone := skin.get_bind_bone(bind)
	return skeleton.get_bone_name(bone) if bone >= 0 else String(skin.get_bind_name(bind))


static func _build(pieces: Array[Array], is_bent: bool) -> ArrayMesh:
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var layers := PackedVector2Array()
	var bones := PackedInt32Array()
	var weights := PackedFloat32Array()
	var indices := PackedInt32Array()
	for piece in pieces:
		var arrays: Array = piece[0]
		var start := vertices.size()
		vertices.append_array(arrays[Mesh.ARRAY_VERTEX])
		normals.append_array(arrays[Mesh.ARRAY_NORMAL])
		uvs.append_array(arrays[Mesh.ARRAY_TEX_UV])
		var layer := PackedVector2Array()
		layer.resize(vertices.size() - start)
		layer.fill(Vector2(piece[1], 0.0))
		layers.append_array(layer)
		for index: int in arrays[Mesh.ARRAY_INDEX]:
			indices.append(start + index)
		if is_bent:
			bones.append_array(arrays[Mesh.ARRAY_BONES])
			weights.append_array(arrays[Mesh.ARRAY_WEIGHTS])
	var joined := []
	joined.resize(Mesh.ARRAY_MAX)
	joined[Mesh.ARRAY_VERTEX] = vertices
	joined[Mesh.ARRAY_NORMAL] = normals
	joined[Mesh.ARRAY_TEX_UV] = uvs
	joined[Mesh.ARRAY_TEX_UV2] = layers
	joined[Mesh.ARRAY_INDEX] = indices
	if is_bent:
		joined[Mesh.ARRAY_BONES] = bones
		joined[Mesh.ARRAY_WEIGHTS] = weights
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, joined)
	return mesh


static func _layered(layers: Array[Texture2D]) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = BODY_SHADER
	for i in layers.size():
		material.set_shader_parameter("layer_%d" % i, layers[i])
	return material
