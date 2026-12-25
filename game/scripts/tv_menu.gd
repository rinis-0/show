class_name TvMenu
extends Control
## The menu as a card of the channel: a title, a note, rows that can be chosen, and the settings.
## It lives inside of a TV picture, see tv_card.gdshader. The volume is kept between runs.

## The player has chosen a row, by the name given to `show_rows`.
signal chosen(row: String)
## The test slider has been moved.
signal stress_tested

const SETTINGS_FILE := "user://settings.cfg"
const WORDS := "res://dialogue/menu.json"
const ROW_HEIGHT := 46.0
## Seconds for the picture to get as bad as the host feels.
const CHANGE_TIME := 0.5

## What the picture is shown on.
@export var picture: CanvasItem

var words: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORDS))

var _rows: Array = []
var _title := ""
var _notes: Array = []
var _shown_stress := 1.0

@onready var _feel: SoftPress = $SoftPress
@onready var _heading: Label = $Card/Title
@onready var _note: Label = $Card/Note
@onready var _list: VBoxContainer = $Card/Rows
@onready var _settings: VBoxContainer = $Card/Settings
@onready var _stress: HSlider = $Card/Settings/Stress/Slider
## Audio bus: its slider.
@onready var _sliders := {
	"Music": $Card/Settings/Music/Slider,
	"Master": $Card/Settings/Master/Slider,
}


func _ready() -> void:
	var saved := ConfigFile.new()
	saved.load(SETTINGS_FILE)
	for bus: String in _sliders:
		var slider: HSlider = _sliders[bus]
		slider.value = saved.get_value("volume", bus, slider.value)
		_set_volume(slider.value, bus)
		slider.value_changed.connect(_set_volume.bind(bus))
		slider.value_changed.connect(_feel.tick.unbind(1))
	# Only while the game is being made: the player must never see the stress as a number.
	$Card/Settings/Stress.visible = OS.is_debug_build()
	_stress.value = Gloom.stress
	_stress.value_changed.connect(_on_stress_tested)
	_feel.wire($Card/Settings/Back)
	$Card/Settings/Back.pressed.connect(_leave_settings)
	_settings.hide()


func _process(delta: float) -> void:
	_shown_stress = move_toward(_shown_stress, Gloom.stress, delta / CHANGE_TIME)
	(picture.material as ShaderMaterial).set_shader_parameter("level", (_shown_stress - 1.0) / (Gloom.WORST - 1.0))


## Rows: [[name, text], ...]. Notes: for every level of stress its lines.
func show_rows(title: String, notes: Array, rows: Array) -> void:
	_title = title
	_notes = notes
	_rows = rows
	_settings.hide()
	_list.show()
	for old in _list.get_children():
		_list.remove_child(old)
		old.queue_free()
	for row: Array in rows:
		var button := Button.new()
		button.name = row[0]
		button.text = row[1]
		button.custom_minimum_size.y = ROW_HEIGHT
		_feel.wire(button)
		button.pressed.connect(_choose.bind(row[0]))
		_list.add_child(button)
	_write()
	(_list.get_child(0) as Button).grab_focus()


## Esc inside of the settings only leaves the settings.
func step_back() -> bool:
	if not _settings.visible:
		return false
	_leave_settings()
	return true


func save() -> void:
	var saved := ConfigFile.new()
	for bus: String in _sliders:
		saved.set_value("volume", bus, _sliders[bus].value)
	saved.save(SETTINGS_FILE)


func _choose(row: String) -> void:
	if row == "settings":
		_open_settings()
	else:
		chosen.emit(row)


func _open_settings() -> void:
	_list.hide()
	_settings.show()
	_stress.set_value_no_signal(Gloom.stress)
	_heading.text = words["settings"]
	_note.text = ""
	(_sliders["Music"] as HSlider).grab_focus()


func _leave_settings() -> void:
	save()
	show_rows(_title, _notes, _rows)
	(_list.get_node("settings") as Button).grab_focus()


func _write() -> void:
	_heading.text = _title
	_note.text = "\n".join(PackedStringArray(_notes[mini(Gloom.stress, _notes.size()) - 1]))


func _set_volume(value: float, bus: String) -> void:
	var index := AudioServer.get_bus_index(bus)
	AudioServer.set_bus_volume_db(index, linear_to_db(value))
	AudioServer.set_bus_mute(index, value <= 0.0)


func _on_stress_tested(value: float) -> void:
	Gloom.stress = roundi(value)
	_feel.tick()
	stress_tested.emit()
