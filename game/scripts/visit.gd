class_name Visit
extends Node3D
## Lera comes up to the desk while Anton can already stand up and walk.
## StudioShift owns the subtitles and calls her away for tea after the exchange.

const NAME := "Лера"

@export var tea: TeaBreak
## Lets the player talk to her on the sofa.
@export var small_talk: Interactable

@onready var _lera: Reporter = $Lera
@onready var _light: SpotLight3D = $Light
## The way from behind the camera to the desk.
@onready var _way: Array[Node] = $Way.get_children()


func _ready() -> void:
	tea.settled.connect(_settled)
	small_talk.interacted.connect(_on_small_talk)
	_let_talk(false)
	_lera.position = _way[0].position + Vector3.UP * _lera.standing_height
	_lera.turn_to($Desk.global_position)


## For a moment she copies the presenter's solemn delivery, then drops the pose.
func mimic() -> void:
	_lera.listener = get_viewport().get_camera_3d()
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


func come_up(player: Player) -> void:
	_light.light_energy = 0.0
	_lera.listener = null
	await _come_up()
	_lera.listener = player.get_node("Head")


func to_editor(editor: Node3D) -> void:
	_light.light_energy = 0.0
	_lera.listener = null
	(small_talk as Remark).key = "lera_editing"
	_let_talk(true)
	var route: Array[Vector3] = [Vector3(4.14, 0, -1.46)]
	if _lera.global_position.z < -5.0:
		route.push_front(Vector3(2.44, 0, -3.1))
		_lera.walk_to(Vector3(2.4, 0, -5.6), route)
	else:
		_lera.walk_to(Vector3(2.44, 0, -3.1), route)
	await _lera.arrived
	_lera.turn_to(editor.global_position)
	_lera.listener = editor


func go_for_tea() -> void:
	_lera.listener = null
	(small_talk as Remark).key = "lera_walking"
	_let_talk(true)
	tea.start(_lera, true)


## Arriving later in the day.
func skip() -> void:
	tea.start_seated(_lera)


func _come_up() -> void:
	_lera.listener = get_viewport().get_camera_3d()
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
	if _lera.reading and not _lera.talking:
		_lera.listener = null
