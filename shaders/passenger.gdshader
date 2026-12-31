// All the people in a car of a train, as one mesh: they sit or stand still (scripts/rail/passengers.gd). COLOR is the root of their colours, dyed already.
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;

varying vec3 tint;

void vertex() {
	tint = COLOR.rgb * COLOR.rgb;
}

void fragment() {
	ALBEDO = tint;
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
	// The roof keeps out most of the sky, and the lamps of the car make up for some of it, as in train.gdshader.
	AO = 0.5;
	AO_LIGHT_AFFECT = 0.4;
	EMISSION = tint * vec3(1.0, 1.0, 0.88) * mix(0.14, 0.42, night);
	{
		CITY_LIGHT
	}
	IRRADIANCE.rgb *= 0.55;
}
