// How old and dirty every place is, and what the stress of the host adds to it.
// The age is always there: no pure colors (`mood`), clouds of dirt, spots, streaks, scratches, dark corners (`dirt`).
// How much of both a place has is in gloom.gd. The map is painted by tools/textures/age.py.
global uniform float mood;
global uniform float dirt;
global uniform sampler2D age_map : filter_linear_mipmap, repeat_enable;
// The stress: damp comes through, streaks run down, walls crack,
// and the light keeps only close to the lamps. Set by gloom.gd, nothing changes while the stress is zero.
// The maps are painted by tools/textures/grime.py.
global uniform float stress;
// How much of it has come through the walls and the floor. In the studio the story does not add to it: there is one leak there.
global uniform float damage;
global uniform sampler2D stress_grime : filter_linear_mipmap, repeat_enable;
// How much of it a material takes: less for machines and printed things, nothing for people.
uniform float wear : hint_range(0.0, 1.0) = 1.0;

// Old paint turns the color of a pond.
const vec3 FADED = vec3(0.97, 1.0, 0.86);
const vec3 DAMP = vec3(0.66, 0.60, 0.50);

vec3 grow_old(vec3 color, vec3 pos, vec2 at, float along, float wall) {
	vec4 big = texture(age_map, at * 0.13);
	vec4 small = texture(age_map, at * 0.71 + 0.3);
	float cloud = mix(big.r, small.r, 0.35);
	color *= 1.0 - 0.3 * smoothstep(0.25, 1.0, cloud);
	// Grain of the material itself, and the places where hands and feet have been.
	color *= 1.0 - 0.24 * smoothstep(0.35, 0.95, small.g) * (0.45 + 0.55 * cloud);
	color *= 1.0 + 0.4 * (small.a - 0.5);
	float streak = texture(age_map, vec2(along * 0.31, -pos.y * 0.09)).b;
	color *= 1.0 - wall * 0.2 * smoothstep(0.5, 1.0, streak) * smoothstep(0.25, 0.8, cloud) * smoothstep(0.3, 2.6, pos.y);
	// Mops never reach the corner, and smoke goes up.
	color *= 1.0 - wall * 0.42 * (1.0 - smoothstep(0.0, 0.55, pos.y + (small.r - 0.5) * 0.35));
	color *= 1.0 - wall * 0.36 * smoothstep(1.7, 3.0, pos.y + (big.r - 0.5) * 0.8);
	return color;
}

vec3 spoil(vec3 color, vec3 pos, vec3 normal) {
	if (wear <= 0.0) {
		return color;
	}
	vec3 clean = color;
	vec3 n = abs(normalize(normal));
	float wall = 1.0 - smoothstep(0.5, 0.8, n.y);
	float along = n.x > n.z ? pos.z : pos.x;
	vec2 at = n.y > 0.7 ? pos.xz : vec2(along, -pos.y);
	// The dirt of the stress covers a part of the old one.
	float old = 1.0 - 0.45 * damage;
	color = mix(color, dot(color, vec3(0.299, 0.587, 0.114)) * FADED, 0.42 * mood * old);
	color = mix(color, grow_old(color, pos, at, along, wall), dirt * old);
	if (damage <= 0.0) {
		return mix(clean, color, wear);
	}
	float fine = texture(stress_grime, at * 1.13 + 0.37).r;

	// The spots are always in the same places and only grow, with a dark line where they have stopped.
	float damp = mix(texture(stress_grime, at * 0.23).r, fine, 0.3);
	float from = 0.96 - 0.5 * pow(damage, 1.3);
	float spot = smoothstep(from, from + 0.3, damp);
	float line = smoothstep(from, from + 0.05, damp) * (1.0 - smoothstep(from + 0.05, from + 0.14, damp));
	color *= mix(vec3(1.0), DAMP, spot * (0.55 + 0.45 * damage)) * (1.0 - 0.2 * line * mix(0.5, 1.0, wall));

	// Water comes from above, dirt from below.
	float run = smoothstep(1.0 - 0.62 * damage, 1.05, texture(stress_grime, vec2(along * 0.47, -pos.y * 0.13)).g);
	color *= 1.0 - wall * run * mix(0.25, 0.75, smoothstep(0.9, 2.6, pos.y)) * damage;
	color *= 1.0 - wall * 0.45 * damage * (1.0 - smoothstep(0.0, 0.75, pos.y + (fine - 0.5) * 0.7));

	float crack = texture(stress_grime, at * 0.36 + 0.61).b;
	color *= 1.0 - 0.7 * crack * smoothstep(0.25, 0.8, damage);
	return mix(clean, color, wear);
}

// Weak light goes first: what is left are islands around the lamps.
vec3 sink_light(vec3 light) {
	float strength = max(light.r, max(light.g, light.b));
	return light * mix(1.0, strength / (strength + 0.1), max(0.8 * stress, 0.4 * mood));
}
