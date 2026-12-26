class_name EditingCorner
extends Node3D
## The work place of the tape editor: he sits behind two monitors and cuts the shows.
## His old cassettes stand next to it, and the right monitor can play them.

## The right monitor shows something.
@export var second_is_on := false:
	set(value):
		second_is_on = value
		if is_node_ready():
			$MonitorRight/Screen.visible = value

## How much of the old tape is under noise, from 0 to 1.
var noise := 0.0:
	set(value):
		noise = value
		(($MonitorRight/Screen as MeshInstance3D).mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("noise", value)

## Seconds until he turns back to his work.
var _listens := 0.0

@onready var editor: TapeEditor = $Editor


func _ready() -> void:
	second_is_on = second_is_on
	noise = 0.0
	var seat: Vector3 = $Seat.global_position
	editor.global_position = Vector3(seat.x + 0.1, editor.standing_height, seat.z)
	editor.turn_to(editor.position + global_basis.z)
	editor.rotation.y = global_rotation.y
	editor.at_desk = true
	editor.sit_down(editor.get_parent().to_local(seat), 0.01)
	editor.take(0, $HandLeft, 0.01)
	editor.take(1, $HandRight, 0.01)


func _process(delta: float) -> void:
	if _listens > 0.0:
		_listens -= delta
		editor.talking = _listens > 2.0
		if _listens <= 0.0:
			editor.listener = null


## He says something short and looks up for a moment.
func answer() -> void:
	editor.listener = get_viewport().get_camera_3d()
	_listens = 3.8
