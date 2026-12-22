@tool
class_name LowPolyTube
extends MeshInstance3D
## A faceted tube through a few points: a sleeve, a finger, a microphone neck, a mug handle.

@export var points: PackedVector3Array = []:
	set(value):
		points = value
		_rebuild()
## One radius for every point.
@export var radii: PackedFloat32Array = []:
	set(value):
		radii = value
		_rebuild()
@export var sides := 6:
	set(value):
		sides = value
		_rebuild()
## Which way the thin side of a flat tube looks.
@export var up := Vector3.UP:
	set(value):
		up = value
		_rebuild()
## 1 is round, less is flat.
@export var thickness := 1.0:
	set(value):
		thickness = value
		_rebuild()


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree() or points.size() < 2 or radii.size() != points.size():
		return
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)  # Hard edges.
	var length := 0.0
	for i in points.size() - 1:
		var next := length + points[i].distance_to(points[i + 1])
		for side in sides:
			var a := _corner(i, side)
			var b := _corner(i, side + 1)
			var c := _corner(i + 1, side)
			var d := _corner(i + 1, side + 1)
			var left := float(side) / sides
			var right := float(side + 1) / sides
			_triangle(tool, [a, c, b], [Vector2(left, length), Vector2(left, next), Vector2(right, length)])
			_triangle(tool, [b, c, d], [Vector2(right, length), Vector2(left, next), Vector2(right, next)])
		length = next
	for end: int in [0, points.size() - 1]:
		for side in sides:
			_triangle(tool, [points[end], _corner(end, side), _corner(end, side + 1)],
				[Vector2(0.5, 0.5), Vector2(0.2, 0.2), Vector2(0.8, 0.2)])
	tool.generate_normals()
	mesh = tool.commit()


func _corner(index: int, side: int) -> Vector3:
	var along := (points[mini(index + 1, points.size() - 1)] - points[maxi(index - 1, 0)]).normalized()
	var across := up.cross(along).normalized()
	var over := along.cross(across)
	var angle := TAU * (side + 0.5) / sides
	return points[index] + (across * cos(angle) + over * sin(angle) * thickness) * radii[index]


func _triangle(tool: SurfaceTool, corners: Array, uvs: Array) -> void:
	for i in 3:
		tool.set_uv(uvs[i])
		tool.add_vertex(corners[i])
