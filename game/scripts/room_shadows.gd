class_name RoomShadows
extends Node
## Soft shadows in the corners of a location, baked in Blender: tools/blender/studio/shadows.py.
## The volume says how open every place of the air is, the surface shader reads it.

@export var volume: Texture3D
## The middle of the first cell, the size of a cell and their number: the same as in shadows.py.
@export var low := Vector3(-4.7, 0.05, -11.2)
@export var cell := 0.1
@export var cells := Vector3(190, 30, 137)


func _enter_tree() -> void:
	RenderingServer.global_shader_parameter_set("room_open", volume)
	RenderingServer.global_shader_parameter_set("room_low", low - Vector3.ONE * cell * 0.5)
	RenderingServer.global_shader_parameter_set("room_size", cells * cell)


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set("room_size", Vector3.ZERO)
