shader_type spatial;
// A screen in the dream that is on air: a pale picture of an old camera over the card that was there.
render_mode unshaded, cull_disabled, shadows_disabled;

uniform sampler2D picture : source_color, filter_linear, repeat_disable;
// How much of the picture has come through the card.
uniform float shown : hint_range(0.0, 1.0) = 0.0;
uniform float glow = 2.4;

void fragment() {
	vec3 color = texture(picture, UV).rgb;
	color = mix(vec3(dot(color, vec3(0.3, 0.59, 0.11))), color, 0.45) * vec3(0.86, 0.97, 1.12);
	// Lines of the tube, they stand still.
	color *= 0.9 + 0.1 * cos(UV.y * 150.0 * 6.2832);
	ALBEDO = (color + 0.012) * glow;
	ALPHA = shown;
}
