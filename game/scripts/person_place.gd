class_name PersonPlace
extends Marker3D
## Where somebody is in a scene: he stands here and looks along +Z, or sits on the child Seat.
## The hands lie on the children Left and Right, if they are there. The person is the child Person.

@export var at_desk := false

@onready var person: Person = $Person


func _ready() -> void:
	# People count their steps and seats in the room, not from here.
	person.top_level = true
	person.global_transform = global_transform
	person.position += Vector3.UP * person.standing_height
	person.turn_to(global_transform * Vector3(0.0, 0.0, 1.0))
	if has_node("Seat"):
		person.sit_down(($Seat as Marker3D).global_position, 0.01)
	if person is TapeEditor:
		(person as TapeEditor).at_desk = at_desk
	for side in 2:
		var mark: Node3D = get_node_or_null(["Left", "Right"][side])
		if mark:
			person.take(side, mark, 0.01)
