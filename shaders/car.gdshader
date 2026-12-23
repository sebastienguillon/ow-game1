// Every part of a car except its glass, in one material. UV.x is the part (see
// tools/blender/car.py), COLOR.r how much open sky the spot sees (baked). Paint colour
// (rgb) and brake lights (a) arrive in `look` for a Vehicle, and as custom data for traffic on rails.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;
instance uniform vec4 look = vec4(0.0);

varying flat vec3 paint;
varying flat float brake;
varying vec3 local;

const vec3 TINTS[12] = {
	vec3(1.0), vec3(0.022), vec3(0.62), vec3(0.9), vec3(0.32, 0.006, 0.008), vec3(0.42, 0.43, 0.45),
	vec3(0.035), vec3(0.72, 0.72, 0.70), vec3(0.020), vec3(0.075, 0.066, 0.058), vec3(0.55), vec3(0.015, 0.02, 0.09)};
const vec3 FINISH[12] = {      // roughness, metal, specular
	vec3(0.07, 0.0, 0.55), vec3(0.5, 0.0, 0.4), vec3(0.12, 1.0, 0.5), vec3(0.2, 0.0, 0.5), vec3(0.08, 0.0, 0.7), vec3(0.28, 0.95, 0.5),
	vec3(0.85, 0.0, 0.3), vec3(0.4, 0.0, 0.5), vec3(0.9, 0.0, 0.25), vec3(0.75, 0.0, 0.3), vec3(0.15, 1.0, 0.5), vec3(0.5, 0.0, 0.4)};

void vertex() {
	vec4 l = look + INSTANCE_CUSTOM;
	paint = pow(l.rgb, vec3(2.2));
	brake = l.a;
	local = VERTEX;
}

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

void fragment() {
	int id = int(UV.x + 0.5);
	float sky = COLOR.r;
	if (id >= 12) {
		// Glass, on the light version for distant traffic.
		ALBEDO = vec3(0.012, 0.014, 0.016);
		ROUGHNESS = 0.05;
		SPECULAR = 0.8;
	} else {
		vec3 c = TINTS[id];
		vec3 f = FINISH[id];
		ROUGHNESS = f.x;
		METALLIC = f.y;
		SPECULAR = f.z;
		if (id == 0) {
			c = paint;
			// Metal flakes that glitter up close, clear lacquer, and road dust on the lower body.
			float near = smoothstep(9.0, 2.0, length(VERTEX));
			float flake = hash13(floor(local * 700.0));
			c *= 1.0 + near * (step(0.93, flake) * 0.22 - 0.015);
			float dust = smoothstep(0.62, 0.22, local.y) * (0.5 + 0.5 * hash13(floor(local * 60.0)));
			c = mix(c, vec3(0.17, 0.15, 0.125), dust * 0.22);
			ROUGHNESS = f.x + dust * 0.2;
		}
		ALBEDO = c * mix(0.45, 1.0, sky);
		AO = sky;
		AO_LIGHT_AFFECT = 0.35;
		if (id == 3) {
			EMISSION = vec3(1.0, 0.96, 0.9) * (0.7 + night * 7.0);
		} else if (id == 4) {
			EMISSION = vec3(1.0, 0.03, 0.02) * (0.02 + night * 0.45 + brake * 4.0);
		}
	}
	CITY_LIGHT_MIRROR(0.35)
}
