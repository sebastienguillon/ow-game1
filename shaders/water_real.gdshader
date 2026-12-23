// The sea of the realistic look: water.gdshader, mirroring the photographed sky.
shader_type spatial;
render_mode cull_back, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform vec3 deep : source_color = vec3(0.03, 0.13, 0.19);
uniform vec3 shallow : source_color = vec3(0.07, 0.26, 0.3);

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec2 wave(vec2 p, vec2 k, float speed, float amp) {
	return amp * cos(dot(p, k) + TIME * speed) * k;
}

void fragment() {
	vec2 p = wpos.xz;
	vec2 g = vec2(0.0);
	g += wave(p, vec2(0.08, 0.05), 1.1, 0.2);
	g += wave(p, vec2(-0.06, 0.11), 1.4, 0.15);
	g += wave(p, vec2(0.31, -0.22), 2.3, 0.08);
	g += wave(p, vec2(-0.45, -0.37), 3.1, 0.05);
	g += wave(p, vec2(1.1, 0.7), 4.7, 0.02);
	vec3 n_world = normalize(vec3(-g.x * 3.0, 1.0, -g.y * 3.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(n_world, 0.0)).xyz);
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = mix(shallow, deep, facing);
	ROUGHNESS = 0.04;
	SPECULAR = 0.6;
	vec3 d = reflect(normalize(wpos - CAMERA_POSITION_WORLD), n_world);
	IRRADIANCE = vec4(city_sky_color.rgb, 1.0);
	RADIANCE = vec4(city_sky(vec3(d.x, abs(d.y), d.z), 3.0), 1.0);
}
