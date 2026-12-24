shader_type spatial;
// Walls and furniture of a room with baked light, see baked_room.gdshaderinc.
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx, ambient_light_disabled;

#include "baked_room.gdshaderinc"

varying float world_x;

void vertex() {
	world_x = (MODEL_MATRIX * vec4(VERTEX, 1.0)).x;
}

void fragment() {
	vec3 color = texture(albedo_tex, UV).rgb;
	ALBEDO = color;
	EMISSION = color * (room_light(UV2, world_x) + glow);
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
