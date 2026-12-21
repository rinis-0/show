class_name Interactable
extends Area3D
## An object the player can look at and use. Add a CollisionShape3D child to set its size
## and connect the "interacted" signal in the scene.

signal interacted

## Shown on screen while the player looks at the object.
@export var prompt := "Осмотреть"


func interact() -> void:
	interacted.emit()
