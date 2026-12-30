extends Node
## One Thursday shift. Only the live studio starts it, never a tape, dream or flashback.
## No errand waits for a member of the crew.

const WORKER = preload("res://scripts/studio_worker.gd")
const WORDS := "res://dialogue/act1_shift.json"
const BOOTH := Vector3(7.46, 0, -4.1)
const AISLE := Vector3(7.51, 0, -1.32)
const HALL := Vector3(7.56, 0, 1.15)

var _words: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORDS))
var _finished := false
var _exchange := false
var _editing: Tween
var _desk: Vector3
var _ui: InteractionUI

@onready var _room: SubViewport = get_parent()
@onready var _director: WORKER = _room.get_node("Palych")
@onready var _operator: WORKER = _room.get_node("Operator")
@onready var _corner: EditingCorner = _room.get_node("EditingCorner")
@onready var _right: Marker3D = _corner.get_node("HandRight")
@onready var _player: Player = _room.get_node("Location/Player")
@onready var _door: Door = _room.get_node("Location/CommonCorridor/StudioDoor")
@onready var _lera_reach: Remark = _room.get_node("Objects/Lera")
@onready var _lera: Reporter = _room.get_node("Visit/Lera")


func begin(ui: InteractionUI) -> void:
	_ui = ui
	_desk = _right.position
	_room.get_node("Objects/Editor").interacted.connect(_handle_tape)
	_room.get_node("Objects/Ledger").interacted.connect(_check_journal)
	_room.get_node("Broadcast").break_started.connect(_focus_camera)
	_operator.look(Vector3(0, 1.32, 0.45))
	_director.look(Vector3(-0.45, 1.03, 0.8))
	if Passage.entrance.is_empty():
		_operator.reach(Vector3(-0.03, 1.27, 0.39), Vector3(0.24, 1.14, 0.36), 0.55)
		_edit_sequence()


func _focus_camera() -> void:
	_operator.look(Vector3(-0.2, 1.35, 0.48))
	await _operator.reach(Vector3(-0.11, 1.27, 0.44), Vector3(0.17, 1.3, 0.39), 0.55)
	await _operator.reach(Vector3(-0.12, 1.32, 0.43), Vector3(0.17, 1.28, 0.38), 0.65)


func wrap() -> void:
	_finished = true
	_pack_camera()
	_edit_sequence()
	_director.look(Vector3(0.38, 1.02, 0.64))
	await _director.reach(Vector3(-0.25, 0.84, 0.40), Vector3(0.16, 0.9, 0.35), 0.8)
	await _director.reach(Vector3(-0.25, 0.88, 0.38), Vector3(0.23, 0.83, 0.41), 0.55)
	await _director.release()


func free_floor() -> void:
	_edit_sequence()
	_check_tripod()
	_chat_by_camera()
	await _wait(0.65)
	if not Story.known.has(TapeErrand.HAS_TAPE):
		await _chat("ready", _director, _player, 8.0)
	await _wait(3.0)
	await _director.leave_console(_room.get_node("Location/Studio/ControlCorner/Chair"), _room.get_node("Location"))
	await _director.walk(BOOTH, _player)
	await _director.walk(AISLE, _player)
	await _cross_door(HALL)
	await _director.walk(Vector3(9.4, 0, 1.12), _player)
	await _director.walk(Vector3(9.4, 0, 1.68), _player)
	_director.look(Vector3(0, 1.65, 1.0))
	await _wait(21.0)
	await _director.walk(HALL, _player)
	await _cross_door(AISLE)
	await _chat("copies", _director, _corner.editor, 4.0)
	await _director.walk(BOOTH, _player)
	await _director.walk(Vector3(7.46, 0, -5.05), _player)
	_director.look(_director.to_local(Vector3(7.25, 1.95, -7.0)))
	await _wait(2.2)
	# Checks his pockets and takes one last look at the deck.
	_director.look(Vector3(-0.24, 0.91, 0.16))
	await _director.reach(Vector3(-0.23, 1.05, 0.16), Vector3(0.18, 1.16, 0.2), 0.8)
	await _wait(0.8)
	await _director.release()
	await _wait(6.0)
	await _director.walk(BOOTH, _player)
	await _director.walk(AISLE, _player)
	await _cross_door(HALL)
	await _director.walk(Vector3(13.45, 0, 1.2), _player)
	# The hall may be in the camera frustum but behind the studio wall.
	while _visible_at_exit():
		await _wait(0.3)
	_director.hide()
	_director.remark.get_node("Reach").set_deferred("disabled", true)


