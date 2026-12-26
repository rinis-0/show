class_name FolderView
extends ScaledLayer
## The folder of the host lies open: a slip for every paper in it on the left, the chosen paper on the right.
## Nothing tells how many papers there could be.

signal opened
signal closed

const PAPERS := "res://dialogue/papers.json"
const SLIP_HEIGHT := 48.0

var _papers: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PAPERS))

@onready var _feel: SoftPress = $SoftPress
@onready var _view: Control = $View
@onready var _folder: Control = $View/Center/Folder
@onready var _slips: VBoxContainer = $View/Center/Folder/Margin/Content/Left/Scroll/Slips
@onready var _sheet: Control = $View/Center/Folder/Margin/Content/Sheet
@onready var _title: Label = $View/Center/Folder/Margin/Content/Sheet/Margin/Text/Title
@onready var _text: Label = $View/Center/Folder/Margin/Content/Sheet/Margin/Text/Lines


func _ready() -> void:
	super()
	_view.hide()


func _input(event: InputEvent) -> void:
	if not _view.visible:
		return
	if event.is_action_pressed("interact") or event.is_action_pressed("ui_cancel"):
		# Handled here so that Esc closes the folder and does not open the menu.
		get_viewport().set_input_as_handled()
		_close()
	elif event.is_action_pressed("move_back"):
		_turn(1)
	elif event.is_action_pressed("move_forward"):
		_turn(-1)


func open() -> void:
	for old in _slips.get_children():
		_slips.remove_child(old)
		old.queue_free()
	# One of them is always chosen.
	var slips := ButtonGroup.new()
	for paper in Story.papers:
		var slip := Button.new()
		slip.name = paper
		slip.text = _papers[paper]["short"]
		slip.toggle_mode = true
		slip.button_group = slips
		slip.custom_minimum_size.y = SLIP_HEIGHT
		slip.alignment = HORIZONTAL_ALIGNMENT_LEFT
		_feel.wire(slip)
		slip.focus_entered.connect(slip.set_pressed.bind(true))
		slip.focus_entered.connect(_show_paper.bind(paper))
		_slips.add_child(slip)
	_title.text = ""
	_view.show()
	_feel.pop(_folder)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	(_slips.get_child(0) as Button).grab_focus()
	opened.emit()


## The arrows move between the slips on their own, W and S do the same.
func _turn(by: int) -> void:
	get_viewport().set_input_as_handled()
	var next := clampi(get_viewport().gui_get_focus_owner().get_index() + by, 0, _slips.get_child_count() - 1)
	(_slips.get_child(next) as Button).grab_focus()


func _show_paper(paper: String) -> void:
	if _title.text != _papers[paper]["title"]:
		_feel.rustle()
	_title.text = _papers[paper]["title"]
	_text.text = "\n\n".join(PackedStringArray(_papers[paper]["lines"]))


func _close() -> void:
	_feel.rustle()
	_view.hide()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	closed.emit()
