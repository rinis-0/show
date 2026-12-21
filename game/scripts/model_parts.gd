class_name ModelParts
extends RetroModel
## Shows only the listed parts of an imported model, so one file can hold
## the host, the set and the desk props.

@export var parts: PackedStringArray = []


func _ready() -> void:
	for part in $Model.get_children():
		if not parts.has(part.name):
			part.free()
	super()
