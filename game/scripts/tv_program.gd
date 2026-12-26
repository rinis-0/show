class_name TvProgram
extends Control
## What an old TV set shows, drawn with simple shapes. The words are in a data file:
## {"name of a program": [["line", "line"], ...]}

const SIZE := Vector2(200, 160)
const YELLOW := Color(1.0, 0.88, 0.3)
const WHITE := Color(0.94, 0.94, 0.9)

@export_file("*.json") var text_file := ""
## Seconds for one card with words.
@export var card_time := 3.6

## "off", "snow", "concert", "garden", "ads", "fishing", "chess", "card", "no_programs" or "over".
var program := "off":
	set(value):
		program = value
		_time = 0.0
## The channel in the corner.
var channel := 0:
	set(value):
		channel = value
		_since_channel = 0.0
## The clock of the channel.
var clock := ""
## How much snow is over the picture, from 0 to 1.
var noise := 0.0

var _time := 0.0
var _since_channel := 0.0
var _words: Dictionary
var _snow: Array[ImageTexture] = []


func _ready() -> void:
	size = SIZE
	_words = JSON.parse_string(FileAccess.get_file_as_string(text_file))
	for i in 4:
		var bytes := PackedByteArray()
		for pixel in 80 * 64:
			bytes.append(randi_range(20, 230))
		_snow.append(ImageTexture.create_from_image(Image.create_from_data(80, 64, false, Image.FORMAT_L8, bytes)))


func _process(delta: float) -> void:
	_time += delta
	_since_channel += delta
	queue_redraw()


func _draw() -> void:
	# A badly caught picture leans to the sides, slowly.
	draw_set_transform(Vector2(sin(_time * 1.7) * 9.0 * noise, 0.0))
	match program:
		"off":
			_fill(Color(0.02, 0.022, 0.03))
			return
		"snow":
			draw_texture_rect(_snow[int(_time * 24.0) % _snow.size()], Rect2(Vector2.ZERO, SIZE), false)
		"concert":
			_draw_concert()
		"garden":
			_draw_garden()
		"ads":
			_draw_ads()
		"fishing":
			_draw_fishing()
		"chess":
			_draw_chess()
		"card", "no_programs", "over":
			_draw_end_card()
	draw_set_transform(Vector2.ZERO)
	if noise > 0.0:
		draw_texture_rect(_snow[int(_time * 12.0) % _snow.size()], Rect2(Vector2.ZERO, SIZE), false, Color(0.75, 0.77, 0.8, 0.96 * sqrt(noise)))
	if _since_channel < 3.5:
		_write(str(channel), Vector2(162, 50), 22, Color(0.3, 1.0, 0.4))


func _draw_concert() -> void:
	_fill(Color(0.35, 0.05, 0.25))
	for i in 5:
		draw_circle(Vector2(30 + i * 36, 24), 12, Color(0.95, 0.6 + 0.3 * sin(_time * 5.0 + i), 0.2))
	var sway := sin(_time * 4.0) * 5.0
	draw_colored_polygon([Vector2(70, 150), Vector2(130, 150), Vector2(112 + sway, 84), Vector2(88 + sway, 84)], Color(0.9, 0.85, 0.95))
	draw_circle(Vector2(100 + sway, 70), 14, Color(0.9, 0.68, 0.55))
	draw_circle(Vector2(100 + sway, 62), 15, Color(0.95, 0.85, 0.5))


func _draw_garden() -> void:
	_fill(Color(0.6, 0.78, 0.9))
	draw_rect(Rect2(0, 80, 200, 80), Color(0.35, 0.24, 0.14))
	for i in 5:
		var at := Vector2(24 + i * 38, 118 + (i % 2) * 14)
		draw_circle(at, 15, Color(0.3, 0.55, 0.2))
		draw_circle(at, 9, Color(0.5, 0.72, 0.32))


## Paid notes one after another. That is all this channel has to show.
func _draw_ads() -> void:
	_fill(Color(0.05, 0.09, 0.42))
	draw_rect(Rect2(0, 0, 200, 24), Color(0.6, 0.1, 0.12))
	_write("86 КАНАЛ", Vector2(8, 18), 14, WHITE)
	_write(clock, Vector2(150, 18), 14, WHITE)
	_write_card(_card(), 74.0, YELLOW)


