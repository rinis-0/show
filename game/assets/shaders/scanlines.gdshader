shader_type canvas_item;
// Soft dark lines of an old TV set. They stand still, so the picture never flickers.
// Noise is only for the first seconds: grain and a pale band that slowly rolls down.

uniform float focus : hint_range(0.0, 1.0) = 0.0;
uniform float lines = 162.0;
uniform float strength : hint_range(0.0, 1.0) = 0.26;
uniform float noise : hint_range(0.0, 1.0) = 0.0;

float random(vec2 at) {
	return fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec4 dark = vec4(0.03, 0.0, 0.02, strength * (0.5 + 0.5 * cos(UV.y * lines * TAU)));
	float grain = random(floor(UV * vec2(288.0, 162.0)) + floor(TIME * 12.0));
	float band = smoothstep(0.16, 0.0, abs(fract(UV.y - TIME * 0.22) - 0.5));
	COLOR = mix(dark, vec4(vec3(grain), 0.75), noise * (0.35 * grain + 0.3 * band));
	// A warm pool of light stays on the desk as the edges go quiet.
	if (focus > 0.0) {
		vec2 edge = (UV - vec2(0.52, 0.42)) * vec2(1.6, 1.3);
		// The vignette closes in slightly as the camera slows.
		float falloff = smoothstep(0.34 - 0.12 * focus, 1.0 - 0.12 * focus, length(edge));
		COLOR = mix(COLOR, vec4(0.08, 0.035, 0.015, 0.87), focus * falloff * 0.96);
	}
}
