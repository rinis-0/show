extends Node
## The cafe where the host has his date. For now the player can only walk around and sit down.

@onready var _player: Player = $Screen/World/Player
@onready var _ui: InteractionUI = $InteractionUI
@onready var _seats: Array[Node] = $Screen/World/Seats.get_children()

var _seat: Seat


func _ready() -> void:
	for seat: Seat in _seats:
		seat.taken.connect(_on_seat_taken)
	_ui.fade(false, 0.7)


func _on_seat_taken(seat: Seat) -> void:
	_seat = seat
	_player.sit(seat.place)
	_free_seats(false)
	_ui.idle_hint = "Встать из-за стола"
	_ui.show_prompt(null)


func _on_player_stand_requested() -> void:
	_player.stand(_seat.beside)
	_free_seats(true)
	_ui.idle_hint = ""
	_ui.show_prompt(null)


func _free_seats(free: bool) -> void:
	for seat: Seat in _seats:
		seat.set_free(free)
