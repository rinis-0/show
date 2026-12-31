class_name OnAir
extends Node3D
## The show as the audience sees it: the camera, the host, the lamps of the set and the canned sounds.
## The opening and the news both happen here.

## Somebody begins to say a line: the name, or empty for the host. "-" when nobody talks.
signal speaker_changed(who: String)

@export var ui: BroadcastUI
## Its baked light belongs to the room, so it is almost off while the audience is watching.
@export var room: BakedPlace
## The round stage has its own baked light: its lamps stay, what the hall gives it goes.
@export var stage: BakedPlace
## Off while the audience is watching: only the lamps of the set are left.
@export var room_lights: Array[Light3D] = []
## Stands where the picture is taken from, so it is hidden while on air.
@export var behind_camera: Array[Node3D] = []
## Somebody who has been invited, and the name in the lines.
@export var guest: Person
@export var guest_name := ""

const SEAT := Vector3(3.3, Host.STANDING_HEIGHT - 0.37, -5.35)
const SEAT_VIEW := Vector3(3.2, 1.16, -1.6)
## Pictures of the host at the desk: the angle of the camera, what it looks at from the seat
## and the angle after a slow zoom.
const VIEWS := {
	"desk": [20.0, Vector3(-0.3, -0.1, 0.0), 19.0],
	"close": [12.5, Vector3(-0.06, 0.02, 0.0), 11.6],
	"wide": [21.0, Vector3(-0.3, -0.06, 0.0), 27.0],
	"guest": [14.5, Vector3(0.96, -0.08, 0.1), 13.6],
	"both": [24.0, Vector3(0.22, -0.16, 0.0), 22.5],
}
const ZOOM_TIME := 9.0
## What is left of the light of the room while on air: the corners are dark, but they are there.
const ROOM_ON_AIR := 0.12

## Sounds that are fading out: name and tween.
var _hushed := {}
var missing_sounds: Array[String] = []

var pace := 1.0:
	set(value):
		pace = value
		camera.pace = value
		host.pace = value
		ui.viewfinder.slow_motion = 1.0 - value

@onready var camera: TvCamera = $Camera
@onready var host: Host = $Host


func _ready() -> void:
	ui.line_spoken.connect(_on_line_spoken)


## A recorded show looks the same, but nothing is live.
func start(recorded := false) -> void:
	_set_on_air(true)
	ui.show_on_air(true, recorded)
	camera.make_current()


func stop() -> void:
	_set_on_air(false)
	ui.show_on_air(false)
	host.hide()
	for sound: AudioStreamPlayer in $Sounds.get_children():
		hush(sound.name, 0.4)


## The host at the desk. In "desk" he is a little to the right: the answers and the photos need room.
func show_desk(view := "desk") -> void:
	host.show()
	host.sit(SEAT)
	camera.cut(SEAT_VIEW, SEAT + VIEWS[view][1], VIEWS[view][0])
	camera.zoom(VIEWS[view][2], SEAT + VIEWS[view][1], ZOOM_TIME)


## The host says the line, or somebody else if the line begins with a name.
func say(line: String) -> void:
	host.talking = speaker_of(line) == "" and not ui.skipping
	if guest:
		guest.talking = speaker_of(line) == guest_name and not ui.skipping
	speaker_changed.emit("-" if ui.skipping else speaker_of(line))
	await ui.speak(line)
	_on_line_spoken()


func _on_line_spoken() -> void:
	host.talking = false
	if guest:
		guest.talking = false
	speaker_changed.emit("-")


## The host says what the player has just chosen. It is not written again.
func say_chosen(text: String) -> void:
	host.talking = true
	await ui.wait(clampf(text.length() * 0.03, 0.9, 2.2))
	host.talking = false


## "Name: line". Empty if there is no name.
static func speaker_of(line: String) -> String:
	var who := line.get_slice(": ", 0)
	return "" if who == line or who.contains(" ") else who


func sound(sound_name: String) -> void:
	if sound_name in missing_sounds:
		return
	var player: AudioStreamPlayer = $Sounds.get_node(sound_name)
	_stop_hushing(sound_name)
	player.volume_db = player.get_meta("level", 0.0)
	player.play()


func hush(sound_name: String, time: float) -> void:
	var player: AudioStreamPlayer = $Sounds.get_node(sound_name)
	if player.playing:
		_stop_hushing(sound_name)
		var tween := create_tween()
		_hushed[sound_name] = tween
		tween.tween_property(player, "volume_db", -60.0, time)
		tween.tween_callback(player.stop)


func _stop_hushing(sound_name: String) -> void:
	if _hushed.has(sound_name):
		_hushed[sound_name].kill()
		_hushed.erase(sound_name)


func _set_on_air(on_air: bool) -> void:
	$Lights.visible = on_air
	for group: String in room.groups:
		room.dim(group, ROOM_ON_AIR if on_air else 1.0)
	stage.dim("hall", ROOM_ON_AIR if on_air else 1.0)
	for light in room_lights:
		light.visible = not on_air
	for prop in behind_camera:
		prop.visible = not on_air
