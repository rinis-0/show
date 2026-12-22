shader_type canvas_item;
// Soft dark lines of an old TV set. They stand still, so the picture never flickers.

uniform float lines = 162.0;
uniform float strength : hint_range(0.0, 1.0) = 0.26;

void fragment() {
	COLOR = vec4(0.03, 0.0, 0.02, strength * (0.5 + 0.5 * cos(UV.y * lines * TAU)));
}
