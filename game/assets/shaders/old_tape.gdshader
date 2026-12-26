shader_type spatial;
render_mode unshaded;
// A worn cassette. The noise tears the picture into strips and covers it with snow.
// Everything drifts, nothing flashes.

uniform sampler2D picture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(0.85, 0.88, 0.95);
uniform float noise : hint_range(0.0, 1.0) = 0.0;

float grain(vec2 at) {
	return fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 at = UV;
	float strip = floor(at.y * 18.0 + TIME * 0.7);
	at.x += (grain(vec2(strip, 3.0)) - 0.5) * 0.55 * noise * noise + sin(at.y * 9.0 + TIME * 0.8) * 0.03 * noise;
	at.y += noise * noise * 0.18 * sin(TIME * 0.5);
	float spread = 0.012 * noise;
	vec3 color = vec3(texture(picture, at + vec2(spread, 0.0)).r, texture(picture, at).g, texture(picture, at - vec2(spread, 0.0)).b) * tint;
	color = mix(color, vec3(dot(color, vec3(0.3, 0.59, 0.11))), noise * 0.7);
	float snow = grain(floor(UV * vec2(150.0, 110.0)) * 0.137 + mod(floor(TIME * 11.0), 37.0) * vec2(1.31, 2.17));
	color = mix(color, vec3(0.08 + snow * 0.62), 0.9 * noise);
	// A pale band goes up slowly, like a badly set head.
	float band = fract(UV.y + TIME * 0.09);
	color += 0.28 * noise * smoothstep(0.0, 0.06, band) * smoothstep(0.2, 0.06, band);
	ALBEDO = color;
}
