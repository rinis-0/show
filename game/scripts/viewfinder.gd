extends Control
## The picture of the studio camera: frame corners, tally light, clock and zoom scale.

const INK := Color(0.93, 0.93, 0.88, 0.85)
const LIVE := Color(0.9, 0.2, 0.16)
const MARGIN := 34.0
const CORNER := 38.0

## 0 is the widest picture, 1 is the closest.
var zoom := 0.0
## The show starts at seven in the evening.
var clock := 19 * 3600.0


func _process(delta: float) -> void:
	clock += delta
	queue_redraw()


func _draw() -> void:
	var right := size.x - MARGIN
	var bottom := size.y - MARGIN
	for corner: Vector2 in [Vector2(MARGIN, MARGIN), Vector2(right, MARGIN), Vector2(MARGIN, bottom), Vector2(right, bottom)]:
		var inward := (size / 2.0 - corner).sign() * CORNER
		draw_line(corner, corner + Vector2(inward.x, 0), INK, 2.0)
		draw_line(corner, corner + Vector2(0, inward.y), INK, 2.0)
	# Slow pulse, not a blink.
	draw_circle(Vector2(MARGIN + 24, MARGIN + 25), 7.0, Color(LIVE, 0.75 + 0.25 * sin(clock * 2.0)))
	_text(Vector2(MARGIN + 40, MARGIN + 32), "ПРЯМОЙ ЭФИР", HORIZONTAL_ALIGNMENT_LEFT, -1, 19)
	var seconds := int(clock)
	var time := "%02d:%02d:%02d" % [seconds / 3600, seconds / 60 % 60, seconds % 60]
	_text(Vector2(right - 220, MARGIN + 32), "КАМ 1   " + time, HORIZONTAL_ALIGNMENT_RIGHT, 200, 19)
	var top := size.y / 2.0 - 90.0
	var x := right - 14.0
	draw_line(Vector2(x, top), Vector2(x, top + 180), Color(INK, 0.5), 2.0)
	draw_rect(Rect2(x - 7, top + 176 - 172 * zoom, 14, 4), INK)
	_text(Vector2(x - 7, top - 8), "T", HORIZONTAL_ALIGNMENT_LEFT, -1, 15)
	_text(Vector2(x - 8, top + 198), "W", HORIZONTAL_ALIGNMENT_LEFT, -1, 15)


## White letters with a dark edge, readable on any picture.
func _text(at: Vector2, text: String, align: HorizontalAlignment, width: float, font_size: int) -> void:
	var font := get_theme_default_font()
	draw_string_outline(font, at, text, align, width, font_size, 5, Color(0, 0, 0, 0.55))
	draw_string(font, at, text, align, width, font_size, INK)
