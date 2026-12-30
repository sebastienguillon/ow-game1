// The panes of a train close by: clear, or one could not look in. Those of the doors slide along with them, as in train.gdshader.
shader_type spatial;
render_mode blend_premul_alpha, cull_back, depth_draw_never, diffuse_burley, specular_schlick_ggx, shadows_disabled;

#include "res://shaders/city_light.gdshaderinc"

const float DOOR_WAY = 0.63;

void vertex() {
	int mark = int(UV.y + 0.5);
	if (mark > 0) {
		VERTEX.z += (mark == 1 || mark == 3 ? -DOOR_WAY : DOOR_WAY) * (mark < 3 ? INSTANCE_CUSTOM.r : INSTANCE_CUSTOM.g);
	}
}

void fragment() {
	ALBEDO = vec3(0.0);
	ROUGHNESS = 0.03;
	SPECULAR = 0.6;
	ALPHA = 0.22;
	CITY_LIGHT_MIRROR(0.2)
}
