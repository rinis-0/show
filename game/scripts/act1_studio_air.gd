extends Node
## The first episode: the opening and the news on air, where the player answers for the host,
## then the reporter comes to talk, and the player is free to walk around the studio
## and to watch the tape with the show.

@onready var _player: Player = $Screen/World/Location/Player
@onready var _ui: InteractionUI = $InteractionUI
@onready var _broadcast: Broadcast = $Screen/World/Broadcast
@onready var _visit: Visit = $Screen/World/Visit
@onready var _music: Music = $Music
@onready var _seat: Marker3D = $Screen/World/HostSeat
@onready var _beside_seat: Marker3D = $Screen/World/BesideSeat


func _ready() -> void:
	_ui.hide()
	_player.can_move = false


func _on_intro_finished() -> void:
	_player.sit(_seat)
	_broadcast.play()


func _on_broadcast_finished(said: Array[String]) -> void:
	_music.stay_under_speech()
	_visit.play(said)


func _on_visit_finished(looking_at: Vector3) -> void:
	_player.look_at_point(looking_at)
	_player.can_move = true
	_music.come_forward()
	_player.look_through_own_eyes()
	_ui.idle_hint = "Встать из-за стола"
	_ui.show()
	_ui.show_prompt(null)


func _on_player_stand_requested() -> void:
	_player.stand(_beside_seat)
	_ui.idle_hint = ""
	_ui.show_prompt(null)


func _on_replay_started() -> void:
	_player.can_move = false
	_ui.hide()
	_music.leave()


func _on_replay_tape_stopped() -> void:
	_music.end_show()
	_music.come_forward()


func _on_replay_finished() -> void:
	_player.can_move = true
	_ui.show()
