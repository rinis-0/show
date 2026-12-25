class_name Haunting
extends Node3D
## What the dream does under stress. Nothing jumps out and nobody comments on it: the player may miss all of it.
## 2: somebody stands at the end of the corridor with his back to the player. Whoever comes close finds nobody.
## 3: he faces the player. The TV set is on air, papers hang in the office.
## 4: he is nearer every time the player looks away. All screens are on air, and there is a queue on the ceiling.

const DOUBLE := preload("res://scenes/dream_double.tscn")
const CORRIDOR := "corridor"
const OFFICE := "office"
## The corridor bends, see corridor() in tools/blender/places/dreams.py.
const CORRIDOR_START := 5.14
const CORRIDOR_LENGTH := 13.86
## Where he stands, from 0 to 1, and how much nearer he gets.
const FAR_END := 0.8
const STEP := 0.13
const NEAREST := 5.5
## Closer than this the lamps go down and he is gone.
const TOO_CLOSE := 4.2
## Seconds without a look at him.
const LOOKED_AWAY := 0.7
## Seconds between the sounds of an audience.
const AUDIENCE_WAIT := Vector2(18.0, 34.0)

@export var walk: DreamWalk
@export var place: BakedPlace
@export var player: Player

var _level := 0
var _passerby: DreamDouble
var _where := FAR_END
var _gone := false
var _unseen := 0.0
var _queue: Array[DreamDouble] = []
var _energy := {}
var _audience_in := 9.0

@onready var _camera: Camera3D = player.get_node("Head/Camera")
@onready var _screens: LiveScreens = $LiveScreens
@onready var _papers: HangingPapers = $Papers
@onready var _lamps: Array[Node] = $Lamps.get_children()


func _ready() -> void:
	# The test slider works while the game is paused.
	process_mode = PROCESS_MODE_ALWAYS
	for lamp: Light3D in _lamps:
		_energy[lamp] = lamp.light_energy
	_screens.place = place
	_screens.player = player
	_set_level(Gloom.stress)
	_screens.show_now()


func _process(delta: float) -> void:
	if _level != Gloom.stress:
		_set_level(Gloom.stress)
	for lamp: Light3D in _lamps:
		var level: float = place.lamps.get(_group_of(lamp), 0.0) if _level > 1 else 0.0
		lamp.light_energy = _energy[lamp] * level
		lamp.visible = level > 0.01
	var in_office: bool = place.lamps.get(OFFICE, 0.0) > 0.01
	_papers.visible = _level >= 3 and in_office
	_papers.light = place.lamps.get(OFFICE, 0.0)
	for guest in _queue:
		guest.visible = _level >= 4 and in_office
		guest.set_process(guest.visible)
	if get_tree().paused or _level < 2:
		return
	_move_passerby(delta)
	_play_audience(delta)


func _set_level(level: int) -> void:
	_level = level
	_gone = false
	_where = FAR_END
	if level >= 2 and not _passerby:
		_passerby = _new_guest(self)
	if level >= 4 and _queue.is_empty():
		for spot: Node3D in $Queue.get_children():
			var guest := _new_guest(spot)
			guest.appear(Vector3.ZERO, 0.0)
			guest.listener = _camera
			_queue.append(guest)
	if _passerby:
		_passerby.visible = level >= 2
		_passerby.listener = _camera if level >= 3 else null
		_put_passerby()
	_screens.go_on_air(clampi(level - 2, 0, 2))


func _new_guest(parent: Node3D) -> DreamDouble:
	var guest: DreamDouble = DOUBLE.instantiate()
	guest.process_mode = PROCESS_MODE_PAUSABLE
	parent.add_child(guest)
	return guest


func _group_of(lamp: Node) -> String:
	return String(lamp.name).to_lower().rstrip("0123456789")


func _put_passerby() -> void:
	var at := _in_corridor(_where)
	var facing := 0.0
	if _level >= 3:
		var ahead := _in_corridor(_where - 0.15) - at
		facing = atan2(ahead.x, ahead.z)
	_passerby.appear(at, facing)


func _in_corridor(part: float) -> Vector3:
	return Vector3(2.5 + 1.35 * sin(TAU * part) * pow(sin(PI * part), 2.0), 0.0, CORRIDOR_START + CORRIDOR_LENGTH * part)


func _move_passerby(delta: float) -> void:
	_passerby.set_process(_passerby.visible)
	if _gone:
		# He is there again when the player has gone back.
		if player.global_position.z < CORRIDOR_START - 1.0 and not _is_seen():
			_gone = false
			_where = FAR_END
			_put_passerby()
			_passerby.show()
		return
	var distance := player.global_position.distance_to(_in_corridor(_where))
	if distance < TOO_CLOSE:
		_leave()
		return
	_unseen = 0.0 if _is_seen() else _unseen + delta
	if _level >= 4 and _unseen > LOOKED_AWAY and player.global_position.z > CORRIDOR_START:
		var next := _where - STEP
		if player.global_position.distance_to(_in_corridor(next)) > NEAREST and next > 0.1:
			_where = next
			_put_passerby()
			_unseen = 0.0


func _is_seen() -> bool:
	for height: float in [0.2, 1.0, 1.75]:
		if _camera.is_position_in_frustum(_passerby.global_position * Vector3(1, 0, 1) + Vector3.UP * height):
			return true
	return false


## One long breath of the lamps, not a flicker.
func _leave() -> void:
	_gone = true
	var breath := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	breath.set_pause_mode(Tween.TWEEN_PAUSE_STOP)
	breath.tween_method(_sigh, 1.0, 0.0, 1.0)
	breath.tween_callback(_passerby.hide)
	breath.tween_interval(0.5)
	breath.tween_method(_sigh, 0.0, 1.0, 2.4)


func _sigh(left: float) -> void:
	walk.sighs[CORRIDOR] = left


## A recorded audience, far away in the nearest screen that is on air.
func _play_audience(delta: float) -> void:
	_audience_in -= delta
	if _level < 3 or _audience_in > 0.0:
		return
	_audience_in = randf_range(AUDIENCE_WAIT.x, AUDIENCE_WAIT.y)
	var sound: AudioStreamPlayer3D = $Applause if _level == 3 else $Laughter
	var nearest: Node3D = $Voices/Flat
	if _level >= 4:
		for voice: Node3D in $Voices.get_children():
			if voice.global_position.distance_to(player.global_position) < nearest.global_position.distance_to(player.global_position):
				nearest = voice
	sound.global_position = nearest.global_position
	sound.play()
