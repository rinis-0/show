extends "res://scripts/act1_studio_air.gd"
## The studio in a dream: the light is on, nobody is here.


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	_begin_after_show(_entrances.get_node("Desk"))
	_ui.put_errands_away()
	for somebody: Node3D in [$Screen/World/Palych, $Screen/World/Operator, $Screen/World/Visit/Lera, $Screen/World/EditingCorner/Editor, $Screen/World/TeaBreak]:
		somebody.hide()
	DreamPlace.silence($Screen/World/Objects)
	($Screen/World/Objects/Zucchini as Node3D).hide()
	($Screen/World/Objects/ScriptSheet as Node3D).hide()
	# He stands by the desk already.
	_player.stand(_beside_seat)
