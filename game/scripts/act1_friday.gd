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
const OLD_TITLE := "Новостное рагу\n№ 127"

## The old cassette is in the monitor, but he has not seen it yet.
var _tape_is_in := false

@onready var _corner: EditingCorner = $Screen/World/EditingCorner
@onready var _objects: Node3D = $Screen/World/Objects
@onready var _conversation: Conversation = $Screen/World/Conversation
@onready var _shelf: TapeShelf = $Screen/World/TapeShelf
@onready var _tracking: TapeTracking = $Screen/World/TapeTracking


func _ready() -> void:
	# The clock still goes, but it does not tick today.
	_room_sounds.missing = ["Clock"]
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	_begin_after_show(_entrances.get_node(Passage.entrance if Passage.entrance != "" else "Street"))
	_ui.idle_hint = ""
	for thing: String in ["Palych", "Operator", "Lera", "Phone", "CrewPhoto", "CourierBox"]:
		(_objects.get_node(thing) as Remark).text_file = REMARKS
	_corner.second_is_on = false
	Story.known["came_to_work"] = true
	($BucketRequest as BucketRequest).begin()
	# He still has the cassette in his hand.
	if Story.known.has(SAW_TAPES) and not Story.known.has(REMEMBERED):
		_player.hand.take(OLD_TITLE, true, true)
	_shift = SHIFT.new()
	$Screen/World.add_child(_shift)
	_shift.friday(_ui)
	_show_day()
	if not Story.known.has(ASKED):
		_think.call_deferred("arrive")


## Everything that depends on what has happened.
func _show_day() -> void:
	var asked := Story.known.has(ASKED)
	var ready_to_record := Story.known.has(TALKED_AFTER)
	var recorded := Story.known.has(RECORDED)
	var saw_tapes := Story.known.has(SAW_TAPES)
	var remembered := Story.known.has(REMEMBERED)
	_corner.second_is_on = (remembered or _tape_is_in) and not ready_to_record
	_key("Palych", "palych_after" if recorded else "palych_ready" if ready_to_record else "palych_wait" if asked else "palych")
	_key("Operator", "operator_after" if recorded else "operator_ready" if ready_to_record else "operator")
	_key("Lera", "lera_after" if recorded else "lera")
	_enable("OldTape", saw_tapes and not ready_to_record)
	(_objects.get_node("OldTape") as Interactable).prompt = "Включить кассету № 127" if remembered or _tape_is_in else "Вставить кассету № 127"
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
		_shelf.open()
	else:
		_think("cassettes")


func _talk(part: String) -> void:
	if part in ["busy", "weekend", "look_there", "right_monitor"]:
		_corner.answer()
		_think(part)
		return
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


## Any other cassette goes back to its place.
func _on_tape_chosen(number: int) -> void:
	if number != TapeShelf.OLD:
		_think("tape_other")
		return
	_player.hand.take(OLD_TITLE, true)
	await _shelf.close()
	_talk("tapes")


## First the cassette goes into the slot, then the knob of the monitor has to be found.
func _on_old_tape_used() -> void:
	if _player.hand.is_busy:
		_player.can_move = false
		($Screen/World/OldTapeSlot/In as AudioStreamPlayer3D).play()
		await _player.hand.put_into($Screen/World/OldTapeSlot)
		_tape_is_in = true
		_corner.second_is_on = true
		_show_day()
		_think("tape_noise")
	_music.stay_under_speech(1.0)
	_tracking.open()


func _on_tape_slipped(times: int) -> void:
	_think("tape_slip_%d" % times)


## The eyes go nearer and nearer, until there is only the picture.
func _on_tape_cleared() -> void:
	_tracking.is_open = false
	_ui.hide()
	_music.leave(1.2)
	var tween := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_interval(1.4)
	tween.tween_property(_tracking.eyes, "fov", INTO_SCREEN, LEAN_TIME)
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


func _on_broadcast_finished(said: Array[String]) -> void:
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
	_shift.weekend(said.back() if not said.is_empty() else "read")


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
