extends Control
## The show on an old TV set: the number of the channel and the sign that it is live,
## or the counter of the video recorder.

const INK := Color(0.96, 0.86, 0.78, 0.92)
const LIVE := Color(0.9, 0.2, 0.16)
const MARGIN := 34.0

@export var channel := "86"
@export var channel_font: Font

## A tape is playing, so nothing is live.
var recorded := false:
	set(value):
		if value and not recorded:
			_time = 0.0
		recorded = value

## Follows the same tween as the host, including an early answer on the way in.
var slow_motion := 0.0:
	set(value):
		slow_motion = value
		($Scanlines.material as ShaderMaterial).set_shader_parameter("focus", value)

var _time := 0.0


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	var sign_text := "ПРЯМОЙ ЭФИР"
	if recorded:
		sign_text = "ЗАПИСЬ  %02d:%02d" % [int(_time) / 60, int(_time) % 60]
		draw_colored_polygon([Vector2(MARGIN, MARGIN + 4), Vector2(MARGIN + 13, MARGIN + 11), Vector2(MARGIN, MARGIN + 18)], INK)
	else:
		# Slow pulse, not a blink.
		draw_circle(Vector2(MARGIN + 6, MARGIN + 11), 6.0, Color(LIVE, 0.75 + 0.25 * sin(_time * 2.0)))
	_text(get_theme_default_font(), Vector2(MARGIN + 21, MARGIN + 18), sign_text, HORIZONTAL_ALIGNMENT_LEFT, 18)
	if slow_motion > 0.0:
		_draw_slow_motion()
	_text(channel_font, Vector2(size.x - MARGIN - 200, MARGIN + 34), channel, HORIZONTAL_ALIGNMENT_RIGHT, 54)


## The slow-play symbol on a tape deck, under the channel's own caption.
func _draw_slow_motion() -> void:
	var ink := Color(1.0, 0.82, 0.47, slow_motion)
	var at := Vector2(MARGIN, MARGIN + 36)
	draw_rect(Rect2(at - Vector2(6, 12), Vector2(161, 25)), Color(0.07, 0.04, 0.02, 0.76 * slow_motion))
	for x in [0, 5]:
		draw_rect(Rect2(at + Vector2(x, -6), Vector2(2, 12)), ink)
	draw_colored_polygon([at + Vector2(11, -6), at + Vector2(20, 0), at + Vector2(11, 6)], ink)
	draw_string(get_theme_default_font(), at + Vector2(28, 6), "ЗАМЕДЛЕНИЕ", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, ink)


## Light letters with a dark edge, readable on any picture.
func _text(font: Font, at: Vector2, text: String, align: HorizontalAlignment, font_size: int) -> void:
	draw_string_outline(font, at, text, align, 200, font_size, 6, Color(0, 0, 0, 0.4))
	draw_string(font, at, text, align, 200, font_size, INK)
