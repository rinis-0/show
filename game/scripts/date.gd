class_name Date
extends Node3D
## The date in the cafe: Nina waits at the table, they order, talk, and at seven the host asks to turn on
## his channel. The show is not there. The camera is the eyes of the host: they follow whoever speaks.

## The player has the eyes of the host again and still sits at the table.
signal finished(looking_at: Vector3)

const NINA := "Нина"
const WAITRESS := "Официантка"
const OWN_EYES := 58.0
const CLOSE := 33.0
const BOTH := 40.0
const TV_ANGLE := 5.6
## Where the eyes rest, from the base of the neck.
const FACE := Vector3(0.0, 0.01, 0.0)
const CHANNEL := 86
const LEFT := 0
const RIGHT := 1
## Degrees per mouse pixel, and how far the host turns his head.
const MOUSE := 0.12
const HEAD_LIMIT := Vector2(75.0, 40.0)
## The remote control in the palm, along the fingers.
const IN_HAND := Transform3D(Vector3.BACK, Vector3.RIGHT, Vector3.UP, Vector3(0.028, -0.07, 0.0))
const LATER := ["Полчаса спустя", "Двадцать минут спустя"]
## From seven o'clock on everybody answers a little later.
const LATE := 0.5
const HINT_LOOK := "Мышь: осмотреться"

@export var ui: BroadcastUI
@export var tv: TvSet
@export var clock: WallClock
@export var evening: Evening
@export var radio: AudioStreamPlayer3D
@export var bell: AudioStreamPlayer3D
@export var later: Label

## What the player has ordered: the node with this name is on the table.
var _dish := "Coffee"
var _watching: Node3D
var _eyes := Vector3.ZERO
## The player turns the head with the mouse.
var _free := false
var _turned := Vector2.ZERO

@onready var _camera: Camera3D = $Camera
@onready var _nina: Person = $Nina
@onready var _waitress: Person = $Waitress
@onready var _talk: Talk = $Talk
@onready var _light: OmniLight3D = $FaceLight
@onready var _dishes: Node3D = $Dishes


func _ready() -> void:
	_talk.line_started.connect(_on_line_started)
	_talk.line_spoken.connect(_be_quiet)
	_talk.part_started.connect(_on_part_started)
	_dishes.hide()
	$Napkin.hide()
	$Waitress/Notepad.hide()
	$Remote.hide()
	later.hide()
	clock.show_time(18, 10)
	_seat_nina()
	_put(_waitress, $Places/Counter)


## Nina sees the player at the door.
func wave() -> void:
	await _nina.take(RIGHT, $Hands/Wave, 0.5)
	for i in 3:
		await create_tween().tween_property($Hands/Wave, "position:x", 0.06 * (1 - i % 2 * 2), 0.22).as_relative().finished
	_nina.take(RIGHT, $Hands/NinaRight, 0.7)


func look_at_player(player: Node3D) -> void:
	_nina.listener = player
	_waitress.listener = player


func play() -> void:
	_camera.make_current()
	_nina.listener = _camera
	_eyes = _nina.global_position + FACE
	_camera.fov = OWN_EYES
	_look(_nina, CLOSE + 6.0, 1.6)
	await _wait(1.0)
	await _talk.play("hello")
	await _call_waitress()
	$Waitress/Notepad.show()
	_waitress.take(LEFT, $Waitress/Notepad/Left, 0.5)
	_waitress.take(RIGHT, $Waitress/Notepad/Right, 0.5)
	await _talk.play("order")
	await _cut_to_later(LATER[0], _serve)
	await _talk.play("dinner")
	await _turn_on_tv()
	await _wait_for_show()
	await _see_fishing()
	await _cut_to_later(LATER[1], _get_dark)
	await _wait(1.2)
	await _call_waitress()
	await _talk.play("leave")
	_send_away_waitress()
	await _wait(0.6)
	_look(_nina, CLOSE, 1.2)
	await _talk.play("sorry")
	await _say_goodbye()
	finished.emit(_eyes)


## Everything has been said, and she has left.
func skip() -> void:
	_nina.hide()
	_serve()
	_get_dark()
	_show_leftovers()
	radio.stop()
	tv.show_program(CHANNEL, "fishing")
	Story.known[Story.MISSING_ONCE] = true


func tv_is_on() -> bool:
	return tv.is_on()


