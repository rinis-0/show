shader_type spatial;
// Lit low-poly surface with hard texture pixels and optional vertex snapping.
render_mode cull_disabled, diffuse_lambert, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform bool pixelated = true;
uniform vec3 emission_color = vec3(0.0);
// Lower for varnish and leather.
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float specular : hint_range(0.0, 1.0) = 0.15;
// 0 = stable geometry, 1 = full PS1 style vertex snapping.
uniform float jitter : hint_range(0.0, 1.0) = 0.0;
uniform vec2 snap_grid = vec2(160.0, 120.0);
// Texture tiles per meter in world space. 0 = use the UV of the mesh.
uniform float world_tiles = 0.0;

varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = MODEL_NORMAL_MATRIX * NORMAL;
	vec4 clip = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	if (clip.w > 0.0) {
		vec2 ndc = clip.xy / clip.w;
		vec2 snapped = round(ndc * snap_grid) / snap_grid;
		clip.xy = mix(ndc, snapped, jitter) * clip.w;
	}
	POSITION = clip;
}

vec2 pick_uv(vec2 mesh_uv) {
	if (world_tiles <= 0.0) {
		return mesh_uv;
	}
	vec3 n = abs(world_normal);
	if (n.y > n.x && n.y > n.z) {
		return world_pos.xz * world_tiles;
	}
	return (n.x > n.z ? world_pos.zy : world_pos.xy) * vec2(1.0, -1.0) * world_tiles;
}

void fragment() {
	vec2 uv = pick_uv(UV);
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	if (pixelated) {
		// Hard texture pixels up close, mipmaps far away, so the floor does not shimmer while walking.
		vec2 size = vec2(textureSize(albedo_tex, 0));
		uv = (floor(uv * size) + 0.5) / size;
	}
	vec3 color = textureGrad(albedo_tex, uv, dx, dy).rgb;
	ALBEDO = color;
	EMISSION = color * emission_color;
	ROUGHNESS = roughness;
	SPECULAR = specular;
}
