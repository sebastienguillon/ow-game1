// The Christmas present in the zoo (ZooPresent). COLOR: its colour, a: open sky; UV: a place on the paper (m); UV2.x: 1 for wrapping paper, 0 for ribbon.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

// Small stars in rows, every second row moved by half a step.
float stars(vec2 p) {
	vec2 q = p / 0.052;
	q.x += 0.5 * mod(floor(q.y), 2.0);
	float turned = fract(sin(dot(floor(q), vec2(12.9898, 78.233))) * 43.758) * TAU;
	vec2 c = fract(q) - 0.5;
	float a = atan(c.y, c.x) + turned;
	float reach = mix(0.13, 0.30, pow(abs(cos(a * 2.5)), 3.0));
	float soft = max(fwidth(length(c)), 0.01);
	return smoothstep(reach + soft, reach - soft, length(c)) * smoothstep(0.6, 0.2, fwidth(q.x) + fwidth(q.y));
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.32;
	if (UV2.x > 0.5) {
		ALBEDO = mix(ALBEDO, vec3(0.50, 0.29, 0.05), stars(UV));
		ROUGHNESS = 0.42;
	}
	ALBEDO *= mix(0.45, 1.0, COLOR.a);
	SPECULAR = 0.35;
	AO = COLOR.a;
	AO_LIGHT_AFFECT = 0.3;
	CITY_LIGHT
}
