class_name Visit
extends Node3D
## After the show Lera comes up from behind the camera, praises the host, talks a little and goes back to have her tea.
## The host is still at the desk: the camera is his eyes, they follow her.

## The talk is over. The player looks at this point.
signal finished(looking_at: Vector3)

const NAME := "Лера"
const OWN_EYES := 60.0
const CLOSE := 25.0
## Where the eyes rest, from the base of her neck.
const FACE := Vector3(0.0, 0.03, 0.0)
## The lamp on the desk side, so that her face is not in the shadow.
const LIGHT := 2.6
@export var tea: TeaBreak
## Lets the player talk to her on the sofa.
@export var small_talk: Interactable

var _watching := false
var _eyes := Vector3.ZERO

@onready var _camera: Camera3D = $Camera
@onready var _lera: Reporter = $Lera
@onready var _talk: Talk = $Talk
@onready var _light: SpotLight3D = $Light
## The way from behind the camera to the desk.
@onready var _way: Array[Node] = $Way.get_children()


func _ready() -> void:
	_talk.line_started.connect(func(line: String) -> void: _lera.talking = OnAir.speaker_of(line) == NAME)
	_talk.line_spoken.connect(func() -> void: _lera.talking = false)
	tea.settled.connect(_settled)
	small_talk.interacted.connect(_on_small_talk)
	_let_talk(false)
	_lera.position = _way[0].position + Vector3.UP * _lera.standing_height
	_lera.turn_to(_camera.global_position)


## For a moment she copies the presenter's solemn delivery, then drops the pose.
func mimic() -> void:
	_lera.listener = _camera
	_light.look_at(_lera.global_position)
	_light.light_energy = 5.2
	_light.spot_range = 5.0
	_lera.smiling = true
	var chin := Marker3D.new()
	_lera.add_child(chin)
	chin.position = Vector3(-0.06, -0.085, 0.18)
	await _lera.take(0, chin, 0.45)
	await get_tree().create_timer(0.85, false).timeout
	await _lera.let_go(0, 0.55)
	chin.queue_free()
	_lera.smiling = false


func behind_camera(who: String) -> void:
	_lera.talking = who == NAME


func play(said: Array[String]) -> void:
	_light.light_energy = 0.0
	_light.spot_range = 3.2
	_camera.fov = OWN_EYES
	_camera.make_current()
	_eyes = _camera.global_position - _camera.global_basis.z * 2.0
	await _come_up()
	_light.look_at(_lera.global_position)
	_zoom(CLOSE, LIGHT, 1.4)
	await get_tree().create_timer(0.9, false).timeout
	await _talk.play(said.back() if not said.is_empty() else "read")
	_zoom(OWN_EYES, 0.0, 1.2)
	_lera.listener = null
	(small_talk as Remark).key = "lera_walking"
	_let_talk(true)
	tea.start(_lera)
	await get_tree().create_timer(1.3, false).timeout
	_watching = false
	finished.emit(_eyes)


## Arriving later in the day.
func skip() -> void:
	tea.start_seated(_lera)


func _come_up() -> void:
	_lera.listener = _camera
	_watching = true
	var points: Array[Vector3] = []
	for i in range(2, _way.size()):
		points.append(_way[i].position)
	_lera.walk_to(_way[1].position, points)
	await _lera.arrived


func _settled() -> void:
	var remark := small_talk as Remark
	if remark.key == "lera_walking":
		remark.key = "lera"
	_let_talk(true)


func _let_talk(yes: bool) -> void:
	small_talk.get_node("Reach").set_deferred("disabled", not yes)


## She looks up from the newspaper for a moment.
func _on_small_talk() -> void:
	var who := get_viewport().get_camera_3d()
	if _lera.reading:
		_lera.listener = who
	_lera.talking = true
	await get_tree().create_timer(1.6, false).timeout
	_lera.talking = false
	await get_tree().create_timer(2.6, false).timeout
	if not _lera.talking:
		_lera.listener = null


func _zoom(angle: float, light: float, time: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "fov", angle, time)
	tween.tween_property(_light, "light_energy", light, time)


func _process(delta: float) -> void:
	if not _watching:
		return
	_eyes = _eyes.lerp(_lera.global_position + FACE, 1.0 - exp(-3.0 * delta))
	_camera.look_at(_eyes)