func _draw_fishing() -> void:
	_fill(Color(0.72, 0.8, 0.82))
	draw_circle(Vector2(150, 42), 13, Color(0.98, 0.93, 0.75))
	draw_colored_polygon([Vector2(0, 74), Vector2(0, 58), Vector2(40, 50), Vector2(90, 62), Vector2(140, 52), Vector2(200, 60), Vector2(200, 74)], Color(0.3, 0.42, 0.34))
	draw_rect(Rect2(0, 74, 200, 86), Color(0.36, 0.5, 0.56))
	for i in 9:
		var y := 82.0 + i * 8.0
		var x := fposmod(i * 47.0 + _time * (4.0 + i), 220.0) - 20.0
		draw_line(Vector2(x, y), Vector2(x + 22, y), Color(0.55, 0.67, 0.7), 1.0)
	var boat := Vector2(62, 96 + sin(_time * 1.3) * 1.6)
	draw_colored_polygon([boat + Vector2(-34, -4), boat + Vector2(34, -4), boat + Vector2(24, 9), boat + Vector2(-26, 9)], Color(0.32, 0.2, 0.13))
	# The man does not move. That is fishing.
	draw_colored_polygon([boat + Vector2(-14, -4), boat + Vector2(8, -4), boat + Vector2(3, -28), boat + Vector2(-9, -28)], Color(0.22, 0.28, 0.2))
	draw_circle(boat + Vector2(-2, -34), 6.5, Color(0.82, 0.62, 0.5))
	draw_rect(Rect2(boat + Vector2(-12, -41), Vector2(20, 4)), Color(0.2, 0.24, 0.17))
	draw_rect(Rect2(boat + Vector2(-8, -47), Vector2(12, 7)), Color(0.2, 0.24, 0.17))
	var tip := boat + Vector2(58, -46)
	var float_at := Vector2(136, 106 + sin(_time * 2.1) * 2.0)
	draw_line(boat + Vector2(5, -18), tip, Color(0.16, 0.12, 0.08), 1.5)
	draw_line(tip, float_at, Color(0.9, 0.9, 0.9, 0.7), 1.0)
	draw_rect(Rect2(float_at - Vector2(2, 4), Vector2(4, 7)), Color(0.85, 0.15, 0.1))
	draw_rect(Rect2(0, 122, 200, 38), Color(0.05, 0.12, 0.1, 0.72))
	_write_card(_card(), 139.0, WHITE)


## Two empty chairs and a board. Nothing has moved for years.
func _draw_chess() -> void:
	_fill(Color(0.2, 0.16, 0.13))
	draw_rect(Rect2(0, 96, 200, 64), Color(0.3, 0.2, 0.13))
	for side: float in [-1.0, 1.0]:
		var chair := Vector2(100 + side * 74, 62)
		draw_rect(Rect2(chair - Vector2(13, 22), Vector2(26, 36)), Color(0.36, 0.12, 0.1))
		draw_rect(Rect2(chair + Vector2(-15, 14), Vector2(30, 8)), Color(0.28, 0.09, 0.08))
	for row in 8:
		for column in 8:
			var light := (row + column) % 2 == 0
			draw_rect(Rect2(60 + column * 10, 26 + row * 10, 10, 10), Color(0.86, 0.78, 0.6) if light else Color(0.36, 0.22, 0.14))
	for i in 7:
		draw_circle(Vector2(65 + (i * 30) % 80, 41 - (i % 2) * 10), 3.4, Color(0.1, 0.08, 0.08))
		draw_circle(Vector2(65 + (i * 50) % 80, 91 + (i % 2) * 10), 3.4, Color(0.97, 0.94, 0.86))
	draw_rect(Rect2(0, 122, 200, 38), Color(0.06, 0.05, 0.12, 0.78))
	_write_card(_card(), 139.0, WHITE)


## The channel has gone to sleep and left a note. Pale letters with a hard shadow on blue.
func _draw_end_card() -> void:
	_fill(Color(0.04, 0.07, 0.36))
	var lines := _card()
	for i in lines.size():
		var at := Vector2(0, 42.0 + i * 19.0)
		for part: Array in [[Vector2(1.5, 1.5), Color(0.0, 0.0, 0.06)], [Vector2.ZERO, Color(0.95, 0.92, 0.66)]]:
			draw_string(ThemeDB.fallback_font, at + part[0], lines[i], HORIZONTAL_ALIGNMENT_CENTER, SIZE.x, 16, part[1])


func _fill(color: Color) -> void:
	draw_rect(Rect2(Vector2.ZERO, SIZE), color)


func _card() -> Array:
	var cards: Array = _words[program]
	return cards[int(_time / card_time) % cards.size()]


func _write_card(lines: Array, y: float, color: Color) -> void:
	for i in lines.size():
		draw_string(ThemeDB.fallback_font, Vector2(0, y + i * 15.0), lines[i], HORIZONTAL_ALIGNMENT_CENTER, SIZE.x, 14, color)


func _write(text: String, at: Vector2, font_size: int, color: Color) -> void:
	draw_string(ThemeDB.fallback_font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)
