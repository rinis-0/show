class_name TvMenu
extends Control
## The menu as a card of the channel: a title, a note, rows that can be chosen, and the settings.
## It lives inside of a TV picture, see tv_card.gdshader. What is set up here is kept in Settings.

## The player has chosen a row, by the name given to `show_rows`.
signal chosen(row: String)
## The test slider has been moved.
signal stress_tested

const WORDS := "res://dialogue/menu.json"
const ROW_HEIGHT := 46.0
const NOTE_SIZE := 21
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
@onready var _list_top := _list.position.y
@onready var _settings: VBoxContainer = $Card/Settings
@onready var _stress: HSlider = $Card/Settings/Stress/Slider
@onready var _mouse: HSlider = $Card/Settings/Mouse/Slider
@onready var _letters: HSlider = $Card/Settings/Letters/Slider
@onready var _window: Button = $Card/Settings/Window/Switch
## Audio bus: its slider.
@onready var _sliders := {
	"Music": $Card/Settings/Music/Slider,
	"Master": $Card/Settings/Master/Slider,
}


func _ready() -> void:
	Settings.recall()
	for bus: String in _sliders:
		var slider: HSlider = _sliders[bus]
		slider.value = Settings.volume[bus]
		slider.value_changed.connect(func(value: float) -> void: Settings.set_volume(bus, value))
		slider.value_changed.connect(_feel.tick.unbind(1))
	_mouse.value = Settings.mouse
	_mouse.value_changed.connect(func(value: float) -> void: Settings.mouse = value)
	_mouse.value_changed.connect(_feel.tick.unbind(1))
	_letters.value = Settings.TEXT_SIZES.find(Settings.text_size) + 1
	_letters.value_changed.connect(_on_letters_changed)
	var motion: HSlider = $Card/Settings/Motion/Slider
	motion.value = Settings.prompter_motion
	motion.value_changed.connect(func(value: float) -> void: Settings.prompter_motion = value)
	motion.value_changed.connect(_feel.tick.unbind(1))
	_feel.wire(_window)
	_window.pressed.connect(_on_window_pressed)
	# Only while the game is being made: the player must never see the stress as a number.
	$Card/Settings/Stress.visible = OS.is_debug_build() and OS.get_cmdline_user_args().has("--test-stress")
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
	_list.position.y = _list_top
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
	if not rows.is_empty():
		(_list.get_child(0) as Button).grab_focus()


## A page to read, with one button. Its name is "back".
func show_text(title: String, lines: Array) -> void:
	show_rows(title, [lines], [["back", "НАЗАД"]])
	_note.size.y = 0.0
	_list.position.y = maxf(_note.position.y + _note.get_combined_minimum_size().y + 14.0, _list_top)


## Esc inside of the settings only leaves the settings.
func step_back() -> bool:
	if not _settings.visible:
		return false
	_leave_settings()
	return true


func save() -> void:
	Settings.save()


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
	_show_window()
	(_sliders["Music"] as HSlider).grab_focus()


func _leave_settings() -> void:
	save()
	show_rows(_title, _notes, _rows)
	(_list.get_node("settings") as Button).grab_focus()


func _write() -> void:
	_note.add_theme_font_size_override("font_size", NOTE_SIZE)
	_heading.text = _title
	_note.text = "\n".join(PackedStringArray(_notes[mini(Gloom.stress, _notes.size()) - 1]))


## The letters are shown at once in the size they will have.
func _on_letters_changed(value: float) -> void:
	Settings.text_size = Settings.TEXT_SIZES[int(value) - 1]
	_feel.tick()
	_note.text = words["letters"]
	_note.add_theme_font_size_override("font_size", roundi(NOTE_SIZE * Settings.text_size))


func _on_window_pressed() -> void:
	Settings.set_full_screen(not Settings.is_full_screen())
	_show_window()


func _show_window() -> void:
	_window.text = "ДА" if Settings.is_full_screen() else "НЕТ"


func _on_stress_tested(value: float) -> void:
	Gloom.stress = roundi(value)
	_feel.tick()
	stress_tested.emit()
