extends "res://scripts/act1_date.gd"
## The cafe on the later days. Nina sits at the same table. The talk is short and happens while sitting there.

## Day: how late it is outside, see Evening, and the time on the clock.
const HOURS := {3: [0.0, 11, 20], 15: [0.8, 18, 35]}

@onready var _rules: DayRules = $Rules


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	for seat: Seat in _seats:
		seat.taken.connect(_on_seat_taken)
	_broadcast_ui.show_on_air(false)
	_broadcast_ui.show_hint("")
	_broadcast_ui.fade(false, 0.7)
	# Not for the evening of the date.
	_objects.get_node("Napkin/Reach").disabled = true
	_his_seat.get_node("Reach").disabled = true
	var now: Array = HOURS.get(Story.day, HOURS[3])
	_date.evening.hour = now[0]
	_date.clock.show_time(now[1], now[2])
	_date.look_at_player(_player.get_node("Head"))
	_date.wave()
	_rules.begin()


func _process(_delta: float) -> void:
	pass
