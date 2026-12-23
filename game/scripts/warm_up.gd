class_name WarmUp
extends RefCounted
## Draws a whole location once before the player sees it. Otherwise the video card prepares a thing
## at the moment when it first comes into view, and the game stops for a tenth of a second.

const MARGIN := 2.0


## Everything happens inside of one frame, nothing of it is shown.
static func draw(world: SubViewport) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var usual_camera := world.get_camera_3d()
	var hidden: Array[Node3D] = []
	var lights := {}
	for node: Node3D in world.find_children("*", "Node3D", true, false):
		if node is Light3D:
			lights[node] = [node.visible, node.is_visible_in_tree()]
		elif not node.visible:
			hidden.append(node)
	for node in hidden:
		node.show()
	var camera := _camera_over(world)
	# What the video card prepares depends on the lights: once as they are now, once the other way round,
	# because on air the lamps of the set are on instead of the lamps of the room.
	for turned: bool in [false, true]:
		for light: Light3D in lights:
			light.visible = lights[light][1] != turned
		RenderingServer.force_draw(false)
	for light: Light3D in lights:
		light.visible = lights[light][0]
	for node in hidden:
		node.hide()
	if usual_camera:
		usual_camera.make_current()
	camera.free()


## Looks down from above at everything at once.
static func _camera_over(world: SubViewport) -> Camera3D:
	var all := AABB()
	for node: GeometryInstance3D in world.find_children("*", "GeometryInstance3D", true, false):
		var box := node.global_transform * node.get_aabb()
		all = all.merge(box) if all.has_volume() else box
	var camera := Camera3D.new()
	world.add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = maxf(all.size.x, all.size.z) + MARGIN
	camera.far = all.size.y + MARGIN * 2.0
	camera.global_position = all.get_center() + Vector3.UP * (all.size.y / 2.0 + MARGIN)
	camera.rotation = Vector3(-PI / 2.0, 0.0, 0.0)
	camera.make_current()
	return camera
