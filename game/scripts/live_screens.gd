class_name LiveScreens
extends Node3D
## The screens of the dream go on air: an old camera under the ceiling shows the place where the player is,
## and the host in it does what the player does.

## Only the camera sees the host here, and only the player sees the picture.
const HERO_LAYER := 1 << 18
const SCREEN_LAYER := 1 << 19
const SCREEN_MATERIAL := "channel86__prints_screen"
## The card "it begins later" in the sheet of pictures.
const CARD := Rect2(0.6, 0.15, 0.3, 0.25)
## In front of the glass, meters.
const FRONT := 0.004
## Pictures in a second.
const PACE := 12.0
## Meters from the camera to the player.
const TOO_NEAR := 2.4
## Seconds for the picture to come through the card.
const COME_TIME := 2.5
const SCREEN_SHADER := preload("res://assets/shaders/live_screen.gdshader")

## The first screen that goes on air is in this box.
@export var first := AABB()

var place: Node3D
var player: Player

var _hero: DreamDouble
var _screens: Array[MeshInstance3D] = []
var _wanted: Array[float] = [0.0, 0.0]
var _next := 0.0

@onready var _view: SubViewport = $View
@onready var _camera: Camera3D = $View/Camera
@onready var _spots: Array[Node] = $Spots.get_children()


## 0: nothing, 1: the first screen, 2: all of them, and the host on them looks back.
func go_on_air(much: int) -> void:
	if much > 0 and _screens.is_empty():
		_prepare()
	_wanted = [1.0 if much > 0 else 0.0, 1.0 if much > 1 else 0.0]
	if _hero:
		_hero.listener = _camera if much > 1 else null


## At once, without coming through.
func show_now() -> void:
	for i in _screens.size():
		_set_shown(i, _wanted[i])


func _prepare() -> void:
	_hero = preload("res://scenes/dream_double.tscn").instantiate()
	_hero.process_mode = PROCESS_MODE_PAUSABLE
	add_child(_hero)
	_hero.set_layer(HERO_LAYER)
	_hero.appear(player.global_position, player.global_rotation.y + PI)
	_camera.cull_mask &= ~SCREEN_LAYER
	(player.get_node("Head/Camera") as Camera3D).cull_mask &= ~HERO_LAYER
	var pieces := _find_screens()
	for piece: Array in pieces:
		var screen := MeshInstance3D.new()
		var material := ShaderMaterial.new()
		material.shader = SCREEN_SHADER
		material.set_shader_parameter("picture", _view.get_texture())
		screen.mesh = _build(piece)
		screen.material_override = material
		screen.layers = SCREEN_LAYER
		screen.hide()
		add_child(screen)
		_screens.append(screen)


func _process(delta: float) -> void:
	var on_air := false
	for i in _screens.size():
		var now: float = _screens[i].get_meta("shown", 0.0)
		_set_shown(i, move_toward(now, _wanted[i], delta / COME_TIME))
		on_air = on_air or _screens[i].visible
	if not _hero:
		return
	_hero.visible = on_air
	_hero.set_process(on_air)
	if not on_air:
		return
	if not get_tree().paused:
		_hero.follow(player, delta)
	_next -= delta
	if _next <= 0.0:
		_next = 1.0 / PACE
		_choose_spot()
		_camera.look_at(player.global_position + Vector3.UP * 1.25)
		_view.render_target_update_mode = SubViewport.UPDATE_ONCE


func _set_shown(i: int, shown: float) -> void:
	_screens[i].set_meta("shown", shown)
	_screens[i].visible = shown > 0.0
	(_screens[i].material_override as ShaderMaterial).set_shader_parameter("shown", smoothstep(0.0, 1.0, shown))


## The nearest place of the camera with nothing in between.
func _choose_spot() -> void:
	var best: Node3D
	var nearest := INF
	var head := player.global_position + Vector3.UP * 1.5
	for spot: Node3D in _spots:
		var distance := spot.global_position.distance_to(head)
		# From right above him one sees only hair.
		if distance < TOO_NEAR:
			distance += 100.0
		if distance >= nearest:
			continue
		var ray := PhysicsRayQueryParameters3D.create(spot.global_position, head, 0xFFFFFFFF, [player.get_rid()])
		if get_world_3d().direct_space_state.intersect_ray(ray).is_empty():
			best = spot
			nearest = distance
	if best:
		_camera.global_position = best.global_position


## Triangles with the card: those of the first screen and those of the others.
func _find_screens() -> Array[Array]:
	var found: Array[Array] = [[], []]
	for part: MeshInstance3D in place.find_children("*", "MeshInstance3D", true, false):
		for surface in part.mesh.get_surface_count():
			if part.mesh.surface_get_material(surface).resource_name != SCREEN_MATERIAL:
				continue
			var arrays := part.mesh.surface_get_arrays(surface)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var pictures: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
			var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
			var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			for start in range(0, order.size(), 3):
				if not CARD.has_point(pictures[order[start]]) or not CARD.has_point(pictures[order[start + 1]]):
					continue
				var group := 0 if first.has_point(part.global_transform * points[order[start]]) else 1
				for corner in 3:
					var at := order[start + corner]
					found[group].append([part.global_transform * points[at] + normals[at] * FRONT, pictures[at]])
	return found


func _build(corners: Array) -> ArrayMesh:
	var from := Vector2.INF
	var to := -Vector2.INF
	for corner: Array in corners:
		from = from.min(corner[1])
		to = to.max(corner[1])
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for corner: Array in corners:
		tool.set_uv((corner[1] - from) / (to - from))
		tool.add_vertex(to_local(corner[0]))
	return tool.commit()
