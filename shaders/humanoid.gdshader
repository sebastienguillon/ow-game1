// Low-poly people. The whole body is one mesh; limbs are animated here instead of
// with bones. UV.x is the part (0 body, 1 left leg, 2 right leg, 3 left arm,
// 4 right arm) and UV.y the height of its joint. COLOR.rgb is the sRGB color.
shader_type spatial;
render_mode cull_back, diffuse_burley;

instance uniform float phase = 0.0;  // walk cycle
instance uniform float amp = 0.0;    // swing amount (0 = standing)
instance uniform float air = 0.0;    // 1 = jumping pose
instance uniform float limp = 0.0;   // 1 = knocked down

void vertex() {
	int part = int(UV.x + 0.5);
	if (part > 0) {
		float s = sin(phase);
		float a = 0.0;
		if (part == 1) { a = s * amp; a = mix(a, 0.55, air); a = mix(a, 0.35, limp); }
		else if (part == 2) { a = -s * amp; a = mix(a, -0.25, air); a = mix(a, -0.2, limp); }
		else if (part == 3) { a = -s * amp * 0.8; a = mix(a, -0.5, air); a = mix(a, -2.6, limp); }
		else { a = s * amp * 0.8; a = mix(a, -0.5, air); a = mix(a, -2.2, limp); }
		float pivot = UV.y;
		vec3 p = VERTEX - vec3(0.0, pivot, 0.0);
		float c = cos(a);
		float sn = sin(a);
		p = vec3(p.x, p.y * c - p.z * sn, p.y * sn + p.z * c);
		VERTEX = p + vec3(0.0, pivot, 0.0);
		NORMAL = vec3(NORMAL.x, NORMAL.y * c - NORMAL.z * sn, NORMAL.y * sn + NORMAL.z * c);
	}
}

void fragment() {
	ALBEDO = pow(COLOR.rgb, vec3(2.2));
	ROUGHNESS = 0.8;
}
