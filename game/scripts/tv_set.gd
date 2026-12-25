class_name TvSet
extends Node3D
## The TV set in the cafe: the picture on the screen, its light in the room and its sound.

## Program: the color of its light and the sound, if there is one.
const LIGHTS := {
	"snow": Color(0.8, 0.85, 0.9), "concert": Color(1.0, 0.5, 0.7), "garden": Color(0.7, 1.0, 0.8),
	"ads": Color(0.35, 0.45, 1.0), "fishing": Color(0.75, 0.9, 1.0),
	"card": Color(0.4, 0.5, 1.0), "chess": Color(1.0, 0.82, 0.62),
}

@export var sounds := {}
@export var brightness := 0.7

@onready var _picture: TvProgram = $Picture/Program
@onready var _light: OmniLight3D = $Light
@onready var _sound: AudioStreamPlayer3D = $Sound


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


func show_time(text: String) -> void:
	_picture.clock = text


func turn_off() -> void:
	_picture.program = "off"
	_light.light_energy = 0.0
	_sound.stop()
