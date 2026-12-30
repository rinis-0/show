extends Node
## The first episode: the opening and the news on air, where the player answers for the host,
## then the reporter comes to talk, and the player is free to walk around the studio
## and to watch the tape with the show. Whoever comes in from another location finds the show over.

## The player has been told how to walk.
const CAN_WALK := "can_walk"
## The table in the cafe, and the name it is booked for: "anton" or "show".
const TABLE := "table"
const SHIFT = preload("res://scripts/studio_shift.gd")
const SHOW_OVER := "show_847"
const ANSWERS_847 := "answers_847"

var _shift: SHIFT

@onready var _player: Player = $Screen/World/Location/Player
@onready var _ui: InteractionUI = $InteractionUI
@onready var _menu: PauseMenu = $PauseMenu
@onready var _broadcast_ui: BroadcastUI = $BroadcastUI
@onready var _on_air: OnAir = $Screen/World/OnAir
@onready var _intro: BroadcastIntro = $Screen/World/Intro
@onready var _entrances: Node3D = $Screen/World/Entrances
@onready var _broadcast: Broadcast = $Screen/World/Broadcast
@onready var _visit: Visit = $Screen/World/Visit
@onready var _phone: Phone = $Screen/World/Objects/Phone
@onready var _music: Music = $Music
@onready var _room_sounds: RoomSounds = $Screen/World/RoomSounds
@onready var _seat: Marker3D = $Screen/World/HostSeat
@onready var _beside_seat: Marker3D = $Screen/World/BesideSeat


func _ready() -> void:
	Passage.remember(scene_file_path)
	_broadcast.beat_requested.connect(_intro.perform)
	_broadcast.break_started.connect(_visit.mimic)
	_broadcast.break_started.connect(func() -> void: _on_air.speaker_changed.connect(_visit.behind_camera))
	_broadcast.break_ended.connect(func() -> void: _on_air.speaker_changed.disconnect(_visit.behind_camera))
	# The way to the other places is only for those who make the game.
	$Screen/World/Objects/ToOffice/Reach.disabled = not OS.is_debug_build()
	_shift = SHIFT.new()
	$Screen/World.add_child(_shift)
	_shift.begin(_ui)
	_phone.waiting = not Story.known.has(TABLE)
	($TapeErrand as TapeErrand).begin()
	($BucketRequest as BucketRequest).begin()
	# After the shapes of the walls are counted.
	WarmUp.draw.call_deferred($Screen/World)
	if Passage.entrance != "":
		Broadcast.put_answers(Story.known.get(ANSWERS_847, []))
		_begin_after_show(_entrances.get_node(Passage.entrance))
		_shift.wrap()
		_shift.free_floor()
		return
	_ui.hide()
	_player.can_move = false
	_menu.can_skip = true
	_broadcast_ui.show_hint("")
	_intro.play()


func _begin_after_show(place: Marker3D) -> void:
	Story.known[SHOW_OVER] = true
	_broadcast_ui.show_on_air(false)
	_broadcast_ui.show_hint("")
	_broadcast_ui.fade(false, 0.7)
	_on_air.sound("Hum")
	_room_sounds.begin()
	_visit.skip()
	_player.global_transform = place.global_transform
	_player.look_through_own_eyes()
	_music.come_forward(2.0)
	_teach_walking()


func _on_pause_menu_skip_requested() -> void:
	Passage.go(get_tree(), scene_file_path, "Desk")


func _on_intro_finished() -> void:
	_player.sit(_seat)
	_broadcast.play()


func _on_broadcast_finished(said: Array[String]) -> void:
	_room_sounds.begin()
	_music.stay_under_speech()
	_shift.wrap()
	_visit.play(said)


func _on_visit_finished(looking_at: Vector3) -> void:
	_menu.can_skip = false
	_player.look_at_point(looking_at)
	_player.can_move = true
	_music.come_forward()
	_player.look_through_own_eyes()
	Story.known[SHOW_OVER] = true
	Story.known[ANSWERS_847] = Broadcast.answers()
	Story.arrive(scene_file_path, "Desk")
	_ui.idle_hint = "Встать из-за стола"
	_ui.show()
	_ui.show_prompt(null)
	_shift.free_floor()


## The reservation is optional and still uses the two names recognized at the cafe.
func _on_phone_picked_up() -> void:
	var talk: Talk = _phone.get_node("Talk")
	var dialing: AudioStreamPlayer3D = _phone.get_node("Dialing")
	_player.can_move = false
	_ui.hide()
	_music.stay_under_speech(1.0)
	dialing.play()
	await dialing.finished
	talk.part_started.connect(func(part: String) -> void: if part != "order": Story.known[TABLE] = part)
	await talk.play("order")
	_phone.put_down()
	_music.come_forward()
	_ui.show()
	_player.can_move = true


func _teach_walking() -> void:
	if Story.day == 1 and not Story.known.has(CAN_WALK):
		Story.known[CAN_WALK] = true
		_ui.show_keys()


func _on_player_stand_requested() -> void:
	_teach_walking()
	_player.stand(_beside_seat)
	_ui.idle_hint = ""
	_ui.show_prompt(null)


func _on_replay_started() -> void:
	_player.can_move = false
	_ui.hide()
	_room_sounds.end()
	_music.leave()


func _on_replay_tape_stopped() -> void:
	_room_sounds.begin()
	_music.end_show()
	_music.come_forward()


func _on_replay_finished() -> void:
	_player.can_move = true
	_ui.show()
