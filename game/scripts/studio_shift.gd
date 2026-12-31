extends Node
## Thursday blocking and the two days of conversations heard on the studio floor.
## No errand waits for a member of the crew.

const BREAK = preload("res://scripts/studio_break.gd")
const WORKER = preload("res://scripts/studio_worker.gd")
const WORDS := "res://dialogue/act1_shift.json"
const BOOTH := Vector3(7.46, 0, -4.1)
const AISLE := Vector3(7.51, 0, -1.32)
const HALL := Vector3(7.56, 0, 1.15)
const EXIT := Vector3(13.45, 0, 1.2)
const CHAIR := Vector3(5.04, 0, -0.82)
const BEHIND := Vector3(4.99, 0, -2.42)
const CROSSING := Vector3(7.48, 0, -2.45)
const DECK := Vector3(7.38, 0, -4.85)

var _words: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORDS))
var _finished := false
var _exchange := false
var _heard := {}
var _equipment: BREAK
var _mix: Tween
var _at_editor := false
var _reply_pending := false
var _joining := false
var _leaving := false
var _normal_prompt: String
var _errand: TapeErrand
var _choices: TalkUI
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
	_errand = _room.get_node("../../TapeErrand")
	_choices = _room.get_node("../../TalkUI")
	_normal_prompt = _lera_reach.prompt
	_lera_reach.remark_requested.connect(_join)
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
	await _wait(7.0)
	await _idle_floor()
	await _chat(_words["break"], 10.0)
	await _director.leave_console(_room.get_node("Location/Studio/ControlCorner/Chair"), _room.get_node("Location"))
	await _director.walk(BOOTH, _player)
	await _director.walk(AISLE, _player)
	await _open_door()
	await _director.walk(HALL, _player)
	await _director.walk(Vector3(9.4, 0, 1.12), _player)
	await _director.walk(Vector3(9.4, 0, 1.68), _player)
	_director.look(Vector3(0, 1.65, 1.0))
	await _wait(9.0)
	await _director.walk(Vector3(9.4, 0, 1.12), _player)
	await _director.walk(EXIT, _player)
	_disappear(_director, _director.remark)


func _disappear(person: Node3D, reach: Remark) -> void:
	reach.get_node("Reach").set_deferred("disabled", true)
	var camera: Camera3D = _player.get_node("Head/Camera")
	var head := Vector3(EXIT.x, 1.55, EXIT.z)
	while camera.is_position_in_frustum(head):
		var ray := PhysicsRayQueryParameters3D.create(camera.global_position, head)
		ray.exclude = [_player.get_rid()]
		var hit := person.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit and not person.is_ancestor_of(hit.collider):
			break
		await _wait(0.3)
	person.hide()


func _open_door() -> void:
	# Recheck after a swing in case the player was closing the door.
	while not _door.is_open:
		_door.interact()
		await _wait(_door.swing_time)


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
	while not _leaving:
		await _operator.reach(Vector3(-0.102, 1.166, 0.253), Vector3(0.102, 1.166, 0.253), 0.66)
		await _wait(1.4)
		await _operator.reach(Vector3(-0.099, 1.174, 0.26), Vector3(0.099, 1.165, 0.25), 0.24)
		await _wait(0.8)
	_equipment.set_process(false)
	var game: Node3D = _operator.get_node("PocketGame")
	create_tween().tween_property(game, "position", Vector3(-0.15, 1.01, 0.13), 0.55)
	create_tween().tween_property(_operator.pose, "grip", 0.0, 0.55)
	await _operator.reach(Vector3(-0.185, 0.97, 0.095), Vector3(0.16, 1.03, 0.14), 0.55)
	game.hide()
	await _operator.release()
	_operator.remark.get_node("Reach").set_deferred("disabled", true)
	for i in 2:
		_operator.pose.feet[i] = _operator.to_global(WORKER.FOOT * Vector3(-1 if i == 0 else 1, 1, 1))
	await _operator.walk(Vector3(5.1, 0, -3.52), _player)
	await _operator.walk(CROSSING, _player)
	await _operator.walk(AISLE, _player)
	await _open_door()
	await _operator.walk(HALL, _player)
	await _operator.walk(EXIT, _player)
	_disappear(_operator, _operator.remark)


## No one takes the player's camera. Walking away also ends Anton's side of the talk.
func _wrap_talk(reaction: String) -> void:
	await _wait(0.35)
	if not Story.known.has(TapeErrand.HAS_TAPE):
		await _chat(_words["music"] + _words["ready"], 8.0)
	if not reaction.is_empty() and _in_range(_operator, 5.2) and not _reply_pending and not Story.known.has(TapeErrand.HAS_TAPE):
		await _visit.come_up(_player)
		await _idle_floor()
		await _chat(_words[reaction], 5.2)
		var remarks: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dialogue/act1_lera.json"))
		if not Story.known.has(TapeErrand.HAS_TAPE) and not _reply_pending:
			await _chat(remarks[reaction], 3.4, _lera)
	await _visit.to_editor(_corner.editor)
	_at_editor = true
	await _idle_floor()
	await _chat(_words["edit"], 8.5)
	_lera_reach.prompt = _words["join_prompt"]
	_lera_reach.key = "lera_join"
	_player.look_again()
	_murmur()
	_close_shift()


