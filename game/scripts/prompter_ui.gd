class_name PrompterUI
extends ScaledLayer
## Captured mouse and directional controls share one vertical selector.
## Only the ink moves. The 44 px hit areas never animate.

signal _chosen(index: int)

const LATE := -1
const HEIGHT := 44.0
const PAPER := Color(1.0, 0.9, 0.76)
const DARK := Color(0.11, 0.08, 0.05)

@export var normal: StyleBox
@export var focus: StyleBox

var _choosing := false
var _time := 0.0
var _seconds := 1.0
var _hovered := 0
var _pointer := 0.0
var _fallback := LATE
var _stick := false
var _stress := 0.0
var _snap := LATE
var _idle := 0.0
var _rows: Array[Control] = []
var _count := 0
var _text_size := 1.0

@onready var _glass: Panel = $View/Glass
@onready var _cue: Label = $View/Glass/Cue
@onready var _feel: SoftPress = $SoftPress


func _ready() -> void:
	super()
	hide()
	_rows.append($View/Glass/Row)
	for i in 2:
		var row := _rows[0].duplicate() as Control
		_glass.add_child(row)
		_rows.append(row)
	get_window().size_changed.connect(_layout)


func choose(choice: Dictionary) -> int:
	_cue.text = choice["prompter"]
	_fallback = LATE if choice.has("late") else choice.get("usual", 0)
	_snap = LATE
	_stress = choice.get("stress", 0.0)
	_idle = 0.0
	var letters := _cue.text.length()
	_count = choice["answers"].size()
	for i in _rows.size():
		_rows[i].visible = i < _count
		if i >= _count:
			continue
		var answer: Dictionary = choice["answers"][i]
		var line: Label = _rows[i].get_node("Ink/Line")
		line.text = answer["text"]
		letters += line.text.length()
		if answer["kind"] == "read":
			_fallback = i
		elif answer["kind"] == "snap":
			_snap = i
	_seconds = choice.get("seconds", clampf(8.0 + (letters - 130) / 35.0, 8.0, 10.0))
	_time = 0.0
	_stick = false
	_layout()
	_select(0)
	_signal_noise(0.0)
	_glass.modulate.a = 1.0
	show()
	_choosing = true
	var result: int = await _chosen
	await create_tween().tween_property(_glass, "modulate:a", 0.0, 0.13).finished
	hide()
	return result


static func panel_width(view_width: float) -> float:
	return minf(880.0, view_width - 56.0)


func _layout() -> void:
	var width := panel_width($View.size.x)
	_glass.size = Vector2(width, 46.0 + HEIGHT * _count)
	_glass.position = Vector2(($View.size.x - width) / 2.0, BASE_HEIGHT - 14.0 - _glass.size.y)
	_cue.position = Vector2(26, 3)
	_cue.size = Vector2(width - 52, 33)
	_text_size = Settings.text_size
	_fit(_cue, 19, width - 52)
	for i in _rows.size():
		_rows[i].position = Vector2(20, 35 + i * HEIGHT)
		_rows[i].size = Vector2(width - 40, HEIGHT)
		_fit(_rows[i].get_node("Ink/Line"), 21, width - 92)


func _fit(label: Label, base: int, width: float) -> void:
	var font := label.get_theme_font("font")
	var letters := roundi(base * _text_size)
	while letters > 14 and font.get_string_size(label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, letters).x > width:
		letters -= 1
	label.add_theme_font_size_override("font_size", letters)


func _process(delta: float) -> void:
	if not _choosing:
		return
	if Settings.text_size != _text_size:
		_layout()
	# The studio camera runs on its own clock. This layer pauses with the tree.
	_time += delta
	_signal_noise(_time / _seconds)
	if _stress > 0.0 and _snap != LATE:
		_hesitate(delta)
	if _time >= _seconds:
		_finish(_fallback)


## Separate from the deadline. Stress biases the virtual pointer only.
func _hesitate(delta: float) -> void:
	_idle += delta
	var pull := 120.0 * smoothstep(0.35, 1.0, _stress) * delta
	if _idle > lerpf(1.9, 0.45, _stress):
		pull += 14.0 * _stress
		_idle = 0.0
	var y := move_toward(_pointer, (_snap + 0.5) * HEIGHT, pull)
	if int(y / HEIGHT) != _hovered:
		_select(int(y / HEIGHT))
	_pointer = y


func _signal_noise(progress: float) -> void:
	var amount := Settings.prompter_motion * (0.32 * smoothstep(0.5, 0.8, progress)
			+ 0.68 * smoothstep(0.75, 1.0, progress))
	for i in _rows.size():
		var ink: Panel = _rows[i].get_node("Ink")
		var phase := _time * 13.0 + i * 2.3
		ink.position.x = amount * (1.6 * sin(phase) + 0.65 * sin(phase * 2.1))
		ink.modulate.a = 1.0 - amount * 0.055 * (1.0 + sin(phase * 0.55))


func _input(event: InputEvent) -> void:
	if not _choosing or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	if event is InputEventMouseMotion:
		var y: float = _pointer + event.screen_relative.y * Settings.mouse / scale.y
		y = clampf(y, 0.0, HEIGHT * _count - 0.01)
		if int(y / HEIGHT) != _hovered:
			_select(int(y / HEIGHT))
		_pointer = y
	elif event is InputEventJoypadMotion and event.axis == JOY_AXIS_LEFT_Y:
		if absf(event.axis_value) < 0.3:
			_stick = false
		elif not _stick and absf(event.axis_value) > 0.6:
			_stick = true
			_select(_hovered + roundi(event.axis_value))
	elif event.is_action_pressed("ui_up") or event.is_action_pressed("move_forward"):
		_select(_hovered - 1)
	elif event.is_action_pressed("ui_down") or event.is_action_pressed("move_back"):
		_select(_hovered + 1)
	elif event.is_action_pressed("interact") or event.is_action_pressed("ui_accept") or (
			event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		if event is InputEventJoypadButton:
			Input.start_joy_vibration(event.device, 0.18, 0.0, 0.06)
		_finish(_hovered)
	else:
		return
	_idle = 0.0
	get_viewport().set_input_as_handled()


func _select(index: int) -> void:
	_hovered = clampi(index, 0, _count - 1)
	_pointer = (_hovered + 0.5) * HEIGHT
	for i in _rows.size():
		var ink: Panel = _rows[i].get_node("Ink")
		ink.add_theme_stylebox_override("panel", focus if i == _hovered else normal)
		ink.get_node("Line").add_theme_color_override("font_color", DARK if i == _hovered else PAPER)
		ink.get_node("Mark").visible = i == _hovered


func _finish(index: int) -> void:
	_choosing = false
	if index != LATE:
		_select(index)
		_feel.tap(_rows[index].get_node("Ink"))
	_chosen.emit(index)
