extends Node
## The end of the game: one card of the channel in the dark, the people who made it, and the way back to the menu.
## Which card it is depends on what the host has decided. The next run begins from the beginning.

const MAIN_MENU := "res://scenes/main_menu.tscn"
const STAYED := "stayed"
const SILENCE := 1.6
const CARD_TIME := 6.0
const AUTHORS_TIME := 9.0

var _in_hurry := false

@onready var _view: Control = $View
@onready var _menu: TvMenu = $View/Picture/Tube/Menu


func _ready() -> void:
	_menu.chosen.connect(_on_chosen)
	var words: Dictionary = _menu.words["endings"]["stayed" if Story.known.has(STAYED) else "left"]
	Story.erase()
	_menu.show_rows(words["card"], [[]], [])
	_view.modulate.a = 0.0
	var coming := create_tween()
	coming.tween_interval(SILENCE)
	coming.tween_property(_view, "modulate:a", 1.0, 1.2)
	await coming.finished
	await _wait(CARD_TIME)
	_menu.show_rows(_menu.words["title"], [_menu.words["authors_lines"]], [])
	await _wait(AUTHORS_TIME)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_menu.show_rows(words["over"], [words["note"]], [["leave", "В ГЛАВНОЕ МЕНЮ"], ["quit", "ВЫЙТИ ИЗ ИГРЫ"]])


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("interact"):
		_in_hurry = true


func _wait(time: float) -> void:
	_in_hurry = false
	while time > 0.0 and not _in_hurry:
		await get_tree().process_frame
		time -= get_process_delta_time()


func _on_chosen(row: String) -> void:
	if row == "leave":
		Passage.change(get_tree(), load(MAIN_MENU))
	else:
		get_tree().quit()
