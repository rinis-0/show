extends Node
## The cafe where the host has his date. The player comes in, sits down with Nina, and after the date
## is free to walk around. Whoever has skipped the talk finds the date over.

## The entrance for that.
const AFTER := "After"
## Nina calls when the player is this near, in meters.
const NEAR := 4.6
## Before the date the door leads back to the studio, after it the evening goes on at home.
const HOME := "res://scenes/act1_home.tscn"

@onready var _player: Player = $Screen/World/Player
@onready var _ui: InteractionUI = $InteractionUI
@onready var _broadcast_ui: BroadcastUI = $BroadcastUI
@onready var _menu: PauseMenu = $PauseMenu
@onready var _date: Date = $Screen/World/Date
@onready var _his_seat: Seat = $Screen/World/DateSeat
@onready var _seats: Array[Node] = $Screen/World/Seats.get_children()
@onready var _objects: Node3D = $Screen/World/Objects

var _seat: Seat
var _date_is_over := false
var _called := false


func _ready() -> void:
	Passage.remember(scene_file_path)
	# After the shapes of the walls are counted.
	WarmUp.draw.call_deferred($Screen/World)
	_seats.append(_his_seat)
	for seat: Seat in _seats:
		seat.taken.connect(_on_seat_taken)
	_broadcast_ui.show_on_air(false)
	_broadcast_ui.show_hint("")
	_broadcast_ui.fade(false, 0.7)
	_objects.get_node("Napkin/Reach").disabled = true
	Story.known["went_out"] = true
	if Passage.entrance == AFTER:
		_date.skip()
		_end_date()
		return
	if Story.known.has("table"):
		(_objects.get_node("Counter") as Remark).key = "counter_" + Story.known["table"]
	_menu.can_skip = true
	_date.look_at_player(_player.get_node("Head"))


func _process(_delta: float) -> void:
	if _called or _date_is_over or _player.global_position.distance_to(_his_seat.global_position) > NEAR:
		return
	_called = true
	_date.wave()
	(_objects.get_node("NinaCalls") as Remark).interact()


func _on_seat_taken(seat: Seat) -> void:
	_seat = seat
	_player.sit(seat.place)
	_free_seats(false)
	if seat == _his_seat and not _date_is_over:
		_called = true
		_player.can_move = false
		_ui.hide()
		_date.play()
		return
	_offer_to_stand()


func _on_date_finished(looking_at: Vector3) -> void:
	_player.look_at_point(looking_at)
	_player.look_through_own_eyes()
	_player.can_move = true
	_ui.show()
	Story.arrive(scene_file_path, AFTER)
	_end_date()
	_offer_to_stand()


## What people and things say changes after the date.
func _end_date() -> void:
	_date_is_over = true
	Story.known["date_over"] = true
	_menu.can_skip = false
	(_objects.get_node("Counter") as Remark).key = "counter_after"
	(_objects.get_node("Tv") as Remark).key = "tv_after" if _date.tv_is_on() else "tv_off"
	_objects.get_node("Napkin/Reach").set_deferred("disabled", false)
	var door: Passage = _objects.get_node("Door")
	door.leads_to = HOME
	door.arrive_at = ""
	door.prompt = "Пойти домой"


func _on_pause_menu_skip_requested() -> void:
	Passage.go(get_tree(), scene_file_path, AFTER)


func _offer_to_stand() -> void:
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
