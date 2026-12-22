@tool
class_name PaintedIcon
extends Texture2D
## A picture for the interface that is sharper than its size: `density` pixels are one unit.

@export var picture: Texture2D
@export var density := 2.0


func _get_width() -> int:
	return int(picture.get_width() / density) if picture else 1


func _get_height() -> int:
	return int(picture.get_height() / density) if picture else 1


func _draw(canvas: RID, at: Vector2, color: Color, transpose: bool) -> void:
	if picture:
		picture.draw_rect(canvas, Rect2(at, get_size()), false, color, transpose)
