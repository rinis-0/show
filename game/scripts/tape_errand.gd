class_name TapeErrand
extends Node
## Thursday after the show: Anton or the editor takes the tape from the recorder to the editing desk,
## then the journal, then the ready cassette into the box of the courier. In the evening it is not on.
## What is done is in Story, so the player can leave the game at any place and come back.

## What has happened, in this order.
const HAS_TAPE := "has_tape"
const GIVEN := "tape_to_editor"
const SIGNED := "signed_journal"
const HAS_READY := "has_ready_tape"
const SENT := "sent_847"
## How many cassettes the host has written down.
const PIECES := "pieces"
const RAW_TITLE := "Рабочая\n№ 847"
const READY_TITLE := "Новостное рагу\n№ 847\nТелесервис"

@export var player: Player
@export var ledger: LedgerView
@export var objects: Node3D

var _just_signed := false


func begin() -> void:
	if _is(HAS_TAPE) and not _is(GIVEN):
		player.hand.take(RAW_TITLE, false, true)
	elif _is(HAS_READY) and not _is(SENT):
		player.hand.take(READY_TITLE, false, true)
	_show_state()


## Everything that depends on how far the cassette has come.
func _show_state() -> void:
	var is_out := _is(HAS_TAPE)
	_enable("Tape", not is_out)
	objects.get_node("Tape/Screen").visible = not is_out
	_enable("Recorder", true)
	_say("Recorder", "tape_gone" if is_out else "tape_out", "Осмотреть" if is_out else "Достать кассету")
	var ask := "palych_tape"
	if _is(SENT):
		ask = "palych"
	elif _is(HAS_READY):
		ask = "palych_box"
	elif _is(GIVEN):
		ask = "palych_edit"
	elif is_out:
		ask = "palych_go"
	_say("Palych", ask)
	if not is_out:
		_say("Editor", "editor_waiting", "Поговорить с монтажером")
	elif _is(HAS_READY):
		_say("Editor", "editor", "Поговорить с монтажером")
	elif _is(SIGNED):
		_say("Editor", "editor_ready", "Поговорить с монтажером")
	elif _is(GIVEN):
		_say("Editor", "editor_journal", "Поговорить с монтажером")
	else:
		_say("Editor", "editor_take", "Отдать кассету монтажеру")
	_enable("Ledger", true)
	_enable("TakeTape", _is(SIGNED) and not _is(HAS_READY))
	_enable("NewTape", not _is(SIGNED))
	objects.get_node("NewTape").visible = not _is(HAS_READY)
	if _is(SENT):
		_say("CourierBox", "courier_box_after", "Осмотреть ящик курьера")
	elif _is(HAS_READY):
		_say("CourierBox", "courier_drop", "Опустить кассету в ящик")
	_enable("Exit", _is(SENT))
	_enable("ExitWait", not _is(SENT))


func _on_recorder_used(_said: String) -> void:
	if _is(HAS_TAPE):
		return
	(objects.get_node("Recorder/Out") as AudioStreamPlayer3D).play()
	player.hand.take(RAW_TITLE)
	_happened(HAS_TAPE)


## Save both flags together, including if Anton never touched the raw tape.
func collected_by_editor() -> void:
	if _is(GIVEN):
		return
	if _is(HAS_TAPE):
		player.hand.put_away()
	else:
		(objects.get_node("Recorder/Out") as AudioStreamPlayer3D).play()
		Story.known[HAS_TAPE] = true
	_happened(GIVEN)
	player.look_again()


func _on_editor_used(_said: String) -> void:
	if not _is(HAS_TAPE) or _is(GIVEN):
		return
	(objects.get_node("EditorSlot/In") as AudioStreamPlayer3D).play()
	player.hand.put_into(objects.get_node("EditorSlot"))
	_happened(GIVEN)


func _on_ledger_used() -> void:
	if _is(SIGNED):
		_think("ledger_signed")
	elif _is(GIVEN):
		ledger.open()
	else:
		_think("ledger_early")


func _on_ledger_signed(values: Array) -> void:
	Story.known[PIECES] = values[LedgerView.HOW_MANY]
	_just_signed = true
	_happened(SIGNED)


func _on_ledger_closed() -> void:
	if not _just_signed:
		return
	_just_signed = false
	var pieces: int = Story.known[PIECES]
	_think("signed_one" if pieces == 1 else "signed_none" if pieces == 0 else "signed_many")


func _on_ready_tape_taken() -> void:
	player.hand.take(READY_TITLE)
	_happened(HAS_READY)
	_think("take_to_courier")


func _on_courier_box_used(_said: String) -> void:
	if not _is(HAS_READY) or _is(SENT):
		return
	var box: Node3D = objects.get_node("CourierBox")
	_happened(SENT)
	await player.hand.put_into(box.get_node("Slot"))
	(box.get_node("Drop") as AudioStreamPlayer3D).play()


func _is(what: String) -> bool:
	return Story.known.has(what)


func _happened(what: String) -> void:
	Story.known[what] = true
	Story.save()
	_show_state()


func _think(key: String) -> void:
	var thoughts: Remark = objects.get_node("Thoughts")
	thoughts.key = key
	thoughts.interact()


func _say(thing: String, key: String, prompt := "") -> void:
	var remark: Remark = objects.get_node(thing)
	remark.key = key
	if prompt != "":
		remark.prompt = prompt


func _enable(thing: String, yes: bool) -> void:
	objects.get_node(thing + "/Reach").set_deferred("disabled", not yes)
