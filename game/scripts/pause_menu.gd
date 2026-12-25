class_name PauseMenu
extends ScaledLayer
## A break in the broadcast: the pause with the settings. Esc opens and closes it.

## For testing: go on as if everything has been said.
signal skip_requested

## The menu comes and goes softly, but it works from the first moment.
const FADE := 0.1
## While the stress is being tested the place has to be seen, for so many seconds.
const TEST_ALPHA := 0.12
const TEST_TIME := 1.2
const MAIN_MENU := "res://scenes/main_menu.tscn"

## There is something to skip.
@export var can_skip := false

var _fading: Tween
var _testing: Tween
var _is_open := false

@onready var _view: Control = $View
@onready var _shade: ColorRect = $View/Shade
@onready var _picture: SubViewportContainer = $View/Picture
@onready var _menu: TvMenu = $View/Picture/Tube/Menu


func _ready() -> void:
	super()
	_view.hide()
	_menu.chosen.connect(_on_chosen)
	_menu.stress_tested.connect(_on_stress_tested)


func _input(event: InputEvent) -> void:
	if _is_open and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if not _menu.step_back():
			_close()


# Only when nobody else needs Esc, for example to skip the opening or to put a sheet away.
func _unhandled_input(event: InputEvent) -> void:
	if not _is_open and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_open()


func _open() -> void:
	_is_open = true
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_fade(1.0)
	var rows := [["resume", "ПРОДОЛЖИТЬ"]]
	if can_skip:
		rows.append(["skip", "ПРОПУСТИТЬ ВСЕ ДИАЛОГИ"])
	rows.append_array([["settings", "НАСТРОЙКИ"], ["leave", "В ГЛАВНОЕ МЕНЮ"], ["quit", "ВЫЙТИ ИЗ ИГРЫ"]])
	_menu.show_rows(_menu.words["pause"], _menu.words["notes"], rows)


func _close() -> void:
	_menu.save()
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


func _on_chosen(row: String) -> void:
	match row:
		"resume":
			_close()
		"skip":
			_close()
			skip_requested.emit()
		"leave":
			_menu.save()
			get_tree().paused = false
			Passage.change(get_tree(), load(MAIN_MENU))
		"quit":
			_menu.save()
			get_tree().quit()


func _on_stress_tested() -> void:
	if _testing:
		_testing.kill()
	_shade.modulate.a = 0.0
	_picture.modulate.a = TEST_ALPHA
	_testing = create_tween()
	_testing.tween_interval(TEST_TIME)
	_testing.tween_property(_shade, "modulate:a", 1.0, 0.3)
	_testing.parallel().tween_property(_picture, "modulate:a", 1.0, 0.3)
