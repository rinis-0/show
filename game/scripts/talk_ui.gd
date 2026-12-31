class_name TalkUI
extends ScaledLayer
## The answers in a talk. The same cards and cursor as on air, but nobody hurries the player.

signal _chosen(index: int)

const START := Vector2(576, 400)
## Cursor speed for the movement keys, in pixels per second.
const KEY_SPEED := 480.0

var _choosing := false
var _hovered := -1

@onready var _view: Control = $View
@onready var _cursor: Control = $View/Cursor
@onready var _answers: AnswerCards = $View/Answers
@onready var _cards: Array[Node] = _answers.get_children()


func _ready() -> void:
	super()
	_view.resized.connect(_fit_cards)
	_fit_cards()
	hide()


func _fit_cards() -> void:
	# Leave room for both margins and the two gaps on 4:3 screens.
	for card: Control in _cards:
		card.custom_minimum_size.x = minf(350.0, floorf((_view.size.x - 88.0) / 3.0))


## Waits for the player and returns the number of the answer. There is room for three.
func choose(answers: Array[String]) -> int:
	for i in _cards.size():
		_cards[i].visible = i < answers.size()
		if _cards[i].visible:
			_cards[i].get_node("Line").text = answers[i]
	_cursor.position = Vector2(_view.size.x / 2.0, START.y)
	_cursor.show()
	show()
	_answers.appear()
	# The cards get their places one frame later.
	await get_tree().process_frame
	_move_cursor(Vector2.ZERO)
	_choosing = true
	return await _chosen


func _process(delta: float) -> void:
	if not _listens():
		return
	var move := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if move != Vector2.ZERO:
		_move_cursor(move * KEY_SPEED * delta)


func _input(event: InputEvent) -> void:
	if not _listens():
		return
	if event is InputEventMouseMotion:
		_move_cursor(event.screen_relative / scale * Settings.mouse)
	elif event.is_action_pressed("interact") or (event is InputEventMouseButton
			and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		get_viewport().set_input_as_handled()
		if _hovered >= 0:
			_choosing = false
			_cursor.hide()
			_answers.leave(_hovered, hide)
			_chosen.emit(_hovered)


## Not while the mouse is free, for example after Esc.
func _listens() -> bool:
	return _choosing and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED


func _move_cursor(by: Vector2) -> void:
	_cursor.position = (_cursor.position + by).clamp(Vector2.ZERO, _view.size)
	_hovered = _answers.point_at(_cursor.position)
