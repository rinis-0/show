extends Node
## The game begins in the flat of the host: a lamp, and the TV set with a card of the channel.
## The menu lies exactly on the screen of the TV set. The room and the picture look as bad as
## the host felt when the player left.

## The screen of the TV set, in meters.
const SCREEN := Vector2(0.604, 0.448)
const FADE := 0.9

var _leaving := false

@onready var _camera: Camera3D = $Screen/World/Tv/Camera
@onready var _tv: Node3D = $Screen/World/Tv
@onready var _picture: SubViewportContainer = $Picture
@onready var _menu: TvMenu = $Picture/Tube/Menu
@onready var _black: ColorRect = $Black


func _enter_tree() -> void:
	Story.recall()


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_menu.chosen.connect(_on_chosen)
	get_window().size_changed.connect(_fit)
	_fit()
	_show_first()
	create_tween().tween_property(_black, "color:a", 0.0, FADE)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and not _menu.step_back():
		_show_first()


## The camera looks straight at the screen, so in the window it is a rectangle too.
func _fit() -> void:
	await get_tree().process_frame
	var in_world := Vector2(_camera.get_viewport().get_visible_rect().size)
	var from := _camera.unproject_position(_tv.to_global(Vector3(-SCREEN.x, SCREEN.y, 0.0) / 2.0)) / in_world
	var to := _camera.unproject_position(_tv.to_global(Vector3(SCREEN.x, -SCREEN.y, 0.0) / 2.0)) / in_world
	var window := get_viewport().get_visible_rect().size
	_picture.position = from * window
	_picture.size = (to - from) * window


func _show_first() -> void:
	var rows := []
	if Story.can_go_on():
		rows.append(["go_on", "ПРОДОЛЖИТЬ"])
	rows.append_array([["new", "НОВАЯ ИГРА"], ["settings", "НАСТРОЙКИ"], ["authors", "АВТОРЫ"], ["quit", "ВЫЙТИ ИЗ ИГРЫ"]])
	_menu.show_rows(_menu.words["title"], _menu.words["first_notes"], rows)


func _on_chosen(row: String) -> void:
	if _leaving:
		return
	match row:
		"go_on":
			_leave(Story.go_on.bind(get_tree()))
		"new" when Story.can_go_on():
			_menu.show_rows(_menu.words["again"], [_menu.words["again_note"]], [["back", "НЕТ, НАЗАД"], ["again", "ДА, ЗАНОВО"]])
		"new", "again":
			_leave(_begin)
		"authors":
			_menu.show_text(_menu.words["authors"], _menu.words["authors_lines"])
		"back":
			_show_first()
		"quit":
			_menu.save()
			get_tree().quit()


func _begin() -> void:
	Story.begin()
	Passage.go(get_tree(), Story.FIRST_SCENE, "")


func _leave(then: Callable) -> void:
	_leaving = true
	_menu.save()
	var fading := create_tween()
	fading.tween_property(_black, "color:a", 1.0, FADE)
	fading.parallel().tween_property($Waltz, "volume_db", -50.0, FADE)
	fading.tween_callback(then)
