class_name Gloom
extends Node
## Every location looks as bad as the host feels: damp and cracks come through, the lamps get weaker,
## the day behind the windows turns overcast, colors leave. One such node in every location.
## The story makes it a little worse for everybody, see `Story.stage`. The stress of the host adds to it.
## The stress itself is never shown to the player. How it grows is not decided yet: for now only
## the test slider in the pause menu changes it.

## 1 is the place as it was made, 4 is the worst. It stays the same in the next location.
static var stress := 1

const WORST := 4
const AGE := preload("res://assets/textures/age.png")
const GRIME := preload("res://assets/textures/grime.png")
## Seconds for one level: slow enough not to be a cut.
const CHANGE_TIME := 0.5
## Levels in a second, when the story makes it worse: nobody can name the moment.
const STORY_SPEED := 0.015
## What is left at the levels 1, 2, 3 and 4.
const HAZE := [1.0, 1.5, 2.2, 3.0]
const HAZE_LIGHT := [1.0, 0.95, 0.85, 0.75]
const OUTSIDE := [1.0, 0.74, 0.5, 0.32]
## How far the sun is behind the clouds before any stress.
const OVERCAST := 0.6
const AIR := [1.0, 0.88, 0.74, 0.62]

@export var environment: WorldEnvironment
## The color that is left when all the others are gone.
@export var tint := Color(0.94, 1.0, 1.0)
## How gray and dark the place is before any stress: from 0 (as it was painted) to 1.
@export_range(0.0, 1.0) var mood := 1.0
## How dirty it is: 0 is a place that is cleaned every day.
@export_range(0.0, 1.0) var dirt := 1.0
## How much damp and cracks the story brings. In the studio it takes only light and colors: the water there has one address, see leak.gd.
@export_range(0.0, 1.0) var story_damage := 1.0
@export_group("Light")
## A location with baked light, and for each of its groups what is left at the four levels.
@export var room: BakedRoom
@export var groups := {}
## A part of the location that brings its own baked light, like the round stage in the studio.
@export var stage: BakedRoom
@export var stage_groups := {}
## Usual lamps, and what is left of them.
@export var lights: Array[Light3D] = []
@export var lights_left := [1.0, 0.88, 0.74, 0.6]
## Pictures behind the windows.
@export var outside: Node3D
@export var evening: Evening

var _shown := -1.0
var _shown_damage := -1.0
var _stage := 0.0
var _shown_stress := 1.0
var _energy := {}
var _air: Environment
var _usual_air: Environment
## Picture behind a window: its own material and the usual color of it.
var _panes := {}
var _pane_colors := {}


func _ready() -> void:
	# The test slider works while the game is paused.
	process_mode = PROCESS_MODE_ALWAYS
	RenderingServer.global_shader_parameter_set("stress_grime", GRIME)
	RenderingServer.global_shader_parameter_set("age_map", AGE)
	RenderingServer.global_shader_parameter_set("mood", mood)
	RenderingServer.global_shader_parameter_set("dirt", dirt)
	RenderingServer.global_shader_parameter_set("stress_tint", Vector3(tint.r, tint.g, tint.b))
	for light in lights:
		_energy[light] = light.light_energy
	# The scene stays in memory, so its own air has to stay as it was.
	_usual_air = environment.environment
	_air = _usual_air.duplicate()
	environment.environment = _air
	_stage = Story.stage()
	_shown_stress = stress
	_show(_level(), _damage())


## For a place out of the past: the stress of today can not touch it.
func stay_clean() -> void:
	set_process(false)
	_show(1.0, 1.0)


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set("stress", 0.0)
	RenderingServer.global_shader_parameter_set("damage", 0.0)
	RenderingServer.global_shader_parameter_set("mood", 1.0)
	RenderingServer.global_shader_parameter_set("dirt", 1.0)


func _process(delta: float) -> void:
	if outside:
		for view: MeshInstance3D in outside.get_children():
			if view.material_override == null or view.material_override != _panes.get(view):
				_take_pane(view)
	_stage = move_toward(_stage, Story.stage(), delta * STORY_SPEED)
	_shown_stress = move_toward(_shown_stress, stress, delta / CHANGE_TIME)
	if _shown != _level() or _shown_damage != _damage():
		_show(_level(), _damage())


func _level() -> float:
	return minf(_shown_stress + _stage, WORST)


func _damage() -> float:
	return minf(_shown_stress + _stage * story_damage, WORST)


func _show(level: float, damage: float) -> void:
	_shown = level
	_shown_damage = damage
	var depth := (level - 1.0) / (WORST - 1.0)
	RenderingServer.global_shader_parameter_set("stress", depth)
	RenderingServer.global_shader_parameter_set("damage", (damage - 1.0) / (WORST - 1.0))
	_air.fog_density = _usual_air.fog_density * _at(HAZE)
	_air.fog_light_energy = _usual_air.fog_light_energy * _at(HAZE_LIGHT)
	_air.fog_light_color = _usual_air.fog_light_color.lerp(tint * _usual_air.fog_light_color.get_luminance(), depth)
	for view: MeshInstance3D in _panes:
		_dim_pane(view)
	if evening:
		evening.gloom = lerpf(OVERCAST * mood, 1.0, depth)
	else:
		_air.ambient_light_energy = _usual_air.ambient_light_energy * _at(AIR)
	for light: Light3D in _energy:
		light.light_energy = _energy[light] * _at(lights_left)
	if room:
		room.weaken(_left_of(groups))
	if stage:
		stage.weaken(_left_of(stage_groups))


func _left_of(levels: Dictionary) -> Dictionary:
	var left := {}
	for group: String in levels:
		left[group] = _at(levels[group])
	return left


## The picture may be changed by the story, for example in the morning.
func _take_pane(view: MeshInstance3D) -> void:
	var pane: StandardMaterial3D = view.get_active_material(0).duplicate()
	_pane_colors[view] = pane.albedo_color
	_panes[view] = pane
	view.material_override = pane
	_dim_pane(view)


func _dim_pane(view: MeshInstance3D) -> void:
	var color: Color = _pane_colors[view] * _at(OUTSIDE)
	color.a = _pane_colors[view].a
	_panes[view].albedo_color = color


func _at(levels: Array) -> float:
	var first := clampi(int(_shown) - 1, 0, WORST - 2)
	return lerpf(levels[first], levels[first + 1], clampf(_shown - 1.0 - first, 0.0, 1.0))
