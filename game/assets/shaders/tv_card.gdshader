shader_type canvas_item;
// The picture of an old TV set over the menu. The stress of the host takes its color away,
// doubles it and lets it sag. Everything moves slowly, nothing flickers, the letters stay readable.

uniform float level : hint_range(0.0, 1.0) = 0.0;
// How round the corners are, in parts of the height.
uniform float corner = 0.05;

float grain(vec2 at) {
	return fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 from_middle = UV - 0.5;
	vec2 at = 0.5 + from_middle * (1.0 + 0.03 * dot(from_middle, from_middle));
	// The bottom of the picture is pulled aside, like on a worn tape.
	float low = smoothstep(0.82, 1.0, at.y);
	at.x += level * (0.004 * sin(at.y * 5.0 + TIME * 0.35) + low * low * 0.045 * (0.7 + 0.3 * sin(TIME * 0.5)));
	at.y += level * 0.006 * sin(TIME * 0.23);

	float spread = 0.0011 + 0.0011 * level;
	vec3 color = vec3(
		texture(TEXTURE, at + vec2(spread, 0.0)).r,
		texture(TEXTURE, at).g,
		texture(TEXTURE, at - vec2(spread, 0.0)).b);
	color = mix(color, texture(TEXTURE, at + vec2(0.0018, 0.0)).rgb, 0.3);
	// A second, weaker picture beside the first one.
	vec3 ghost = texture(TEXTURE, at - vec2(0.008 + 0.007 * level, 0.0)).rgb;
	color = max(color, ghost * (0.12 + 0.12 * level));

	float gray = dot(color, vec3(0.3, 0.59, 0.11));
	color = mix(color, vec3(gray) * vec3(0.92, 0.98, 1.0), 0.72 * level);
	color *= 1.0 - 0.2 * level;

	float line = 0.5 + 0.5 * cos(at.y * 240.0 * TAU);
	color *= 1.0 - (0.10 + 0.05 * level) * line;
	// A pale band goes over the picture once in a while.
	float band = fract(at.y - TIME * 0.045);
	color *= 1.0 + (0.03 + 0.07 * level) * smoothstep(0.0, 0.12, band) * smoothstep(0.3, 0.12, band);
	color += (grain(floor(at * vec2(320.0, 240.0)) + floor(TIME * 10.0)) - 0.5) * (0.018 + 0.035 * level);
	color *= 1.0 - (0.5 + 0.5 * level) * dot(from_middle, from_middle);

	vec2 size = vec2(TEXTURE_PIXEL_SIZE.y / TEXTURE_PIXEL_SIZE.x, 1.0);
	vec2 edge = abs(from_middle) * size - (size * 0.5 - corner);
	float outside = length(max(edge, 0.0)) - corner;
	COLOR = vec4(color, COLOR.a * smoothstep(0.004, -0.004, outside));
}
