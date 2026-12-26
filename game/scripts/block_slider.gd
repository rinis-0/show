class_name BlockSlider
extends HSlider
## A slider made of blocks, like the volume on an old TV set.

@export var blocks := 20
@export var gap := 4.0
@export var block_height := 22.0
@export var lit := Color(0.95, 0.92, 0.66)
@export var dark := Color(0.95, 0.92, 0.66, 0.2)


func _ready() -> void:
	value_changed.connect(queue_redraw.unbind(1))
	focus_entered.connect(queue_redraw)
	focus_exited.connect(queue_redraw)


func _draw() -> void:
	var step_width := size.x / blocks
	var top := (size.y - block_height) / 2.0
	# From zero nothing is lit. Otherwise the smallest value is the first block.
	var full := roundi(remap(value, min_value, max_value, 0.0 if min_value == 0.0 else 1.0, blocks))
	for i in blocks:
		draw_rect(Rect2(i * step_width, top, step_width - gap, block_height), lit if i < full else dark)
	if has_focus():
		draw_rect(Rect2(-5.0, top - 6.0, size.x + 6.0, block_height + 12.0), lit, false, 2.0)
