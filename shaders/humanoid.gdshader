// Low-poly people. The whole body is one mesh; limbs are animated here instead of
// with bones. UV.x is the part (0 body, 1 left leg, 2 right leg, 3 left arm,
// 4 right arm), UV.y the height of its joint and UV2.x the garment.
//
// Four numbers describe a person: x limb swing (radians), y posture (1 = knocked
// down, -1 = in the air), z and w the outfit (see Humanoid.pack_look). They come
// from the `pose` instance uniform for the player and from INSTANCE_CUSTOM for the
// MultiMesh crowd; whichever is not in use is zero.
shader_type spatial;
render_mode cull_back, diffuse_burley;

instance uniform vec4 pose = vec4(0.0);
uniform vec3 palette[40];   // 8 colors (sRGB) each: skin, hair, top, bottom, shoes

varying flat vec3 tint;

void vertex() {
	vec4 data = pose + INSTANCE_CUSTOM;
	int a_look = int(data.z + 0.5);
	int b_look = int(data.w + 0.5);
	int garment = int(UV2.x + 0.5);
	int pick;
	if (garment == 0) { pick = a_look % 8; }
	else if (garment == 1) { pick = (a_look / 8) % 8; }
	else if (garment == 2) { pick = b_look % 8; }
	else if (garment == 3) { pick = (b_look / 8) % 8; }
	else { pick = (a_look / 64) % 8; }
	tint = pow(palette[garment * 8 + pick], vec3(2.2));

	int part = int(UV.x + 0.5);
	if (part > 0) {
		float swing = data.x;
		float air = clamp(-data.y, 0.0, 1.0);
		float limp = clamp(data.y, 0.0, 1.0);
		float a;
		if (part == 1) { a = mix(mix(swing, 0.55, air), 0.35, limp); }
		else if (part == 2) { a = mix(mix(-swing, -0.25, air), -0.2, limp); }
		else if (part == 3) { a = mix(mix(-swing * 0.8, -0.5, air), -2.6, limp); }
		else { a = mix(mix(swing * 0.8, -0.5, air), -2.2, limp); }
		vec3 p = VERTEX - vec3(0.0, UV.y, 0.0);
		float c = cos(a);
		float s = sin(a);
		VERTEX = vec3(p.x, p.y * c - p.z * s + UV.y, p.y * s + p.z * c);
		NORMAL = vec3(NORMAL.x, NORMAL.y * c - NORMAL.z * s, NORMAL.y * s + NORMAL.z * c);
	}
}

void fragment() {
	ALBEDO = tint;
	ROUGHNESS = 0.8;
}
