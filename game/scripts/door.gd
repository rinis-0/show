class_name Door
extends Interactable
## A swinging door. Place this node on the hinge line in the closed position
## and add the visible, solid part as a CSGBox3D child named Leaf.

## Turn from the closed to the open position, in degrees.
@export var open_turn := -100.0
@export var swing_time := 0.9
@export var open_prompt := "Открыть дверь"
@export var close_prompt := "Закрыть дверь"

var is_open := false

var _swing: Tween

@onready var _leaf: CSGShape3D = $Leaf
@onready var _closed_angle := rotation_degrees.y


func _ready() -> void:
	prompt = open_prompt


func interact() -> void:
	if _swing != null and _swing.is_running():
		return
	super()
	is_open = not is_open
	prompt = close_prompt if is_open else open_prompt
	# The leaf is not solid while it swings, so it cannot squeeze the player into a wall.
	_leaf.use_collision = false
	_swing = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_swing.tween_property(self, "rotation_degrees:y", _closed_angle + (open_turn if is_open else 0.0), swing_time)
	_swing.tween_callback(func() -> void: _leaf.use_collision = true)
