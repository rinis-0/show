extends Node
## The flat of the host after the date. The evening is free: lamps, the TV set, a tape, small things.
## The bed ends the day. In the morning the same rooms are full of sun, and the front door leads to work.
## On Friday he comes home a minute before his show, and after the night the second part of the story begins.

## Channel: its program. The set remembers where it was.
const CHANNELS := [[2, "concert"], [4, "garden"], [31, "card"], [86, "ads"]]
const OUR_CHANNEL := 86
const EVENING := [22, 40]
const MORNING := [7, 30]
const FRIDAY_EVENING := [18, 59]
const SEVEN := [19, 0]
## The entrance for those who go on from a saved morning.
const AT_MORNING := "Morning"
## On Saturday the next part begins, in the same flat.
const NEXT := "res://scenes/act2_home.tscn"
## Seconds in front of the TV set until seven o'clock, until he believes what he sees, and between two thoughts.
const LAST_MINUTE := 9.0
const SURPRISE := 3.2
const NEXT_THOUGHT := 5.0
## What he has done in front of the TV set on Friday, in this order.
const FOUND := "found_86"
const NOT_THERE := "not_there"
const LOOKED := "looked_everywhere"
## Things about which he thinks differently in the morning: name, key of the remark.
const MORNING_KEYS := {"Window": "window_morning", "Phone": "phone_morning", "Fridge": "fridge_morning", "Stove": "stove_morning"}
const FRIDAY_KEYS := {"Window": "window_second", "Phone": "phone_second", "Fridge": "fridge_second", "Zucchini": "zucchini_second", "Calendar": "calendar_second"}
## He sits quietly for so long before he notices the silence, in seconds.
const QUIET := 5.0
const NIGHT_LENGTH := 2.6
## Nina calls on Thursday: after so many seconds, and she waits for so long.
const CALL_AFTER := 38.0
const CALL_PATIENCE := 28.0
## "talked" or "missed".
const CALL := "nina_called"

@export var day_yard: Texture2D
@export var morning_air: AudioStream

var _seat: Seat
var _channel := 3
var _quiet_for := 0.0
var _noticed_silence := false
var _noticed_ads := false
var _is_morning := false
var _until_call := CALL_AFTER
var _rings_for := 0.0
var _is_friday := false
var _now := EVENING
## Seven o'clock has come, and he has seen that his show is not there.
var _is_seven := false
var _has_seen := false
## The other channels where he has looked for himself.
var _searched := {}
## The tape goes on from the place where it was stopped.
var _tape_stopped_at := 0.0

@onready var _player: Player = $Screen/World/Player
@onready var _home: BakedRoom = $Screen/World/Home
@onready var _tv: TvSet = $Screen/World/TvSet
@onready var _tuner: TvTuner = $Screen/World/TvTuner
@onready var _tape: AudioStreamPlayer3D = $Screen/World/Tape
@onready var _click: AudioStreamPlayer3D = $Screen/World/Click
@onready var _objects: Node3D = $Screen/World/Objects
@onready var _phone: Phone = $Screen/World/Objects/Phone
@onready var _ring: AudioStreamPlayer3D = _phone.get_node("Ring")
@onready var _broadcast_ui: BroadcastUI = $BroadcastUI
@onready var _seats: Array[Node] = $Screen/World/Seats.get_children()
@onready var _ui: InteractionUI = $InteractionUI


func _ready() -> void:
	Passage.remember(scene_file_path)
	WarmUp.draw.call_deferred($Screen/World)
	for seat: Seat in _seats:
		seat.taken.connect(_on_seat_taken)
	_broadcast_ui.show_on_air(false)
	_broadcast_ui.show_hint("")
	_broadcast_ui.fade(false, 0.01)
	Story.known["came_home"] = true
	_show_time(EVENING)
	_ui.fade(false, 1.2)
	if Story.known.has("recorded_848"):
		_begin_friday_evening()
	elif Passage.entrance == AT_MORNING:
		_begin_morning()
		_think("morning")


func _begin_friday_evening() -> void:
	_is_friday = true
	Story.known["home_on_friday"] = true
	# The evening begins again for those who go on from a saved game.
	for done: String in [FOUND, NOT_THERE, LOOKED]:
		Story.known.erase(done)
	# The set was on this channel when he turned it off.
	_noticed_silence = true
	_noticed_ads = true
	for thing: String in FRIDAY_KEYS:
		(_objects.get_node(thing) as Remark).key = FRIDAY_KEYS[thing]
	_show_time(FRIDAY_EVENING)
	_prompt("Tv", "Включить телевизор и поймать канал")
	_think("second_evening")


