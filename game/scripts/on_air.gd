class_name OnAir
extends Node3D
## The show as the audience sees it: the camera, the host, the lamps of the set and the canned sounds.
## The opening and the news both happen here.

@export var ui: BroadcastUI
## Off while the audience is watching: only the lamps of the set are left.
@export var room_lights: Array[Light3D] = []
## Stands where the picture is taken from, so it is hidden while on air.
@export var behind_camera: Array[Node3D] = []

const OFF_SCREEN := "Голос за кадром"
const SEAT := Vector3(3.3, Host.STANDING_HEIGHT - 0.37, -5.35)
const SEAT_VIEW := Vector3(3.2, 1.16, -1.6)

@onready var camera: TvCamera = $Camera
@onready var host: Host = $Host


func _ready() -> void:
	ui.line_spoken.connect(func() -> void: host.talking = false)


func start() -> void:
	_set_on_air(true)
	ui.show_on_air(true)
	camera.make_current()


func stop() -> void:
	_set_on_air(false)
	ui.show_on_air(false)
	host.hide()
	for sound: AudioStreamPlayer in $Sounds.get_children():
		hush(sound.name, 0.4)


## The host at the desk, a little to the right: the answers and the prompter need room.
func show_desk(angle := 20.0) -> void:
	host.show()
	host.sit(SEAT)
	camera.cut(SEAT_VIEW, SEAT + Vector3(-0.3, -0.1, 0.0), angle)


func say(line: String) -> void:
	host.talking = not line.begins_with(OFF_SCREEN) and not ui.skipping
	await ui.speak(line)
	host.talking = false


func sound(sound_name: String) -> void:
	var player: AudioStreamPlayer = $Sounds.get_node(sound_name)
	player.volume_db = player.get_meta("level", 0.0)
	player.play()


func hush(sound_name: String, time: float) -> void:
	var player: AudioStreamPlayer = $Sounds.get_node(sound_name)
	if player.playing:
		var tween := create_tween()
		tween.tween_property(player, "volume_db", -60.0, time)
		tween.tween_callback(player.stop)


func _set_on_air(on_air: bool) -> void:
	$Lights.visible = on_air
	for light in room_lights:
		light.visible = not on_air
	for prop in behind_camera:
		prop.visible = not on_air
