shader_type canvas_item;
// Final look: soft glow, muted colors, vignette, still grain and ordered dithering.
// The grain does not move, so the picture never flickers.

uniform float glow : hint_range(0.0, 1.0) = 0.35;
uniform float saturation : hint_range(0.0, 1.0) = 0.86;
uniform float vignette : hint_range(0.0, 1.0) = 0.22;
uniform float grain : hint_range(0.0, 0.1) = 0.02;
uniform float color_steps : hint_range(8.0, 255.0) = 47.0;

float bayer2(vec2 p) {
	p = floor(p);
	return fract(p.x / 2.0 + p.y * p.y * 0.75);
}

float bayer4(vec2 p) {
	return bayer2(0.5 * p) * 0.25 + bayer2(p);
}

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void fragment() {
	vec2 pixel = floor(UV / TEXTURE_PIXEL_SIZE);
	vec3 color = texture(TEXTURE, UV).rgb;

	vec3 bright = vec3(0.0);
	float total = 0.0;
	for (int x = -3; x <= 3; x++) {
		for (int y = -3; y <= 3; y++) {
			float weight = exp(-float(x * x + y * y) / 6.0);
			vec2 at = UV + vec2(float(x), float(y)) * 2.5 * TEXTURE_PIXEL_SIZE;
			bright += clamp((texture(TEXTURE, at).rgb - 0.5) * 2.0, 0.0, 1.0) * weight;
			total += weight;
		}
	}
	color = 1.0 - (1.0 - color) * (1.0 - bright / total * glow);

	color = mix(vec3(dot(color, vec3(0.333))), color, saturation);
	vec2 centered = UV * 2.0 - 1.0;
	color *= 1.0 - vignette * max(dot(centered, centered) - 0.5, 0.0);
	color = color * 0.96 + vec3(0.016, 0.016, 0.026);
	color += (hash(pixel) - 0.5) * grain;
	color = floor(color * color_steps + bayer4(pixel) * 0.8 + 0.1) / color_steps;
	COLOR = vec4(color, 1.0);
}
