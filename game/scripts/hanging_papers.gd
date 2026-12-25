class_name HangingPapers
extends MultiMeshInstance3D
## Sheets of paper that hang in the air in even rows, as if they lay on tables that are not there.

@export var rows := Vector2i(4, 5)
@export var step := Vector2(1.05, 1.0)

## The lamps of the place are baked, so the paper is told how bright they are now.
var light := 0.0:
	set(value):
		light = value
		_page.albedo_color = Color(0.38, 0.4, 0.42) * light
		_page.albedo_color.a = 1.0

var _time := 0.0

@onready var _page: StandardMaterial3D = multimesh.mesh.surface_get_material(0)


func _ready() -> void:
	multimesh = multimesh.duplicate()
	multimesh.instance_count = rows.x * rows.y
	_process(0.0)


func _process(delta: float) -> void:
	_time += delta
	for i in multimesh.instance_count:
		var x := i % rows.x
		var z := i / rows.x
		var at := Vector3(x * step.x, sin(_time * 0.45 + x * 0.9 + z * 0.6) * 0.05, z * step.y)
		var turned := Basis.from_euler(Vector3(sin(_time * 0.31 + i) * 0.1, sin(_time * 0.17 + z) * 0.12, cos(_time * 0.27 + i) * 0.1))
		multimesh.set_instance_transform(i, Transform3D(turned, at))
