// The panes of a train close by: clear, or one could not look in. Those of the doors slide along with them, as in train.gdshader.
shader_type spatial;
render_mode blend_premul_alpha, cull_back, depth_draw_never, diffuse_burley, specular_schlick_ggx, shadows_disabled;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/shed.gdshaderinc"

uniform vec2 door = vec2(0.63, 0.0);
uniform float ends = 1.0e9;
uniform float tint = 0.22;         // how dark the glass is

varying vec3 at;

void vertex() {
	int mark = int(UV.y + 0.5);
	if (mark > 0) {
		float open = mark < 3 ? INSTANCE_CUSTOM.r : INSTANCE_CUSTOM.g;
		VERTEX.z += (mark == 1 || mark == 3 ? -door.x : door.x) * open;
		VERTEX.x += sign(VERTEX.x) * door.y * smoothstep(0.0, 0.12, open);
	}
	float over = (MODEL_MATRIX * vec4(VERTEX, 1.0)).z - ends;
	if (over > 0.0) {
		VERTEX.z -= over / MODEL_MATRIX[2].z;
	}
	at = in_station((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
}

void fragment() {
	ALBEDO = vec3(0.0);
	ROUGHNESS = 0.03;
	SPECULAR = 0.6;
	ALPHA = tint;
	if (is_in_shed(at)) {
		CITY_LIGHT
		vec3 n = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
		// The panes around a cab bend: what they mirror is a blur.
		float bend = length(fwidth(n)) / max(length(fwidth(at)), 1e-4);
		RADIANCE = vec4(in_the_shed(at, reflect(-(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz, n), 0.25 + 0.2 * smoothstep(0.12, 0.5, bend)), 1.0);
	} else {
		CITY_LIGHT_MIRROR(0.2)
	}
}
