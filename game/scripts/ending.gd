extends Node
## The end of the version: one card of the channel in the dark. The next run begins from the beginning.

const MAIN_MENU := "res://scenes/main_menu.tscn"
const SILENCE := 1.6

@onready var _view: Control = $View
@onready var _menu: TvMenu = $View/Picture/Tube/Menu


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_menu.chosen.connect(_on_chosen)
	_menu.show_rows(_menu.words["end"], _menu.words["end_notes"], [["leave", "В ГЛАВНОЕ МЕНЮ"], ["quit", "ВЫЙТИ ИЗ ИГРЫ"]])
	Story.erase()
	_view.modulate.a = 0.0
	var coming := create_tween()
	coming.tween_interval(SILENCE)
	coming.tween_property(_view, "modulate:a", 1.0, 1.2)


func _on_chosen(row: String) -> void:
	if row == "leave":
		Passage.change(get_tree(), load(MAIN_MENU))
	else:
		get_tree().quit()
