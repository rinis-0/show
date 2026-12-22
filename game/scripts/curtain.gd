@tool
class_name Curtain
extends MeshInstance3D
## One hanging curtain. The origin is the left end of the rail, the cloth hangs down from it.
## The material texture is one fold wide. The vertex color is the light on the cloth.

@export var width := 1.2:
	set(value):
		width = value
		_rebuild()
@export var height := 2.6:
	set(value):
		height = value
		_rebuild()
@export var folds := 8:
	set(value):
		folds = value
		_rebuild()
@export var depth := 0.06:
	set(value):
		depth = value
		_rebuild()
## How far the right upper corner has slipped off the rail, in meters.
@export var slipped := 0.0:
	set(value):
		slipped = value
		_rebuild()
## Every number gives different folds.
@export var variant := 1:
	set(value):
		variant = value
		_rebuild()

const STEPS_PER_FOLD := 8
const ROWS := 14


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree():
		return
	var random := RandomNumberGenerator.new()
	random.seed = variant
	var sizes: Array[float] = []
	var lights: Array[float] = []
	var edges: Array[float] = [0.0]
	for i in folds + 1:
		sizes.append(random.randf_range(0.55, 1.35))
		lights.append(random.randf_range(0.15, 1.0))
		edges.append(edges[i] + random.randf_range(0.6, 1.5))
	var spots := FastNoiseLite.new()
	spots.frequency = 0.55
	var columns := folds * STEPS_PER_FOLD
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for row in ROWS + 1:
		var down := float(row) / ROWS
		for column in columns + 1:
			var fold := float(column) / STEPS_PER_FOLD
			var index := mini(int(fold), folds - 1)
			# Folds are never equally wide.
			var along := lerpf(edges[index], edges[index + 1], fold - index) / edges[folds]
			var size := lerpf(sizes[index], sizes[index + 1], fold - index)
			# Tight at the rail, loose at the floor.
			var x := along * width + sin(fold * 1.7 + variant) * 0.03 * down
			var z := cos(fold * TAU) * depth * size * lerpf(0.55, 1.0, down)
			var top := -slipped * smoothstep(0.72, 1.0, along) - absf(sin(fold * PI)) * 0.012
			# Stage light: long hot spots, only on the ridges of some folds.
			var spot := smoothstep(-0.25, 0.4, spots.get_noise_2d((position.x + x) * 2.2, down * height * 0.8))
			var ridge := pow(0.5 + 0.5 * cos(fold * TAU), 2.0)
			tool.set_color(Color(ridge * spot * lights[roundi(fold)], 0.0, 0.0))
			tool.set_uv(Vector2(fold, down * height * 1.2))
			tool.add_vertex(Vector3(x, lerpf(top, -height, down), z))
	for row in ROWS:
		for column in columns:
			var a := row * (columns + 1) + column
			var b := a + columns + 1
			for index: int in [a, a + 1, b, a + 1, b + 1, b]:
				tool.add_index(index)
	tool.generate_normals()
	mesh = tool.commit()
