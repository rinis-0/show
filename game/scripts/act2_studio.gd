extends "res://scripts/act1_friday.gd"
## The studio on the later days: the same people, the same desk, another number of the show.
## What can be done on which day is in the rules, only the shows are played from here.

## Day: the number of the show that is recorded on it.
const SHOWS := {5: 849, 7: 851, 9: 853, 13: 855, 14: 856, 16: 858}
const SCRIPT := "res://dialogue/act2_show_%d.json"
## The box with old papers is taken away on the evening of this day.
const LAST_DAY_OF_BOX := 9
const GUEST_DAY := 7
## In the evening of this day only the editor is still here.
const EMPTY_DAY := 12
## The show that the host will watch himself at night: what he said in it.
const FOR_NIGHT := 855
const ANSWERS := "answers_855"

@onready var _rules: DayRules = $Rules
@onready var _guest: PersonPlace = $Screen/World/Guest


## The broadcast reads its file when it is ready.
func _enter_tree() -> void:
	($Screen/World/Broadcast as Broadcast).script_file = SCRIPT % SHOWS.get(Story.day, 849)
	($Screen/World/OnAir as OnAir).guest = $Screen/World/Guest/Person if Story.day == GUEST_DAY else null


func _ready() -> void:
	_room_sounds.missing = ["Clock"]
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	_begin_after_show(_entrances.get_node(Passage.entrance if Passage.entrance != "" else "Street"))
	_ui.idle_hint = ""
	_corner.second_is_on = false
	($BucketRequest as BucketRequest).begin()
	_show_day()
	_rules.asked.connect(_on_asked)
	_rules.begin()


func _show_day() -> void:
	if Story.day > LAST_DAY_OF_BOX:
		_put_away("OldPapersBox")
	if Story.day == EMPTY_DAY:
		for somebody: Node3D in [$Screen/World/Palych, $Screen/World/Operator, $Screen/World/Visit/Lera]:
			somebody.hide()
		for thing: String in ["Palych", "Operator", "Lera"]:
			_put_away(thing)
	_guest.visible = Story.day == GUEST_DAY and not Story.known.has(_recorded())


func _put_away(thing: String) -> void:
	(_objects.get_node(thing) as Node3D).position.y = -20.0


func _on_asked(what: String) -> void:
	if what == "record":
		_record()


func _record() -> void:
	_player.can_move = false
	_ui.hide()
	_music.leave(0.8)
	await _ui_fade(true)
	_menu.can_skip = true
	_player.sit(_seat)
	_room_sounds.end()
	_on_air.start()
	_broadcast_ui.fade(false, 1.0)
	_broadcast_ui.warm_up()
	_broadcast.play()


func _on_broadcast_finished(_said: Array[String]) -> void:
	_menu.can_skip = false
	_room_sounds.begin()
	_finish_show()
	Story.arrive(scene_file_path, "Desk")
	_player.can_move = true
	_player.look_through_own_eyes()
	_music.end_show()
	_music.come_forward()
	_ui.idle_hint = "Встать из-за стола"
	_ui.show()
	_ui.show_prompt(null)
	_show_day()
	_rules.refresh()


func _on_pause_menu_skip_requested() -> void:
	_finish_show()
	Passage.go(get_tree(), scene_file_path, "Desk")


func _finish_show() -> void:
	Story.known[_recorded()] = true
	if SHOWS.get(Story.day) == FOR_NIGHT:
		Story.known[ANSWERS] = Broadcast.answers()


func _recorded() -> String:
	return "recorded_%d" % SHOWS.get(Story.day, 0)


# On Friday these things had their own way. Now they follow the rules.
func _on_editor_used() -> void:
	pass


func _on_cassettes_used() -> void:
	pass


func _on_chair_used() -> void:
	pass


func _on_conversation_finished(_part: String) -> void:
	pass
