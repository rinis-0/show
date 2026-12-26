extends "res://scripts/act1_date.gd"
## The cafe in a dream: seven o'clock, nobody is here.


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	_broadcast_ui.show_on_air(false)
	_broadcast_ui.show_hint("")
	_broadcast_ui.fade(false, 0.7)
	_ui.put_errands_away()
	for somebody: Node3D in [$Screen/World/Date/Nina, $Screen/World/Date/Waitress]:
		somebody.hide()
	DreamPlace.silence(_objects)
	DreamPlace.silence($Screen/World/Seats)
	_his_seat.get_node("Reach").disabled = true
	_date.evening.hour = 1.4
	_date.evening.is_empty = true
	_date.clock.show_time(19, 0)


func _process(_delta: float) -> void:
	pass
