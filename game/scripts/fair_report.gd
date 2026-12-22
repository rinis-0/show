class_name FairReport
extends Node3D
## The recorded report from the autumn fair. A small set far away from the studio with its own camera.

@export var ui: BroadcastUI

@onready var _camera: Camera3D = $Camera
@onready var _reporter: Reporter = $Reporter
@onready var _drift := _camera.rotation


func _ready() -> void:
	hide()
	_reporter.holding = Reporter.Thing.MIC
	_reporter.raise_hand(true, 0.01)
	_reporter.listener = _camera
	_reporter.set_process(false)
	set_process(false)


func play(lines: Array) -> void:
	show()
	_reporter.set_process(true)
	set_process(true)
	_camera.make_current()
	ui.show_caption("РЕПОРТАЖ С ЯРМАРКИ")
	await ui.wait(0.7)
	for line: String in lines:
		_reporter.talking = true
		ui.line_spoken.connect(func() -> void: _reporter.talking = false, CONNECT_ONE_SHOT)
		await ui.speak(line)
	ui.hide_line()
	await ui.wait(0.5)


func stop() -> void:
	hide()
	_reporter.set_process(false)
	set_process(false)


## The camera is on a shoulder.
func _process(_delta: float) -> void:
	var time := Time.get_ticks_msec() / 1000.0
	_camera.rotation = _drift + Vector3(sin(time * 1.1) * 0.006, sin(time * 0.8 + 1.0) * 0.008, sin(time * 0.6) * 0.005)
