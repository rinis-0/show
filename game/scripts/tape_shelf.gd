class_name TapeShelf
extends CloseLook
## The row of cassettes of the editor from near. One of them is always pulled out a little.
## The titles are in a data file: {"112": "..."}.

## The player has pulled out this one with the button.
signal chosen(number: int)

const FILE := "res://dialogue/act1_friday_tapes.json"
const FIRST := 112
const LAST := 133
## The one from the first year has a yellow label.
const OLD := 127
const OLD_PAPER := Color(0.8, 0.54, 0.18)
const NEW_PAPER := Color(0.74, 0.7, 0.6)
const OLD_STRIPE := Color(0.62, 0.13, 0.08)
const NEW_STRIPE := Color(0.16, 0.22, 0.42)
## From the first cassette to the last one, in meters along the row.
const ROW := 0.5245
const PULLED := 0.035
## A held key goes on by itself, in seconds.
const REPEAT := 0.13

var number := 118
var _until_next := 0.0
var _titles: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FILE))

@onready var _tape: Node3D = $Tape
@onready var _start := _tape.position


func _ready() -> void:
	_tape.hide()


func _input(event: InputEvent) -> void:
	super(event)
	if is_open and event.is_action_pressed("interact"):
		get_viewport().set_input_as_handled()
		chosen.emit(number)


func _process(delta: float) -> void:
	if not is_open:
		return
	_until_next -= delta
	var way := roundi(Input.get_axis("move_left", "move_right"))
	if way == 0:
		_until_next = 0.0
	elif _until_next <= 0.0:
		_until_next = REPEAT if _until_next > -0.05 and _until_next != 0.0 else REPEAT * 2.2
		_go(way)


func open() -> void:
	super()
	_tape.show()
	_pull_out()


func close() -> void:
	_tape.hide()
	await super()


func _go(by: int) -> void:
	var next := clampi(number + by, FIRST, LAST)
	if next == number:
		return
	number = next
	$Slide.pitch_scale = randf_range(0.92, 1.08)
	$Slide.play()
	_pull_out()


func _pull_out() -> void:
	var paper: StandardMaterial3D = $Tape/Label.material_override
	paper.albedo_color = OLD_PAPER if number == OLD else NEW_PAPER
	var stripe: StandardMaterial3D = $Tape/Stripe.material_override
	stripe.albedo_color = OLD_STRIPE if number == OLD else NEW_STRIPE
	$Tape/Number.text = "\n".join(str(number).split(""))
	_tape.position = _start + Vector3(0.0, 0.0, ROW * float(number - FIRST) / (LAST - FIRST))
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT).tween_property(_tape, "position:x", _start.x - PULLED, 0.14)
	hud.look_closely("№ %d. %s      %s" % [number, _titles[str(number)], keys])
