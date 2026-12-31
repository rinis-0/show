class_name TeaBreak
extends Node3D
## What Lera does when the work is over: pours tea, sits down on the sofa and reads a newspaper.
## The cup stands on the edge of the table next to the sofa, so she can reach it.

## She has sat down: from now on the player can talk to her.
signal settled

const LEFT := 0
const RIGHT := 1
## Seconds between two sips.
const PAUSE := Vector2(7.0, 13.0)
## The kettle over the cup: how far it moves and how much it tips.
const POUR := Vector3(-0.02, 0.17, 0.09)
const POUR_TIP := 40.0
const POUR_TIME := 1.9
## The rim of the cup from the base of the neck.
const MOUTH := Vector3(-0.01, 0.025, 0.155)
## The hand comes to the cup from above and drinks from below.
const WRIST_LOW := Vector3(0.0, -0.075, 0.05)

@export var sound: AudioStreamPlayer3D

var _lera: Reporter

@onready var _kettle: Node3D = $Kettle
@onready var _stream: Node3D = $Kettle/Stream
@onready var _cup: Node3D = $Cup
@onready var _tea: Node3D = $Cup/Tea
@onready var _newspaper: Node3D = $Newspaper
@onready var _way: Array[Node] = $Way.get_children()


func _ready() -> void:
	_stream.hide()
	_tea.hide()
	$Cup/Steam.emitting = false


func start(lera: Reporter, from_editor := false) -> void:
	_lera = lera
	if from_editor:
		_lera.walk_to(Vector3(4.0, 0, -2.35), [Vector3(6.32, 0, -2.34)])
		await _lera.arrived
		await _walk([2, 3])
	else:
		await _walk([0, 1, 2, 3])
	_lera.turn_to(_kettle.global_position)
	await _wait(0.5)
	await _pour()
	await _walk([4])
	_lera.turn_to(_lera.global_position + Vector3.LEFT)
	await _wait(0.7)
	await _lera.sit_down($Seat.global_position)
	_rest()


## The tea is poured long ago.
func start_seated(lera: Reporter) -> void:
	_lera = lera
	_tea.show()
	$Cup/Steam.emitting = true
	_lera.position = _way[4].global_position + Vector3.UP * _lera.standing_height
	_lera.turn_to(_lera.global_position + Vector3.LEFT)
	_lera.rotation.y = -PI / 2.0
	await _lera.sit_down($Seat.global_position, 0.01)
	_rest()


func _rest() -> void:
	_newspaper.hide()
	_lera.reading = true
	settled.emit()
	for _sip_number in 2:
		await _wait(randf_range(PAUSE.x, PAUSE.y))
		await _sip()


func _walk(numbers: Array) -> void:
	var points: Array[Vector3] = []
	for i: int in numbers:
		points.append(_way[i].global_position)
	var first: Vector3 = points.pop_front()
	_lera.walk_to(first, points)
	await _lera.arrived


func _pour() -> void:
	var home := _kettle.transform
	await _lera.take(RIGHT, $Kettle/Wrist)
	await _move(_kettle, Transform3D(home.basis * Basis(Vector3.RIGHT, deg_to_rad(POUR_TIP)), home.origin + POUR), 0.9)
	_stream.show()
	sound.play()
	await _wait(0.4)
	_tea.show()
	$Cup/Steam.emitting = true
	await _wait(POUR_TIME - 0.4)
	_stream.hide()
	await _move(_kettle, home, 0.8)
	await _lera.let_go(RIGHT)


func _sip() -> void:
	# Not while she talks to somebody.
	if _lera.listener:
		return
	var home := _cup.transform
	var wrist: Node3D = $Cup/Wrist
	var wrist_high := wrist.position
	await _lera.take(LEFT, wrist, 0.8)
	var mouth := _lera.global_transform * MOUTH
	create_tween().tween_property(wrist, "position", WRIST_LOW, 0.9)
	await _move(_cup, Transform3D(_lera.global_basis * Basis(Vector3.RIGHT, deg_to_rad(-26.0)) * Basis(Vector3.UP, deg_to_rad(-55.0)), to_local(mouth)), 1.0)
	await _wait(1.1)
	create_tween().tween_property(wrist, "position", wrist_high, 0.9)
	await _move(_cup, home, 1.0)
	await _lera.let_go(LEFT, 0.8)


func _move(what: Node3D, to: Transform3D, time: float) -> void:
	await create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT).tween_property(what, "transform", to, time).finished


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout
