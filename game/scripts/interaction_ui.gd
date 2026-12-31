class_name InteractionUI
extends ScaledLayer
## Interaction prompt and the reading view. It lives outside of the low resolution
## viewport, so the text stays sharp.

signal reading_started
signal reading_finished

const PAPERS := "res://dialogue/papers.json"
const PUT_BACK := "[E] Положить на место"
const KEEP := "[F] Оставить себе копию"
const STRIP = preload("res://scripts/speech_strip.gd")
## How to walk is shown until the player has walked for so many seconds.
const ENOUGH_WALKING := 1.4
## People speak a remark at this pace. The thoughts of the host are silent.
const LETTERS_PER_SECOND := 26.0

## Offered when the player looks at nothing in particular, for example to stand up.
var idle_hint := ""
var remark_id := 0

@onready var _feel: SoftPress = $SoftPress
@onready var _hud: Control = $Hud
@onready var _prompt: Label = $Hud/Prompt
@onready var _remark: STRIP = $Hud/Remark
@onready var _remark_timer: Timer = $RemarkTimer
@onready var _reader: Control = $Reader
@onready var _fade: ColorRect = $Fade
@onready var _title: Label = $Reader/Center/Sheet/Margin/Content/Title
@onready var _text: Label = $Reader/Center/Sheet/Margin/Content/Text
@onready var _hint: Label = $Reader/Center/Sheet/Margin/Content/Hint
@onready var _keys: Label = $Hud/Keys
@onready var _voice: Murmur = $Voice
@onready var _stamp: Label = $Reader/Center/Sheet/Over/Stamp

## The paper that is being read, if it is one of those that can be kept.
var _paper := ""
var _walked := 0.0
## The letters of the remark that have been said.
var _said := 0.0
var _papers: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PAPERS))


func _ready() -> void:
	_remark_timer.timeout.connect(_remark.hide)
	visibility_changed.connect(func() -> void:
		if not visible:
			_stop_remark()
	)
	super()
	if Passage.came_through_door:
		Passage.came_through_door = false
		$DoorClose.play()


func _process(delta: float) -> void:
	_said += LETTERS_PER_SECOND * delta
	_voice.reach(int(_said), delta)
	if _keys.visible and _hud.visible and visible:
		if Input.get_vector("move_left", "move_right", "move_forward", "move_back") != Vector2.ZERO:
			_walked += delta
		if _walked > ENOUGH_WALKING:
			_keys.hide()


## The player bends over something: only the keys for it are left on the screen. An empty text ends it.
func look_closely(keys: String) -> void:
	$Hud/Hint.text = keys
	$Hud/Hint.visible = keys != ""
	$Hud/Dot.visible = keys == ""
	_prompt.visible = false
	if keys != "":
		_keys.hide()
		($Hud/ErrandSlip as ErrandSlip).put_away()


## In the past there is nothing to do yet.
func put_errands_away() -> void:
	$Hud/ErrandSlip.hide()


## For the first steps of the player.
func show_keys() -> void:
	_walked = 0.0
	_keys.show()


func _input(event: InputEvent) -> void:
	if not _reader.visible:
		if event.is_action_pressed("interact") and visible and _prompt.is_visible_in_tree():
			_feel.tap(_prompt)
		return
	if event.is_action_pressed("keep") and _paper != "":
		get_viewport().set_input_as_handled()
		_keep()
	elif event.is_action_pressed("interact") or event.is_action_pressed("ui_cancel"):
		# Handled here so that Esc closes the sheet and does not free the mouse.
		get_viewport().set_input_as_handled()
		_close()


func show_prompt(target: Interactable) -> void:
	if $Hud/Hint.visible:
		return
	var text := target.prompt if target != null else idle_hint
	_prompt.visible = text != ""
	_prompt.text = "[E] " + text


func can_remark() -> bool:
	return visible and _hud.visible and not _remark.visible and not _fade.visible


func _stop_remark() -> void:
	remark_id += 1
	_remark_timer.stop()
	_remark.hide()
	_voice.hush()


func show_remark(text: String, seconds := 0.0) -> void:
	remark_id += 1
	_remark.write(text)
	_said = 0.0
	if OnAir.speaker_of(text) != "":
		_voice.begin(text)
	else:
		_voice.hush()
	# Longer lines stay on screen longer.
	_remark_timer.start(seconds if seconds > 0.0 else 2.0 + text.length() * 0.05)


func open_text(title: String, text: String) -> void:
	_open(title, text, "")


## A paper that may be useful one day: the player can read it and can keep a copy.
func open_paper(paper: String) -> void:
	_open(_papers[paper]["title"], "\n\n".join(PackedStringArray(_papers[paper]["lines"])), paper)


func _open(title: String, text: String, paper: String) -> void:
	_paper = paper
	_show_copy()
	_stop_remark()
	_feel.rustle()
	_title.text = title
	_text.text = text
	_hud.hide()
	_reader.show()
	_feel.pop($Reader/Center/Sheet)
	reading_started.emit()


## The original stays where it is, with a stamp on it.
func _keep() -> void:
	if Story.papers.has(_paper):
		return
	Story.keep(_paper)
	_show_copy()
	_feel.stamp()
	_feel.pop(_stamp)


func _show_copy() -> void:
	var may_keep := _paper != "" and not Story.papers.has(_paper)
	_stamp.visible = _paper != "" and not may_keep
	_hint.text = KEEP + "      " + PUT_BACK if may_keep else PUT_BACK


func open_door() -> void:
	$DoorOpen.play()


## The whole screen, for the way to another location.
func fade(to_black: bool, time: float) -> void:
	_fade.show()
	_fade.color.a = 0.0 if to_black else 1.0
	await create_tween().tween_property(_fade, "color:a", 1.0 if to_black else 0.0, time).finished
	_fade.visible = to_black


func _close() -> void:
	_feel.rustle()
	_reader.hide()
	_hud.show()
	reading_finished.emit()
	if _paper != "":
		show_remark(_papers[_paper]["thought"])
