extends SceneTree
## Writes the triangles of everything that stands still in the studio to a file for shadows.py.
## Usage: Godot --headless --path game -s ../tools/blender/studio/collect_room.gd -- room.bin

const MOVING := ["Operator", "Palych", "Visit", "TeaBreak", "FairReport", "Player", "OnAir", "Broadcast", "Replay"]


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	Passage.entrance = "Desk"
	change_scene_to_file("res://scenes/act1_studio_air.tscn")
	for i in 5:
		await process_frame
	var points := PackedFloat32Array()
	_collect(current_scene.get_node("Screen/World"), points)
	var file := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	file.store_buffer(points.to_byte_array())
	file.close()
	print("triangles ", points.size() / 9)
	quit()


func _collect(node: Node, points: PackedFloat32Array) -> void:
	if node.name in MOVING or (node is Node3D and not node.visible):
		return
	var shape := node as CSGShape3D
	if shape and shape.is_root_shape():
		var parts := shape.get_meshes()
		if parts.size() > 1:
			_add(parts[1], shape.global_transform * parts[0], points)
		return
	if node is MeshInstance3D and node.mesh:
		_add(node.mesh, node.global_transform, points)
	for child in node.get_children():
		_collect(child, points)


func _add(mesh: Mesh, at: Transform3D, points: PackedFloat32Array) -> void:
	for point in mesh.get_faces():
		var place := at * point
		points.append_array([place.x, place.y, place.z])
