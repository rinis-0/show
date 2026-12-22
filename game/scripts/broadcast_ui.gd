class_name BroadcastUI
extends ScaledLayer
## What is drawn over the broadcast: the viewfinder, the speech and the fade.
## E finishes the current line, then goes to the next one.

## All letters of the current line are on screen.
signal line_spoken

@export var letters_per_second := 26.0
## Pause after a finished line, plus a bit more for long lines.
@export var line_pause := 1.1

## Lines are passed over at once while this is on.
var skipping := false

var _speaking := false
var _next := false

@onready var viewfinder: Control = $Viewfinder
@onready var _line: Label = $Text/Line
@onready var _hint: Label = $Text/Hint
@onready var _fade: ColorRect = $Fade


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


## From here on the picture is what the host sees, not what the camera sees.
func hide_viewfinder() -> void:
	viewfinder.hide()
