// A room whose light was counted in Blender (tools/blender/home/light.py), one picture for every group of lamps.
// The pictures are added together, so every lamp can be switched and dimmed. Lamps of the scene only add
// the shine on varnish and enamel, and the TV set lights the room for real.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float roughness : hint_range(0.0, 1.0) = 0.9;
uniform float specular : hint_range(0.0, 1.0) = 0.15;
// What shines by itself: a shade with a lamp inside, numbers on a panel.
uniform float glow = 0.0;

// Every picture keeps the square root of the light. The strength holds the scale of the picture too.
uniform sampler2D light_lamp : filter_linear, repeat_disable;
uniform sampler2D light_ceiling : filter_linear, repeat_disable;
// The kitchen and the bedroom are far from each other and share one picture.
uniform sampler2D light_rooms : filter_linear, repeat_disable;
uniform sampler2D light_hall : filter_linear, repeat_disable;
uniform sampler2D light_night : filter_linear, repeat_disable;
uniform sampler2D light_morning : filter_linear, repeat_disable;
uniform float lamp = 0.0;
uniform float ceiling = 0.0;
uniform float kitchen = 0.0;
uniform float bed = 0.0;
uniform float hall = 0.0;
uniform float night = 0.0;
uniform float morning = 0.0;
// Where the bedroom begins, in meters along x.
const float BEDROOM = 5.56;

#define ADD_LIGHT(picture, strength) if (strength > 0.0) { vec3 root = texture(picture, at).rgb; light += root * root * strength; }

vec3 room_light(vec2 at, float x) {
	vec3 light = vec3(0.0);
	float near = x > BEDROOM ? bed : kitchen;
	ADD_LIGHT(light_lamp, lamp)
	ADD_LIGHT(light_ceiling, ceiling)
	ADD_LIGHT(light_rooms, near)
	ADD_LIGHT(light_hall, hall)
	ADD_LIGHT(light_night, night)
	ADD_LIGHT(light_morning, morning)
	return light;
}
