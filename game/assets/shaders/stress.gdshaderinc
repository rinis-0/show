// What the stress of the host does to a place: damp comes through, streaks run down, walls crack,
// and the light keeps only close to the lamps. Set by gloom.gd, nothing changes while the stress is zero.
// The maps are painted by tools/textures/grime.py.
global uniform float stress;
global uniform sampler2D stress_grime : filter_linear_mipmap, repeat_enable;
// How much of it a material takes: less for machines and printed things, nothing for people.
uniform float wear : hint_range(0.0, 1.0) = 1.0;

const vec3 DAMP = vec3(0.66, 0.60, 0.50);

vec3 spoil(vec3 color, vec3 pos, vec3 normal) {
	if (stress <= 0.0 || wear <= 0.0) {
		return color;
	}
	vec3 clean = color;
	vec3 n = abs(normalize(normal));
	float wall = 1.0 - smoothstep(0.5, 0.8, n.y);
	float along = n.x > n.z ? pos.z : pos.x;
	vec2 at = n.y > 0.7 ? pos.xz : vec2(along, -pos.y);
	float fine = texture(stress_grime, at * 1.13 + 0.37).r;

	// The spots are always in the same places and only grow, with a dark line where they have stopped.
	float damp = mix(texture(stress_grime, at * 0.23).r, fine, 0.3);
	float from = 0.96 - 0.5 * pow(stress, 1.3);
	float spot = smoothstep(from, from + 0.3, damp);
	float line = smoothstep(from, from + 0.05, damp) * (1.0 - smoothstep(from + 0.05, from + 0.14, damp));
	color *= mix(vec3(1.0), DAMP, spot * (0.55 + 0.45 * stress)) * (1.0 - 0.2 * line * mix(0.5, 1.0, wall));

	// Water comes from above, dirt from below.
	float run = smoothstep(1.0 - 0.62 * stress, 1.05, texture(stress_grime, vec2(along * 0.47, -pos.y * 0.13)).g);
	color *= 1.0 - wall * run * mix(0.25, 0.75, smoothstep(0.9, 2.6, pos.y)) * stress;
	color *= 1.0 - wall * 0.45 * stress * (1.0 - smoothstep(0.0, 0.75, pos.y + (fine - 0.5) * 0.7));

	float crack = texture(stress_grime, at * 0.36 + 0.61).b;
	color *= 1.0 - 0.7 * crack * smoothstep(0.25, 0.8, stress);
	return mix(clean, color, wear);
}

// Weak light goes first: what is left are islands around the lamps.
vec3 sink_light(vec3 light) {
	float strength = max(light.r, max(light.g, light.b));
	return light * mix(1.0, strength / (strength + 0.13), stress);
}
