// Car windows and lamp covers: dark tint, full-strength reflections.
shader_type spatial;
render_mode blend_premul_alpha, cull_back, depth_draw_never, diffuse_burley, specular_schlick_ggx, shadows_disabled;

#include "res://shaders/city_light.gdshaderinc"

void fragment() {
	ALBEDO = vec3(0.0);
	ROUGHNESS = 0.03;
	SPECULAR = 0.75;
	ALPHA = UV.y > 6.5 ? 0.1 : 0.5;  // the covers of headlamps are clear (tools/blender/badges.py, mark 7)
	CITY_LIGHT_MIRROR(0.2)
}
