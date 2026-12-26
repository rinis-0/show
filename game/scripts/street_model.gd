@tool
class_name StreetModel
extends Node3D
## A model from tools/blender/street: the houses, the lights of the evening or one car. It gets its materials
## by their names. Models with the same materials share them.

const SURFACE := preload("res://assets/shaders/street.gdshader")
const LEAVES := preload("res://assets/shaders/leaves.gdshader")
## Where the picture of a material is looked for.
const FOLDERS := ["res://assets/street", "res://assets/textures"]
const PICTURES := {"matte": "colors", "gloss": "colors", "glass": "prints", "lit": "prints"}
## Material: roughness and specular. The others are like a wall.
const SHINE := {
	"gloss": Vector2(0.25, 0.7), "glass": Vector2(0.12, 0.7), "matte": Vector2(0.75, 0.2), "prints": Vector2(0.4, 0.3),
	"asphalt": Vector2(0.8, 0.2), "roof_iron": Vector2(0.55, 0.3),
}
const CAR_SHINE := Vector2(0.28, 0.5)
## Things that glow: the color, and how bright.
const GLOW := {"bulb": Color(1.0, 0.86, 0.58), "glow_go": Color(0.2, 1.0, 0.5), "glow_red": Color(1.0, 0.16, 0.1)}
const WINDOW_LIGHT := Vector3(1.0, 0.74, 0.42)
## Only the sun and the lamps of the street light this layer. The lamps of the cafe leave it out,
## because one big mesh takes no more than eight lamps.
const LAYER := 1 << 9

@export var is_car := false
## The color of a car.
@export var paint := Color.WHITE

static var _shared := {}
static var _fill := Vector3.ZERO


func _ready() -> void:
	for part: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		part.layers = LAYER
		# The houses would close the sun for the cafe, and it is warm there because of the sun.
		if not is_car:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for surface in part.mesh.get_surface_count():
			var material_name := part.mesh.surface_get_material(surface).resource_name
			part.set_surface_override_material(surface, _find_material(material_name))


## The cafe stands in the sun and the houses across the road have it behind them. This is the light
## that the sunny side gives back to them, it goes away together with the sun.
static func reflect(light: Color) -> void:
	_fill = Vector3(light.r, light.g, light.b)
	for material: Material in _shared.values():
		if material is ShaderMaterial and material.shader == SURFACE:
			material.set_shader_parameter("fill", _fill)


func _find_material(material_name: String) -> Material:
	var is_body := material_name.begins_with("car_")
	var key := material_name + (paint.to_html() if is_body else "")
	if not _shared.has(key):
		_shared[key] = _make_material(material_name, is_body)
	return _shared[key]


func _make_material(material_name: String, is_body: bool) -> Material:
	if GLOW.has(material_name):
		var lamp := StandardMaterial3D.new()
		lamp.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		lamp.albedo_color = GLOW[material_name]
		return lamp
	if material_name == "shadow":
		return _make_shadow()
	if material_name == "leaf":
		var leaf := StandardMaterial3D.new()
		leaf.vertex_color_use_as_albedo = true
		leaf.cull_mode = BaseMaterial3D.CULL_DISABLED
		return leaf
	var material := ShaderMaterial.new()
	material.shader = LEAVES if material_name == "leaves" else SURFACE
	material.set_shader_parameter("albedo_tex", _find_picture(material_name))
	if material_name == "leaves":
		return material
	var shine: Vector2 = CAR_SHINE if is_body else SHINE.get(material_name, Vector2(0.92, 0.12))
	material.set_shader_parameter("roughness", shine.x)
	material.set_shader_parameter("specular", shine.y)
	material.set_shader_parameter("fill", _fill)
	material.set_shader_parameter("wear", 0.3 if is_body or material_name in ["glass", "gloss", "prints"] else 1.0)
	if is_body:
		material.set_shader_parameter("paint", paint)
	if material_name == "lit":
		material.set_shader_parameter("emission_color", WINDOW_LIGHT)
	return material


## The dark place under a car.
func _make_shadow() -> Material:
	var picture := GradientTexture2D.new()
	picture.gradient = Gradient.new()
	picture.gradient.offsets = PackedFloat32Array([0.3, 1.0])
	picture.gradient.colors = PackedColorArray([Color(0, 0, 0, 0.8), Color(0, 0, 0, 0)])
	picture.fill = GradientTexture2D.FILL_SQUARE
	picture.fill_from = Vector2(0.5, 0.5)
	picture.fill_to = Vector2(1.0, 0.5)
	var shadow := StandardMaterial3D.new()
	shadow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shadow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	shadow.albedo_texture = picture
	return shadow


func _find_picture(material_name: String) -> Texture2D:
	for folder: String in FOLDERS:
		var path := "%s/%s.png" % [folder, PICTURES.get(material_name, material_name)]
		if ResourceLoader.exists(path):
			return load(path)
	push_error("No picture for the material " + material_name)
	return null
