class_name TapeTracking
extends CloseLook
## An old cassette in the right monitor: the picture is under noise until the knob is in the right place.
## The tape is worn and slips away, so the knob has to be found again. In the end the picture stays.

## The tape has slipped for the first or for the second time.
signal slipped(times: int)
## Nothing is left between him and the picture.
signal cleared

## The places of the knob, one after another.
const PLACES := [-0.45, 0.5, 0.05]
const START := 0.95
const KEY_SPEED := 0.55
const MOUSE_SPEED := 0.0018
const CLEAR := 0.07
const LOST := 0.8
## How long the picture stays before the tape slips.
const HOLDS := 0.9
const SLIP_TIME := 0.8

@export var corner: EditingCorner

var _knob := START
var _place: float = PLACES[0]
var _step := 0
var _clear_for := 0.0
var _is_done := false
var _last_click := START

@onready var eyes: Camera3D = $Camera


func _input(event: InputEvent) -> void:
	super(event)
	if is_open and event is InputEventMouseMotion:
		get_viewport().set_input_as_handled()
		_turn(event.screen_relative.x * MOUSE_SPEED)
	elif is_open and event.is_action_pressed("interact"):
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if not is_open or _is_done:
		return
	_turn(Input.get_axis("move_left", "move_right") * KEY_SPEED * delta)
	_show_noise()
	_clear_for = _clear_for + delta if absf(_knob - _place) < CLEAR else 0.0
	if _clear_for < HOLDS:
		return
	_clear_for = 0.0
	_step += 1
	if _step < PLACES.size():
		create_tween().tween_property(self, "_place", PLACES[_step], SLIP_TIME)
		slipped.emit(_step)
		return
	_is_done = true
	cleared.emit()


func open() -> void:
	super()
	_show_noise()


func _show_noise() -> void:
	corner.noise = smoothstep(CLEAR * 0.6, LOST, absf(_knob - _place))


func _turn(by: float) -> void:
	_knob = clampf(_knob + by, -1.0, 1.0)
	if absf(_knob - _last_click) > 0.12:
		_last_click = _knob
		$Knob.pitch_scale = randf_range(1.05, 1.15)
		$Knob.play()
