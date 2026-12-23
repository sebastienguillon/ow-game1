// The realistic drivers: colours stored in the vertices.
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.85;
	SPECULAR = 0.3;
	CITY_LIGHT
}