func _free() -> bool:
	return not _exchange and not _reply_pending and _player.can_move and _ui.can_remark()


func _idle_floor() -> void:
	while not _free() or _joining:
		await _wait(0.2)


func _join(_line: String) -> void:
	if _lera_reach.key != "lera_join" or _joining:
		return
	_joining = true
	var ticket := _ui.remark_id
	_lera.listener = _player.get_node("Head")
	while ticket == _ui.remark_id and _player.can_move and not _ui.can_remark():
		await _wait(0.1)
	if ticket == _ui.remark_id and _free() and _in_range(_lera, 3.0):
		var heard := await _chat(_words["join"], 3.5, _lera)
		if heard and _free() and _in_range(_lera, 3.0):
			_lera_reach.key = "lera_editing"
			_lera_reach.prompt = _normal_prompt
			_player.look_again()
			_player.can_move = false
			_ui.hide()
			var options: Array[String] = []
			options.assign(_words["choices"])
			var answer := await _choices.choose(options)
			_ui.show()
			_player.can_move = true
			var lines: Array = ["Антон: " + options[answer]]
			lines.append_array(_words["replies"][answer])
			await _chat(lines, 3.5, _lera)
	_lera.listener = _corner.editor
	_joining = false


## Keep the same timbres as the subtitles, but local to the two speakers.
func _murmur() -> void:
	var pair: Array[Person] = [_lera, _corner.editor]
	var voices: Array[AudioStreamPlayer3D] = []
	for person in pair:
		var voice := AudioStreamPlayer3D.new()
		voice.stream = preload("res://assets/sounds/voice.wav")
		voice.volume_db = -20.0
		voice.unit_size = 1.8
		voice.max_distance = 7.0
		person.add_child(voice)
		voices.append(voice)
	var turn := 0
	while _at_editor:
		await _wait(randf_range(0.65, 1.7))
		if not _at_editor or _joining or not _free():
			continue
		var speaker := pair[turn]
		var voice := voices[turn]
		var pitch: float = Murmur.HEIGHTS["Лера" if turn == 0 else "Монтажер"]
		speaker.talking = true
		for i in randi_range(3, 8):
			if not _at_editor or _joining or not _free():
				break
			voice.pitch_scale = pitch * randf_range(0.91, 1.08)
			voice.play()
			await _wait(randf_range(0.13, 0.24))
		speaker.talking = false
		turn = 1 - turn
	for voice in voices:
		voice.queue_free()


## Count only time spent in the room. A replay, a phone call or the optional
## conversation must never use up Anton's chance to deliver the tape.
func _close_shift() -> void:
	var elapsed := 0.0
	var asked := 0
	while elapsed < 42.0 or not Story.known.has(TapeErrand.GIVEN):
		await _wait(0.5)
		if not _free() or _joining:
			continue
		elapsed += 0.5
		if not _leaving and elapsed >= 29.0:
			_leaving = true
			await _chat(_words["high_score"], 7.5)
		if Story.known.has(TapeErrand.GIVEN) or elapsed < 16.0 * (asked + 1):
			continue
		var prompts: Array = _words["in_hand" if Story.known.has(TapeErrand.HAS_TAPE) else "reminders"]
		await _chat([prompts[asked]], 20.0)
		asked += 1
		if asked == prompts.size() and not Story.known.has(TapeErrand.GIVEN):
			await _idle_floor()
			_end_talk()
			await _fetch()
			await _idle_floor()
			if not Story.known.has(TapeErrand.SIGNED):
				await _chat(_words["collected"], 20.0)
	await _wait(6.0)
	while _operator.global_position.x < 9.0 or _director.global_position.x < 10.0:
		await _wait(0.4)
	await _idle_floor()
	_end_talk()
	await _chat(_words["done" if Story.known.has(TapeErrand.HAS_READY) else "closing"], 10.0)
	await _stand_editor()
	await _go_home(_corner.editor, _room.get_node("Objects/Editor"))
	await _wait(6.0)
	await _idle_floor()
	_lera.listener = _player.get_node("Head")
	if not _heard.has("farewell"):
		await _chat(_words["farewell"], 20.0, _lera)
	_lera.listener = null
	await _go_home(_lera, _lera_reach)


func _end_talk() -> void:
	_at_editor = false
	_lera_reach.key = "lera_editing"
	_lera_reach.prompt = _normal_prompt
	_lera.listener = null
	_lera_reach.get_node("Reach").set_deferred("disabled", true)


