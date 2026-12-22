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

// Baked shadows of the corners, see room_shadows.gd. The size is zero where there are none.
global uniform sampler3D room_open : filter_linear, repeat_disable;
global uniform vec3 room_low;
global uniform vec3 room_size;
// How dark the darkest corner is, and how far from the surface the light is measured, in meters.
const float DARKEST = 0.3;
const float ABOVE = 0.09;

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

float corner_shadow() {
	if (room_size.x <= 0.0) {
		return 1.0;
	}
	vec3 at = (world_pos + normalize(world_normal) * ABOVE - room_low) / room_size;
	if (any(lessThan(at, vec3(0.0))) || any(greaterThan(at, vec3(1.0)))) {
		return 1.0;
	}
	// A flat wall far from everything has about 0.55.
	return mix(DARKEST, 1.0, smoothstep(0.1, 0.58, texture(room_open, at.xzy).r));
}

void fragment() {
	vec3 color = texture(albedo_tex, pick_uv(UV)).rgb;
	ALBEDO = color * corner_shadow();
	EMISSION = color * emission_color;
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
