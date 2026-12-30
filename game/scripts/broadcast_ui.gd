class_name BroadcastUI
extends ScaledLayer
## What is drawn over the broadcast: the picture of the TV set, the speech and the fade.
## On air the speech is on a dark bar, like in a comic. Off air it floats over the room.
## E finishes the current line, then goes to the next one.

## All letters of the current line are on screen.
signal line_spoken

@export var letters_per_second := 26.0
## Pause after a finished line, plus a bit more for long lines.
@export var line_pause := 1.1
## Letters on the dark bar.
@export var bar_settings: LabelSettings

## The height of the letters: off air and on the bar.
const FLOATING_SIZE := 23
const BAR_SIZE := 27
## The bar has room for two lines of the usual size, or for three of a bigger one.
const TWO_LINES := 72.0
const LINE_HEIGHT := 1.18

## Lines are passed over at once while this is on.
var skipping := false

var _speaking := false
var _next := false
var _is_on_air := false

@onready var _feel: SoftPress = $SoftPress
@onready var _voice: Murmur = $Voice
@onready var viewfinder: Control = $Viewfinder
@onready var _photo: Control = $Pictures/Photo
@onready var _title: TitleCard = $Title
@onready var _credits: Label = $Pictures/Credits
@onready var _line: Label = $Text/Line
@onready var _hint: Label = $Text/Hint
@onready var _fade: ColorRect = $Fade
@onready var _bar: Control = $Bar
@onready var _caption: Label = $Bar/Caption
@onready var _floating_style: StyleBox = _line.get_theme_stylebox("normal")
@onready var _floating_settings: LabelSettings = _line.label_settings

func _input(event: InputEvent) -> void:
	if _speaking and event.is_action_pressed("interact"):
		_next = true
		_feel.tap(_hint)
		get_viewport().set_input_as_handled()


## Types the line letter by letter and waits until it is over.
func speak(line: String) -> void:
	if skipping:
		return
	_speaking = true
	_next = false
	_fit(line)
	_line.visible_characters = 0
	_line.show()
	_voice.begin(line)
	var shown := 0.0
	while shown < line.length() and not _next and not skipping:
		var passed := await _next_frame()
		shown += letters_per_second * passed
		_voice.reach(int(shown), passed)
		_line.visible_characters = int(shown)
	_line.visible_characters = -1
	_voice.hush()
	line_spoken.emit()
	await wait(line_pause + line.length() * 0.02)


func _fit(line: String) -> void:
	if not _is_on_air:
		Settings.fit_subtitle(_line, line, FLOATING_SIZE)
		return
	bar_settings.font_size = roundi(BAR_SIZE * Settings.text_size)
	var more := maxf(bar_settings.font_size * LINE_HEIGHT * 3.0 - TWO_LINES, 0.0) if Settings.text_size > 1.0 else 0.0
	_line.offset_top = -116.0 - more
	_caption.offset_top = -142.0 - more
	_caption.offset_bottom = -116.0 - more
	(_bar.get_node("Back") as Control).offset_top = -150.0 - more
	_line.text = line


## A pause. E makes it shorter.
func wait(seconds: float) -> void:
	_speaking = true
	_next = false
	while seconds > 0.0 and not _next and not skipping:
		seconds -= await _next_frame()
	_speaking = false


## Returns the time that has passed, which is nothing while the game is paused.
func _next_frame() -> float:
	await get_tree().process_frame
	return 0.0 if get_tree().paused else get_process_delta_time()


func under_prompter(active: bool) -> void:
	_bar.visible = _is_on_air and not active


func hide_line() -> void:
	_line.hide()


## The small line about the keys at the bottom of the screen.
func show_hint(text: String) -> void:
	_hint.text = text
	_hint.visible = text != ""


func fade(to_black: bool, time: float) -> void:
	create_tween().tween_property(_fade, "color:a", 1.0 if to_black else 0.0, time)


## A picture next to the host, like in the news. Null hides it.
func show_photo(picture: Texture2D, place := "") -> void:
	_photo.visible = picture != null
	_photo.get_node("Picture").texture = picture
	_photo.get_node("Place").text = place


## The title of a part of the show over the whole picture. An empty one hides it.
func show_title(text: String) -> void:
	_title.show_text(text)


## [["who", "name"], ...] go up on the left of the picture. E ends them at once.
func roll_credits(credits: Array, seconds := 11.0) -> void:
	var text := ""
	for row: Array in credits:
		text += ("%s\n%s\n\n" % row) if row[0] != "" else "%s\n\n" % row[1]
	_credits.text = text.strip_edges()
	_credits.size.y = 0.0
	_credits.position.y = ScaledLayer.BASE_HEIGHT - 150.0
	_credits.show()
	_speaking = true
	_next = false
	var end := -_credits.get_minimum_size().y
	var speed := (_credits.position.y - end) / seconds
	while _credits.position.y > end and not _next and not skipping:
		_credits.position.y -= speed * await _next_frame()
	_speaking = false
	_credits.hide()


## The small yellow line above the speech: what is heard.
func show_caption(text: String) -> void:
	_caption.text = text


## The TV set has just been turned on: a little noise that calms down.
func warm_up() -> void:
	var screen: ShaderMaterial = $Viewfinder/Scanlines.material
	create_tween().tween_method(func(noise: float) -> void: screen.set_shader_parameter("noise", noise), 1.0, 0.0, 3.5)


## On air: the picture of a TV set and the dark bar. Off air: what the host sees.
func show_on_air(on: bool, recorded := false) -> void:
	_is_on_air = on
	viewfinder.visible = on
	viewfinder.recorded = recorded
	_bar.visible = on
	_caption.text = ""
	show_photo(null)
	show_title("")
	_line.label_settings = bar_settings if on else _floating_settings
	_line.add_theme_stylebox_override("normal", StyleBoxEmpty.new() if on else _floating_style)
	_line.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if on else HORIZONTAL_ALIGNMENT_CENTER
	_line.autowrap_mode = TextServer.AUTOWRAP_WORD if on else TextServer.AUTOWRAP_OFF
	_line.grow_vertical = Control.GROW_DIRECTION_END if on else Control.GROW_DIRECTION_BEGIN
	_line.anchor_left = 0.0 if on else 0.5
	_line.anchor_right = 1.0 if on else 0.5
	_line.offset_left = 44.0 if on else 0.0
	_line.offset_right = -44.0 if on else 0.0
	_line.offset_top = -116.0 if on else -112.0
	_line.offset_bottom = -44.0 if on else -70.0
	_hint.offset_top = -38.0 if on else -58.0
	_hint.offset_bottom = -8.0 if on else -24.0
	_fit("")
