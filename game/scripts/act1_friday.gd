extends "res://scripts/act1_studio_air.gd"
## Friday: the host asks why his show was not on, watches an old tape of the editor and records show 848.
## What has happened is in Story, so the player can leave the game at any place and come back.

## What has happened, in this order.
const ASKED := "asked_editor"
const SAW_TAPES := "saw_tapes"
const REMEMBERED := "remembered"
const TALKED_AFTER := "talked_after_tape"
const RECORDED := "recorded_848"
const REMARKS := "res://dialogue/act1_friday_remarks.json"
const MEMORY := "res://scenes/act1_memory.tscn"
## The angle of the eyes when nothing is left but the screen.
const INTO_SCREEN := 12.0
const LEAN_TIME := 1.6

@onready var _corner: EditingCorner = $Screen/World/EditingCorner
@onready var _objects: Node3D = $Screen/World/Objects
@onready var _conversation: Conversation = $Screen/World/Conversation
@onready var _viewing: Camera3D = $Screen/World/Viewing


func _ready() -> void:
	# The clock still goes, but it does not tick today.
	_room_sounds.missing = ["Clock"]
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	_begin_after_show(_entrances.get_node(Passage.entrance if Passage.entrance != "" else "Street"))
	_ui.idle_hint = ""
	for thing: String in ["Palych", "Operator", "Lera", "Phone", "CrewPhoto"]:
		(_objects.get_node(thing) as Remark).text_file = REMARKS
	_corner.second_is_on = false
	_show_day()
	if not Story.known.has(ASKED):
		_think.call_deferred("arrive")


## Everything that depends on what has happened.
func _show_day() -> void:
	var asked := Story.known.has(ASKED)
	var ready_to_record := Story.known.has(TALKED_AFTER)
	var recorded := Story.known.has(RECORDED)
	_corner.second_is_on = Story.known.has(SAW_TAPES) and not ready_to_record
	_key("Palych", "palych_after" if recorded else "palych_ready" if ready_to_record else "palych_wait" if asked else "palych")
	_key("Operator", "operator_after" if recorded else "operator_ready" if ready_to_record else "operator")
	_key("Lera", "lera_after" if recorded else "lera")
	_enable("OldTape", _corner.second_is_on)
	_enable("Chair", not recorded)
	(_objects.get_node("Chair") as Interactable).prompt = "Сесть за стол и начать запись" if ready_to_record else "Сесть за стол"
	_enable("Exit", recorded)
	_enable("ExitEarly", not recorded)


func _on_editor_used() -> void:
	if Story.known.has(RECORDED):
		_talk("weekend")
	elif Story.known.has(TALKED_AFTER):
		_talk("busy")
	elif Story.known.has(REMEMBERED):
		_talk("free_monitor")
	elif Story.known.has(SAW_TAPES):
		_talk("right_monitor")
	elif Story.known.has(ASKED):
		_talk("look_there")
	else:
		_talk("yesterday")


func _on_cassettes_used() -> void:
	if Story.known.has(ASKED) and not Story.known.has(SAW_TAPES):
		_talk("tapes")
	else:
		_think("cassettes")


func _talk(part: String) -> void:
	_music.stay_under_speech(1.0)
	_conversation.play(part)


func _on_conversation_finished(part: String) -> void:
	_music.come_forward()
	match part:
		"yesterday":
			_happened(ASKED)
		"tapes":
			_happened(SAW_TAPES)
		"free_monitor":
			_happened(TALKED_AFTER)


func _happened(what: String) -> void:
	Story.known[what] = true
	Story.arrive(scene_file_path, "Editing")
	_show_day()


## A sheet lies between the pages of the journal: after the journal comes the sheet, and the other way round.
func _offer_journal_sheet(offer: bool) -> void:
	_enable("JournalSheet", offer)
	_enable("Journal", not offer)


## The eyes go nearer and nearer, until there is only the picture.
func _on_old_tape_used() -> void:
	_player.can_move = false
	_ui.hide()
	_music.leave(1.2)
	var eyes := _player.get_viewport().get_camera_3d()
	var to := _viewing.global_transform
	var angle := _viewing.fov
	_viewing.global_transform = eyes.global_transform
	_viewing.fov = eyes.fov
	_viewing.make_current()
	var tween := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_viewing, "global_transform", to, 0.9)
	tween.parallel().tween_property(_viewing, "fov", angle, 0.9)
	tween.tween_interval(0.6)
	tween.tween_property(_viewing, "fov", INTO_SCREEN, LEAN_TIME)
	tween.parallel().tween_callback(_broadcast_ui.fade.bind(true, 0.7)).set_delay(LEAN_TIME - 0.7)
	await tween.finished
	Passage.go(get_tree(), MEMORY, "")


func _on_chair_used() -> void:
	if not Story.known.has(TALKED_AFTER):
		_think("chair_early")
		return
	_player.can_move = false
	_ui.hide()
	_music.leave(0.8)
	await _ui_fade(true)
	_menu.can_skip = true
	_player.sit(_seat)
	_enable("Chair", false)
	_room_sounds.end()
	_on_air.start()
	_broadcast_ui.fade(false, 1.0)
	_broadcast_ui.warm_up()
	_broadcast.play()


func _on_broadcast_finished(_said: Array[String]) -> void:
	_menu.can_skip = false
	_room_sounds.begin()
	_happened(RECORDED)
	Story.arrive(scene_file_path, "Desk")
	_player.can_move = true
	_player.look_through_own_eyes()
	_music.end_show()
	_music.come_forward()
	_ui.idle_hint = "Встать из-за стола"
	_ui.show()
	_ui.show_prompt(null)


func _on_pause_menu_skip_requested() -> void:
	Story.known[RECORDED] = true
	Passage.go(get_tree(), scene_file_path, "Desk")


func _ui_fade(to_black: bool) -> void:
	_broadcast_ui.fade(to_black, 0.6)
	await get_tree().create_timer(0.65, false).timeout


func _think(key: String) -> void:
	var thoughts: Remark = _objects.get_node("Thoughts")
	thoughts.key = key
	thoughts.interact()


func _key(thing: String, key: String) -> void:
	(_objects.get_node(thing) as Remark).key = key


func _enable(thing: String, yes: bool) -> void:
	_objects.get_node(thing + "/Reach").set_deferred("disabled", not yes)
