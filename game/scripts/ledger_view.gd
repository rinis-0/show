class_name LedgerView
extends ScaledLayer
## The journal of the cassettes: the player turns the number of the show and how many cassettes there are,
## stamps both and signs. The number has to be right. Nobody ever checks how many.
##
## Keys: W and S turn, E stamps, E held down signs. The mouse can do all of it too.

signal opened
signal closed
signal signed(pieces: int)

const NUMBERS := [843, 849]
const PIECES := [0, 9]
const START := 846
const TIME_TO_SIGN := 1.0
const NUMBER := 0
const HOW_MANY := 1
const NAME := 2
const NOT_THAT := "Не тот номер. Сегодня восемьсот сорок седьмой."
const KEYS := {
	NUMBER: "[W] [S] номер выпуска      [E] поставить      [Esc] закрыть",
	HOW_MANY: "[W] [S] сколько кассет      [E] поставить      [Esc] закрыть",
	NAME: "[E] держать: расписаться      [Esc] закрыть",
}

## The number of the show that is handed over.
@export var right_number := 847

var _field := NUMBER
var _values := [START, 1]
var _signature := 0.0
var _holds := false
var _done := false

@onready var _feel: SoftPress = $SoftPress
@onready var _view: Control = $View
@onready var _page: Control = $View/Center/Page
@onready var _hint: Label = $View/Hint
@onready var _wheels: Array[Control] = [%Number, %Pieces]
@onready var _sign: Button = %Sign
@onready var _ink: Line2D = %Ink
@onready var _stroke: PackedVector2Array = _ink.points


func _ready() -> void:
	super()
	_view.hide()
	for i in _wheels.size():
		var up: Button = _wheels[i].get_node("Up")
		var down: Button = _wheels[i].get_node("Down")
		var stamp: Button = _wheels[i].get_node("Value")
		for button: Button in [up, down, stamp]:
			_feel.wire(button)
		up.pressed.connect(_turn.bind(1, i))
		down.pressed.connect(_turn.bind(-1, i))
		stamp.pressed.connect(_stamp.bind(i))
	_feel.wire(_sign)
	_sign.button_down.connect(func() -> void: _holds = _field == NAME)
	_sign.button_up.connect(func() -> void: _holds = false)


func open() -> void:
	_field = NUMBER
	_values = [START, 1]
	_signature = 0.0
	_holds = false
	_done = false
	_show()
	_view.show()
	_feel.rustle()
	_feel.pop(_page)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	opened.emit()


func _input(event: InputEvent) -> void:
	if not _view.visible or event is InputEventMouse:
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed("ui_cancel"):
		_close()
	elif _done:
		return
	elif event.is_action_pressed("move_forward", true):
		_turn(1, _field)
	elif event.is_action_pressed("move_back", true):
		_turn(-1, _field)
	elif event.is_action_pressed("interact"):
		if _field == NAME:
			_holds = true
		else:
			_stamp(_field)
	elif event.is_action_released("interact"):
		_holds = false


func _process(delta: float) -> void:
	if not _view.visible or _done or _field != NAME:
		return
	var pen: AudioStreamPlayer = $Pen
	if _holds and not pen.playing:
		pen.play(_signature)
	elif not _holds and pen.playing:
		pen.stop()
	if not _holds:
		return
	_signature = minf(_signature + delta / TIME_TO_SIGN, 1.0)
	_draw_ink()
	if _signature >= 1.0:
		_finish()


func _turn(by: int, field: int) -> void:
	if field != _field or field == NAME:
		return
	var limits: Array = NUMBERS if field == NUMBER else PIECES
	_values[field] = wrapi(_values[field] + by, limits[0], limits[1] + 1)
	$Knob.pitch_scale = randf_range(0.95, 1.05)
	$Knob.play()
	_show()
	_feel.pop(_wheels[field].get_node("Value"))


func _stamp(field: int) -> void:
	if field != _field or _done:
		return
	_feel.stamp()
	_feel.pop(_wheels[field])
	if field == NUMBER and _values[NUMBER] != right_number:
		_hint.text = NOT_THAT
		return
	_field += 1
	_show()


func _show() -> void:
	for i in _wheels.size():
		var value: Button = _wheels[i].get_node("Value")
		value.text = str(_values[i])
		value.disabled = _field != i
		_wheels[i].get_node("Up").modulate.a = 1.0 if _field == i else 0.0
		_wheels[i].get_node("Down").modulate.a = 1.0 if _field == i else 0.0
	_sign.disabled = _field != NAME
	_hint.text = KEYS[_field]
	_hint.show()
	%Accepted.hide()
	_draw_ink()


## The part of the signature that is written already.
func _draw_ink() -> void:
	_sign.text = "здесь" if _signature == 0.0 else ""
	_ink.points = _stroke.slice(0, roundi(_signature * _stroke.size()))


func _finish() -> void:
	_done = true
	_holds = false
	await get_tree().create_timer(0.35).timeout
	_hint.hide()
	%Accepted.show()
	_feel.stamp()
	_feel.pop(%Accepted)
	signed.emit(_values[HOW_MANY])
	await get_tree().create_timer(0.9).timeout
	_close()


func _close() -> void:
	if not _view.visible:
		return
	$Pen.stop()
	_feel.rustle()
	_view.hide()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit()
