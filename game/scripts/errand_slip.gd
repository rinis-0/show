class_name ErrandSlip
extends Control
## The slip of paper in the pocket of the host: what to do now, what is done already.
## It comes out by itself when something changes, or when the player has been lost for a while. Tab does the same.
## Only work and daily life are on it. It never tells about papers and secrets the player could find.
##
## The pages are in a data file. A line is there after "after" has happened and is crossed out after "done".
## Whoever has come further has done everything before it. A line with "side" can be left undone.

const FILE := "res://dialogue/errands.json"
## Seconds on the screen after a change, and seconds without a change until it comes out again.
const STAYS := 7.0
const LOST := 50.0
const LEFT := 26.0
const INK := Color(0.15, 0.17, 0.3)
const PALE := Color(0.15, 0.17, 0.3, 0.5)
## A line of the pencil, in seconds.
const STROKE := 0.4

## What has been crossed out in front of the player. Survives the way to another place.
static var _crossed := {}

var _pages: Array = JSON.parse_string(FileAccess.get_file_as_string(FILE))
var _page := {}
var _written := ""
var _rows := {}
var _held := false
var _stays := 0.0
var _since_change := 0.0
## From 0 (in the pocket) to 1.
var _out := 0.0
var _was_out := false

@onready var _sheet: Control = $Sheet
@onready var _title: Label = $Sheet/Margin/Content/Title
@onready var _list: VBoxContainer = $Sheet/Margin/Content/List
@onready var _foot: Label = $Sheet/Margin/Content/Foot


func _ready() -> void:
	_sheet.position.x = -1000.0


func _input(event: InputEvent) -> void:
	if not event.is_action_pressed("errands") or not is_visible_in_tree():
		return
	get_viewport().set_input_as_handled()
	_held = not (_held or _stays > 0.0)
	_stays = 0.0


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_read()
	_stays = maxf(_stays - delta, 0.0)
	_since_change += delta
	if _since_change > LOST:
		_come_out()
	var wanted := _held or _stays > 0.0
	if wanted != _was_out:
		_was_out = wanted
		$Rustle.play()
	_out = lerpf(_out, 1.0 if wanted else 0.0, 1.0 - exp(-9.0 * delta))
	_sheet.position.x = lerpf(-_sheet.size.x - 40.0, LEFT, _out)


## Something else needs the eyes now. A new line brings the slip out again.
func put_away() -> void:
	_held = false
	_stays = 0.0


func _come_out() -> void:
	_stays = STAYS
	_since_change = 0.0


func _read() -> void:
	var page := _find_page()
	var lines := _lines_of(page)
	if str(lines) == _written:
		return
	_written = str(lines)
	if page != _page:
		_page = page
		_title.text = page.get("title", "")
		_foot.text = page.get("foot", "")
		_rows = {}
		for old in _list.get_children():
			_list.remove_child(old)
			old.queue_free()
	for i in lines.size():
		_write(lines[i][0], lines[i][1])
		_list.move_child(_rows[lines[i][0]], i)
	_sheet.size = Vector2.ZERO
	_come_out()


## The last page of this day that has begun.
func _find_page() -> Dictionary:
	var found := {}
	for page: Dictionary in _pages:
		if page["day"] == Story.day and _has_happened(page.get("after", "")):
			found = page
	return found


## [text, is done] for every line that is on the page now.
func _lines_of(page: Dictionary) -> Array:
	var lines := []
	var came_further := false
	var errands: Array = page.get("errands", [])
	for i in range(errands.size() - 1, -1, -1):
		var errand: Dictionary = errands[i]
		var is_side: bool = errand.get("side", false)
		var done: bool = Story.known.has(errand["done"]) or (came_further and not is_side)
		if done or _has_happened(errand.get("after", "")):
			lines.push_front([errand["text"], done])
		came_further = came_further or (done and not is_side)
	return lines


func _has_happened(what: String) -> bool:
	return what == "" or Story.known.has(what)


func _write(text: String, done: bool) -> void:
	if not _rows.has(text):
		var row := Label.new()
		row.text = text
		row.add_theme_color_override("font_color", INK)
		var stroke := ColorRect.new()
		stroke.name = "Stroke"
		stroke.color = Color(INK, 0.85)
		stroke.rotation = randf_range(-0.012, 0.012)
		row.add_child(stroke)
		_list.add_child(row)
		_rows[text] = row
	if not done:
		_crossed.erase(text)
		return
	_cross_out(_rows[text], not _crossed.has(text))
	_crossed[text] = true


func _cross_out(row: Label, slowly: bool) -> void:
	var stroke: ColorRect = row.get_node("Stroke")
	var whole := Vector2(row.get_minimum_size().x + 6.0, 2.0)
	if stroke.size.x > whole.x / 2.0:
		return
	stroke.position = Vector2(-3.0, row.get_minimum_size().y * 0.56)
	if not slowly:
		stroke.size = whole
		row.add_theme_color_override("font_color", PALE)
		return
	stroke.size = Vector2(0.0, 2.0)
	var tween := create_tween()
	# The slip has to be out of the pocket first.
	tween.tween_interval(0.45)
	tween.tween_callback($Pencil.play)
	tween.tween_property(stroke, "size", whole, STROKE)
	tween.tween_callback(row.add_theme_color_override.bind("font_color", PALE))
