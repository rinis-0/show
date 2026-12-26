@tool
class_name BakedPlace
extends BakedRoom
## A location built by tools/blender/places. It works like the flat, but brings its own groups of lamps,
## at most four, and its own folder with the pictures.

const PLACE_SURFACE := preload("res://assets/shaders/baked_place.gdshader")
## Where the picture of a material is looked for after the folder of the place.
const FOLDERS := ["res://assets/places", "res://assets/home", "res://assets/textures"]
const PLACE_PICTURES := {
	"prints": "prints", "matte": "colors", "gloss": "colors", "tulle": "linen",
}
## Material: roughness and specular. The others are like cloth.
const PLACE_SHINE := {
	"vinyl_check": Vector2(0.28, 0.5), "hospital_tile": Vector2(0.25, 0.5), "raised_floor": Vector2(0.4, 0.4), "laminate": Vector2(0.35, 0.45),
	"mint_wall": Vector2(0.45, 0.4), "door_red": Vector2(0.35, 0.45), "cabinet": Vector2(0.42, 0.4), "leather": Vector2(0.4, 0.45),
	"concrete_floor": Vector2(0.4, 0.42), "stage_dark": Vector2(0.42, 0.4), "walnut": Vector2(0.3, 0.5), "case_black": Vector2(0.45, 0.4), "duct": Vector2(0.35, 0.6),
	"gloss": Vector2(0.25, 0.55), "matte": Vector2(0.75, 0.2), "prints": Vector2(0.6, 0.25), "punched": Vector2(0.4, 0.4),
}

@export_dir var folder := ""
## Group: how bright it is when it is on, the scale of its picture in the script of the place.
@export var groups := {}
## Material: the group whose lamp is inside, and how much it glows. An empty group glows always.
@export var shades := {}
## Parts of the model that wait until a scene shows them.
@export var hidden_parts: Array[String] = []
## Usual lamps that are only for people and furniture leave this layer out: the light of the walls is counted already.
@export_flags_3d_render var layers := 1


func _ready() -> void:
	for glint: Light3D in glints.get_children():
		_glint_energy[glint] = glint.light_energy
	for part: MeshInstance3D in $Model.find_children("*", "MeshInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.layers = layers
		for surface in part.mesh.get_surface_count():
			var material_name := part.mesh.surface_get_material(surface).resource_name
			part.set_surface_override_material(surface, glass if material_name == "glass" else _paint(material_name, {}))
	for part in hidden_parts:
		$Model.get_node(part).hide()
	for group: String in groups:
		_set_level(lamps.get(group, 0.0), group)


## Another strength at once, for light that moves all the time.
func dim(group: String, level: float) -> void:
	lamps[group] = level
	_set_level(level, group)


func _paint(material_name: String, _pictures: Dictionary) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.resource_name = material_name
	material.shader = PLACE_SURFACE
	material.set_shader_parameter("albedo_tex", _find_picture(material_name))
	for group: String in groups:
		material.set_shader_parameter("light_%d" % groups.keys().find(group), load("%s/light_%s.png" % [folder, group]))
	var own := material_name.get_slice("__", 1) if "__" in material_name else material_name
	var shine: Vector2 = PLACE_SHINE.get(own, Vector2(0.95, 0.1))
	material.set_shader_parameter("wear", WEAR.get("prints" if own.begins_with("prints") else own, 1.0))
	material.set_shader_parameter("roughness", shine.x)
	material.set_shader_parameter("specular", shine.y)
	if shades.has(material_name) and shades[material_name][0] == "":
		material.set_shader_parameter("glow", shades[material_name][1])
	_materials.append(material)
	return material


## A bulb has no picture of its own: it is a plain light spot. In a dream the name of a material begins with the place
## it comes from: "office__prints" are the prints of the office.
func _find_picture(material_name: String) -> Texture2D:
	var places: Array = [folder] + FOLDERS
	var own := material_name
	if "__" in material_name:
		var home := "res://assets/" + material_name.get_slice("__", 0)
		own = material_name.get_slice("__", 1)
		places = [home] + (FOLDERS if own.begins_with("prints") else FOLDERS.filter(func(at: String) -> bool: return at != home))
	var picture: String = PLACE_PICTURES.get(own, "prints" if own.begins_with("prints_") else own)
	for place: String in places:
		if ResourceLoader.exists("%s/%s.png" % [place, picture]):
			return load("%s/%s.png" % [place, picture])
	return load("res://assets/home/lampshade.png")


func _set_level(level: float, group: String) -> void:
	_levels[group] = level
	level *= _left.get(group, 1.0)
	for material in _materials:
		var shade: Array = shades.get(material.resource_name, ["", 0.0])
		if shade[0] == group:
			material.set_shader_parameter("glow", level * shade[1])
		else:
			material.set_shader_parameter("level_%d" % groups.keys().find(group), level * groups[group])
	for glint: Light3D in _glint_energy:
		if String(glint.name).to_lower().begins_with(group):
			glint.light_energy = _glint_energy[glint] * level
			glint.visible = level > 0.0
