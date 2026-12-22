class_name PrompterUI
extends ScaledLayer
## The teleprompter and the answers of the host. The text moves up while the player
## chooses. When the time is gone, the host says whatever the cursor is on.
##
## The stress of the host is never shown. It only spoils the cursor: at first a rare tiny
## jerk towards the outburst while the mouse lies still, easy to take for a bad mouse.
## Later in the game the jerks grow, come more often and turn into a steady pull.

## The number of the answer, or LATE.
signal _chosen(index: int)

## The time is over and there is nothing to say.
const LATE := -1
## Kinds of answers: the title of the card and its color.
const KINDS := {
	"read": ["ЗАЧИТАТЬ", Color(0.7, 0.82, 0.86)],
	"joke": ["СГЛАДИТЬ ШУТКОЙ", Color(0.92, 0.78, 0.45)],
	"snap": ["СОРВАТЬСЯ", Color(0.93, 0.45, 0.38)],
	"improvise": ["ПОШУТИТЬ", Color(0.92, 0.78, 0.45)],
	"news": ["ЭТО ЛОЖЬ", Color(0.7, 0.82, 0.86)],
}

const START := Vector2(576, 385)
## Cursor speed for the movement keys, in pixels per second.
const KEY_SPEED := 480.0
const DIM := Color(1, 1, 1, 0.86)

## The steady pull starts only above this stress.
const PULL_FROM := 0.35
## Speed of the pull at full stress, in pixels per second.
const PULL_SPEED := 280.0
## The cursor jumps back a moment after a jerk, but not all the way.
const JERK_TIME := 0.09
const JERK_RETURN := 0.6

@export var card_style: StyleBox
@export var card_style_active: StyleBox

var _choosing := false
var _time := 0.0
var _seconds := 1.0
## From 0 (calm) to 1 (cannot hold back any more).
var _stress := 0.0
## Seconds since the player last moved the cursor.
var _idle := 0.0
var _next_jerk := 0.0
var _jerk := Vector2.ZERO
var _hovered := LATE
## Kinds of the answers on the cards, in order.
var _kinds: Array[String] = []

@onready var _view: Control = $View
@onready var _screen: Control = $View/Prompter/Screen
@onready var _text: Label = $View/Prompter/Screen/Text
@onready var _time_left: TimeRing = $View/Prompter/TimeLeft
@onready var _answers: Control = $View/Answers
@onready var _cursor: Control = $View/Cursor
@onready var _cards: Array[Node] = _answers.get_children()


func _ready() -> void:
	super()
	hide()


func open() -> void:
	_text.text = ""
	_time_left.hide()
	_answers.hide()
	_cursor.hide()
	show()


## The new line slides in from below.
func show_text(text: String) -> void:
	_text.text = text
	_text.size = Vector2(_screen.size.x, 0.0)
	_text.position.y = _screen.size.y
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT).tween_method(_slide, 0.0, 1.0, 0.5)


## Waits for the player and returns the number of the answer. There is room for three.
## Without an answer the host reads the prompter, if that is offered.
## {"prompter": "...", "seconds": 9, "stress": 0.1, "answers": [{"kind": "joke", "text": "..."}]}
func choose(choice: Dictionary) -> int:
	open()
	show_text(choice["prompter"])
	var answers: Array = choice["answers"]
	_kinds.clear()
	for i in _cards.size():
		_cards[i].visible = i < answers.size()
		if i < answers.size():
			var kind: String = answers[i]["kind"]
			_kinds.append(kind)
			_cards[i].get_node("Content/Kind").text = KINDS[kind][0]
			_cards[i].get_node("Content/Kind").add_theme_color_override("font_color", KINDS[kind][1])
			_cards[i].get_node("Content/Line").text = answers[i]["text"]
	_seconds = choice.get("seconds", 10.0)
	_stress = choice.get("stress", 0.0) if _kinds.has("snap") else 0.0
	_idle = 0.0
	_jerk = Vector2.ZERO
	_plan_jerk()
	_time = 0.0
	_cursor.position = Vector2(_view.size.x / 2.0, START.y)
	_answers.show()
	_cursor.show()
	_time_left.show()
	# The cards get their places one frame later.
	await get_tree().process_frame
	_move_cursor(Vector2.ZERO)
	_choosing = true
	return await _chosen


func _process(delta: float) -> void:
	# The time stands still while the mouse is free, for example after Esc.
	if not _choosing or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	_time += delta
	var gone := _time / _seconds
	var move := Input.get_vector("move_left", "move_right", "move_forward", "move_back") * KEY_SPEED
	if move != Vector2.ZERO:
		_idle = 0.0
		_move_cursor(move * delta)
	if _stress > 0.0:
		_disturb(delta, gone)
	_text.position.y = lerpf(_resting_place(), -_text.size.y * 0.6, gone)
	_time_left.left = 1.0 - gone
	if gone >= 1.0:
		_choose(_hovered if _hovered != LATE else _kinds.find("read"))


func _input(event: InputEvent) -> void:
	if not _choosing or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	if event is InputEventMouseMotion:
		_idle = 0.0
		_move_cursor(event.screen_relative / scale)
	elif event.is_action_pressed("interact") or (event is InputEventMouseButton
			and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		get_viewport().set_input_as_handled()
		if _hovered != LATE:
			_choose(_hovered)


## What the stress does to the cursor.
func _disturb(delta: float, gone: float) -> void:
	var to_snap: Vector2 = _cards[_kinds.find("snap")].get_global_rect().get_center() - _cursor.position
	var pull := maxf(0.0, inverse_lerp(PULL_FROM, 1.0, _stress)) * PULL_SPEED
	if pull > 0.0:
		# The less time is left, the harder it is to hold back.
		_move_cursor(to_snap.limit_length(pull * (0.4 + gone) * delta))
	_idle += delta
	if _idle < lerpf(1.2, 0.0, _stress):
		# A hand on the mouse hides the jerks.
		_jerk = Vector2.ZERO
		return
	_next_jerk -= delta
	if _next_jerk > 0.0:
		return
	if _jerk == Vector2.ZERO:
		_jerk = to_snap.limit_length(lerpf(4.0, 34.0, _stress))
		_next_jerk = JERK_TIME
		_move_cursor(_jerk)
	else:
		_move_cursor(-_jerk * JERK_RETURN)
		_jerk = Vector2.ZERO
		_plan_jerk()


func _plan_jerk() -> void:
	_next_jerk = lerpf(1.7, 0.4, _stress) * randf_range(0.6, 1.4)


func _choose(index: int) -> void:
	_choosing = false
	hide()
	_chosen.emit(index)


func _move_cursor(by: Vector2) -> void:
	_cursor.position = (_cursor.position + by).clamp(Vector2.ZERO, _view.size)
	_hovered = LATE
	for i in _cards.size():
		var card: Control = _cards[i]
		var active := card.visible and card.get_global_rect().has_point(_cursor.position)
		card.add_theme_stylebox_override("panel", card_style_active if active else card_style)
		card.modulate = Color.WHITE if active else DIM
		if active:
			_hovered = i


func _slide(progress: float) -> void:
	if not _choosing:
		_text.position.y = lerpf(_screen.size.y, _resting_place(), progress)


func _resting_place() -> float:
	return (_screen.size.y - _text.size.y) / 2.0
