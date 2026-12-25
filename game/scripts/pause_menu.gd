class_name PauseMenu
extends ScaledLayer
## Pause with the volume settings. Esc opens and closes it. The volume is kept between runs.

## For testing: go on as if everything has been said.
signal skip_requested

## The menu comes and goes softly, but it works from the first moment.
const FADE := 0.1
## How dark the game is behind the menu, and while the look of the place is being tested.
const SHADE := 0.55
const SHADE_TEST := 0.0
const SETTINGS_FILE := "user://settings.cfg"

## There is something to skip.
@export var can_skip := false:
	set(value):
		can_skip = value
		if is_node_ready():
			_skip.visible = value

var _fading: Tween
var _is_open := false

@onready var _feel: SoftPress = $SoftPress
@onready var _view: Control = $View
@onready var _shade: ColorRect = $View/Shade
@onready var _stress: HSlider = $View/Center/Panel/Content/Stress/Slider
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
		slider.value_changed.connect(_feel.tick.unbind(1))
	_set_up_stress()
	for button: Button in [_resume, _skip, $View/Center/Panel/Content/Quit]:
		_feel.wire(button)
	_skip.visible = can_skip
	_skip.pressed.connect(_on_skip_pressed)
	_resume.pressed.connect(_close)
	$View/Center/Panel/Content/Quit.pressed.connect(_quit)


func _input(event: InputEvent) -> void:
	if _is_open and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_close()


# Only when nobody else needs Esc, for example to skip the opening or to put a sheet away.
func _unhandled_input(event: InputEvent) -> void:
	if not _is_open and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_open()


func _open() -> void:
	_is_open = true
	_shade.color.a = SHADE
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_fade(1.0)
	_feel.pop($View/Center/Panel)
	_resume.grab_focus()


func _close() -> void:
	_save()
	_is_open = false
	_fade(0.0)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	get_tree().paused = false


func _fade(alpha: float) -> void:
	if _fading:
		_fading.kill()
	if not _view.visible:
		_view.modulate.a = 0.0
	_view.show()
	_fading = create_tween()
	_fading.tween_property(_view, "modulate:a", alpha, FADE)
	if alpha == 0.0:
		_fading.tween_callback(_view.hide)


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


## Only while the game is being made: the player must never see the stress as a number.
func _set_up_stress() -> void:
	_stress.get_parent().visible = OS.is_debug_build()
	_stress.value = Gloom.stress
	_show_stress(_stress.value)
	_stress.value_changed.connect(_on_stress_changed)


func _on_stress_changed(value: float) -> void:
	Gloom.stress = roundi(value)
	_show_stress(value)
	_feel.tick()
	# The place has to be seen while it changes.
	create_tween().tween_property(_shade, "color:a", SHADE_TEST, 0.2)


func _show_stress(value: float) -> void:
	_stress.get_parent().get_node("Value").text = "%d из %d" % [roundi(value), Gloom.WORST]


func _save() -> void:
	var settings := ConfigFile.new()
	for bus: String in _sliders:
		settings.set_value("volume", bus, _sliders[bus].value)
	settings.save(SETTINGS_FILE)
