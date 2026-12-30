// Clothes of the people. They are grey: `above` and `below` dye them, so that one model wears many colours (see Wardrobe).
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/person_dye.gdshaderinc"

uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic;      // alpha: which dye (ZONES in person.py)
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform float rough = 0.85;
instance uniform vec3 above : instance_index(0) = vec3(0.5);
instance uniform vec3 below : instance_index(1) = vec3(0.5);

const float NEUTRAL = 0.5;      // the grey of the cloth, as in person.py

void fragment() {
	vec4 c = texture(color_map, UV);
	vec3 dye = c.a > 0.82 ? above : c.a > 0.47 ? below : vec3(NEUTRAL);
	ALBEDO = c.rgb * dye * (FILM / NEUTRAL);
	ROUGHNESS = rough;
	SPECULAR = 0.3;
	NORMAL_MAP = texture(normal_map, UV).xyz;
	// Cloth fibres catch light at grazing angles.
	RIM = 0.08;
	RIM_TINT = 0.8;
	CITY_LIGHT
}
