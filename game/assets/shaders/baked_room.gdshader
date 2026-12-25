shader_type spatial;
// Walls and furniture of a room with baked light, see baked_room.gdshaderinc.
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx, ambient_light_disabled;

#include "baked_room.gdshaderinc"
#include "stress.gdshaderinc"

varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 color = texture(albedo_tex, UV).rgb;
	// A lamp stays clean.
	color = glow > 0.0 ? color : spoil(color, world_pos, world_normal);
	ALBEDO = color;
	EMISSION = color * (sink_light(room_light(UV2, world_pos.x)) + glow);
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
