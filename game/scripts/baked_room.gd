@tool
class_name BakedRoom
extends Node3D
## A location with baked light, one picture for every group of lamps: tools/blender/home.
## Gives the imported model its painted materials and switches the lamps.

## A group of lamps has got another strength.
signal lamp_changed(group: String, on: bool)

const SURFACE := preload("res://assets/shaders/baked_room.gdshader")
const CLOTH := preload("res://assets/shaders/baked_cloth.gdshader")
## Group: how bright it is when it is on. The numbers of the pictures are in light.py.
const FULL := {
	"lamp": 3.0, "ceiling": 3.0, "kitchen": 3.0, "bed": 3.0, "hall": 3.0, "night": 0.5, "morning": 6.0,
}
const PICTURES := ["lamp", "ceiling", "rooms", "hall", "night", "morning"]
## Material: roughness and specular. The others are like cloth.
const SHINE := {
	"pine": Vector2(0.45, 0.4), "pine_panel": Vector2(0.55, 0.3), "cabinet": Vector2(0.42, 0.4), "floor_planks": Vector2(0.4, 0.4),
	"counter": Vector2(0.35, 0.45), "tile": Vector2(0.25, 0.5), "leather": Vector2(0.4, 0.45), "gloss": Vector2(0.25, 0.55),
	"prints": Vector2(0.6, 0.25), "prints_lit": Vector2(0.4, 0.4), "matte": Vector2(0.8, 0.2),
}
## Material: the group whose lamp is inside, and how much it glows.
const SHADES := {
	"shade_lamp": ["lamp", 1.5], "shade_ceiling": ["ceiling", 2.2], "shade_bed": ["bed", 1.3], "shade_hall": ["hall", 1.4], "bulb_kitchen": ["kitchen", 2.6],
}
## Pictures that do not have the name of their material.
const OTHER_PICTURES := {
	"prints_lit": "res://assets/home/prints.png", "matte": "res://assets/home/colors.png", "gloss": "res://assets/home/colors.png",
	"newspaper": "res://assets/textures/newspaper.png", "tulle": "res://assets/home/linen.png", "bulb_kitchen": "res://assets/home/lampshade.png",
	"shade_lamp": "res://assets/home/lampshade.png", "shade_ceiling": "res://assets/home/lampshade.png",
	"shade_bed": "res://assets/home/lampshade.png", "shade_hall": "res://assets/home/lampshade.png",
}

## What is on at the beginning, from 0 to 1.
@export var lamps := {"night": 1.0}
## Lamps of the scene that belong to a group. They only make things shine.
@export var glints: Node3D
@export var glass: Material

## How much damp and cracks a material takes under stress. The others take all of it.
const WEAR := {"prints": 0.4, "prints_lit": 0.2, "cabinet": 0.5, "gloss": 0.35, "matte": 0.45, "newspaper": 0.2, "punched": 0.4}

var _materials: Array[ShaderMaterial] = []
var _glint_energy := {}
var _changes := {}
## Group: its strength now, and how much of it the stress of the host leaves, see Gloom.
var _levels := {}
var _left := {}


func _ready() -> void:
	for glint: Light3D in glints.get_children():
		_glint_energy[glint] = glint.light_energy
	var pictures := {}
	for picture: String in PICTURES:
		pictures["light_" + picture] = load("res://assets/home/light_%s.png" % picture)
	for part: MeshInstance3D in $Model.find_children("*", "MeshInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for surface in part.mesh.get_surface_count():
			var material_name := part.mesh.surface_get_material(surface).resource_name
			part.set_surface_override_material(surface, glass if material_name == "glass" else _paint(material_name, pictures))
	for group: String in FULL:
		_set_level(lamps.get(group, 0.0), group)


## The lamps get weaker, but the switches go on working. Group: what is left of its light.
func weaken(left: Dictionary) -> void:
	_left = left
	for group: String in _levels:
		_set_level(_levels[group], group)


func is_lit(group: String) -> bool:
	return lamps.get(group, 0.0) > 0.0


## A bulb needs a moment to warm up. Longer times are for the morning.
func set_lamp(group: String, level: float, time := 0.09) -> void:
	if _changes.has(group):
		_changes[group].kill()
	var from: float = lamps.get(group, 0.0)
	lamps[group] = level
	_changes[group] = create_tween()
	_changes[group].tween_method(_set_level.bind(group), from, level, time)
	lamp_changed.emit(group, level > 0.0)


func _paint(material_name: String, pictures: Dictionary) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.resource_name = material_name
	material.shader = CLOTH if material_name == "tulle" else SURFACE
	material.set_shader_parameter("albedo_tex", load(OTHER_PICTURES.get(material_name, "res://assets/home/%s.png" % material_name)))
	for picture: String in pictures:
		material.set_shader_parameter(picture, pictures[picture])
	var shine: Vector2 = SHINE.get(material_name, Vector2(0.95, 0.1))
	material.set_shader_parameter("roughness", shine.x)
	material.set_shader_parameter("specular", shine.y)
	material.set_shader_parameter("wear", WEAR.get(material_name, 1.0))
	if material_name == "prints_lit":
		material.set_shader_parameter("glow", 0.55)
	_materials.append(material)
	return material


func _set_level(level: float, group: String) -> void:
	_levels[group] = level
	level *= _left.get(group, 1.0)
	for material in _materials:
		var shade: Array = SHADES.get(material.resource_name, ["", 0.0])
		if shade[0] == group:
			# The light right next to the bulb would only make the shade plain white.
			material.set_shader_parameter("glow", level * shade[1])
		else:
			material.set_shader_parameter(group, level * FULL[group])
	for glint: Light3D in _glint_energy:
		if String(glint.name).to_lower().begins_with(group):
			glint.light_energy = _glint_energy[glint] * level
			glint.visible = level > 0.0
