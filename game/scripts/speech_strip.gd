extends Panel
## The whole sentence is measured before the first letter appears.
## Captions can stand alone, for example when the audience laughs.

const LEFT := 38.0
const RIGHT := 24.0
const PADDING := 12.0

var on_air := false
var _bottom := 50.0
var _text_size := 1.0

@onready var line: Label = $Line
@onready var caption: Label = $Caption


func _ready() -> void:
	get_parent().resized.connect(_layout)


func write(text: String) -> void:
	line.text = text
	line.visible = not text.is_empty()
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
			label.position = Vector2(LEFT, top)
			label.size = Vector2(width - LEFT - RIGHT, 0.0)
			label.size.y = label.get_minimum_size().y
			top += label.size.y
	size = Vector2(width, top + PADDING)
	position = Vector2(roundf((view.x - width) * 0.5), view.y - _bottom - size.y)
