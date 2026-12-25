class_name Phone
extends Remark
## A telephone. Most of the time the host only thinks something about it. When there is somebody to talk to,
## the receiver goes up and the scene plays the talk.

signal picked_up

## The part that is not on the telephone while somebody talks. Not every telephone has one.
@export var receiver: Node3D
@export var talk_prompt := "Снять трубку"

## There is somebody to talk to.
var waiting := false:
	set(value):
		waiting = value
		prompt = talk_prompt if waiting else _own_prompt

@onready var _own_prompt := prompt


func interact() -> void:
	if not waiting:
		super()
		return
	waiting = false
	if receiver:
		receiver.hide()
	picked_up.emit()


func put_down() -> void:
	if receiver:
		receiver.show()
	$Put.play()
