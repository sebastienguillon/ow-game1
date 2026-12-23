// Clothes of the realistic people. `dye` makes the same outfit look different on each person.
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"

uniform sampler2D color_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform float rough = 0.85;
instance uniform vec4 dye = vec4(1.0);

void fragment() {
	vec3 c = texture(color_map, UV).rgb;
	// Alpha 1: multiply. Alpha 0: replace whatever is bright blue, keeping its folds.
	c = dye.a > 0.5 ? c * dye.rgb : mix(c, dye.rgb * clamp(c.b / 0.35, 0.4, 1.6), smoothstep(0.06, 0.2, c.b - c.r));
	ALBEDO = c;
	ROUGHNESS = rough;
	SPECULAR = 0.3;
	NORMAL_MAP = texture(normal_map, UV).xyz;
	// Cloth fibres catch light at grazing angles.
	RIM = 0.08;
	RIM_TINT = 0.8;
	CITY_LIGHT
}
