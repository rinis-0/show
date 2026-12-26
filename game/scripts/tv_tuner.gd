class_name TvTuner
extends CloseLook
## The TV set from near: the channel is changed on the set and the picture is caught with the antenna.
## Every channel has its own direction. The picture comes out of the snow slowly, there is no jump.

signal channel_changed(channel: int)
## The picture is clear and the player has had time to see what it is.
signal caught(channel: int)

const LIMIT := 55.0
## Degrees a second for the keys, degrees a pixel for the mouse.
const KEY_SPEED := 24.0
const MOUSE_SPEED := 0.07
## The picture is clear nearer than the first angle, there is only snow farther than the second one.
const CLEAR := 5.0
const LOST := 30.0
const TO_SEE := 0.9

## Channel: where the antenna has to look, in degrees.
@export var directions := {2: 24.0, 4: -14.0, 31: 41.0, 86: -36.0}
@export var tv: TvSet
@export var antenna: Node3D

@export var channel := 86
var _direction := 6.0
var _clear_for := 0.0
var _is_caught := false
## The click of the joint, once in a few degrees.
var _last_click := 0.0


func _input(event: InputEvent) -> void:
	super(event)
	if not is_open:
		return
	if event is InputEventMouseMotion:
		_turn(event.screen_relative.x * MOUSE_SPEED)
	elif event.is_action_pressed("move_left"):
		_change_channel(-1)
	elif event.is_action_pressed("move_right"):
		_change_channel(1)
	elif event.is_action_pressed("interact"):
		close()
	else:
		return
	get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if not is_open:
		return
	_turn(Input.get_axis("move_back", "move_forward") * KEY_SPEED * delta)
	var off := absf(_direction - directions[channel])
	_show_noise()
	_clear_for = _clear_for + delta if off < CLEAR else 0.0
	if off > CLEAR:
		_is_caught = false
	elif _clear_for > TO_SEE and not _is_caught:
		_is_caught = true
		caught.emit(channel)


func open() -> void:
	antenna.rotation_degrees.y = _direction
	_show_noise()
	super()


## There is something new to see on the same channel.
func look_anew() -> void:
	_is_caught = false
	_clear_for = 0.0


func _show_noise() -> void:
	tv.set_noise(smoothstep(CLEAR, LOST, absf(_direction - directions[channel])))


func _turn(by: float) -> void:
	_direction = clampf(_direction + by, -LIMIT, LIMIT)
	antenna.rotation_degrees.y = _direction
	if absf(_direction - _last_click) > 6.0:
		_last_click = _direction
		$Joint.pitch_scale = randf_range(0.8, 0.9)
		$Joint.play()


func _change_channel(by: int) -> void:
	var all := directions.keys()
	channel = all[posmod(all.find(channel) + by, all.size())]
	look_anew()
	_show_noise()
	channel_changed.emit(channel)