func _serve() -> void:
	evening.hour = 0.85
	clock.show_time(18, 50)
	_dishes.show()
	for dish in ["Borsch", "Cutlet", "Coffee"]:
		_dishes.get_node(dish).visible = dish == _dish
	_put(_waitress, $Places/Counter)
	$Waitress/Notepad.hide()
	_waitress.let_go(LEFT, 0.1)
	_waitress.let_go(RIGHT, 0.1)
	_look(_nina, CLOSE + 4.0, 0.0)


func _turn_on_tv() -> void:
	await _call_waitress()
	$Remote.show()
	_waitress.take(LEFT, $Waitress/RemoteWrist, 0.4)
	await _talk.play("remote")
	_waitress.listener = null
	_waitress.turn_to(tv.global_position)
	_turn_nina(tv)
	await _wait(0.5)
	_cut_to_tv(TV_ANGLE + 3.4)
	create_tween().tween_property(radio, "volume_db", -50.0, 0.8).finished.connect(radio.stop)
	tv.show_time("18:56")
	for step: Array in [[1, "concert", 0.9], [2, "garden", 0.9], [3, "snow", 0.35], [17, "snow", 0.3], [41, "snow", 0.3], [70, "snow", 0.3], [85, "snow", 0.6], [CHANNEL, "ads", 2.6]]:
		tv.show_program(step[0], step[1])
		await _wait(step[2])
	clock.show_time(18, 56)
	_waitress.listener = _camera
	_waitress.turn_to(_camera.global_position)
	await _wait(0.4)
	_look(_waitress, BOTH, 0.0)
	await _talk.play("channel")
	_send_away_waitress()


## Three minutes are three short moments here. The player looks around: at her, at the clock, at the TV.
func _wait_for_show() -> void:
	_turn_nina(_camera)
	_look(_nina, CLOSE + 4.0, 1.0)
	tv.show_time("18:57")
	clock.show_time(18, 57)
	await _talk.play("wait")
	_turn_nina(tv)
	_zoom(OWN_EYES, 0.0, 1.0)
	_free = true
	_turned = Vector2.ZERO
	ui.show_hint(HINT_LOOK)
	for minute: int in [58, 59]:
		clock.show_time(18, minute)
		tv.show_time("18:%d" % minute)
		await _wait(5.0)
	ui.show_hint("")
	_free = false


func _see_fishing() -> void:
	_talk.delay = LATE
	tv.show_time("18:59")
	_cut_to_tv(TV_ANGLE)
	_zoom(TV_ANGLE - 0.6, 0.0, 6.0)
	await _wait(2.4)
	tv.show_time("19:00")
	clock.show_time(19, 0)
	await _wait(1.8)
	tv.show_program(CHANNEL, "fishing")
	Story.known[Story.MISSING_ONCE] = true
	await _wait(4.2)
	_nina.take(LEFT, $Hands/Fringe, 0.6)
	_look(_nina, CLOSE, 0.0)
	await _wait(1.4)
	_nina.take(LEFT, $Hands/NinaLeft, 0.8)
	_turn_nina(_camera)
	await _talk.play("fish")


func _get_dark() -> void:
	evening.hour = 2.0
	evening.is_empty = true
	# Nobody notices that it still shows seven.
	clock.show_time(19, 0)
	for food: Node3D in _dishes.find_children("Food*", "", true, false):
		food.hide()
	_cut_to_tv(TV_ANGLE + 1.5)
	_turn_nina(tv)


func _say_goodbye() -> void:
	_nina.let_go(LEFT)
	_nina.let_go(RIGHT)
	await _nina.stand_up()
	var points: Array[Vector3] = []
	for place in $WayOut.get_children():
		points.append(place.global_position)
	_nina.listener = null
	_look(_nina, BOTH, 1.0)
	_nina.walk_to(points.pop_front(), points)
	await _wait(2.6)
	# She has gone past the table. The host does not look back.
	_watching = null
	await _nina.arrived
	bell.play()
	_nina.hide()
	_show_leftovers()
	_look($Napkin, BOTH + 8.0, 2.0)
	await _wait(2.6)
	_zoom(OWN_EYES, 0.0, 1.0)
	await _wait(1.0)
	_watching = null


func _show_leftovers() -> void:
	$Napkin.show()


## She comes out from behind the counter while the host looks at Nina.
func _call_waitress() -> void:
	_put(_waitress, $Places/Hall)
	_waitress.listener = _camera
	_waitress.walk_to($Places/Table.global_position)
	await _wait(1.3)
	_look(_waitress, BOTH, 1.4)
	if _waitress.global_position.distance_to($Places/Table.global_position + Vector3.UP * _waitress.standing_height) > 0.1:
		await _waitress.arrived


