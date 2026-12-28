shader_type spatial;
render_mode cull_disabled;
uniform sampler2D skin : source_color, filter_linear_mipmap;
uniform sampler2D half_lid : source_color, filter_linear_mipmap;
uniform sampler2D shut : source_color, filter_linear_mipmap;
uniform sampler2D smile : source_color, filter_linear_mipmap;
uniform int eyelid = 0;
uniform int mouth = 0;
uniform bool friendly = false;

void fragment() {
	vec3 c = texture(skin, UV).rgb;
	// Unposed portrait coordinates, independent of the neck and head bones.
	vec2 p = vec2(UV2.x,1.74-UV2.y)*1838.71+vec2(0.0,20.0);
	if (abs(p.x)<112.0 && abs(p.y-250.0)<34.0) {
		if (eyelid==1) { c=texture(half_lid,UV).rgb; }
		if (eyelid==2) { c=texture(shut,UV).rgb; }
	}
	if (abs(p.x)<65.0 && abs(p.y-378.0)<31.0) {
		if (friendly) { c=texture(smile,UV).rgb; }
		if (mouth>0) {
			float d = p.y-379.0+(friendly ? 5.0 : 1.0)*pow(abs(p.x)*0.024,2.0);
			float gap = mouth==1 ? 3.2 : 5.8;
			float a = 1.0-smoothstep(0.8,1.15,length(vec2(p.x/33.0,(d-1.0)/gap)));
			vec3 inner = vec3(0.023,0.005,0.007);
			if (mouth==2) {
				inner = mix(inner,vec3(0.33,0.23,0.19),1.0-smoothstep(-1.9,-0.5,d));
			}
			c=mix(c,inner,a);
		}
	}
	ALBEDO=c;
	ROUGHNESS=0.93;
	SPECULAR=0.12;
}
