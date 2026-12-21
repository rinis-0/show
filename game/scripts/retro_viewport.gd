class_name RetroViewport
extends SubViewportContainer
## Renders the 3D world at a low resolution and scales it up with hard pixels.
## UI placed outside of this node stays sharp.

## Wanted height of the 3D picture in pixels. The real height is close to it,
## because the picture is always scaled by a whole number.
@export var target_height := 384


func _ready() -> void:
	get_window().size_changed.connect(_update_scale)
	_update_scale()


func _update_scale() -> void:
	stretch_shrink = maxi(1, roundi(get_viewport_rect().size.y / target_height))
