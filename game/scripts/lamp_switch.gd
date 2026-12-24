class_name LampSwitch
extends Interactable
## Switches one group of lamps of a room with baked light. A lamp may have several switches.

@export var room: BakedRoom
## The name of the group, see BakedRoom.
@export var group := ""
@export var on_prompt := "Включить свет"
@export var off_prompt := "Выключить свет"
@export var click: AudioStreamPlayer3D


func _ready() -> void:
	room.lamp_changed.connect(func(_group: String, _on: bool) -> void: _update_prompt())
	_update_prompt()


func interact() -> void:
	super()
	room.set_lamp(group, 0.0 if room.is_lit(group) else 1.0)
	click.global_position = global_position
	click.pitch_scale = randf_range(0.96, 1.04)
	click.play()


func _update_prompt() -> void:
	prompt = off_prompt if room.is_lit(group) else on_prompt
