extends "res://scripts/act1_home.gd"
## The flat in the last dream: it is his, but the door leads somewhere else.


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	_broadcast_ui.show_on_air(false)
	_broadcast_ui.show_hint("")
	_broadcast_ui.fade(false, 0.7)
	_ui.put_errands_away()
	DreamPlace.silence(_objects)
	DreamPlace.silence($Screen/World/Seats)
	_show_time([3, 40])
	_ui.fade(false, 1.2)


func _process(_delta: float) -> void:
	pass
