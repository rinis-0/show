extends Node
## The first episode: the opening and the news on air, where the player answers for the host,
## then the player is free to walk around the studio.

@onready var _player: Player = $Screen/World/Location/Player
@onready var _ui: InteractionUI = $InteractionUI
@onready var _broadcast: Broadcast = $Screen/World/Broadcast
@onready var _music: Music = $Music
@onready var _seat: Marker3D = $Screen/World/HostSeat
@onready var _beside_seat: Marker3D = $Screen/World/BesideSeat


func _ready() -> void:
	_ui.hide()
	_player.can_move = false


func _on_intro_finished() -> void:
	_player.sit(_seat)
	_music.stay_under_speech()
	_broadcast.play()


func _on_broadcast_finished(_said: Array[String]) -> void:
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
