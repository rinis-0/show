shader_type canvas_item;
// How the host sees a dream: sharp only where he looks, and even there not quite. The edges melt, the picture breathes
// and has a pale second one next to it. Everything moves slowly: nothing here flickers.

// How far the picture spreads at the edges and in the middle, in parts of its height.
uniform float blur_edge = 0.014;
uniform float blur_middle = 0.0016;
uniform float wave = 0.0035;
// The second picture: where it is and how strong.
uniform float ghost_shift = 0.011;
uniform float ghost : hint_range(0.0, 1.0) = 0.24;
uniform float glow : hint_range(0.0, 2.0) = 0.75;
uniform float saturation : hint_range(0.0, 1.0) = 0.62;
uniform vec3 tint : source_color = vec3(0.90, 0.95, 1.0);
uniform float vignette : hint_range(0.0, 1.0) = 0.42;

#include "stress_screen.gdshaderinc"

const int TAPS = 16;

void fragment() {
	vec2 square = vec2(TEXTURE_PIXEL_SIZE.x / TEXTURE_PIXEL_SIZE.y, 1.0);
	vec2 centered = UV * 2.0 - 1.0;
	float edge = smoothstep(0.12, 1.25, dot(centered, centered));
	vec2 at = UV + vec2(sin(UV.y * 5.0 + TIME * 0.42), sin(UV.x * 4.0 + TIME * 0.31)) * wave * square;

	float radius = mix(blur_middle, blur_edge, edge) * (1.0 + 0.18 * sin(TIME * 0.5));
	vec3 soft = texture(TEXTURE, at).rgb;
	vec3 wide = vec3(0.0);
	for (int i = 0; i < TAPS; i++) {
		// A spiral covers the circle evenly.
		float far = sqrt((float(i) + 0.5) / float(TAPS));
		vec2 way = vec2(cos(float(i) * 2.4), sin(float(i) * 2.4)) * far * square;
		soft += texture(TEXTURE, at + way * radius).rgb;
		wide += clamp(texture(TEXTURE, at + way * 0.035).rgb - 0.35, 0.0, 1.0);
	}
	soft /= float(TAPS + 1);
	vec2 shift = vec2(cos(TIME * 0.23), 0.4 * sin(TIME * 0.37)) * ghost_shift * square;
	vec3 color = mix(soft, max(soft, texture(TEXTURE, at + shift).rgb), ghost);
	color = 1.0 - (1.0 - color) * (1.0 - wide / float(TAPS) * glow);
	color = mix(vec3(dot(color, vec3(0.333))), color, saturation) * tint;
	color = tired_eyes(color, UV, TIME);
	color *= 1.0 - vignette * smoothstep(0.35, 1.9, dot(centered, centered));
	COLOR = vec4(color * 0.94 + vec3(0.022, 0.024, 0.036), 1.0);
}
