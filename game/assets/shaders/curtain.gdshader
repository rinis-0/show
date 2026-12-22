shader_type spatial;
// Heavy cloth under stage light: almost black valleys, some folds burn orange.
// The vertex color holds the painted light, see curtain.gd.
render_mode cull_disabled, diffuse_lambert, specular_disabled;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 hot_color : source_color = vec3(1.0, 0.4, 0.04);
uniform float glow : hint_range(0.0, 3.0) = 1.1;

void fragment() {
	vec2 size = vec2(textureSize(albedo_tex, 0));
	vec2 uv = (floor(UV * size) + 0.5) / size;
	vec3 color = textureGrad(albedo_tex, uv, dFdx(UV), dFdy(UV)).rgb;
	ALBEDO = color;
	EMISSION = hot_color * COLOR.r * glow * (0.55 + color.r);
	ROUGHNESS = 1.0;
}
