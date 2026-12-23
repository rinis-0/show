shader_type spatial;
// The same surface as retro_surface, for a person made of one mesh: every part has its own texture,
// UV2.x says which one. See body_parts.gd.
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;

uniform sampler2D layer_0 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D layer_1 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D layer_2 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D layer_3 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D layer_4 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D layer_5 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D layer_6 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D layer_7 : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

#include "corner_shadow.gdshaderinc"

varying flat int layer;
varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	layer = int(UV2.x + 0.5);
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = MODEL_NORMAL_MATRIX * NORMAL;
}

vec3 paint(int index, vec2 uv, vec2 dx, vec2 dy) {
	switch (index) {
		case 1:
			return textureGrad(layer_1, uv, dx, dy).rgb;
		case 2:
			return textureGrad(layer_2, uv, dx, dy).rgb;
		case 3:
			return textureGrad(layer_3, uv, dx, dy).rgb;
		case 4:
			return textureGrad(layer_4, uv, dx, dy).rgb;
		case 5:
			return textureGrad(layer_5, uv, dx, dy).rgb;
		case 6:
			return textureGrad(layer_6, uv, dx, dy).rgb;
		case 7:
			return textureGrad(layer_7, uv, dx, dy).rgb;
	}
	return textureGrad(layer_0, uv, dx, dy).rgb;
}

void fragment() {
	ALBEDO = paint(layer, UV, dFdx(UV), dFdy(UV)) * corner_shadow(world_pos, world_normal);
	ROUGHNESS = 0.9;
	SPECULAR = 0.15;
}
