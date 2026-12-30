// Street furniture (see tools/blender/props.py): everything is stored in the vertices.
// COLOR.rgb = square root of the colour, COLOR.a = open sky, UV = (roughness, 1 - metal);
// a roughness of 2 marks lamps, which shine at night.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

void fragment() {
	vec3 c = COLOR.rgb * COLOR.rgb;
	float sky = COLOR.a;
	float dirt = 0.86 + 0.14 * hash13(floor(wpos * 150.0));
	ALBEDO = c * dirt * mix(0.5, 1.0, sky);
	ROUGHNESS = min(UV.x, 1.0);
	METALLIC = 1.0 - UV.y;
	SPECULAR = 0.45;
	AO = sky;
	AO_LIGHT_AFFECT = 0.3;
	CITY_LIGHT_MIRROR(0.2)
	EMISSION = step(1.5, UV.x) * vec3(1.0, 0.78, 0.5) * night * 9.0;
}
