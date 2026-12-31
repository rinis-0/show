extends Node
## The first episode: the opening and the news on air, where the player answers for the host,
## then the reporter talks as the player is free to walk around the studio
## and to watch the tape with the show. Whoever comes in from another location finds the show over.

## The player has been told how to walk.
const CAN_WALK := "can_walk"
## Optional reservation at the cafe.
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
	# Leave room for the cassette after show 847, including after a replay.
	_music.cues = {
		preload("res://assets/music/show/news.ogg"): preload("res://assets/music/847/news.ogg"),
		preload("res://assets/music/show/quiz.ogg"): preload("res://assets/music/847/quiz.ogg"),
		preload("res://assets/music/show/fair.ogg"): preload("res://assets/music/847/fair.ogg"),
		preload("res://assets/music/show/pigeons.ogg"): preload("res://assets/music/847/pigeons.ogg"),
	}
	_on_air.get_node("Sounds/Laughter").set_meta("level", -11.0)
	_room_sounds.missing = ["Air"]
	_on_air.missing_sounds = ["Hum"]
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
	_player.global_transform = place.global_transform
	_player.look_through_own_eyes()
	if Story.day > 1:
		_visit.skip()
		_music.come_forward(2.0)
	else:
		_music.stop()
	_teach_walking()


func _on_pause_menu_skip_requested() -> void:
	Passage.go(get_tree(), scene_file_path, "Desk")


func _on_intro_finished() -> void:
	_player.sit(_seat)
	_broadcast.play()


func _on_broadcast_finished(said: Array[String]) -> void:
	_room_sounds.begin()
	_shift.wrap()
	_menu.can_skip = false
	_player.can_move = true
	_music.stop()
	_music.end_show(0.1)
	_player.look_through_own_eyes()
	Story.known[SHOW_OVER] = true
	Story.known[ANSWERS_847] = Broadcast.answers()
	Story.arrive(scene_file_path, "Desk")
	_ui.idle_hint = "Встать из-за стола"
	_ui.show()
	_ui.show_prompt(null)
	_shift.free_floor(said.back() if not said.is_empty() else "read")


## The cafe also recognizes the old booking under the name of the show.
func _on_phone_picked_up() -> void:
	var talk: Talk = _phone.get_node("Talk")
	var dialing: AudioStreamPlayer3D = _phone.get_node("Dialing")
	_player.can_move = false
	_ui.hide()
	_shift.duck_deck(true)
	dialing.play()
	await dialing.finished
	await talk.play("order")
	Story.known[TABLE] = "anton"
	_phone.put_down()
	_shift.duck_deck(false)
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
	_shift.duck_deck(true)


func _on_replay_tape_stopped() -> void:
	_room_sounds.begin()
	_music.end_show()
	_shift.duck_deck(false)


func _on_replay_finished() -> void:
	_player.can_move = true
	_ui.show()
