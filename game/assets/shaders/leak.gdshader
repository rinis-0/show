shader_type spatial;
// The only water in the studio: a stain on the ceiling over the bucket that comes down the wall behind it.
// It darkens what is under it, so it takes the light of the room. The ceiling and the wall are one sheet folded in the corner.
// `size` only grows, see leak.gd. Every time the water stops, a dry edge stays, and the next stain goes around it.
render_mode unshaded, blend_mul, depth_draw_never, shadows_disabled, fog_disabled;

global uniform sampler2D age_map : filter_linear_mipmap, repeat_enable;
uniform float size : hint_range(0.0, 1.0) = 0.0;
// The corner between the ceiling and the wall, and the place over the bucket, along x and away from the corner.
uniform float ceiling = 4.8;
uniform vec2 drop = vec2(6.7, 1.6);
// Where the fresh water goes down, and the pipe where it stops.
uniform float track = 6.95;
uniform float track_end = -2.02;

const vec3 DRY = vec3(0.90, 0.82, 0.68);
const vec3 EDGE = vec3(0.60, 0.46, 0.31);
const vec3 WET = vec3(0.58, 0.54, 0.49);
// Sizes at which the water has already stopped once.
const float STOPS[3] = { 0.0, 0.3, 0.62 };

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float reach(float grown) {
	return mix(1.5, 2.75, grown);
}

// 1 inside of a stain of this size, and in `line` its dry edge: sharp outside, soft inside.
float stain(float far, float grown, out float line) {
	float r = reach(grown);
	line = smoothstep(r - 0.16, r - 0.015, far) * (1.0 - smoothstep(r - 0.015, r + 0.012, far));
	return 1.0 - smoothstep(r - 0.03, r + 0.012, far);
}

// A narrow run of water with a dry border.
vec3 run_down(vec3 color, vec2 p, float x, float end, float width) {
	float way = x + 0.035 * sin(p.y * 4.3 + x) + 0.05 * (texture(age_map, vec2(x, p.y * 0.21)).r - 0.5);
	float side = abs(p.x - way);
	float here = smoothstep(end, end + 0.10, p.y) * (1.0 - smoothstep(0.15, 0.5, p.y));
	color *= mix(vec3(1.0), DRY, here * (1.0 - smoothstep(width * 1.8, width * 2.6, side)));
	return color * mix(vec3(1.0), WET, here * (1.0 - smoothstep(width * 0.6, width, side)));
}

void fragment() {
	vec2 p = vec2(at.x, -at.z + at.y - ceiling);
	float rough = (texture(age_map, p * 0.23 + 0.11).r - 0.5) * 0.6 + (texture(age_map, p * 0.8 + 0.4).r - 0.5) * 0.14;
	float far = length((p - vec2(drop.x + 0.25, 0.55)) * vec2(1.35, 1.0)) + rough;
	vec3 color = vec3(1.0);
	float line;
	color *= mix(vec3(1.0), DRY, stain(far, size, line));
	color *= mix(vec3(1.0), EDGE, line * 0.85);
	for (int i = 0; i < 3; i++) {
		// An old edge is seen as soon as the water has gone over it.
		stain(far, STOPS[i], line);
		color *= mix(vec3(1.0), EDGE, line * 0.45 * smoothstep(STOPS[i] + 0.04, STOPS[i] + 0.14, size));
	}
	float wet = length(p - drop) + rough * 0.35;
	color *= mix(vec3(1.0), WET, 1.0 - smoothstep(0.16 + 0.5 * size, 0.34 + 0.75 * size, wet));
	color = run_down(color, p, track, track_end, 0.034 + 0.03 * size);
	color = run_down(color, p, track - 0.62, mix(0.2, -1.55, smoothstep(0.3, 0.8, size)), 0.014 + 0.012 * size);
	color = run_down(color, p, track + 0.33, mix(0.2, -1.1, smoothstep(0.55, 1.0, size)), 0.010 + 0.012 * size);
	ALBEDO = color;
}
