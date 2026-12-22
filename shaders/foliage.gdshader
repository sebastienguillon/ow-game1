// Trees: one MultiMesh per chunk. UV.x is 1 on the crown, which takes the instance
// color (sRGB), and 0 on the trunk, which is always bark.
shader_type spatial;
render_mode cull_back, diffuse_burley;

varying flat vec3 tint;

void vertex() {
	vec3 bark = vec3(0.3, 0.22, 0.15);
	tint = pow(mix(bark, COLOR.rgb, UV.x), vec3(2.2));
}

void fragment() {
	ALBEDO = tint;
	ROUGHNESS = 0.95;
	SPECULAR = 0.3;
}
