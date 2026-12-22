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

## Lines are passed over at once while this is on.
var skipping := false

var _speaking := false
var _next := false

@onready var viewfinder: Control = $Viewfinder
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
		get_viewport().set_input_as_handled()


## Types the line letter by letter and waits until it is over.
func speak(line: String) -> void:
	if skipping:
		return
	_speaking = true
	_next = false
	_line.text = line
	_line.visible_characters = 0
	_line.show()
	var shown := 0.0
	while shown < line.length() and not _next and not skipping:
		shown += letters_per_second * await _next_frame()
		_line.visible_characters = int(shown)
	_line.visible_characters = -1
	line_spoken.emit()
	_next = false
	var pause := line_pause + line.length() * 0.02
	while pause > 0.0 and not _next and not skipping:
		pause -= await _next_frame()
	_speaking = false


## Returns the time that has passed, which is nothing while the game is paused.
func _next_frame() -> float:
	await get_tree().process_frame
	return 0.0 if get_tree().paused else get_process_delta_time()


func hide_line() -> void:
	_line.hide()


## The small line about the keys at the bottom of the screen.
func show_hint(text: String) -> void:
	_hint.text = text
	_hint.visible = text != ""


func fade(to_black: bool, time: float) -> void:
	create_tween().tween_property(_fade, "color:a", 1.0 if to_black else 0.0, time)


## The small yellow line above the speech: what is heard.
func show_caption(text: String) -> void:
	_caption.text = text


## On air: the picture of a TV set and the dark bar. Off air: what the host sees.
func show_on_air(on: bool) -> void:
	viewfinder.visible = on
	_bar.visible = on
	_caption.text = ""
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
