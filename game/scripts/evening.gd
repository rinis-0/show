class_name Evening
extends Node
## It gets dark behind the window: the sun, the sky and the lamps between day and night.

const SUN := [Color(1.0, 0.86, 0.62), Color(1.0, 0.5, 0.24), Color(0.3, 0.3, 0.5)]
const SUN_ENERGY := [2.3, 1.5, 0.0]
const SKY_TOP := [Color(0.16, 0.38, 0.72), Color(0.2, 0.2, 0.42), Color(0.012, 0.016, 0.045)]
const SKY_LOW := [Color(0.72, 0.78, 0.8), Color(0.98, 0.5, 0.28), Color(0.05, 0.055, 0.11)]
const AMBIENT := [Color(1.0, 0.8, 0.66), Color(1.0, 0.68, 0.56), Color(0.62, 0.62, 0.9)]
const AMBIENT_ENERGY := [0.42, 0.34, 0.2]
## How much brighter the lamps seem.
const LAMPS := [1.0, 1.5, 2.3]
const AWNING := [0.42, 0.2, 0.03]

@export var sun: DirectionalLight3D
@export var environment: WorldEnvironment
@export var lamps: Node3D
@export var awning: Node3D
## Windows and street lamps that are lit after dark.
@export var night_lights: Node3D

## 0 is the late afternoon, 1 the sunset, 2 the night.
var hour := 0.0:
	set(value):
		hour = value
		_show()

var _lamp_energy := {}


func _ready() -> void:
	for lamp in lamps.get_children():
		if lamp is OmniLight3D:
			_lamp_energy[lamp] = lamp.light_energy
	_show()


func _show() -> void:
	sun.light_color = _between(SUN)
	sun.light_energy = _between(SUN_ENERGY)
	sun.visible = sun.light_energy > 0.01
	var air := environment.environment
	air.ambient_light_color = _between(AMBIENT)
	air.ambient_light_energy = _between(AMBIENT_ENERGY)
	var sky: ProceduralSkyMaterial = air.sky.sky_material
	sky.sky_top_color = _between(SKY_TOP)
	sky.sky_horizon_color = _between(SKY_LOW)
	sky.ground_horizon_color = _between(SKY_LOW)
	for lamp: OmniLight3D in _lamp_energy:
		lamp.light_energy = _lamp_energy[lamp] * _between(LAMPS)
	for part: MeshInstance3D in awning.get_children():
		var cloth := part.get_active_material(0) as ShaderMaterial
		if cloth and cloth.get_shader_parameter("emission_color") != null:
			cloth.set_shader_parameter("emission_color", Vector3.ONE * _between(AWNING))
	night_lights.visible = hour > 1.3


func _between(values: Array) -> Variant:
	var first := clampi(int(hour), 0, values.size() - 2)
	return lerp(values[first], values[first + 1], clampf(hour - first, 0.0, 1.0))
