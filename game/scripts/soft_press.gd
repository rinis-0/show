class_name SoftPress
extends Node
## The feel of everything that can be pressed: it answers in the same frame, gets a little smaller,
## comes back like a soft spring and clicks quietly. One such node in every interface.

## The spring: how hard it pulls and how soon it calms down.
const STIFFNESS := 560.0
const DAMPING := 27.0
const PRESSED := 0.965
## Under the cursor.
const LIFTED := 1.015
## Where a new thing grows from.
const SMALL := 0.94
const STEP := 1.0 / 240.0
## A tap of a key goes back on its own after this time.
const TAP := 0.07

## Control: its scale, the speed of the scale and where it goes.
var _springs := {}

@onready var _press: AudioStreamPlayer = $Press
@onready var _release: AudioStreamPlayer = $Release
@onready var _tick: AudioStreamPlayer = $Tick
@onready var _paper: AudioStreamPlayer = $Paper
@onready var _stamp: AudioStreamPlayer = $Stamp


func _process(delta: float) -> void:
	for control: Variant in _springs.keys():
		if not is_instance_valid(control):
			_springs.erase(control)
			continue
		var spring: Vector3 = _springs[control]
		var left := minf(delta, 0.1)
		while left > 0.0:
			var step := minf(left, STEP)
			spring.y += ((spring.z - spring.x) * STIFFNESS - spring.y * DAMPING) * step
			spring.x += spring.y * step
			left -= step
		if absf(spring.x - spring.z) < 0.0005 and absf(spring.y) < 0.01:
			spring = Vector3(spring.z, 0.0, spring.z)
		_show(control, spring)
		if spring == Vector3(1.0, 0.0, 1.0):
			_springs.erase(control)


## A real button: it works when it is released, and sliding off it cancels.
func wire(button: BaseButton) -> void:
	button.button_down.connect(down.bind(button))
	button.button_up.connect(up.bind(button))
	button.mouse_entered.connect(lift.bind(button, true))
	button.mouse_exited.connect(lift.bind(button, false))


func down(control: Control) -> void:
	var spring := _spring_of(control)
	# Half of the way at once: the hand does not wait.
	_show(control, Vector3(lerpf(spring.x, PRESSED, 0.5), 0.0, PRESSED))
	_play(_press)


func up(control: Control) -> void:
	_aim(control, 1.0)
	_play(_release)


## For a key: down and up again.
func tap(control: Control) -> void:
	down(control)
	await get_tree().create_timer(TAP).timeout
	if is_instance_valid(control):
		up(control)


func lift(control: Control, on: bool) -> void:
	_aim(control, LIFTED if on else 1.0)


## Something new comes to the screen.
func pop(control: Control) -> void:
	_show(control, Vector3(SMALL, 0.0, 1.0))


func tick() -> void:
	_play(_tick)


## A sheet is taken or put away.
func rustle() -> void:
	_play(_paper)


func stamp() -> void:
	_play(_stamp)


func _aim(control: Control, target: float) -> void:
	var spring := _spring_of(control)
	if spring.z != target:
		_springs[control] = Vector3(spring.x, spring.y, target)


func _spring_of(control: Control) -> Vector3:
	return _springs.get(control, Vector3(1.0, 0.0, 1.0))


func _show(control: Control, spring: Vector3) -> void:
	_springs[control] = spring
	control.pivot_offset = control.size / 2.0
	control.scale = Vector2.ONE * spring.x


## A little different every time, like a real thing.
func _play(player: AudioStreamPlayer) -> void:
	player.pitch_scale = randf_range(0.96, 1.04)
	player.play()