func _process(delta: float) -> void:
	_wait_for_call(delta)
	if _noticed_silence or _is_morning or _seat == null or _tv.is_on() or _tape.playing:
		_quiet_for = 0.0
		return
	_quiet_for += delta
	if _quiet_for > QUIET:
		_noticed_silence = true
		_think("neighbours")


func _on_tv_used() -> void:
	if _is_friday:
		_look_for_the_show()
		return
	if _tv.is_on():
		_channel = (_channel + 1) % CHANNELS.size()
	_show_channel()


## From the sofa: only on and off.
func _on_remote_used() -> void:
	if _is_friday:
		_think("remote_friday")
		return
	if not _tv.is_on():
		_show_channel()
		return
	_tv.turn_off()
	_press_tv()


func _show_channel() -> void:
	var channel: Array = CHANNELS[_channel]
	_tv.show_program(channel[0], "chess" if _is_seven and channel[0] == OUR_CHANNEL else channel[1])
	_tv.show_time("%d:%02d" % _now)
	_press_tv()
	if channel[0] == OUR_CHANNEL and not _noticed_ads and not _is_morning:
		_noticed_ads = true
		await get_tree().create_timer(2.5, false).timeout
		if _tv.is_on() and not _is_morning:
			_think("channel_86")


## Friday: the antenna has slipped, and the channels have to be caught one by one.
func _look_for_the_show() -> void:
	if not _tv.is_on():
		_on_channel_changed(_tuner.channel)
		_think("antenna")
	_prompt("Tv", "Ловить канал")
	_tuner.open()


func _on_channel_changed(channel: int) -> void:
	for i in CHANNELS.size():
		if CHANNELS[i][0] == channel:
			_channel = i
	_show_channel()
	_prompt("Tv", "Ловить канал")


## Only a clear picture counts. Whoever turns the knob meanwhile does not miss anything.
func _on_channel_caught(channel: int) -> void:
	if channel != OUR_CHANNEL:
		_look_for_himself(channel)
	elif not Story.known.has(FOUND):
		Story.known[FOUND] = true
		_wait_for_seven()
	elif _is_seven and not _has_seen:
		_see_the_program()


func _wait_for_seven() -> void:
	_think("wait_for_seven")
	await get_tree().create_timer(LAST_MINUTE, false).timeout
	_is_seven = true
	_show_time(SEVEN)
	_tv.show_time("%d:%02d" % SEVEN)
	if CHANNELS[_channel][0] == OUR_CHANNEL:
		_show_channel()
		_prompt("Tv", "Ловить канал")
		_tuner.look_anew()
	else:
		_think("seven")


func _see_the_program() -> void:
	_has_seen = true
	await get_tree().create_timer(SURPRISE, false).timeout
	_think("chess")
	await get_tree().create_timer(NEXT_THOUGHT, false).timeout
	_think("other_channels")
	Story.known[NOT_THERE] = true
	_tuner.look_anew()


func _look_for_himself(channel: int) -> void:
	if not Story.known.has(NOT_THERE) or _searched.has(channel):
		return
	_searched[channel] = true
	_think("not_on_%d" % channel)
	if _searched.size() < CHANNELS.size() - 1:
		return
	await get_tree().create_timer(NEXT_THOUGHT, false).timeout
	Story.known[Story.MISSING_TWICE] = true
	Story.known[LOOKED] = true
	_think("monday")


func _press_tv() -> void:
	($Screen/World/TvSet/Button as AudioStreamPlayer3D).play()
	_prompt("Tv", "Переключить канал" if _tv.is_on() else "Включить телевизор")
	_prompt("Remote", "Выключить телевизор" if _tv.is_on() else "Взять пульт")


func _on_stereo_used() -> void:
	_click.global_position = _tape.global_position
	_click.pitch_scale = 0.8
	_click.play()
	if _tape.playing:
		_tape_stopped_at = _tape.get_playback_position()
		_tape.stop()
	else:
		_tape.play(_tape_stopped_at)
	_prompt("Stereo", "Выключить кассету" if _tape.playing else "Включить кассету")


