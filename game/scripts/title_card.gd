class_name TitleCard
extends Control
## The title of a part of the show, in the taste of a cheap channel: slanted stripes that crawl,
## slanted letters with a shadow.

const BACK := Color(0.36, 0.05, 0.1)
const STRIPE := Color(0.46, 0.08, 0.11)
const GOLD := Color(0.96, 0.78, 0.24)
const SHADOW := Color(0.1, 0.01, 0.05, 0.85)
const FONT_SIZE := 84
const LINE := 96.0
## The dark bar for the speech stays free.
const BAR := 150.0

@export var font: Font

var _lines: PackedStringArray = []
var _time := 0.0


func show_text(text: String) -> void:
	_lines = text.split("\n", false)
	_time = 0.0
	visible = text != ""


func _process(delta: float) -> void:
	if visible:
		_time += delta
		queue_redraw()


func _draw() -> void:
	var height := size.y - BAR
	draw_rect(Rect2(0, 0, size.x, height), BACK)
	var step := 130.0
	var x := fposmod(_time * 40.0, step) - step * 4.0
	while x < size.x:
		draw_colored_polygon([Vector2(x, height), Vector2(x + 62, height), Vector2(x + 62 + height * 0.5, 0), Vector2(x + height * 0.5, 0)], STRIPE)
		x += step
	var top := (height - LINE * _lines.size()) / 2.0
	draw_rect(Rect2(0, top - 34, size.x, 5), GOLD)
	draw_rect(Rect2(0, height - top + 29, size.x, 5), GOLD)
	# The lines drive in from both sides.
	var away := size.x * pow(1.0 - clampf(_time / 0.45, 0.0, 1.0), 3.0)
	for i in _lines.size():
		var at := Vector2(away if i % 2 else -away, top + LINE * i + 72.0)
		draw_string(font, at + Vector2(6, 6), _lines[i], HORIZONTAL_ALIGNMENT_CENTER, size.x, FONT_SIZE, SHADOW)
		draw_string(font, at, _lines[i], HORIZONTAL_ALIGNMENT_CENTER, size.x, FONT_SIZE, GOLD)
