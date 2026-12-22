class_name WallClock
extends Node3D
## The hands of a round clock. The time goes only where the story moves it.

@onready var _hour: Node3D = $Hour
@onready var _minute: Node3D = $Minute


func show_time(hours: int, minutes: int) -> void:
	_minute.rotation.z = -TAU * minutes / 60.0
	_hour.rotation.z = -TAU * (hours + minutes / 60.0) / 12.0