func _visible_at_exit() -> bool:
	var camera: Camera3D = _player.get_node("Head/Camera")
	var head := _director.global_position + Vector3.UP * 1.55
	if not camera.is_position_in_frustum(head):
		return false
	var ray := PhysicsRayQueryParameters3D.create(camera.global_position, head)
	ray.exclude = [_player.get_rid(), _director.get_node("Body").get_rid()]
	return _director.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


func _cross_door(destination: Vector3) -> void:
	# Recheck after a swing in case the player was closing the door.
	while not _door.is_open:
		_door.interact()
		await _wait(_door.swing_time)
	await _director.walk(destination, _player)


func _process(_delta: float) -> void:
	_director.remark.global_position = _director.global_position + Vector3.UP * (0.9 + 0.25 * _director.pose.rise)
	_operator.remark.global_position = _operator.global_position + Vector3.UP * 0.95
	_lera_reach.global_position = _lera.global_position - Vector3.UP * 0.28


func _pack_camera() -> void:
	_operator.look(Vector3(0.12, 0.87, 0.32))
	await _operator.reach(Vector3(-0.08, 1.09, 0.34), Vector3(0.18, 1.16, 0.42), 1.1)
	await _operator.reach(Vector3(-0.08, 1.06, 0.35), Vector3(0.22, 1.11, 0.4), 0.55)
	await _wait(0.6)
	await _operator.release()


func _check_tripod() -> void:
	await _wait(6.0)
	_operator.look(Vector3(0, 0.96, 0.42))
	await _operator.reach(Vector3(-0.09, 1.04, 0.32), Vector3(0.13, 1.08, 0.3), 0.8)
	await _operator.reach(Vector3(-0.09, 1.02, 0.32), Vector3(0.19, 1.03, 0.28), 0.55)
	await _wait(0.55)
	await _focus_camera()
	await _wait(2.0)
	await _operator.release()
	_operator.look(Vector3(-0.55, 1.45, 1.0))


func _chat_by_camera() -> void:
	await _wait(15.0)
	if _lera.reading and not _lera.listener:
		await _chat("lens", _operator, _lera, 4.7)


## A single subtitle slot. An interaction can replace a line and cancels its reply.
func _chat(key: String, first: Node3D, second: Node3D, radius: float) -> void:
	if _exchange or not _ui.can_remark() or not _player.can_move:
		return
	_exchange = true
	var speaker := first
	for line: String in _words[key]:
		if not _ui.can_remark() or not _player.can_move or speaker.global_position.distance_to(_player.global_position) > radius:
			break
		if speaker == _lera and (_lera.listener or not _lera.reading):
			break
		if speaker != _player:
			speaker.set("talking", true)
		_ui.show_remark(line)
		var ticket := _ui.remark_id
		var voice := clampf(line.length() / InteractionUI.LETTERS_PER_SECOND, 0.9, 2.8)
		await _wait(voice)
		if speaker != _player:
			speaker.set("talking", false)
		await _wait(2.15 + line.length() * 0.05 - voice)
		if _ui.remark_id != ticket:
			break
		speaker = second
	_exchange = false


## A new task takes over from the current wrist position without delaying a handoff.
func _edit_sequence() -> void:
	_start_edit()
	for pass_number in (3 if _finished else 2):
		_editing.tween_interval(0.8 + pass_number * 2.1)
		_key(Vector3(-0.07, 0.04, 0.05))
		_key(Vector3(0.01, 0.035, -0.02))
		_editing.tween_property(_right, "position", _desk, 0.48)
		_editing.tween_interval(3.2)


func _start_edit() -> void:
	if _editing:
		_editing.kill()
	_editing = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _key(offset: Vector3) -> void:
	_editing.tween_property(_right, "position", _desk + offset, 0.38)
	_editing.tween_property(_right, "position", _desk + offset + Vector3.DOWN * 0.033, 0.14)


func _handle_tape() -> void:
	_start_edit()
	if Story.known.has(TapeErrand.HAS_TAPE) and not Story.known.has(TapeErrand.GIVEN):
		_key(Vector3(0.11, 0.08, 0.1))
		_editing.tween_interval(0.6)
	else:
		_editing.tween_interval(1.7)
	_editing.tween_property(_right, "position", _desk, 0.5)
	_editing.tween_callback(_edit_sequence)


func _check_journal() -> void:
	if Story.known.has(TapeErrand.GIVEN) and not Story.known.has(TapeErrand.SIGNED):
		_start_edit()
		_key(Vector3(0.12, 0.02, 0.0))
		_editing.tween_interval(0.9)
		_editing.tween_property(_right, "position", _desk, 0.5)
		_editing.tween_callback(_edit_sequence)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout
