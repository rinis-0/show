@tool
class_name Newspaper
extends MeshInstance3D
## A newspaper. Open: two pages with a fold, the outer side looks along +Z. Folded: the front page only.
## The texture is the outer side, the back page is on the left.

const PAGE := Vector2(0.25, 0.35)

## Degrees between a page and the flat spread.
@export var bend := 16.0
@export var folded := false


func _ready() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var back := Vector3(0.0, 0.0, -0.003)
	for side: float in ([1.0] if folded else [-1.0, 1.0]):
		var edge := Vector3(side * PAGE.x * cos(deg_to_rad(bend)), 0.0, -PAGE.x * sin(deg_to_rad(bend)))
		var middle := Vector3.ZERO
		if folded:
			edge = Vector3(PAGE.x / 2.0, 0.0, 0.0)
			middle = -edge
		_page(tool, middle, edge, 0.5, 0.5 + side * 0.5)
		# The inner side is another spread, so that the letters are not mirrored.
		_page(tool, middle + back, edge + back, 0.5, 0.5 - side * 0.5)
	tool.generate_normals()
	mesh = tool.commit()


func _page(tool: SurfaceTool, from: Vector3, to: Vector3, u_from: float, u_to: float) -> void:
	var up := Vector3.UP * PAGE.y / 2.0
	var corners := [from - up, to - up, to + up, from + up]
	var uvs := [Vector2(u_from, 1.0), Vector2(u_to, 1.0), Vector2(u_to, 0.0), Vector2(u_from, 0.0)]
	for i: int in [0, 1, 2, 0, 2, 3]:
		tool.set_uv(uvs[i])
		tool.add_vertex(corners[i])
