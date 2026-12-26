extends "res://scripts/act1_studio_air.gd"
## The studio in a dream: the light is on, nobody is here.

## The room as it was years ago.
@export var is_new := false
## The room as it will never be: the paint has come off everywhere.
@export var is_ruined := false


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	var entrance := Passage.entrance if _entrances.has_node(Passage.entrance) else "Desk"
	_begin_after_show(_entrances.get_node(entrance))
	_ui.put_errands_away()
	for somebody: Node3D in [$Screen/World/Palych, $Screen/World/Operator, $Screen/World/Visit/Lera, $Screen/World/EditingCorner/Editor, $Screen/World/TeaBreak]:
		somebody.hide()
	DreamPlace.silence($Screen/World/Objects)
	($Screen/World/Objects/Zucchini as Node3D).hide()
	($Screen/World/Objects/ScriptSheet as Node3D).hide()
	if is_new:
		($Gloom as Gloom).stay_clean()
		$Screen/World/Location/Model/Wear.hide()
	$Screen/World/Location/Model/Ruin.visible = is_ruined
	# He stands by the desk already.
	if entrance == "Desk":
		_player.stand(_beside_seat)
