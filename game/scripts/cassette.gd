class_name Cassette
extends Node3D
## A video cassette with words on it. The origin is under its middle, the label is on top.

## Yellowed paper of the first year.
const OLD_PAPER := Color(0.8, 0.6, 0.34)
const WHITE_PAPER := Color(0.93, 0.91, 0.85)

@export_multiline var title := "":
	set(value):
		title = value
		if is_node_ready():
			$Title.text = value
@export var is_old := false:
	set(value):
		is_old = value
		if is_node_ready():
			($Label.material_override as StandardMaterial3D).albedo_color = OLD_PAPER if value else WHITE_PAPER


func _ready() -> void:
	$Label.material_override = $Label.material_override.duplicate()
	title = title
	is_old = is_old
