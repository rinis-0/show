class_name BucketRequest
extends Node
## The leak in the ceiling: on Thursday the host sends a request about the bucket, on Friday it comes back
## with a question. The administration answers to every number, and the ceiling stays as it is.
## The real number of drops can be counted: it is in the sound of the bucket.

## The day when the request was sent, and what was in it.
const SENT := "bucket_sent"
const WHAT := "bucket_what"
const DROPS := "bucket_drops"
## The answer lies in the tray, and it has been answered.
const WAITS := "bucket_waits"
const ANSWERED := "bucket_answered"
## Drops in a minute. Whoever has counted may be wrong by one.
const REAL_DROPS := 22

@export var player: Player
@export var form: RequestForm
@export var objects: Node3D

var _thought := ""

@onready var _tray: Interactable = objects.get_node("RequestTray")


func begin() -> void:
	if Story.day == 2 and Story.known.get(SENT) == 1:
		Story.known[WAITS] = true
	_show_state()


func _show_state() -> void:
	var waits := Story.known.has(WAITS) and not Story.known.has(ANSWERED)
	_tray.get_node("Returned").visible = waits
	_tray.get_node("Mine").visible = Story.known.has(SENT) and not Story.known.has(WAITS)
	_tray.prompt = "Забрать ответ на заявку" if waits else "Осмотреть лоток" if Story.known.has(SENT) else "Написать заявку на ведро"


func _on_tray_used() -> void:
	if not Story.known.has(SENT):
		form.show_form("request")
	elif not Story.known.has(WAITS):
		_think("tray_full")
	elif not Story.known.has(ANSWERED):
		form.show_form("answer", {WHAT: Story.known[WHAT], DROPS: Story.known[DROPS], "verdict": _verdict(Story.known[DROPS])})
	else:
		_think("tray_empty")


func _verdict(drops: int) -> String:
	if drops == 0:
		return "Заявка без капель рассматривается дольше."
	if absi(drops - REAL_DROPS) <= 1:
		return "Совпадает с нашим подсчетом."
	if drops < REAL_DROPS:
		return "Ниже нормы. Потолок может работать лучше."
	return "Норма %d. Лишние капли оформите отдельно." % REAL_DROPS


func _on_form_signed(values: Array) -> void:
	if Story.known.has(SENT):
		Story.known[ANSWERED] = true
		_thought = "bucket_answered"
	else:
		Story.known[SENT] = Story.day
		Story.known[WHAT] = values[0]
		Story.known[DROPS] = values[1]
		_thought = "bucket_sent"
	Story.save()
	_show_state()


func _on_form_closed() -> void:
	player.look_again()
	if _thought != "":
		_think(_thought)
	_thought = ""


func _think(key: String) -> void:
	var thoughts: Remark = objects.get_node("Thoughts")
	thoughts.key = key
	thoughts.interact()
