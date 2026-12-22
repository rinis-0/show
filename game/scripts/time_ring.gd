class_name TimeRing
extends Control
## A round timer: the ring gets shorter while the time runs out.

const COLOR := Color(0.86, 0.96, 0.93, 0.85)
const HURRY := Color(0.93, 0.45, 0.38, 0.95)
const BACK := Color(0.05, 0.05, 0.07, 0.75)
const WIDTH := 6.0

## From 1 (all of the time is left) to 0.
var left := 1.0:
	set(value):
		left = value
		queue_redraw()


func _draw() -> void:
	var center := size / 2.0
	var radius := minf(size.x, size.y) / 2.0
	draw_circle(center, radius, BACK)
	draw_arc(center, radius - WIDTH, -PI / 2.0, -PI / 2.0 + TAU * left, 48, COLOR if left > 0.25 else HURRY, WIDTH, true)
