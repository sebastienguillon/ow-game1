// Every car part in one material. UV.x is a material id:
// 0 paint, 1 glass, 2 trim/rubber, 3 headlight, 4 taillight, 5 rim.
// COLOR.rgb is the sRGB tint.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform float night : hint_range(0.0, 1.0) = 0.0;
instance uniform float brake = 0.0;

void fragment() {
	int id = int(UV.x + 0.5);
	vec3 c = pow(COLOR.rgb, vec3(2.2));
	if (id == 0) {
		ALBEDO = c;
		METALLIC = 0.45;
		ROUGHNESS = 0.28;
		CLEARCOAT = 0.6;
		CLEARCOAT_ROUGHNESS = 0.1;
	} else if (id == 1) {
		ALBEDO = vec3(0.025, 0.03, 0.04);
		METALLIC = 0.2;
		ROUGHNESS = 0.05;
		SPECULAR = 0.8;
	} else if (id == 2) {
		ALBEDO = c;
		ROUGHNESS = 0.75;
	} else if (id == 3) {
		ALBEDO = vec3(0.85);
		ROUGHNESS = 0.2;
		EMISSION = vec3(1.0, 0.95, 0.85) * (0.15 + night * 5.0) * c;
	} else if (id == 4) {
		ALBEDO = vec3(0.45, 0.04, 0.04);
		ROUGHNESS = 0.2;
		EMISSION = vec3(1.0, 0.06, 0.03) * (0.25 + night * 1.2 + brake * 4.0);
	} else {
		ALBEDO = c;
		METALLIC = 0.85;
		ROUGHNESS = 0.3;
	}
}
