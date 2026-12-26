class_name InHand
extends Node3D
## What the host carries. It is seen only through his own eyes.

const LOW := -0.3
const TIME := 0.45

var is_busy := false

@onready var _camera: Camera3D = get_parent()
@onready var _cassette: Cassette = $Cassette
@onready var _height := position.y


func _ready() -> void:
	hide()


func _process(_delta: float) -> void:
	visible = is_busy and _camera.current


## Takes a cassette with this title. Somebody who comes in with it in his hand does not raise it again.
func take(title: String, is_old := false, at_once := false) -> void:
	_cassette.title = title
	_cassette.is_old = is_old
	is_busy = true
	if at_once:
		return
	position.y = _height + LOW
	create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT).tween_property(self, "position:y", _height, TIME)


func put_away() -> void:
	is_busy = false
	hide()


## The cassette goes from the hand to this place, by its own way in.
func put_into(slot: Node3D, time := 0.6) -> void:
	var cassette: Cassette = _cassette.duplicate()
	slot.add_child(cassette)
	cassette.global_transform = _cassette.global_transform
	put_away()
	var tween := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	# To the front of the slot first, then inside: the slot looks along its own +Z.
	tween.tween_property(cassette, "transform", Transform3D(Basis.IDENTITY, Vector3(0.0, 0.0, 0.16)), time)
	tween.tween_property(cassette, "position", Vector3(0.0, 0.0, -0.04), time * 0.6)
	await tween.finished
	cassette.queue_free()
