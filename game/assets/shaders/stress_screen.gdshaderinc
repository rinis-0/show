// How the host sees when he is under stress, see gloom.gd: colors leave, the edges of the view close in.
// What shines keeps a little of its color. The interface is drawn later and stays as it is.
global uniform float stress;
global uniform vec3 stress_tint;

vec3 tired_eyes(vec3 color, vec2 uv, float time) {
	if (stress <= 0.0) {
		return color;
	}
	float light = dot(color, vec3(0.299, 0.587, 0.114));
	float gone = stress * 0.78 * (1.0 - 0.5 * smoothstep(0.5, 0.95, light));
	color = mix(color, light * stress_tint, gone);
	vec2 centered = uv * 2.0 - 1.0;
	// One slow breath in nine seconds, only when it is very bad.
	float breath = 0.10 * smoothstep(0.6, 1.0, stress) * sin(time * 0.7);
	return color * (1.0 - stress * 0.5 * smoothstep(0.25 - breath, 1.9 - breath, dot(centered, centered)));
}
