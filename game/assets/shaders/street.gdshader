shader_type spatial;
// The town behind the window: a painted texture, and in the colors of the mesh the soft shadow of the corners
// and the color of the leaves. Built by tools/blender/street.
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
// The color of a car. White leaves the texture as it is.
uniform vec3 paint : source_color = vec3(1.0);
uniform vec3 emission_color = vec3(0.0);
// Light that comes back from the sunny side of the street, see street_model.gd.
uniform vec3 fill = vec3(0.0);
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float specular : hint_range(0.0, 1.0) = 0.15;

#include "stress.gdshaderinc"

varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 color = texture(albedo_tex, UV).rgb * COLOR.rgb;
	// Only what is painted gets the color: rubber and gaps between the doors are dark anyway.
	color *= paint;
	ALBEDO = spoil(color, world_pos, world_normal);
	EMISSION = color * (emission_color + fill * clamp(world_normal.x * 0.75 + 0.25, 0.0, 1.0));
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
