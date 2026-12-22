extends SceneTree
## Takes the photos of the three buildings from the news: a school, a clinic and the studio itself.
## Usage, with full paths: Godot --path .../game -s .../tools/photos/buildings.gd -- .../game/assets/photos

const SIZE := Vector2i(404, 292)
const SURFACE := preload("res://assets/shaders/retro_surface.gdshader")

var _world: Node3D


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	for photo: String in ["school", "clinic", "studio"]:
		var view := SubViewport.new()
		view.size = SIZE
		view.own_world_3d = true
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(view)
		_world = Node3D.new()
		view.add_child(_world)
		seed(photo.hash())
		_street()
		call("_" + photo)
		for i in 8:
			await process_frame
		_print(view.get_texture().get_image()).save_png("%s/%s.png" % [folder, photo])
		view.free()
	quit()


## Pale colors and grain, as on a photo from the archive.
func _print(image: Image) -> Image:
	image.convert(Image.FORMAT_RGB8)
	for y in image.get_height():
		for x in image.get_width():
			var color := image.get_pixel(x, y)
			var gray := color.get_luminance()
			var edge := Vector2(float(x) / image.get_width() - 0.5, float(y) / image.get_height() - 0.5).length()
			var paper := Color(gray * 1.06 + 0.04, gray * 0.98 + 0.03, gray * 0.86 + 0.03)
			color = color.lerp(paper, 0.3) * (1.32 - edge * 0.55)
			var grain := randf_range(-0.03, 0.03)
			image.set_pixel(x, y, Color(color.r + grain, color.g + grain, color.b + grain))
	return image


func _street() -> void:
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.background_color = Color(0.66, 0.68, 0.7)
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color(0.8, 0.84, 0.9)
	sky.environment.ambient_light_energy = 0.7
	sky.environment.fog_enabled = true
	sky.environment.fog_light_color = Color(0.66, 0.68, 0.7)
	sky.environment.fog_density = 0.008
	_world.add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -38, 0)
	sun.light_energy = 0.8
	sun.shadow_enabled = true
	_world.add_child(sun)
	_box(Vector3(0, -0.5, 0), Vector3(120, 1, 90), "asphalt", 0.12)
	_box(Vector3(0, 0.05, 5.5), Vector3(120, 0.15, 0.3), "concrete", 0.5)


func _camera(from: Vector3, at: Vector3, angle: float) -> void:
	var camera := Camera3D.new()
	_world.add_child(camera)
	camera.look_at_from_position(from, at)
	camera.fov = angle
	camera.make_current()


func _box(at: Vector3, size: Vector3, texture: String, tiles := 0.0, turn := Vector3.ZERO) -> MeshInstance3D:
	var box := MeshInstance3D.new()
	box.mesh = BoxMesh.new()
	box.mesh.size = size
	box.material_override = _surface(texture, tiles)
	box.position = at
	box.rotation_degrees = turn
	_world.add_child(box)
	return box


func _surface(texture: String, tiles := 0.0) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SURFACE
	material.set_shader_parameter("albedo_tex", load("res://assets/textures/%s.png" % texture))
	material.set_shader_parameter("world_tiles", tiles)
	return material


## A wall of windows. One tile of the texture is one window.
func _wall(at: Vector3, width: float, height: float, turn: float, texture: String, columns: int, floors: int) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
		tool.set_uv(Vector2(corner.x * columns, corner.y * floors))
		tool.set_normal(Vector3.BACK)
		tool.add_vertex(Vector3((corner.x - 0.5) * width, (1.0 - corner.y) * height, 0.0))
	var wall := MeshInstance3D.new()
	wall.mesh = tool.commit()
	wall.material_override = _surface(texture)
	wall.position = at
	wall.rotation_degrees.y = turn
	_world.add_child(wall)


func _house(width: float, depth: float, floors: int, columns: int, texture: String) -> float:
	var height := floors * 3.0
	_box(Vector3(0, height / 2.0, -depth / 2.0 - 0.02), Vector3(width - 0.04, height, depth), "concrete", 0.3)
	_wall(Vector3.ZERO, width, height, 0.0, texture, columns, floors)
	_wall(Vector3(width / 2.0, 0, -depth / 2.0), depth, height, 90.0, texture, maxi(1, roundi(depth / width * columns)), floors)
	_box(Vector3(0, height + 0.15, -depth / 2.0), Vector3(width + 0.5, 0.35, depth + 0.5), "concrete", 0.4)
	_box(Vector3(0, 0.3, 0.02), Vector3(width + 0.1, 0.6, 0.1), "concrete", 0.6)
	return height


