class_name BroadcastUI
extends ScaledLayer
## What is drawn over the broadcast: the picture of the TV set, the speech and the fade.
## The same strip carries the host, captions and conversations between shots.
## E finishes the current line, then goes to the next one.

## All letters of the current line are on screen.
signal line_spoken

@export var letters_per_second := 26.0
## Pause after a finished line, plus a bit more for long lines.
@export var line_pause := 1.1

const STRIP = preload("res://scripts/speech_strip.gd")

## Lines are passed over at once while this is on.
var skipping := false

var _speaking := false
var _next := false

@onready var _feel: SoftPress = $SoftPress
@onready var _voice: Murmur = $Voice
@onready var viewfinder: Control = $Viewfinder
@onready var _photo: Control = $Pictures/Photo
@onready var _title: TitleCard = $Title
@onready var _credits: Label = $Pictures/Credits
@onready var _strip: STRIP = $Text/Speech
@onready var _line: Label = _strip.line
@onready var _hint: Label = $Text/Hint
@onready var _fade: ColorRect = $Fade


func _input(event: InputEvent) -> void:
	if _speaking and event.is_action_pressed("interact"):
		_next = true
		_feel.tap(_hint)
		get_viewport().set_input_as_handled()


## Types the line letter by letter and waits until it is over.
func speak(line: String) -> void:
	if skipping:
		return
	_speaking = true
	_next = false
	_strip.write(line)
	_line.visible_characters = 0
	_voice.begin(line)
	var shown := 0.0
	while shown < line.length() and not _next and not skipping:
		var passed := await _next_frame()
		shown += letters_per_second * passed
		_voice.reach(int(shown), passed)
		_line.visible_characters = int(shown)
	_line.visible_characters = -1
	_voice.hush()
	line_spoken.emit()
	# Keep the reading speed and explicit comedy beats. Trim the dead air after the host.
	var hold := line_pause + line.length() * 0.02
	if _strip.on_air and Story.day <= 2 and OnAir.speaker_of(line).is_empty():
		hold = 0.34 + line.length() * 0.012
	await wait(hold)


## A pause. E makes it shorter.
func wait(seconds: float) -> void:
	_speaking = true
	_next = false
	while seconds > 0.0 and not _next and not skipping:
		seconds -= await _next_frame()
	_speaking = false


## Returns the time that has passed, which is nothing while the game is paused.
func _next_frame() -> float:
	await get_tree().process_frame
	return 0.0 if get_tree().paused else get_process_delta_time()


func under_prompter(active: bool) -> void:
	_strip.visible = not active and (_line.visible or _strip.caption.visible)


func hide_line() -> void:
	_strip.write("")


## The small line about the keys at the bottom of the screen.
func show_hint(text: String) -> void:
	_hint.text = text
	_hint.visible = text != ""
	_strip.set_hint(_hint.visible)


func fade(to_black: bool, time: float) -> void:
	create_tween().tween_property(_fade, "color:a", 1.0 if to_black else 0.0, time)


## A picture next to the host, like in the news. Null hides it.
func show_photo(picture: Texture2D, place := "") -> void:
	_photo.visible = picture != null
	_photo.get_node("Picture").texture = picture
	_photo.get_node("Place").text = place


## The title of a part of the show over the whole picture. An empty one hides it.
func show_title(text: String) -> void:
	_title.show_text(text)


## [["who", "name"], ...] go up on the left of the picture. E ends them at once.
func roll_credits(credits: Array, seconds := 11.0) -> void:
	var text := ""
	for row: Array in credits:
		text += ("%s\n%s\n\n" % row) if row[0] != "" else "%s\n\n" % row[1]
	_credits.text = text.strip_edges()
	_credits.size.y = 0.0
	_credits.position.y = ScaledLayer.BASE_HEIGHT - 150.0
	_credits.show()
	_speaking = true
	_next = false
	var end := -_credits.get_minimum_size().y
	var speed := (_credits.position.y - end) / seconds
	while _credits.position.y > end and not _next and not skipping:
		_credits.position.y -= speed * await _next_frame()
	_speaking = false
	_credits.hide()


## The small yellow line above the speech: what is heard.
func show_caption(text: String) -> void:
	_strip.set_caption(text)


## The TV set has just been turned on: a little noise that calms down.
func warm_up() -> void:
	var screen: ShaderMaterial = $Viewfinder/Scanlines.material
	create_tween().tween_method(func(noise: float) -> void: screen.set_shader_parameter("noise", noise), 1.0, 0.0, 3.5)


## On air: the picture of a TV set. Off air: what the host sees.
func show_on_air(on: bool, recorded := false) -> void:
	_strip.on_air = on
	viewfinder.visible = on
	viewfinder.recorded = recorded
	_strip.set_caption("")
	hide_line()
	show_photo(null)
	show_title("")
