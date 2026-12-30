class_name Settings
extends RefCounted
## What the player has set up. It is kept between the runs and is the same in every place.

const FILE := "user://settings.cfg"
## The sizes of the subtitles to choose from.
const TEXT_SIZES: Array[float] = [1.0, 1.15, 1.3]
## A subtitle that is wider than this goes on in the next line, in pixels at the base size of a layer.
const LINE_WIDTH := 1000.0

## Audio bus: its volume, from 0 to 1.
static var volume := {"Music": 0.7, "Master": 1.0}
## How fast the eyes and the cursor follow the mouse. 1 is as it was made.
static var mouse := 1.0
static var text_size := 1.0
static var prompter_motion := 1.0

static var _recalled := false


## Once in every run. The window stays as it was started, unless the player has chosen.
static func recall() -> void:
	if _recalled:
		return
	_recalled = true
	var saved := ConfigFile.new()
	saved.load(FILE)
	for bus: String in volume:
		set_volume(bus, saved.get_value("volume", bus, volume[bus]))
	mouse = saved.get_value("view", "mouse", mouse)
	text_size = saved.get_value("view", "text_size", text_size)
	prompter_motion = saved.get_value("view", "prompter_motion", 1.0)
	if saved.has_section_key("view", "full_screen"):
		set_full_screen(saved.get_value("view", "full_screen"))


static func save() -> void:
	var saved := ConfigFile.new()
	for bus: String in volume:
		saved.set_value("volume", bus, volume[bus])
	saved.set_value("view", "prompter_motion", prompter_motion)
	saved.set_value("view", "mouse", mouse)
	saved.set_value("view", "text_size", text_size)
	saved.set_value("view", "full_screen", is_full_screen())
	saved.save(FILE)


static func set_volume(bus: String, value: float) -> void:
	volume[bus] = value
	var index := AudioServer.get_bus_index(bus)
	AudioServer.set_bus_volume_db(index, linear_to_db(value))
	AudioServer.set_bus_mute(index, value <= 0.0)


static func is_full_screen() -> bool:
	return DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]


static func set_full_screen(on: bool) -> void:
	if on != is_full_screen():
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)


## A subtitle in the middle of the screen, in the size the player has chosen. A long one takes several lines.
static func fit_subtitle(label: Label, text: String, size: int) -> void:
	var letters := roundi(size * text_size)
	label.label_settings.font_size = letters
	var font := label.label_settings.font if label.label_settings.font else label.get_theme_font("font")
	var is_long := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, letters).x > LINE_WIDTH
	label.autowrap_mode = TextServer.AUTOWRAP_WORD if is_long else TextServer.AUTOWRAP_OFF
	label.offset_left = -LINE_WIDTH / 2.0 if is_long else 0.0
	label.offset_right = LINE_WIDTH / 2.0 if is_long else 0.0
	label.text = text
