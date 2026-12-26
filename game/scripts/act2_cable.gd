extends DayPlace
## The cable company: a visit before work, and the night when the host sees his own show there.

const NIGHT_SHOW := "res://scenes/act2_night_show.tscn"
const CHANNEL := 17
const SAW := "saw_855"
## What is on the other channels at night.
const OTHERS := {3: "snow", 17: "no_programs", 86: "card"}
const SHOW_TIME := Vector2i(3, 40)
## Seconds with the blue card until the show begins, and of silence after it.
const UNTIL_SHOW := 5.0
const SILENCE := 5.0
const FOUND := "Синий. Значит, поймал."
const NOT_WIRED := "Кабель до дежурки не дотянули. Кабельщики смотрят через антенну."
const AFTER := "Досмотрел. Нас было двое, и один из нас проверял звук."

var _begins := false

@onready var _tv: TvSet = $Screen/World/TvSet
@onready var _tuner: TvTuner = $Screen/World/TvTuner


func _ready() -> void:
	super()
	_tv.turn_off()
	if Story.day == 13:
		# The chair is taken.
		($Screen/World/Seats/DutyChair as Node3D).position.y = -20.0
		_tv.show_program(CHANNEL, "no_programs")
		_tv.show_time("07:40")
	elif Story.known.has(SAW):
		_tv.show_program(CHANNEL, "over")
		_tv.show_time("03:54")


func _on_asked(what: String) -> void:
	match what:
		"tune":
			_tune()
		"after_show":
			_after_show()


func _tune() -> void:
	if not _tv.is_on():
		($Screen/World/TvSet/Button as AudioStreamPlayer3D).play()
		_on_channel_changed(_tuner.channel)
		rules.think(NOT_WIRED)
	_tuner.open()


func _on_channel_changed(channel: int) -> void:
	_tv.show_program(channel, OTHERS[channel])
	_tv.show_time("03:38")


## It begins as it is written in the plan. Nobody announces it.
func _on_channel_caught(channel: int) -> void:
	if channel != CHANNEL or _begins:
		return
	_begins = true
	rules.think(FOUND)
	await get_tree().create_timer(UNTIL_SHOW, false).timeout
	_tv.show_time("03:40")
	for clock: WallClock in $Screen/World.find_children("*", "WallClock", true, false):
		clock.show_time(SHOW_TIME.x, SHOW_TIME.y)
	await get_tree().create_timer(1.4, false).timeout
	_player.can_move = false
	_ui.look_closely("")
	await _ui.fade(true, 0.4)
	Passage.go(get_tree(), NIGHT_SHOW, "")


func _after_show() -> void:
	await get_tree().create_timer(SILENCE, false).timeout
	if _player.can_move:
		rules.think(AFTER)
