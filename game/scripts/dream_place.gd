class_name DreamPlace
extends FreeWalk
## A known place in a dream: nobody is here, the clocks stand and the light breathes. The riddle is in DreamRoom.

## How much of the light goes and comes back, and how fast.
const BREATH := 0.16
const SPEED := 0.55

@export var people_air := Color(0.5, 0.52, 0.62)
@export var people_air_energy := 0.7
## Group of lamps: how bright it is here.
@export var light := {}
## What is left of the view from the windows.
@export var outside := 1.0

@onready var _place: BakedPlace = $Screen/World/Place


func _enter_tree() -> void:
	DayPlace.light_people($Screen/World/Place, people_air, people_air_energy)
	if not light.is_empty():
		($Screen/World/Place as BakedPlace).lamps = light.duplicate()
	if outside < 1.0:
		DayPlace.darken_view($Screen/World/Place, outside)


func _ready() -> void:
	super()
	silence($Screen/World/Objects)
	silence($Screen/World/Switches)
	if has_node("Screen/World/Seats"):
		silence($Screen/World/Seats)
	if has_node("BroadcastUI"):
		var air: BroadcastUI = $BroadcastUI
		air.show_on_air(false)
		air.show_hint("")
		air.fade(false, 0.01)
	_ui.put_errands_away()


func _process(_delta: float) -> void:
	var breath := 1.0 - BREATH * (0.5 + 0.5 * sin(Time.get_ticks_msec() / 1000.0 * SPEED))
	for group: String in light:
		_place.dim(group, light[group] * breath)


## The things of the day do not answer here.
static func silence(things: Node3D) -> void:
	for thing: Node in things.get_children():
		if thing.has_node("Reach"):
			(thing.get_node("Reach") as CollisionShape3D).set_deferred("disabled", true)
