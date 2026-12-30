// The panes of a telephone booth (PhoneModel): clear glass, a little dirty, that mirrors the street. UV: from the lower left corner of a pane; UV2: which one.
shader_type spatial;
render_mode blend_premul_alpha, cull_disabled, depth_draw_never, diffuse_burley, specular_schlick_ggx, shadows_disabled;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/phone_lamp.gdshaderinc"

varying vec3 at;
varying vec2 state;

void vertex() {
	at = VERTEX;
	state = INSTANCE_CUSTOM.rg;
}

float streaks(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(i.x + vec4(0.0, 1.0, 0.0, 1.0) + (i.y + vec4(0.0, 0.0, 1.0, 1.0)) * 57.0) * 43.758);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

void fragment() {
	// Dust in the lower corners, and what the rain left of it.
	vec2 edge = min(UV, 1.0 - UV);
	float dirt = 0.0;
	if (VERTEX.z > -30.0) {
		vec2 p = UV + UV2 * 7.3;
		dirt = (0.35 + 0.65 * streaks(p * vec2(60.0, 4.0))) * (smoothstep(0.14, 0.0, edge.x) * 0.5 + smoothstep(0.30, 0.0, UV.y));
		dirt = (dirt * 0.09 + 0.010) * (0.6 + 1.2 * state.y);
	}
	ALBEDO = vec3(0.42, 0.41, 0.38) * dirt;
	ALPHA = 0.045 + dirt;
	ROUGHNESS = 0.03;
	SPECULAR = 0.5;
	// Lit from inside, the dirt shows.
	EMISSION = TUBES * (ALBEDO * 0.6 + 0.001) * tubes_on(state.x);
	float mirror = VERTEX.z > -45.0 ? 0.2 : 0.0;
	CITY_LIGHT_MIRROR(mirror)
}
