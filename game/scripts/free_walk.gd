class_name FreeWalk
extends Node
## A location without an episode yet: the player walks around, reads, switches lamps, sits down
## and goes through the doors. The story will come into it later.

## Hours and minutes on every clock of the place.
@export var time := Vector2i(14, 20)
## What the TV sets show here.
@export var channel := 86
@export var program := "ads"

var _seat: Seat

@onready var _player: Player = $Screen/World/Player
@onready var _ui: InteractionUI = $InteractionUI
@onready var _seats: Array[Node] = $Screen/World/Seats.get_children()


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	for clock: WallClock in $Screen/World.find_children("*", "WallClock", true, false):
		clock.show_time(time.x, time.y)
	for tv: TvSet in $Screen/World.find_children("*", "TvSet", true, false):
		tv.show_program(channel, program)
		tv.show_time("%02d:%02d" % [time.x, time.y])
	for seat: Seat in _seats:
		seat.taken.connect(_on_seat_taken)
	var entrance: Node3D = $Screen/World/Entrances.get_node_or_null(Passage.entrance) if Passage.entrance != "" else null
	if entrance:
		_player.global_transform = entrance.global_transform
	_ui.fade(false, 1.0)


func _on_seat_taken(seat: Seat) -> void:
	_seat = seat
	_player.sit(seat.place)
	_free_seats(false)
	_ui.idle_hint = "Встать"
	_ui.show_prompt(null)


func _on_player_stand_requested() -> void:
	_player.stand(_seat.beside)
	_seat = null
	_free_seats(true)
	_ui.idle_hint = ""
	_ui.show_prompt(null)


func _free_seats(free: bool) -> void:
	for seat: Seat in _seats:
		seat.set_free(free)
