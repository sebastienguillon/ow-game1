// Car windows and lamp covers: dark tint, full-strength reflections.
shader_type spatial;
render_mode blend_premul_alpha, cull_back, depth_draw_never, diffuse_burley, specular_schlick_ggx, shadows_disabled;

void fragment() {
	ALBEDO = vec3(0.0);
	ROUGHNESS = 0.03;
	SPECULAR = 0.75;
	ALPHA = 0.5;
}
