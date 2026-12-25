shader_type spatial;
// Walls and furniture of a place with baked light, see baked_place.gdshaderinc.
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx, ambient_light_disabled;

#include "baked_place.gdshaderinc"

void fragment() {
	vec3 color = texture(albedo_tex, UV).rgb;
	ALBEDO = color;
	EMISSION = color * (place_light(UV2) + glow);
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
