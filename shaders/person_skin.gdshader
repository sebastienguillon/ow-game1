// Skin, eyes and shoes of the realistic people.
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"

uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform float rough = 0.52;
uniform float shine = 0.4;
uniform vec3 through = vec3(0.0);      // light that passes through thin parts, such as ears

void fragment() {
	ALBEDO = texture(color_map, UV).rgb;
	ROUGHNESS = rough;
	SPECULAR = shine;
	NORMAL_MAP = texture(normal_map, UV).xyz;
	BACKLIGHT = through;
	CITY_LIGHT
}
