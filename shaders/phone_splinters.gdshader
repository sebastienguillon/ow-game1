// The panes of a telephone booth that a car ran into (PhoneBooths): each splinter flies off, falls on the street and stays there.
// VERTEX: the middle of the splinter, UV: a corner of it, COLOR: four numbers by chance, NORMAL: the side its pane was on.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;

#include "res://shaders/city_light.gdshaderinc"

uniform float age = 0.0;            // since the crash (s)
uniform vec3 push = vec3(0.0);      // how fast the car was, in the space of the booth (m/s)

void vertex() {
	vec3 v = NORMAL * (0.4 + 2.2 * COLOR.r) + (COLOR.gba - 0.5) * vec3(2.6, 3.0, 2.6) + push * (0.25 + 0.55 * fract(COLOR.r * 7.0 + COLOR.g * 3.0));
	vec3 from = VERTEX;
	// Where it lands. The ground there may lie lower than the sidewalk: twice is close enough.
	float ground = 0.0;
	float falls = 0.0;
	for (int i = 0; i < 2; i++) {
		falls = (v.y + sqrt(max(v.y * v.y + 19.6 * (from.y - ground), 0.0))) / 9.8;
		vec3 there = (MODEL_MATRIX * vec4(from + v * vec3(falls, 0.0, falls), 1.0)).xyz;
		ground = clamp(city_ground_at(there.xz) - MODEL_MATRIX[3].y, -1.5, 1.5) + 0.012 + 0.01 * COLOR.b;
	}
	float t = min(age, falls);
	float slide = 0.10 * (1.0 - exp(-max(age - falls, 0.0) * 6.0));
	vec3 at = from + v * vec3(t + slide, t, t + slide) - vec3(0.0, 4.9 * t * t, 0.0);
	// It turns in the air and ends up flat.
	float landed = smoothstep(falls - 0.06, falls, age);
	at.y = mix(at.y, ground, landed);
	float a = COLOR.g * TAU + t * (COLOR.b - 0.5) * 34.0;
	float b = (COLOR.r * TAU + t * (COLOR.a - 0.5) * 40.0) * (1.0 - landed) + 0.25 * (COLOR.r - 0.5) * landed;
	vec3 along = vec3(cos(a), 0.0, sin(a));
	vec3 across = vec3(-sin(a) * cos(b), sin(b), cos(a) * cos(b));
	VERTEX = at + along * UV.x + across * UV.y;
	NORMAL = normalize(cross(across, along));
}

void fragment() {
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	// Broken edges make it pale.
	ALBEDO = vec3(0.62, 0.70, 0.68);
	ROUGHNESS = 0.15;
	SPECULAR = 0.9;
	CITY_LIGHT
}