func _tree(at: Vector3, height: float) -> void:
	_box(at + Vector3.UP * height * 0.3, Vector3(0.22, height * 0.6, 0.22), "planks", 0.5)
	for i in 9:
		var turn := Vector3(randf_range(15, 50), randf_range(0, 360), 0)
		var way := Basis.from_euler(Vector3(deg_to_rad(turn.x), deg_to_rad(turn.y), 0)) * Vector3.UP
		_box(at + Vector3.UP * height * randf_range(0.45, 0.65) + way * height * 0.2, Vector3(0.07, height * 0.4, 0.07), "planks", 0.5, turn)


func _entrance(x: float, width: float, sign_text: String) -> void:
	_box(Vector3(x, 1.2, 0.05), Vector3(width, 2.4, 0.12), "varnish", 0.6)
	_box(Vector3(x, 2.75, 0.9), Vector3(width + 1.6, 0.2, 2.0), "concrete", 0.5)
	for side: float in [-0.5, 0.5]:
		_box(Vector3(x + side * (width + 1.2), 1.35, 1.7), Vector3(0.2, 2.7, 0.2), "concrete", 0.8)
	_box(Vector3(x, 0.15, 1.1), Vector3(width + 1.8, 0.3, 2.4), "concrete", 0.5)
	_text(Vector3(x, 3.35, 0.12), sign_text, 0.011, Color(0.2, 0.18, 0.16))


func _text(at: Vector3, text: String, pixel: float, color: Color) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 64
	label.pixel_size = pixel
	label.modulate = color
	label.outline_size = 0
	label.position = at
	_world.add_child(label)


func _school() -> void:
	_house(30, 10, 3, 12, "facade_yellow")
	_entrance(-3.0, 2.4, "ШКОЛА № 4")
	_tree(Vector3(8, 0, 4.4), 7.0)
	_tree(Vector3(-11.5, 0, 4.0), 6.0)
	_camera(Vector3(9, 1.8, 24), Vector3(-1.6, 5.6, 0), 44.0)


func _clinic() -> void:
	_house(20, 11, 5, 9, "facade_panel")
	_entrance(2.0, 2.0, "ПОЛИКЛИНИКА")
	_box(Vector3(-5, 0.9, 7.5), Vector3(2.0, 0.9, 4.4), "paper", 0.5, Vector3(0, 78, 0))
	_box(Vector3(-5.2, 1.6, 7.5), Vector3(1.8, 0.7, 2.6), "suit", 0.5, Vector3(0, 78, 0))
	for wheel: Vector2 in [Vector2(-6.4, 8.4), Vector2(-3.7, 8.7)]:
		_box(Vector3(wheel.x, 0.38, wheel.y), Vector3(0.7, 0.7, 0.2), "metal_dark", 0.5, Vector3(0, -12, 0))
	_tree(Vector3(8.5, 0, 5.0), 8.0)
	_camera(Vector3(-9, 1.8, 26), Vector3(0.6, 7.6, 0), 45.0)


## The house where the player is right now: props at the wall, a crack, a mast on the roof.
func _studio() -> void:
	var roof := _house(17, 9, 2, 7, "facade_brick")
	_entrance(3.6, 1.6, "")
	_text(Vector3(-3.4, roof + 1.35, 0.3), "86", 0.032, Color(0.93, 0.9, 0.82))
	_box(Vector3(-3.4, roof + 1.3, 0.15), Vector3(3.4, 2.1, 0.12), "set_blue", 0.5)
	for x: float in [-4.7, -2.1]:
		_box(Vector3(x, roof + 0.8, -0.4), Vector3(0.1, 2.0, 0.1), "metal_dark", 0.5, Vector3(24, 0, 0))
	for side: Vector2 in [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(0, 0.5)]:
		_box(Vector3(5.2 + side.x * 0.8, roof + 3.8, -4 + side.y * 0.8), Vector3(0.09, 7.6, 0.09), "metal_dark", 0.5, Vector3(-side.y * 5.0, 0, side.x * 5.0))
	for i in 5:
		_box(Vector3(5.2, roof + 1.2 + i * 1.25, -4), Vector3(0.85 - i * 0.12, 0.07, 0.85 - i * 0.12), "metal_dark", 0.5)
	for x: float in [-7.2, -5.2, -0.6]:
		_box(Vector3(x, 1.7, 1.3), Vector3(0.24, 4.2, 0.24), "planks", 0.6, Vector3(-32, 0, 0))
	# The crack goes down from the roof.
	var at := Vector2(-0.9, roof - 0.1)
	for i in 9:
		var way := Vector2(randf_range(-0.42, 0.34), -0.55)
		_box(Vector3(at.x + way.x / 2.0, at.y + way.y / 2.0, 0.03), Vector3(0.17 - i * 0.012, way.length() + 0.06, 0.03), "metal_dark", 0.5, Vector3(0, 0, rad_to_deg(-atan2(way.x, -way.y)) * -1.0))
		at += way
	_tree(Vector3(9.5, 0, 3.6), 6.5)
	_camera(Vector3(-6, 1.7, 17), Vector3(-0.2, 5.2, 0), 46.0)
