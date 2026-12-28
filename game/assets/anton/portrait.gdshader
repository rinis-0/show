shader_type spatial;
render_mode cull_disabled;
uniform sampler2D skin : source_color, filter_linear_mipmap;
uniform sampler2D eyes : source_color, filter_linear_mipmap;
uniform sampler2D blink : source_color, filter_linear_mipmap;
uniform sampler2D lips : source_color, filter_linear_mipmap;
uniform vec3 frame = vec3(0.0);

float window_mask(vec2 p, vec2 extent, vec2 edge) {
	vec2 w = 1.0 - smoothstep(extent-edge,extent,abs(p));
	return w.x*w.y;
}

void fragment() {
	vec3 c = texture(skin,UV).rgb;
	// UV2 holds rest coordinates so the atlas follows the skinned head.
	vec2 p = vec2(UV2.x*1297.0-1.0,(1.744-UV2.y)*1297.0+46.0);
	vec2 eye = p-vec2(0.0,204.0);
	float upper = window_mask(eye+vec2(0.0,12.0),vec2(81.0,55.0),vec2(13.0,23.0))*COLOR.r;
	if (upper>0.0) {
		vec2 offset = eye*vec2(0.825,0.821);
		vec2 at = vec2(84.0+168.0*frame.z,60.0+120.0*frame.y);
		vec3 art = texture(eyes,(at+offset)/vec2(1512.0,600.0),-0.3).rgb;
		if(frame.y>4.5) {
			art = texture(blink,(vec2(786.5,1074.0)+offset)/1254.0,-0.3).rgb;
		}
		c=mix(c,art*vec3(0.84,0.74,0.75),upper);
	}
	vec2 mouth = p-vec2(1.0,284.5);
	float weight=window_mask(mouth-vec2(0.0,3.0),vec2(49.0,25.0),vec2(12.0,10.0))*COLOR.r;
	if(weight>0.0) {
		vec2 center=vec2(181.0+362.0*mod(frame.x,4.0),166.0+362.0*floor(frame.x/4.0));
		if(frame.x==6.0 || frame.x==7.0) {center.y+=9.0;}
		vec2 lip=mouth*vec2(3.43-0.13*step(8.0,frame.x),3.04);
		vec3 art=texture(lips,(center+lip)/vec2(1448.0,1086.0),-0.45).rgb;
		c=mix(c,art,weight*smoothstep(-19.0,-10.0,mouth.y));
	}
	ALBEDO=c;
	ROUGHNESS=0.92;
	SPECULAR=0.12;
}
