class_name ScaledLayer
extends CanvasLayer
## A UI layer laid out for one window height and scaled to match any other window.
## Every direct Control child covers the whole window.

const BASE_HEIGHT := 648.0


func _ready() -> void:
	get_window().size_changed.connect(_update_scale)
	_update_scale()


func _update_scale() -> void:
	var window_size := Vector2(get_window().size)
	var factor := window_size.y / BASE_HEIGHT
	scale = Vector2(factor, factor)
	for child in get_children():
		if child is Control:
			child.size = window_size / factor
