class_name PrompterUI
extends ScaledLayer
## The teleprompter and the answers of the host. The text moves up while the player
## chooses. When it is gone, the host says whatever the cursor is on.
##
## The stress of the host is never shown. It only spoils the cursor: at first a rare tiny
## jerk towards the outburst while the mouse lies still, easy to take for a bad mouse.
## Later in the game the jerks grow, come more often and turn into a steady pull.

signal _chosen(kind: String)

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
var _hovered := ""

@onready var _view: Control = $View
@onready var _screen: Control = $View/Prompter/Screen
@onready var _text: Label = $View/Prompter/Screen/Text
@onready var _time_left: ColorRect = $View/Prompter/TimeLeft
@onready var _answers: Control = $View/Answers
@onready var _cursor: Control = $View/Cursor
## Kind of the answer: its card.
@onready var _cards := {
	"read": $View/Answers/Read,
	"joke": $View/Answers/Joke,
	"snap": $View/Answers/Snap,
}


func _ready() -> void:
	super()
	hide()


func open() -> void:
	_text.text = ""
	_time_left.hide()
	_answers.hide()
	_cursor.hide()
	show()


func close() -> void:
	hide()


## The new line slides in from below.
func show_text(text: String) -> void:
	_text.text = text
	_text.size = Vector2(_screen.size.x, 0.0)
	_text.position.y = _screen.size.y
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT).tween_method(_slide, 0.0, 1.0, 0.5)


## The prompter gets stuck halfway between two lines.
func jam() -> void:
	create_tween().set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT).tween_property(
		_text, "position:y", _screen.size.y * 0.72, 0.9)


## Waits for the player and returns the kind of the answer. Answers without a text are not
## offered, except "read": reading the prompter is always possible.
## {"seconds": 9, "stress": 0.1, "joke": "...", "snap": "..."}
func choose(answers: Dictionary) -> String:
	for kind: String in _cards:
		_cards[kind].visible = kind == "read" or answers.has(kind)
		if answers.has(kind):
			_cards[kind].get_node("Content/Line").text = answers[kind]
	_seconds = answers.get("seconds", 10.0)
	_stress = answers.get("stress", 0.0) if answers.has("snap") else 0.0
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
	_time_left.scale.x = 1.0 - gone
	if gone >= 1.0:
		_choose(_hovered if _hovered != "" else "read")


func _input(event: InputEvent) -> void:
	if not _choosing or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	if event is InputEventMouseMotion:
		_idle = 0.0
		_move_cursor(event.screen_relative / scale)
	elif event.is_action_pressed("interact") or (event is InputEventMouseButton
			and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		get_viewport().set_input_as_handled()
		if _hovered != "":
			_choose(_hovered)


## What the stress does to the cursor.
func _disturb(delta: float, gone: float) -> void:
	var to_snap: Vector2 = _cards["snap"].get_global_rect().get_center() - _cursor.position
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


func _choose(kind: String) -> void:
	_choosing = false
	_answers.hide()
	_cursor.hide()
	_time_left.hide()
	_chosen.emit(kind)


func _move_cursor(by: Vector2) -> void:
	_cursor.position = (_cursor.position + by).clamp(Vector2.ZERO, _view.size)
	_hovered = ""
	for kind: String in _cards:
		var card: Control = _cards[kind]
		var active := card.visible and card.get_global_rect().has_point(_cursor.position)
		card.add_theme_stylebox_override("panel", card_style_active if active else card_style)
		card.modulate = Color.WHITE if active else DIM
		if active:
			_hovered = kind


func _slide(progress: float) -> void:
	if not _choosing:
		_text.position.y = lerpf(_screen.size.y, _resting_place(), progress)


func _resting_place() -> float:
	return (_screen.size.y - _text.size.y) / 2.0
