shader_type spatial;
// Thin curtains of a room with baked light: one can see the yard through them.
render_mode cull_disabled, diffuse_lambert, specular_disabled, ambient_light_disabled, depth_draw_opaque;

#include "baked_room.gdshaderinc"
#include "stress.gdshaderinc"

// How much the cloth hides, where it is flat to the eye. Folds hide more.
uniform float thickness : hint_range(0.0, 1.0) = 0.5;

varying float world_x;

void vertex() {
	world_x = (MODEL_MATRIX * vec4(VERTEX, 1.0)).x;
}

void fragment() {
	vec3 color = texture(albedo_tex, UV).rgb;
	ALBEDO = color;
	EMISSION = color * (sink_light(room_light(UV2, world_x)) + glow);
	ALPHA = mix(0.95, thickness, pow(abs(dot(NORMAL, VIEW)), 1.5));
}
