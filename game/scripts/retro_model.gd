@tool
class_name RetroModel
extends Node3D
## Replaces the imported materials of all child meshes with the retro surface shader.

const SURFACE_SHADER := preload("res://assets/shaders/retro_surface.gdshader")

## Vertex snapping strength. Keep it low at the start and raise it slowly towards the finale.
@export_range(0.0, 1.0) var jitter := 0.15:
	set(value):
		jitter = value
		for material in _materials:
			material.set_shader_parameter("jitter", jitter)

## Materials that keep smooth texture filtering, for example faces and hair.
@export var smooth_materials: PackedStringArray = ["face", "hair", "ear", "paper"]

## Other textures for the imported materials, by material name.
@export var textures: Dictionary = {}

var _materials: Array[ShaderMaterial] = []


func _ready() -> void:
	var converted := {}
	for node in find_children("*", "MeshInstance3D", true, false):
		var mesh_node := node as MeshInstance3D
		for surface in mesh_node.mesh.get_surface_count():
			var source := mesh_node.mesh.surface_get_material(surface) as BaseMaterial3D
			if source == null:
				continue
			if not converted.has(source):
				converted[source] = _convert(source)
			mesh_node.set_surface_override_material(surface, converted[source])


func _convert(source: BaseMaterial3D) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.resource_name = source.resource_name
	material.shader = SURFACE_SHADER
	material.set_shader_parameter("albedo_tex", textures.get(source.resource_name, source.albedo_texture))
	material.set_shader_parameter("pixelated", not smooth_materials.has(source.resource_name))
	material.set_shader_parameter("jitter", jitter)
	if source.uv1_triplanar:
		material.set_shader_parameter("world_tiles", source.uv1_scale.x)
	if source.emission_enabled:
		var strength := source.emission_energy_multiplier
		var color := source.emission
		material.set_shader_parameter("emission_color", Vector3(color.r, color.g, color.b) * strength)
	_materials.append(material)
	return material


## The converted material that had this name in the model, or null.
func material_named(wanted: String) -> ShaderMaterial:
	for material in _materials:
		if material.resource_name == wanted:
			return material
	return null
