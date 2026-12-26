extends "res://scripts/act1_home.gd"
## The flat on the later days: the first Saturday, and the evenings after work. What can be done is in the rules.

## Hours and minutes in the flat. Saturday is a morning, the others are evenings.
const TIMES := {3: [9, 40], 9: [19, 20], 13: [21, 10], 16: [19, 40]}
## On the ninth day Nina calls after so many seconds, and again after so many.
const NINA_CALLS := 7.0
const NINA_CALLS_AGAIN := 14.0

var _until_ring := NINA_CALLS

@onready var _rules: DayRules = $Rules


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	for seat: Seat in _seats:
		seat.taken.connect(_on_seat_taken)
	_broadcast_ui.show_on_air(false)
	_broadcast_ui.show_hint("")
	_broadcast_ui.fade(false, 0.01)
	if Story.day == 3:
		_show_morning()
	else:
		# The way to the bed is lit: there is nothing more to do in the evening.
		_home.set_lamp("bed", 1.0, 0.05)
	_show_time(TIMES.get(Story.day, EVENING))
	_rules.follower("Phone").interacted.connect(_ring.stop)
	_rules.asked.connect(_on_asked)
	_ui.fade(false, 1.2)
	_rules.begin()


func _process(delta: float) -> void:
	if Story.day != 9 or Story.known.has("answered_nina") or not _player.can_move:
		return
	_until_ring -= delta
	if _until_ring <= 0.0:
		_until_ring = NINA_CALLS_AGAIN
		_ring.play()


# On Friday these things had their own way. Now they follow the rules.
func _on_bed_used() -> void:
	pass


func _on_tv_used() -> void:
	pass


func _on_remote_used() -> void:
	pass


func _on_asked(what: String) -> void:
	if what == "sleep":
		$BedSound.play()
