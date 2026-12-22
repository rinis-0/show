class_name InteractionUI
extends ScaledLayer
## Interaction prompt and the reading view. It lives outside of the low resolution
## viewport, so the text stays sharp.

signal reading_started
signal reading_finished

## Offered when the player looks at nothing in particular, for example to stand up.
var idle_hint := ""

@onready var _feel: SoftPress = $SoftPress
@onready var _hud: Control = $Hud
@onready var _prompt: Label = $Hud/Prompt
@onready var _remark: Label = $Hud/Remark
@onready var _remark_timer: Timer = $RemarkTimer
@onready var _reader: Control = $Reader
@onready var _fade: ColorRect = $Fade
@onready var _title: Label = $Reader/Center/Sheet/Margin/Content/Title
@onready var _text: Label = $Reader/Center/Sheet/Margin/Content/Text


func _ready() -> void:
	_remark_timer.timeout.connect(_remark.hide)
	super()


func _input(event: InputEvent) -> void:
	if not _reader.visible:
		if event.is_action_pressed("interact") and visible and _prompt.is_visible_in_tree():
			_feel.tap(_prompt)
		return
	if event.is_action_pressed("interact") or event.is_action_pressed("ui_cancel"):
		# Handled here so that Esc closes the sheet and does not free the mouse.
		get_viewport().set_input_as_handled()
		_close()


func show_prompt(target: Interactable) -> void:
	var text := target.prompt if target != null else idle_hint
	_prompt.visible = text != ""
	_prompt.text = "[E] " + text


func show_remark(text: String) -> void:
	_remark.text = text
	_remark.show()
	# Longer lines stay on screen longer.
	_remark_timer.start(2.0 + text.length() * 0.05)


func open_text(title: String, text: String) -> void:
	_remark.hide()
	_title.text = title
	_text.text = text
	_hud.hide()
	_reader.show()
	_feel.pop($Reader/Center/Sheet)
	reading_started.emit()


## The whole screen, for the way to another location.
func fade(to_black: bool, time: float) -> void:
	_fade.show()
	_fade.color.a = 0.0 if to_black else 1.0
	await create_tween().tween_property(_fade, "color:a", 1.0 if to_black else 0.0, time).finished
	_fade.visible = to_black


func _close() -> void:
	_feel.tap(_prompt)
	_reader.hide()
	_hud.show()
	reading_finished.emit()
