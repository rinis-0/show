extends Panel
## The whole sentence is measured before the first letter appears.
## Captions can stand alone, for example when the audience laughs.

const LEFT := 38.0
const RIGHT := 24.0
const PADDING := 12.0

const NAMES := {
	"Антон": "93cbff", "Лера": "ff99bd", "Витя": "82eed8", "Палыч": "ffc460",
	"Монтажер": "c1a6ff", "Монтажёр": "c1a6ff", "Нина": "ffad87", "Старик": "dbdc86",
	"Официантка": "aff099", "Рябинка": "ffcecb", "Юрист": "b3bddc", "Продюсер": "ed977b",
	"Техник": "77d8fb", "Завхоз": "e8c486", "Врач": "a9e3ce", "Секретарь": "d3acdf",
	"Сотрудник": "9bcfd3", "Соколов": "b8d096", "Голос": "d4d7e4", "Гость": "f4e3a8",
	"Голос Палыча": "ffc460", "Голос Нины": "ffad87", "Заказчик": "cab998",
}

var _name: Label
var _prefix := 0
var _glass: StyleBox
var _clear := StyleBoxEmpty.new()
var on_air := false:
	set(value):
		on_air = value
		if is_node_ready():
			_style()
var _bottom := 50.0
var _text_size := 1.0

@onready var line: Label = $Line
@onready var caption: Label = $Caption


func _ready() -> void:
	_glass = get_theme_stylebox("panel")
	# The second label shares the whole shaped line so the name can wrap with it.
	_name = line.duplicate()
	_name.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_name.name = "Speaker"
	add_child(_name)
	_style()
	get_parent().resized.connect(_layout)


func _style() -> void:
	add_theme_stylebox_override("panel", _glass if on_air else _clear)
	$Cue.visible = on_air
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if on_air else HORIZONTAL_ALIGNMENT_CENTER
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	line.add_theme_color_override("font_color", Color(1, 0.9, 0.76) if on_air else Color.WHITE)
	line.add_theme_color_override("font_outline_color", Color(0.03, 0.02, 0.02, 0.91))
	line.add_theme_constant_override("outline_size", 0 if on_air else 5)
	_speaker()
	_layout()


func _speaker() -> void:
	var who := line.text.get_slice(": ", 0)
	_name.visible = not on_air and line.visible and who != line.text and NAMES.has(who)
	if _name.visible:
		_name.text = line.text
		_prefix = who.length() + 1
		_name.add_theme_color_override("font_color", Color(NAMES[who]))
		reveal(line.visible_characters)


func reveal(count: int) -> void:
	line.visible_characters = count
	if _name.visible:
		_name.visible_characters = _prefix if count < 0 else mini(count, _prefix)


func write(text: String) -> void:
	line.text = text
	line.visible = not text.is_empty()
	_speaker()
	_refresh()


func set_caption(text: String) -> void:
	caption.text = text
	caption.visible = not text.is_empty()
	_refresh()


func set_hint(active: bool) -> void:
	_bottom = 50.0 if active else 14.0
	_layout()


func _refresh() -> void:
	visible = line.visible or caption.visible
	_layout()


func _process(_delta: float) -> void:
	if visible and _text_size != Settings.text_size:
		_layout()


func _layout() -> void:
	if not visible:
		return
	var view: Vector2 = get_parent().size
	var width := PrompterUI.panel_width(view.x)
	_text_size = Settings.text_size
	var letters := roundi((24 if on_air else 22) * _text_size)
	var small := roundi(17 * _text_size)
	line.add_theme_font_size_override("font_size", letters)
	caption.add_theme_font_size_override("font_size", small)
	if not on_air or not line.visible:
		var spoken := line.get_theme_font("font").get_string_size(line.text, HORIZONTAL_ALIGNMENT_LEFT, -1, letters)
		var sound := caption.get_theme_font("font").get_string_size(caption.text, HORIZONTAL_ALIGNMENT_LEFT, -1, small)
		width = minf(width, ceilf(maxf(spoken.x, sound.x)) + LEFT + RIGHT + 2.0)
	var top := PADDING
	for label: Label in [caption, line]:
		if label.visible:
			label.position = Vector2(LEFT if on_air else (LEFT + RIGHT) * 0.5, top)
			label.size = Vector2(width - LEFT - RIGHT, 0.0)
			label.size.y = label.get_minimum_size().y
			top += label.size.y
	if _name.visible:
		_name.add_theme_font_size_override("font_size", letters)
		_name.position = line.position
		_name.size = line.size
	size = Vector2(width, top + PADDING)
	position = Vector2(roundf((view.x - width) * 0.5), view.y - _bottom - size.y)