## Only while the player is free: nobody calls over an open folder.
func _wait_for_call(delta: float) -> void:
	if _is_morning or _is_friday or not _player.can_move or Story.known.has(CALL):
		return
	if not _phone.waiting:
		_until_call -= delta
		if _until_call <= 0.0:
			_phone.waiting = true
			_ring.play()
			_look_again()
		return
	_rings_for += delta
	if _rings_for > CALL_PATIENCE:
		_end_call("missed", "phone_missed")


func _end_call(how: String, thought: String) -> void:
	_ring.stop()
	_phone.waiting = false
	Story.known[CALL] = how
	_phone.key = thought
	_look_again()


## The host may be looking at the telephone while it begins to ring.
func _look_again() -> void:
	if _ui.visible:
		_player.look_again()


func _on_phone_picked_up() -> void:
	_end_call("talked", "phone_after_call")
	_player.can_move = false
	_ui.hide()
	await (_phone.get_node("Talk") as Talk).play("call")
	_phone.put_down()
	_ui.show()
	_player.can_move = true


func _on_folder_closed() -> void:
	_ui.show()
	_think("folder_more" if Story.papers.size() > 1 else "folder")


func _on_bed_used() -> void:
	if _is_morning:
		_think("bed_morning")
		return
	if _is_friday and not Story.known.has(LOOKED):
		_think("tv_later" if _is_seven else "tv_first")
		return
	_player.can_move = false
	$BedSound.play()
	await _ui.fade(true, 1.4)
	if _is_friday:
		Story.known["slept_friday"] = true
		Story.day = 3
		DayCard.show_before(get_tree(), "Суббота", NEXT, AT_MORNING, "ВТОРАЯ\nСЕРИЯ")
		return
	_begin_morning()
	await get_tree().create_timer(NIGHT_LENGTH, false).timeout
	await _ui.fade(false, 2.2)
	_player.can_move = true
	_think("morning")


## Everything is prepared in the dark.
func _begin_morning() -> void:
	Story.day = 2
	Story.arrive(scene_file_path, AT_MORNING)
	_show_morning()


func _show_morning() -> void:
	_is_morning = true
	_ring.stop()
	_phone.waiting = false
	for group: String in BakedRoom.FULL:
		_home.set_lamp(group, 1.0 if group == "morning" else 0.0, 0.05)
	if _tv.is_on():
		_tv.turn_off()
	_tape.stop()
	_prompt("Tv", "Включить телевизор")
	_prompt("Remote", "Взять пульт")
	_prompt("Bed", "Осмотреть")
	_prompt("Stereo", "Включить кассету")
	for thing: String in MORNING_KEYS:
		(_objects.get_node(thing) as Remark).key = MORNING_KEYS[thing]
	for view: MeshInstance3D in $Screen/World/Home/Yard.get_children():
		var yard: StandardMaterial3D = view.mesh.surface_get_material(0).duplicate()
		yard.albedo_texture = day_yard
		yard.albedo_color = Color(1.9, 1.85, 1.75)
		view.material_override = yard
	_show_time(MORNING)
	$Air.stream = morning_air
	$Air.play()
	_objects.get_node("DoorEvening/Reach").disabled = true
	_objects.get_node("WayOut/Reach").disabled = false
	_player.global_transform = ($Screen/World/WakeUp as Marker3D).global_transform


func _show_time(time: Array) -> void:
	_now = time
	($Screen/World/Home/WallClock as WallClock).show_time(time[0], time[1])
	($Screen/World/Home/AlarmClock as Label3D).text = "%d:%02d" % time


func _think(key: String) -> void:
	var thoughts: Remark = _objects.get_node("Thoughts")
	thoughts.key = key
	thoughts.interact()


func _prompt(thing: String, text: String) -> void:
	(_objects.get_node(thing) as Interactable).prompt = text


func _on_seat_taken(seat: Seat) -> void:
	_seat = seat
	_player.sit(seat.place)
	_free_seats(false)
	_ui.idle_hint = "Встать с дивана"
	_ui.show_prompt(null)


func _on_player_stand_requested() -> void:
	_player.stand(_seat.beside)
	_seat = null
	_free_seats(true)
	_ui.idle_hint = ""
	_ui.show_prompt(null)


func _free_seats(free: bool) -> void:
	for seat: Seat in _seats:
		seat.set_free(free)
