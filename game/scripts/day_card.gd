class_name DayCard
extends Control
## A few words in the dark between two days, or the blue card of the channel between two parts of the story.
## Everything is saved already: whoever leaves here goes on in the next place.

const SCENE := "res://scenes/day_card.tscn"
const TIME := 2.6
const FADE := 0.7
const TITLE_TIME := 4.2

static var _words := ""
static var _title := ""
static var _scene := ""
static var _entrance := ""

var _in_hurry := false

@onready var _line: Label = $Words
@onready var _picture: Control = $Picture


static func show_before(tree: SceneTree, words: String, scene: String, entrance: String, title := "") -> void:
	_words = words
	_title = title
	_scene = scene
	_entrance = entrance
	Story.arrive(scene, entrance)
	Passage.change(tree, load(SCENE))


func _ready() -> void:
	_line.text = _words
	_line.modulate.a = 0.0
	_picture.modulate.a = 0.0
	if _title != "":
		($Picture/Tube/Lines as Label).text = _title
		await _show(_picture, TITLE_TIME)
	await _show(_line, TIME)
	Passage.go(get_tree(), _scene, _entrance)


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("interact"):
		_in_hurry = true


func _show(what: Control, time: float) -> void:
	_in_hurry = false
	await create_tween().tween_property(what, "modulate:a", 1.0, FADE).finished
	while time > 0.0 and not _in_hurry:
		await get_tree().process_frame
		time -= get_process_delta_time()
	await create_tween().tween_property(what, "modulate:a", 0.0, FADE).finished
