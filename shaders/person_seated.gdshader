// The drivers and their passengers: colours stored in the vertices, dyed like those of the crowd (person_far).
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/person_dye.gdshaderinc"

instance uniform vec3 above : instance_index(0) = vec3(0.5);
instance uniform vec3 below : instance_index(1) = vec3(0.5);
instance uniform vec3 hair : instance_index(2) = vec3(0.05);
instance uniform vec3 skin : instance_index(3) = vec3(1.0);

varying vec3 tint;

void vertex() {
	tint = person_dye(COLOR, above, below, hair, skin);
}

void fragment() {
	ALBEDO = tint;
	ROUGHNESS = 0.85;
	SPECULAR = 0.3;
	CITY_LIGHT
}
