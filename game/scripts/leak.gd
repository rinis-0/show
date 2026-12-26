class_name Leak
extends Node3D
## The leak over the bucket. It is the only trace of water in the studio, and everybody has written a request about it.
## It is a little larger on every day of the story and never dries up. In one visit it does not change.

## The day when it is as large as it can be.
const LAST_DAY := 30
## More than 1 would hide the first days: at the beginning it grows faster.
const HASTE := 0.62

## The part of the model with everything that has gone bad. Where it is hidden, the ceiling is still white.
@export var wear: Node3D


func _ready() -> void:
	var size := size_on(Story.day)
	for part: MeshInstance3D in find_children("*", "MeshInstance3D"):
		(part.material_override as ShaderMaterial).set_shader_parameter("size", size)
	wear.visibility_changed.connect(_follow)
	_follow()


static func size_on(day: int) -> float:
	return pow(clampf((day - 1.0) / (LAST_DAY - 1.0), 0.0, 1.0), HASTE)


func _follow() -> void:
	visible = wear.visible
