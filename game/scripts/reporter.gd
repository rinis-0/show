class_name Reporter
extends Person
## Lera, the reporter of the channel and a friend of the host. In reports she has a microphone,
## in the studio her hands are free for other things.

enum Thing { NOTHING, MIC, ZUCCHINI }

## Where the held thing is, from the base of the neck: raised as in the reference picture, and on the way.
const HAND_UP := Vector3(0.033, -0.133, 0.2)
const HAND_DOWN := Vector3(-0.17, -0.42, 0.14)
## From the held thing to the wrist.
const WRIST := Vector3(-0.106, -0.144, -0.01)
## The hands at the edges of the newspaper, in its space.
const PAPER_EDGES: Array[Vector3] = [Vector3(-0.2, -0.13, -0.05), Vector3(0.2, -0.13, -0.05)]

const LERA_MODEL = preload("res://scripts/lera_model.gd")
var _lera: LERA_MODEL

var holding := Thing.NOTHING:
	set(value):
		holding = value
		$Grip.visible = value != Thing.NOTHING
		$Grip/Mic.visible = value == Thing.MIC
		$Grip/Zucchini.visible = value == Thing.ZUCCHINI
		_parts["palm"].visible = value == Thing.NOTHING
## Sits with an open newspaper.
var reading := false:
	set(value):
		reading = value
		$Paper.visible = value

@onready var _grip: Node3D = $Grip
@onready var _paper: Node3D = $Paper


func _ready() -> void:
	super()
	$Model.hide()
	_lera = LERA_MODEL.new(self, _skeleton)
	_grip.position = HAND_DOWN
	# The collar is almost flat on the coat: its shadow would be a black spot.
	_parts["collar"].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holding = Thing.NOTHING
	reading = false


func _process(delta: float) -> void:
	super(delta)
	if is_visible_in_tree():
		_lera.update(_time, talking, holding != Thing.NOTHING, reading)


func _group_of(part: MeshInstance3D) -> String:
	if part.name == "ArmLeftPalm":
		return "palm"
	if part.name.contains("lapel") or part.name.contains("collar"):
		return "collar"
	return super(part)


## The thing in the hand goes up to the face or down.
func raise_hand(up: bool, time := 0.7) -> void:
	move_hand(HAND_UP if up else HAND_DOWN, time)


func move_hand(to: Vector3, time: float) -> void:
	await _smooth().tween_property(_grip, "position", to, time).finished


func _busy_hand(arm: int, side: float) -> Array[Vector3]:
	if arm == 0 and holding != Thing.NOTHING:
		return [_grip.position + WRIST, Vector3(-0.55, -1.0, -0.35)]
	if reading:
		return [_paper.transform * PAPER_EDGES[arm], Vector3(0.6 * side, -1.0, -0.4)]
	return super(arm, side)


func _look_down() -> Basis:
	if not reading:
		return super()
	# The eyes go along the lines. Looks up from the page for a sip.
	var down := lerpf(0.42, -0.02, _grasp[0])
	return Basis(Vector3.UP, sin(_time * 0.8) * 0.1 * (1.0 - _grasp[0])) * Basis(Vector3.RIGHT, down)
