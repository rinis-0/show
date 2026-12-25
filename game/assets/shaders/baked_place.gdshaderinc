// A place whose light was counted in Blender, one picture for every group of lamps, see baked_place.gd.
// The pictures are added together, so every lamp can be switched and dimmed.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float specular : hint_range(0.0, 1.0) = 0.15;
// What shines by itself: a tube, a screen.
uniform float glow = 0.0;

// Every picture keeps the square root of the light. The strength holds the scale of the picture too.
uniform sampler2D light_0 : filter_linear, repeat_disable;
uniform sampler2D light_1 : filter_linear, repeat_disable;
uniform sampler2D light_2 : filter_linear, repeat_disable;
uniform sampler2D light_3 : filter_linear, repeat_disable;
uniform float level_0 = 0.0;
uniform float level_1 = 0.0;
uniform float level_2 = 0.0;
uniform float level_3 = 0.0;

#define ADD_LIGHT(picture, strength) if (strength > 0.0) { vec3 root = texture(picture, at).rgb; light += root * root * strength; }

vec3 place_light(vec2 at) {
	vec3 light = vec3(0.0);
	ADD_LIGHT(light_0, level_0)
	ADD_LIGHT(light_1, level_1)
	ADD_LIGHT(light_2, level_2)
	ADD_LIGHT(light_3, level_3)
	return light;
}
