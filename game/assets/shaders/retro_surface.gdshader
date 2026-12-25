shader_type spatial;
// Lit low-poly surface in the look of PS2: a painted texture, smooth from near and from far.
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 emission_color = vec3(0.0);
// Lower for varnish and leather.
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float specular : hint_range(0.0, 1.0) = 0.15;
// Texture tiles per meter in world space. 0 = use the UV of the mesh.
uniform float world_tiles = 0.0;

#include "corner_shadow.gdshaderinc"
#include "stress.gdshaderinc"

varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = MODEL_NORMAL_MATRIX * NORMAL;
}

vec2 pick_uv(vec2 mesh_uv) {
	if (world_tiles <= 0.0) {
		return mesh_uv;
	}
	vec3 n = abs(world_normal);
	if (n.y > n.x && n.y > n.z) {
		return world_pos.xz * world_tiles;
	}
	return (n.x > n.z ? world_pos.zy : world_pos.xy) * vec2(1.0, -1.0) * world_tiles;
}

void fragment() {
	vec3 color = texture(albedo_tex, pick_uv(UV)).rgb;
	// A lamp stays clean.
	color = max(emission_color.r, emission_color.b) > 0.3 ? color : spoil(color, world_pos, world_normal);
	ALBEDO = color * corner_shadow(world_pos, world_normal);
	EMISSION = color * emission_color;
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
