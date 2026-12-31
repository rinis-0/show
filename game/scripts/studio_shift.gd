extends Node
## Thursday blocking and the two days of conversations heard on the studio floor.
## No errand waits for a member of the crew.

const BREAK = preload("res://scripts/studio_break.gd")
const WORKER = preload("res://scripts/studio_worker.gd")
const WORDS := "res://dialogue/act1_shift.json"
const BOOTH := Vector3(7.46, 0, -4.1)
const AISLE := Vector3(7.51, 0, -1.32)
const HALL := Vector3(7.56, 0, 1.15)

var _words: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORDS))
var _finished := false
var _exchange := false
var _heard := {}
var _equipment: BREAK
var _mix: Tween
var _at_editor := false
var _reply_pending := false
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
@onready var _visit: Visit = _room.get_node("Visit")
@onready var _lera: Reporter = _room.get_node("Visit/Lera")


func begin(ui: InteractionUI) -> void:
	_ui = ui
	_desk = _right.position
	_equipment = BREAK.new()
	_room.add_child(_equipment)
	_room.get_node("Objects/Editor").remark_requested.connect(_editor_request)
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
	_director.look(_director.to_local(_equipment.global_position))
	await _wait(2.15)
	await _director.reach(Vector3(-0.49, 0.96, 0.38), Vector3(0.2, 0.86, 0.37), 0.7)
	await _director.reach(Vector3(-0.52, 0.906, 0.4), Vector3(0.2, 0.86, 0.37), 0.2)
	_equipment.press_play()
	await _wait(0.25)
	await _director.release()


func free_floor(reaction := "") -> void:
	_edit_sequence()
	_play_game()
	_wrap_talk(reaction)
	_background()
	await _wait(10.0)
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
	await _chat(_words["copies"], 4.5)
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


func duck_deck(quiet: bool) -> void:
	if _mix:
		_mix.kill()
	_mix = create_tween()
	_mix.tween_property(_equipment.deck, "volume_db", -24.0 if quiet else BREAK.PLAY_DB, 0.35)


func _play_game() -> void:
	await _wait(3.2)
	var turn := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await turn.tween_property(_operator, "rotation:y", _operator.rotation.y - 1.15, 1.1).finished
	_operator.look(Vector3(-0.16, 0.91, 0.13))
	await _operator.reach(Vector3(-0.185, 0.97, 0.095), Vector3(0.16, 1.03, 0.14), 0.55)
	_equipment.handheld(_operator)
	create_tween().tween_property(_operator.pose, "grip", 1.0, 0.66)
	_operator.look(Vector3(0, 1.25, 0.31))
	while true:
		await _operator.reach(Vector3(-0.102, 1.166, 0.253), Vector3(0.102, 1.166, 0.253), 0.66)
		await _wait(1.4)
		await _operator.reach(Vector3(-0.099, 1.174, 0.26), Vector3(0.099, 1.165, 0.25), 0.24)
		await _wait(0.8)


## No one takes the player's camera. Walking away also ends Anton's side of the talk.
func _wrap_talk(reaction: String) -> void:
	await _wait(0.35)
	if not Story.known.has(TapeErrand.HAS_TAPE):
		await _chat(_words["music"] + _words["ready"], 8.0)
	if not reaction.is_empty() and _in_range(_operator, 5.2) and not _reply_pending and not Story.known.has(TapeErrand.HAS_TAPE):
		await _visit.come_up(_player)
		await _chat(_words[reaction], 5.2)
		var remarks: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dialogue/act1_lera.json"))
		if not Story.known.has(TapeErrand.HAS_TAPE) and not _reply_pending:
			await _chat(remarks[reaction] + remarks["plan"], 3.4, _lera)
	await _visit.to_editor(_corner.editor)
	_at_editor = true
	# She stays by the editing chair long enough to finish the cut together.
	for i in 65:
		await _wait(1.0)
		if i >= 22 and Story.known.has(TapeErrand.SENT) and not _exchange:
			break
	while _exchange or _reply_pending:
		await _wait(0.4)
	_at_editor = false
	_visit.go_for_tea()


