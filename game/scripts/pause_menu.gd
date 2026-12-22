class_name PauseMenu
extends ScaledLayer
## Pause with the volume settings. Esc opens and closes it. The volume is kept between runs.

## For testing: go on as if everything has been said.
signal skip_requested

const SETTINGS_FILE := "user://settings.cfg"

## There is something to skip.
@export var can_skip := false:
	set(value):
		can_skip = value
		if is_node_ready():
			_skip.visible = value

@onready var _view: Control = $View
@onready var _skip: Button = $View/Center/Panel/Content/Skip
@onready var _resume: Button = $View/Center/Panel/Content/Resume
## Audio bus: its slider.
@onready var _sliders := {
	"Music": $View/Center/Panel/Content/Music/Slider,
	"Master": $View/Center/Panel/Content/Master/Slider,
}


func _ready() -> void:
	super()
	_view.hide()
	var settings := ConfigFile.new()
	settings.load(SETTINGS_FILE)
	for bus: String in _sliders:
		var slider: HSlider = _sliders[bus]
		slider.value = settings.get_value("volume", bus, slider.value)
		_set_volume(slider.value, bus)
		slider.value_changed.connect(_set_volume.bind(bus))
	_skip.visible = can_skip
	_skip.pressed.connect(_on_skip_pressed)
	_resume.pressed.connect(_close)
	$View/Center/Panel/Content/Quit.pressed.connect(_quit)


func _input(event: InputEvent) -> void:
	if _view.visible and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_close()


# Only when nobody else needs Esc, for example to skip the opening or to put a sheet away.
func _unhandled_input(event: InputEvent) -> void:
	if not _view.visible and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_open()


func _open() -> void:
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_view.show()
	_resume.grab_focus()


func _close() -> void:
	_save()
	_view.hide()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	get_tree().paused = false


func _on_skip_pressed() -> void:
	_close()
	skip_requested.emit()


func _quit() -> void:
	_save()
	get_tree().quit()


func _set_volume(value: float, bus: String) -> void:
	var index := AudioServer.get_bus_index(bus)
	AudioServer.set_bus_volume_db(index, linear_to_db(value))
	AudioServer.set_bus_mute(index, value <= 0.0)
	_sliders[bus].get_parent().get_node("Value").text = "%d%%" % roundi(value * 100)


func _save() -> void:
	var settings := ConfigFile.new()
	for bus: String in _sliders:
		settings.set_value("volume", bus, _sliders[bus].value)
	settings.save(SETTINGS_FILE)
