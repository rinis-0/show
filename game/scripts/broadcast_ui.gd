class_name BroadcastUI
extends ScaledLayer
## What is drawn over the studio camera picture: the viewfinder, the speech and the fade.

@onready var viewfinder: Control = $Viewfinder
@onready var _line: Label = $Text/Line
@onready var _fade: ColorRect = $Fade


func show_line(text: String) -> void:
	_line.text = text
	_line.visible_characters = 0
	_line.show()


## Shows the first letters of the line. -1 shows all of it.
func reveal(letters: int) -> void:
	_line.visible_characters = letters


func hide_line() -> void:
	_line.hide()


func fade(to_black: bool, time: float) -> void:
	create_tween().tween_property(_fade, "color:a", 1.0 if to_black else 0.0, time)


## Leaves only the fade, for the moment when the player gets control.
func hide_camera_picture() -> void:
	viewfinder.hide()
	$Text.hide()
