shader_type canvas_item;
// Final look: soft glow, muted colors, vignette and a little still grain.
// The grain does not move, so the picture never flickers.
// It also smooths the edges (FXAA): the usual MSAA does not work in this renderer on every computer.

uniform float glow : hint_range(0.0, 1.0) = 0.35;
uniform float saturation : hint_range(0.0, 1.0) = 0.86;
uniform float vignette : hint_range(0.0, 1.0) = 0.22;
uniform float grain : hint_range(0.0, 0.1) = 0.014;
// How far the glow goes, in parts of the height of the picture.
uniform float glow_size = 0.009;

#include "stress_screen.gdshaderinc"

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float brightness(vec3 color) {
	return dot(color, vec3(0.299, 0.587, 0.114));
}

// Finds the direction of an edge and mixes the picture along it.
vec3 smooth_edges(sampler2D picture, vec2 uv, vec2 texel) {
	vec3 center = texture(picture, uv).rgb;
	float nw = brightness(texture(picture, uv + vec2(-1.0, -1.0) * texel).rgb);
	float ne = brightness(texture(picture, uv + vec2(1.0, -1.0) * texel).rgb);
	float sw = brightness(texture(picture, uv + vec2(-1.0, 1.0) * texel).rgb);
	float se = brightness(texture(picture, uv + vec2(1.0, 1.0) * texel).rgb);
	float middle = brightness(center);
	float low = min(middle, min(min(nw, ne), min(sw, se)));
	float high = max(middle, max(max(nw, ne), max(sw, se)));
	if (high - low < max(0.03, high * 0.12)) {
		return center;
	}
	vec2 along = vec2((sw + se) - (nw + ne), (nw + sw) - (ne + se));
	float reduce = max((nw + ne + sw + se) * 0.03125, 0.0078);
	along = clamp(along / (min(abs(along.x), abs(along.y)) + reduce), -8.0, 8.0) * texel;
	vec3 near = 0.5 * (texture(picture, uv - along / 6.0).rgb + texture(picture, uv + along / 6.0).rgb);
	vec3 far = near * 0.5 + 0.25 * (texture(picture, uv - along * 0.5).rgb + texture(picture, uv + along * 0.5).rgb);
	float mixed = brightness(far);
	return (mixed < low || mixed > high) ? near : far;
}

void fragment() {
	vec2 pixel = floor(UV / TEXTURE_PIXEL_SIZE);
	vec3 color = smooth_edges(TEXTURE, UV, TEXTURE_PIXEL_SIZE);

	vec3 bright = vec3(0.0);
	float total = 0.0;
	vec2 spread = vec2(TEXTURE_PIXEL_SIZE.x / TEXTURE_PIXEL_SIZE.y, 1.0) * glow_size;
	for (int x = -2; x <= 2; x++) {
		for (int y = -2; y <= 2; y++) {
			float weight = exp(-float(x * x + y * y) / 3.0);
			vec2 at = UV + vec2(float(x), float(y)) * spread;
			bright += clamp((texture(TEXTURE, at).rgb - 0.5) * 2.0, 0.0, 1.0) * weight;
			total += weight;
		}
	}
	color = 1.0 - (1.0 - color) * (1.0 - bright / total * glow);

	color = mix(vec3(dot(color, vec3(0.333))), color, saturation);
	color = tired_eyes(color, UV, TIME);
	vec2 centered = UV * 2.0 - 1.0;
	color *= 1.0 - vignette * max(dot(centered, centered) - 0.5, 0.0);
	color = color * 0.96 + vec3(0.016, 0.016, 0.026);
	color += (hash(pixel) - 0.5) * grain;
	COLOR = vec4(color, 1.0);
}
