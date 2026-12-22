class_name Seat
extends Interactable
## A place where the player can sit down. The child Place looks where the player will look,
## the child Beside is where they stand up.

signal taken(seat: Seat)

@onready var place: Marker3D = $Place
@onready var beside: Marker3D = $Beside


func interact() -> void:
	super()
	taken.emit(self)


## Nobody looks for a seat while sitting.
func set_free(free: bool) -> void:
	$Reach.set_deferred("disabled", not free)
