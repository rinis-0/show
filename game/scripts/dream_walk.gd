class_name DreamWalk
extends FreeWalk
## A dream: the light wakes up ahead of the player and goes out behind, the lamps breathe and the clocks go back.

## Group of lamps: the box where the player has to be to see it lit.
@export var rooms := {}
## Seconds for a room to appear or to go.
@export var change_time := 1.8
## How much the light breathes.
@export var breath := 0.12

const CLOCK_SPEED := 0.6

## Group of lamps: how much of its light is left for a moment, see Haunting.
var sighs := {}

var _levels := {}
var _minutes := 0.0
var _clocks: Array[Node]

@onready var _place: BakedPlace = $Screen/World/Place


func _ready() -> void:
	super()
	_minutes = time.x * 60.0 + time.y
	_clocks = $Screen/World.find_children("*", "WallClock", true, false)
	for group: String in rooms:
		_levels[group] = 1.0 if _is_near(group) else 0.0
	_show_light(0.0)


func _process(delta: float) -> void:
	_show_light(delta)
	_minutes = fposmod(_minutes - CLOCK_SPEED * delta, 720.0)
	for clock: WallClock in _clocks:
		clock.show_exact(_minutes)


func _is_near(group: String) -> bool:
	return (rooms[group] as AABB).has_point(_player.global_position + Vector3.UP * 0.5)


func _show_light(delta: float) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	var number := 0
	for group: String in rooms:
		_levels[group] = move_toward(_levels[group], 1.0 if _is_near(group) else 0.0, delta / change_time)
		_place.dim(group, smoothstep(0.0, 1.0, _levels[group]) * (1.0 - breath * (0.5 + 0.5 * sin(now * 0.7 + number * 1.9))) * sighs.get(group, 1.0))
		number += 1
