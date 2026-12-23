// Hair of the realistic people: strands cut out of cards, with edges smoothed by MSAA.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, alpha_to_coverage;

#include "res://shaders/city_light.gdshaderinc"

uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;

void fragment() {
	vec4 s = texture(color_map, UV);
	ALBEDO = s.rgb;
	ALPHA = s.a;
	ALPHA_SCISSOR_THRESHOLD = 0.45;
	ALPHA_ANTIALIASING_EDGE = 0.35;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(color_map, 0));
	ROUGHNESS = 0.62;
	SPECULAR = 0.2;
	NORMAL_MAP = texture(normal_map, UV).xyz;
	NORMAL_MAP_DEPTH = 0.5;
	CITY_LIGHT
}
