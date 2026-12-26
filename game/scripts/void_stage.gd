class_name VoidStage
extends Node
## The set without the walls: the desk, the curtain and the dark. The host can only walk here.
## In the last dream it is empty and there is a door. In the last show the others stand close together
## and call him: he comes nearer or steps back, and both ways bring him back to the studio.

const STUDIO := "res://scenes/act2_studio.tscn"
## As near as this he is one of them.
const NEAR := 1.7
## So far from them he is out of the light.
const FAR := 9.0
## Seconds between the lines, and before the first of them.
const PAUSE := 4.4
const FIRST := 2.2
## How fast the four become one, in parts of a second.
const JOINING := 0.035

@export_file("*.json") var file := ""
@export var room := ""
## The people and the ball that they turn into. Empty in the dream.
@export var people: Array[Node3D] = []
@export var ball: MeshInstance3D

var _words := {}
var _joined := 0.0
var _over := false
var _homes := {}

@onready var _player: Player = $Screen/World/Player
@onready var _ui: InteractionUI = $InteractionUI


func _ready() -> void:
	Passage.remember(scene_file_path)
	_words = JSON.parse_string(FileAccess.get_file_as_string(file))[room]
	_ui.put_errands_away()
	_ui.fade(false, 1.6)
	for somebody in people:
		_homes[somebody] = somebody.position
	if ball:
		ball.scale = Vector3.ONE * 0.01
	else:
		var door: Interactable = $Screen/World/Objects/Door
		door.prompt = _words["door"]
		door.interacted.connect(_leave)
	_speak()


func _process(delta: float) -> void:
	if not ball or _over:
		return
	_join(delta)
	var away := Vector2(_player.position.x - ball.position.x, _player.position.z - ball.position.z).length()
	if away < NEAR or away > FAR:
		Story.known["vision"] = "near" if away < NEAR else "far"
		_leave()


## Slowly, so that nobody can say when it was not three people any more.
func _join(delta: float) -> void:
	_joined = minf(_joined + delta * JOINING, 1.0)
	var close := smoothstep(0.0, 0.7, _joined)
	for somebody in people:
		var home: Vector3 = _homes[somebody]
		somebody.position = home.lerp(Vector3(ball.position.x, home.y, ball.position.z), close * 0.8)
	ball.scale = Vector3.ONE * maxf(smoothstep(0.25, 1.0, _joined), 0.01)


func _speak() -> void:
	await get_tree().create_timer(FIRST, false).timeout
	for line: String in _words["lines"]:
		if _over:
			return
		_ui.show_remark(line)
		await get_tree().create_timer(PAUSE, false).timeout


func _leave() -> void:
	if _over:
		return
	_over = true
	if _words.has("next"):
		DayRules.travel(_player, _ui, _words["next"])
		return
	_player.can_move = false
	await _ui.fade(true, 2.0)
	Passage.go(get_tree(), STUDIO, "Desk")
