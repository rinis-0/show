@tool
class_name Booth
extends MeshInstance3D
## An upholstered bench of a cafe. The origin is on the floor in the middle of the back.
## The seats look along +Z and -Z, both sides can have one. The texture is one channel wide.

@export var width := 1.4:
	set(value):
		width = value
		_rebuild()
@export var channels := 7:
	set(value):
		channels = value
		_rebuild()
@export var seat_front := true:
	set(value):
		seat_front = value
		_rebuild()
@export var seat_back := true:
	set(value):
		seat_back = value
		_rebuild()

const STEPS := 5
const HEIGHT := 1.04
## How far a channel swells out.
const SWELL := 0.022
## Outlines from the side: (z, y).
const BACK: Array[Vector2] = [
	Vector2(0.115, 0.40), Vector2(0.105, 0.62), Vector2(0.092, 0.84), Vector2(0.078, 0.95), Vector2(0.045, 1.02),
	Vector2(0.0, HEIGHT), Vector2(-0.045, 1.02), Vector2(-0.078, 0.95), Vector2(-0.092, 0.84), Vector2(-0.105, 0.62), Vector2(-0.115, 0.40)]
const SEAT: Array[Vector2] = [
	Vector2(0.09, 0.455), Vector2(0.3, 0.462), Vector2(0.5, 0.468), Vector2(0.565, 0.45), Vector2(0.585, 0.41), Vector2(0.575, 0.33)]


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree():
		return
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	_pad(tool, BACK, 1.0)
	if seat_front:
		_pad(tool, SEAT, 1.0)
	if seat_back:
		_pad(tool, SEAT, -1.0)
	tool.generate_normals()
	mesh = tool.commit()


## Bends the outline over the width and closes it at both ends.
func _pad(tool: SurfaceTool, outline: Array[Vector2], side: float) -> void:
	var columns := channels * STEPS
	var rows := outline.size()
	var rings: Array[Array] = []
	var length := 0.0
	var middle := Vector2.ZERO
	for point in outline:
		middle += point / rows
	for row in rows:
		var before := outline[maxi(row - 1, 0)]
		var after := outline[mini(row + 1, rows - 1)]
		var out := Vector2(after.y - before.y, before.x - after.x).normalized()
		if out.dot(outline[row] - middle) < 0.0:
			out = -out
		length += outline[row].distance_to(before)
		var ring := []
		for column in columns + 1:
			var across := float(column) / STEPS
			var swell := out * SWELL * sqrt(absf(sin(across * PI)))
			var at := outline[row] + swell
			ring.append([Vector3((across / channels - 0.5) * width, at.y, at.x * side), Vector2(across, length)])
		rings.append(ring)
	for row in rows - 1:
		for column in columns:
			_triangles(tool, [rings[row][column], rings[row + 1][column], rings[row][column + 1],
				rings[row][column + 1], rings[row + 1][column], rings[row + 1][column + 1]], side > 0.0)
	for column: int in [0, columns]:
		var x := (float(column) / columns - 0.5) * width
		var center := [Vector3(x, middle.y, middle.x * side), Vector2(0.1, 0.0)]
		for row in rows - 1:
			_triangles(tool, [center, [rings[row][column][0], Vector2(0.15, 0.1)], [rings[row + 1][column][0], Vector2(0.15, 0.2)]],
				(column == 0) == (side > 0.0))


func _triangles(tool: SurfaceTool, corners: Array, flip: bool) -> void:
	for i in range(0, corners.size(), 3):
		for k: int in ([0, 1, 2] if flip else [0, 2, 1]):
			tool.set_uv(corners[i + k][1])
			tool.add_vertex(corners[i + k][0])