func _send_away_waitress() -> void:
	$Remote.hide()
	_waitress.let_go(LEFT, 0.3)
	_waitress.listener = null
	_waitress.walk_to($Places/Hall.global_position)
	await _waitress.arrived
	_put(_waitress, $Places/Counter)
	_waitress.listener = _camera


func _on_line_started(line: String) -> void:
	var who := OnAir.speaker_of(line)
	_nina.talking = who == NINA
	_waitress.talking = who == WAITRESS
	if who == NINA and _watching != _nina:
		_look(_nina, BOTH, 0.8)
	elif who == WAITRESS and _watching != _waitress:
		_look(_waitress, BOTH, 0.8)


func _be_quiet() -> void:
	_nina.talking = false
	_waitress.talking = false


func _on_part_started(part: String) -> void:
	match part:
		"order_borsch":
			_dish = "Borsch"
		"order_cutlet":
			_dish = "Cutlet"
		"leave_off":
			tv.turn_off()
		"sorry":
			_turn_nina(_camera)
		"phone":
			_write_number()


func _write_number() -> void:
	_nina.take(RIGHT, $Hands/Pen, 0.6)
	await _wait(0.8)
	var pen := create_tween()
	for i in 6:
		pen.tween_property($Hands/Pen, "position:x", 0.05 if i % 2 == 0 else -0.05, 0.3).as_relative()
	await pen.finished
	$Napkin.show()
	_nina.take(RIGHT, $Hands/NinaRight, 0.6)


func _seat_nina() -> void:
	_put(_nina, $Places/Nina)
	_nina.sit_down($Places/NinaSeat.global_position, 0.01)
	_nina.take(LEFT, $Hands/NinaLeft, 0.01)
	_nina.take(RIGHT, $Hands/NinaRight, 0.01)


## At the TV she turns with the whole body: it is behind her.
func _turn_nina(to: Node3D) -> void:
	_nina.listener = to
	if to == tv:
		_nina.turn_to(_nina.position + Vector3(1.0, 0.0, 0.35))
		_nina.let_go(RIGHT)
	else:
		_nina.turn_to(_nina.position + Vector3.BACK)
		_nina.take(RIGHT, $Hands/NinaRight)


func _put(who: Person, at: Node3D) -> void:
	who.position = at.position + Vector3.UP * who.standing_height
	who.rotation.y = at.rotation.y
	who.turn_to(who.position + at.basis.z)


## A black screen with a few words, like between the chapters of a comic.
func _cut_to_later(text: String, change: Callable) -> void:
	ui.fade(true, 0.8)
	await _wait(1.0)
	change.call()
	later.text = text
	later.show()
	await _wait(1.8)
	later.hide()
	ui.fade(false, 0.8)
	await _wait(0.6)


## Time 0 is a cut.
func _look(at: Node3D, angle: float, time: float) -> void:
	_watching = at
	var is_person := at is Person
	if time <= 0.0:
		_eyes = _point_of(at)
		_camera.fov = angle
		_light.light_energy = 0.35 if is_person else 0.0
	else:
		_zoom(angle, 0.35 if is_person else 0.0, time)


func _cut_to_tv(angle: float) -> void:
	_look(tv, angle, 0.0)


func _point_of(at: Node3D) -> Vector3:
	return at.global_position + (FACE if at is Person else Vector3.ZERO)


func _zoom(angle: float, light: float, time: float) -> void:
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_camera, "fov", angle, time)
	tween.tween_property(_light, "light_energy", light, time)


## The speed of the player does not change this pause, unlike BroadcastUI.wait.
func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout


func _input(event: InputEvent) -> void:
	if _free and event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_turned = (_turned - event.screen_relative * MOUSE * Settings.mouse).clamp(-HEAD_LIMIT, HEAD_LIMIT)


func _process(delta: float) -> void:
	if $Remote.visible:
		$Remote.global_transform = _waitress.hand(LEFT).global_transform * IN_HAND
	if not _camera.current:
		return
	if _watching:
		_eyes = _eyes.lerp(_point_of(_watching), 1.0 - exp(-3.5 * delta))
	_camera.look_at(_eyes)
	if _free:
		_camera.global_basis = Basis(Vector3.UP, deg_to_rad(_turned.x)) * _camera.global_basis * Basis(Vector3.RIGHT, deg_to_rad(_turned.y))
