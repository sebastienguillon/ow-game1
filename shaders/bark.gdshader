// Bark that peels off in patches, as on the plane trees of many city streets.
// UV in meters-ish: around the trunk and along it. UV2.y = sway in the wind; UV2.x = 1: dark furrowed bark instead.
shader_type spatial;
render_mode diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"

varying vec3 local;

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float vnoise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash13(i), hash13(i + vec3(1, 0, 0)), f.x), mix(hash13(i + vec3(0, 1, 0)), hash13(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash13(i + vec3(0, 0, 1)), hash13(i + vec3(1, 0, 1)), f.x), mix(hash13(i + vec3(0, 1, 1)), hash13(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 sway = vec3(sin(TIME * 0.9 + at.x * 0.3) * 0.05, 0.0, cos(TIME * 0.7 + at.z * 0.3) * 0.04) * UV2.y;
	vec3 c0 = MODEL_MATRIX[0].xyz;
	vec3 c2 = MODEL_MATRIX[2].xyz;
	VERTEX += vec3(dot(sway, c0) / dot(c0, c0), 0.0, dot(sway, c2) / dot(c2, c2));
	local = VERTEX * vec3(1.0, 0.55, 1.0);
}

void fragment() {
	float big = vnoise(local * 11.0) * 0.65 + vnoise(local * 27.0) * 0.35;
	float fine = VERTEX.z > -25.0 ? vnoise(local * 90.0) : 0.5;
	vec3 c = mix(vec3(0.115, 0.098, 0.075), vec3(0.20, 0.185, 0.135), smoothstep(0.44, 0.50, big));
	c = mix(c, vec3(0.34, 0.32, 0.23), smoothstep(0.60, 0.65, big));
	if (UV2.x > 0.5) {
		c = mix(vec3(0.055, 0.044, 0.034), vec3(0.135, 0.112, 0.086), smoothstep(0.35, 0.65, vnoise(local * vec3(34.0, 9.0, 34.0))));
	}
	c *= 0.72 + 0.5 * fine;
	ALBEDO = c;
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
	CITY_LIGHT
}
