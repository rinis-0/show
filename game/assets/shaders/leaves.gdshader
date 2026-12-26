shader_type spatial;
// Branches with leaves: flat cards cut out by the texture. The normals are those of the whole crown, so a tree is round.
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float roughness : hint_range(0.0, 1.0) = 0.8;

const float CUT = 0.42;
// A card seen from its edge is only a streak, it goes away.
const float EDGE = 0.22;

#include "stress.gdshaderinc"

void fragment() {
	vec4 leaf = texture(albedo_tex, UV);
	// From far away the leaves melt together, without this the crown would get thin.
	vec2 pixels = UV * vec2(textureSize(albedo_tex, 0));
	float level = max(0.0, 0.5 * log2(max(dot(dFdx(pixels), dFdx(pixels)), dot(dFdy(pixels), dFdy(pixels)))));
	float facing = abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), normalize(VIEW)));
	if (leaf.a * (1.0 + level * 0.28) * smoothstep(0.0, EDGE, facing) < CUT) {
		discard;
	}
	vec3 color = leaf.rgb * COLOR.rgb;
	float gray = dot(color, vec3(0.3, 0.59, 0.11));
	ALBEDO = mix(color, vec3(gray) * vec3(0.72, 0.68, 0.62), stress * 0.6);
	// The normal looks out of the crown from both sides of a card.
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = roughness;
}
