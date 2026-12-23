// Baked shadows of the corners, see room_shadows.gd. The size is zero where there are none.
global uniform sampler3D room_open : filter_linear, repeat_disable;
global uniform vec3 room_low;
global uniform vec3 room_size;
// How dark the darkest corner is, and how far from the surface the light is measured, in meters.
const float DARKEST = 0.3;
const float ABOVE = 0.09;

float corner_shadow(vec3 world_pos, vec3 world_normal) {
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