## A response to the actual request. Drop it if another action takes priority.
func _editor_request(_line: String) -> void:
	if Story.known.has(TapeErrand.HAS_TAPE) or _heard.has("tape_reply") or _reply_pending:
		return
	_reply_pending = true
	var ticket := _ui.remark_id
	while ticket == _ui.remark_id and _player.can_move and not _ui.can_remark():
		await _wait(0.1)
	_reply_pending = false
	if ticket != _ui.remark_id or Story.known.has(TapeErrand.HAS_TAPE) or not _player.can_move:
		return
	if _in_range(_lera, 7.0):
		_heard["tape_reply"] = true
		await _chat(_words["tape_reply"], 7.0, _lera)


func memory(ui: InteractionUI) -> void:
	_ui = ui
	set_process(false)
	await _chat(_words["guests"], 8.0)


func friday(ui: InteractionUI) -> void:
	_ui = ui
	# Friday has its own blocking and interaction areas.
	set_process(false)
	_background()


func weekend(reaction: String) -> void:
	await _chat(_words["end"] + _words["friday_" + reaction], 8.0)


## Only count time on the floor. Pick the next exchange from the current errand,
## so there is no backlog of instructions when a tape or a menu closes.
func _background() -> void:
	var quiet := 0.0
	while true:
		await _wait(0.5)
		if _exchange or _reply_pending or not _player.can_move or not _ui.can_remark():
			quiet = 0.0
			continue
		quiet += 0.5
		if quiet < 6.0:
			continue
		var key := _next_exchange()
		if key.is_empty():
			continue
		_heard[key] = true
		quiet = 0.0
		await _chat(_words[key], 7.0)


func _next_exchange() -> String:
	if Story.day == 2:
		if Story.known.has("recorded_848"):
			return _nearby(["weekend"])
		if Story.known.has("talked_after_tape"):
			return _nearby(["chair"])
		return _nearby(["friday"])
	if _at_editor:
		var talk := _nearby(["edit", "again"])
		if not talk.is_empty():
			return talk
	if Story.known.has(TapeErrand.SENT):
		if not Story.known.has("table") and _lera.reading:
			return _nearby(["booking", "tea"])
		return _nearby(["tea", "cut"])
	if Story.known.has(TapeErrand.HAS_READY):
		return _nearby(["box"])
	if Story.known.has(TapeErrand.SIGNED):
		return _nearby(["collect"])
	if Story.known.has(TapeErrand.HAS_TAPE):
		return _nearby(["cut", "tea"])
	return _nearby(["game", "lens", "coffee", "cut", "tea"])


func _nearby(keys: Array) -> String:
	for key: String in keys:
		if _heard.has(key):
			continue
		var nearby := true
		for line: String in _words[key]:
			var person := _speaker(line)
			if not _in_range(person, 6.5) or (person == _lera and not _lera_free()):
				nearby = false
				break
		if nearby:
			return key
	return ""


func _lera_free() -> bool:
	return _at_editor or (_lera.reading and not _lera.listener)


func _speaker(line: String) -> Node3D:
	match OnAir.speaker_of(line):
		"Палыч": return _director
		"Витя": return _operator
		"Лера": return _lera
		"Монтажер": return _corner.editor
	return _player


func _in_range(person: Node3D, radius: float) -> bool:
	return person.is_visible_in_tree() and person.global_position.distance_to(_player.global_position) <= radius


## An interaction immediately replaces the subtitle and cancels any remaining replies.
func _chat(lines: Array, radius: float, partner: Node3D = null) -> void:
	if _exchange:
		return
	_exchange = true
	for line: String in lines:
		var speaker := _speaker(line)
		if not _ui.can_remark() or not _player.can_move or not _in_range(speaker, radius):
			break
		if partner and not _in_range(partner, radius):
			break
		if speaker == _lera and not partner and not _lera_free():
			break
		if _at_editor and speaker == _corner.editor:
			_corner.editor.listener = _lera
		if speaker != _player:
			speaker.set("talking", true)
		var duration := 1.05 + line.length() * 0.045
		_ui.show_remark(line, duration)
		var ticket := _ui.remark_id
		var voice := clampf(line.length() / InteractionUI.LETTERS_PER_SECOND, 0.8, 3.2)
		await _wait(voice)
		if speaker != _player:
			speaker.set("talking", false)
		if _ui.remark_id != ticket:
			break
		await _wait(duration + 0.14 - voice)
		if _ui.remark_id != ticket:
			break
	if _corner.editor.listener == _lera:
		_corner.editor.listener = null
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