func _walk(person: Person, points: Array[Vector3]) -> void:
	var route: Array[Vector3] = []
	for point in points:
		route.append((person.get_parent() as Node3D).to_local(point))
	var first := route[0]
	route.remove_at(0)
	person.walk_to(first, route)
	await person.arrived


func _go_home(person: Person, reach: Remark) -> void:
	await _walk(person, [BEHIND, CROSSING, AISLE])
	await _open_door()
	await _walk(person, [HALL, EXIT])
	_disappear(person, reach)


func _stand_editor() -> void:
	_room.get_node("Objects/Editor/Reach").set_deferred("disabled", true)
	var editor := _corner.editor
	editor.listener = null
	editor.at_desk = false
	editor.let_go(0, 0.3)
	await editor.let_go(1, 0.3)
	await editor.stand_up(0.85)


func _fetch() -> void:
	var editor := _corner.editor
	await _stand_editor()
	await _walk(editor, [BEHIND, CROSSING])
	if not Story.known.has(TapeErrand.HAS_TAPE):
		await _walk(editor, [DECK])
		editor.turn_to(_corner.to_local(_room.get_node("Objects/Recorder").global_position))
		await _idle_floor()
		await editor.take(1, _room.get_node("Objects/Recorder"), 0.55)
		await _idle_floor()
	if Story.known.has(TapeErrand.HAS_TAPE):
		# Anton can still take it from the recorder while the editor is on his way.
		await editor.let_go(1, 0.2)
		await _meet_anton()
	_errand.collected_by_editor()
	var cassette: Cassette = preload("res://scenes/cassette.tscn").instantiate()
	cassette.title = TapeErrand.RAW_TITLE
	editor.hand(1).add_child(cassette)
	cassette.position.y = -0.09
	await editor.let_go(1, 0.45)
	await _back_to_aisle()
	await _walk(editor, [BEHIND, CHAIR])
	editor.turn_to(editor.position + Vector3.BACK)
	await editor.sit_down(_corner.get_node("Seat").position, 0.85)
	editor.take(0, _corner.get_node("HandLeft"), 0.4)
	await editor.take(1, _room.get_node("Objects/EditorSlot"), 0.45)
	cassette.queue_free()
	_room.get_node("Objects/EditorSlot/In").play()
	editor.at_desk = true
	await editor.take(1, _right, 0.35)
	_room.get_node("Objects/Editor/Reach").set_deferred("disabled", false)


func _back_to_aisle() -> void:
	if _corner.editor.global_position.z > 0.0:
		await _walk(_corner.editor, [HALL])
		await _open_door()
		await _walk(_corner.editor, [AISLE])
	await _walk(_corner.editor, [CROSSING])


func _meet_anton() -> void:
	var editor := _corner.editor
	editor.listener = _player.get_node("Head")
	while true:
		await _idle_floor()
		var at := _player.global_position * Vector3(1, 0, 1)
		var here := editor.global_position * Vector3(1, 0, 1)
		if here.distance_to(at) < 1.5 and (at.z > 0.0) == (here.z > 0.0):
			editor.turn_to(_corner.to_local(at))
			await editor.take(1, _player.hand, 0.45)
			if _free() and editor.global_position.distance_to(_player.get_node("Head").global_position) < 1.65:
				break
			await editor.let_go(1, 0.25)
			continue
		if here.z > 0.0 and at.z <= 0.0:
			await _back_to_aisle()
		elif here.z <= 0.0 and at.z > 0.0:
			await _walk(editor, [CROSSING, AISLE])
			await _open_door()
			await _walk(editor, [HALL])
		else:
			await _walk(editor, [at.move_toward(here, 0.85)])
	editor.listener = null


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
		if not _free() or _joining:
			quiet = 0.0
			continue
		# A fast player can finish the errand and reach the door before the others leave.
		if _at_editor and not _heard.has("farewell") and Story.known.has(TapeErrand.HAS_READY) \
				and _player.global_position.z > 0.0:
			_heard["farewell"] = true
			await _chat(_words["farewell"], 20.0, _lera)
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
	if Story.known.has(TapeErrand.SENT):
		if not Story.known.has("table"):
			return _nearby(["booking"])
	elif Story.known.has(TapeErrand.HAS_READY):
		return _nearby(["box"])
	elif Story.known.has(TapeErrand.SIGNED):
		return _nearby(["collect"])
	return ""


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
func _chat(lines: Array, radius: float, partner: Node3D = null) -> bool:
	if _exchange:
		return false
	_exchange = true
	var heard := 0
	for line: String in lines:
		var speaker := _speaker(line)
		if not _ui.can_remark() or not _player.can_move or not _in_range(speaker, radius):
			break
		if partner and not _in_range(partner, radius):
			break
		if speaker == _lera and not partner and not _lera_free():
			break
		if _at_editor and speaker == _corner.editor and not _joining:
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
		heard += 1
	if _corner.editor.listener == _lera:
		_corner.editor.listener = null
	_exchange = false
	return heard == lines.size()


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
