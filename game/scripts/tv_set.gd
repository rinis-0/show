class_name TvSet
extends Node3D
## A TV set: the picture on the screen, its light in the room and its sound.

## Program: the color of its light and the sound, if there is one.
const LIGHTS := {
	"snow": Color(0.8, 0.85, 0.9), "concert": Color(1.0, 0.5, 0.7), "garden": Color(0.7, 1.0, 0.8),
	"ads": Color(0.35, 0.45, 1.0), "fishing": Color(0.75, 0.9, 1.0),
	"card": Color(0.4, 0.5, 1.0), "no_programs": Color(0.3, 0.4, 1.0), "over": Color(0.3, 0.4, 1.0), "chess": Color(1.0, 0.82, 0.62),
}

@export var sounds := {}
@export var brightness := 0.7

@onready var _picture: TvProgram = $Picture/Program
@onready var _light: OmniLight3D = $Light
@onready var _sound: AudioStreamPlayer3D = $Sound
@onready var _loud := _sound.volume_db


func _ready() -> void:
	var glass := StandardMaterial3D.new()
	glass.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glass.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	glass.albedo_texture = ($Picture as SubViewport).get_texture()
	$Screen.material_override = glass
	turn_off()


func is_on() -> bool:
	return _picture.program != "off"


func show_program(channel: int, program: String) -> void:
	_picture.channel = channel
	_picture.program = program
	_light.light_color = LIGHTS[program]
	_light.light_energy = brightness
	_sound.stream = sounds.get(program)
	if _sound.stream:
		_sound.play()


## How badly the channel is caught: from 0, a clear picture, to 1, only snow.
func set_noise(noise: float) -> void:
	_picture.noise = noise
	_sound.volume_db = _loud + linear_to_db(maxf(1.0 - noise, 0.001))
	_light.light_color = LIGHTS[_picture.program].lerp(LIGHTS["snow"], noise)
	var hiss: AudioStreamPlayer3D = $Hiss
	hiss.volume_db = -8.0 + linear_to_db(maxf(noise, 0.001))
	if noise > 0.0 and not hiss.playing:
		hiss.play()
	elif noise == 0.0 and hiss.playing:
		hiss.stop()


func show_time(text: String) -> void:
	_picture.clock = text


func turn_off() -> void:
	_picture.program = "off"
	_light.light_energy = 0.0
	_sound.stop()
