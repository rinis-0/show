class_name PaperForm
extends ScaledLayer
## A paper the player fills in: fields with values to turn, a stamp for each of them, and a signature.
## The scripts that extend this one say which fields there are and what is in them.
##
## Keys: W and S or A and D turn, E stamps, E held down signs. The mouse can do all of it too.
## A field is {"values": [...], "start": index, "hint": "..."}. With "right" only that value can be
## stamped, and "wrong" is what the player reads instead of the keys.

signal opened
signal closed
signal signed(values: Array)

const TIME_TO_SIGN := 1.0
const SIGN_HINT := "[E] держать: расписаться      [Esc] закрыть"

var _fields: Array = []
var _wheels: Array[Node] = []
## The field the player is at. After the last one comes the signature.
var _field := 0
var _values := []
var _signature := 0.0
var _holds := false
var _done := false

@onready var _feel: SoftPress = $SoftPress
@onready var _view: Control = $View
@onready var _page: Control = $View/Center/Page
@onready var _hint: Label = $View/Hint
@onready var _sign: Button = %Sign
@onready var _ink: Line2D = %Ink
@onready var _stroke: PackedVector2Array = _ink.points


func _ready() -> void:
	super()
	_view.hide()
	_feel.wire(_sign)
	_sign.button_down.connect(func() -> void: _holds = _is_at_name())
	_sign.button_up.connect(func() -> void: _holds = false)


## A wheel has the children Up, Down and Value.
func _add_wheel(wheel: Node) -> void:
	var at := _wheels.size()
	_wheels.append(wheel)
	for part: String in ["Up", "Down", "Value"]:
		_feel.wire(wheel.get_node(part))
	wheel.get_node("Up").pressed.connect(_turn.bind(1, at))
	wheel.get_node("Down").pressed.connect(_turn.bind(-1, at))
	wheel.get_node("Value").pressed.connect(_stamp.bind(at))


func open() -> void:
	_field = 0
	_values = _fields.map(func(field: Dictionary) -> Variant: return field["values"][field["start"]])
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
	elif event.is_action_pressed("move_forward", true) or event.is_action_pressed("move_right", true):
		_turn(1, _field)
	elif event.is_action_pressed("move_back", true) or event.is_action_pressed("move_left", true):
		_turn(-1, _field)
	elif event.is_action_pressed("interact"):
		if _is_at_name():
			_holds = true
		else:
			_stamp(_field)
	elif event.is_action_released("interact"):
		_holds = false


func _process(delta: float) -> void:
	if not _view.visible or _done or not _is_at_name():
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


func _is_at_name() -> bool:
	return _field == _fields.size()


func _turn(by: int, field: int) -> void:
	if field != _field or _is_at_name():
		return
	var all: Array = _fields[field]["values"]
	_values[field] = all[posmod(all.find(_values[field]) + by, all.size())]
	$Knob.pitch_scale = randf_range(0.95, 1.05)
	$Knob.play()
	_show()
	_feel.pop(_wheels[field].get_node("Value"))


func _stamp(field: int) -> void:
	if field != _field or _done:
		return
	_feel.stamp()
	_feel.pop(_wheels[field])
	if _values[field] != _fields[field].get("right", _values[field]):
		_hint.text = _fields[field]["wrong"]
		return
	_field += 1
	_show()


func _show() -> void:
	for i in _fields.size():
		var value: Button = _wheels[i].get_node("Value")
		value.text = str(_values[i])
		value.disabled = _field != i
		_wheels[i].get_node("Up").modulate.a = 1.0 if _field == i else 0.0
		_wheels[i].get_node("Down").modulate.a = 1.0 if _field == i else 0.0
	_sign.disabled = not _is_at_name()
	_hint.text = SIGN_HINT if _is_at_name() else _fields[_field]["hint"]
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
	signed.emit(_values)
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
