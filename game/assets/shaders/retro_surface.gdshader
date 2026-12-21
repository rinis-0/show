shader_type spatial;
// Lit low-poly surface with hard texture pixels and optional vertex snapping.
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform bool pixelated = true;
uniform vec3 emission_color = vec3(0.0);
// 0 = stable geometry, 1 = full PS1 style vertex snapping.
uniform float jitter : hint_range(0.0, 1.0) = 0.0;
uniform vec2 snap_grid = vec2(160.0, 120.0);

void vertex() {
	vec4 clip = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	if (clip.w > 0.0) {
		vec2 ndc = clip.xy / clip.w;
		vec2 snapped = round(ndc * snap_grid) / snap_grid;
		clip.xy = mix(ndc, snapped, jitter) * clip.w;
	}
	POSITION = clip;
}

void fragment() {
	vec3 color;
	if (pixelated) {
		vec2 size = vec2(textureSize(albedo_tex, 0));
		color = textureLod(albedo_tex, (floor(UV * size) + 0.5) / size, 0.0).rgb;
	} else {
		color = texture(albedo_tex, UV).rgb;
	}
	ALBEDO = color;
	EMISSION = color * emission_color;
	ROUGHNESS = 0.9;
	SPECULAR = 0.15;
}
