class_name DreamDouble
extends Person
## Somebody in the dream who looks like the host. He only stands and turns his head, slowly.

## Only the lamps of the guests reach this layer: the light of the place is baked.
const LAYER := 1 << 17
## How far he looks up and down, radians.
const HIGH := 0.75
const SITTING := 1.4
const SEAT_HEIGHT := 0.45

## How fast the head follows.
var patience := 1.1
var _sits := false


func _ready() -> void:
	super()
	_parts["desk_hands"].hide()
	set_layer(LAYER)


func set_layer(layer: int) -> void:
	for part: VisualInstance3D in find_children("*", "VisualInstance3D", true, false):
		part.layers = layer
		(part as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Hands for the desk are a part of the model of the host, see host.gd.
func _group_of(part: MeshInstance3D) -> String:
	return "desk_hands" if part.name.ends_with("Desk") else super(part)


## A new place at once: nobody sees how he comes.
func appear(at: Vector3, facing: float) -> void:
	position = _on_floor(at)
	rotation.y = facing
	_facing = facing


## Does what the player does.
func follow(player: Player, delta: float) -> void:
	var sits := (player.get_node("Head") as Node3D).position.y < SITTING
	var at := player.global_position
	if sits != _sits:
		_sits = sits
		appear(at, player.global_rotation.y + PI)
		_sit(at)
	_facing = player.global_rotation.y + PI
	if _sits:
		_walking = false
		return
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	position = _on_floor(at)
	_walking = speed > 0.2 and delta > 0.0
	walk_speed = speed
	_path = [position + Vector3(sin(_facing), 0.0, cos(_facing)) * 5.0]


## At once, like the player.
func _sit(at: Vector3) -> void:
	_seated = 1.0 if _sits else 0.0
	rotation.x = 0.0
	_stood = position
	_seat = at + Vector3.UP * SEAT_HEIGHT
	for i in 2:
		_feet[i] = global_transform * Vector3((-1 if i == 0 else 1) * stance, ankle_height - standing_height, 0.4)


func _move_head(delta: float) -> void:
	var wanted := Basis.IDENTITY
	if listener:
		var to := to_local(listener.global_position) - _head.position
		var side := clampf(atan2(to.x, to.z), -neck_turn, neck_turn)
		var up := clampf(atan2(to.y - 0.1, Vector2(to.x, to.z).length()), -HIGH, HIGH)
		wanted = Basis(Vector3.UP, side) * Basis(Vector3.RIGHT, -up)
	_look = _look.slerp(wanted, 1.0 - exp(-patience * delta)).orthonormalized()
	_head.basis = _look
