// All static city geometry (sidewalks, grass, buildings, roofs) in one material,
// so each chunk is a single draw call. UV2.y selects the surface style (see City.S_*),
// COLOR.rgb is the tint (sRGB) and COLOR.a a per-building random seed.
// Wall UVs are in meters, so windows are drawn procedurally.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

// 0 = day, 1 = night: lights a share of the windows.
uniform float night : hint_range(0.0, 1.0) = 0.0;

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	float a = hash12(i);
	float b = hash12(i + vec2(1.0, 0.0));
	float c = hash12(i + vec2(0.0, 1.0));
	float d = hash12(i + vec2(1.0, 1.0));
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// 1 between lo and hi, antialiased with the pixel footprint fw.
float band(float f, float lo, float hi, float fw) {
	return smoothstep(lo - fw, lo + fw, f) * (1.0 - smoothstep(hi - fw, hi + fw, f));
}

vec3 to_linear(vec3 c) {
	return pow(c, vec3(2.2));
}

void fragment() {
	int style = int(UV2.y + 0.5);
	vec3 base = to_linear(COLOR.rgb);
	// Round the seed: interpolation adds tiny per-pixel differences, and the hash
	// would turn them into noise.
	float seed = floor(COLOR.a * 255.0 + 0.5);
	vec3 albedo = base;
	float rough = 0.9;
	float metal = 0.0;
	float spec = 0.5;
	vec3 emit = vec3(0.0);

	if (style <= 3) {
		// Walls: a grid of window cells. win_box is the window inside a cell.
		vec2 spacing = vec2(3.6, 3.0);
		vec4 win_box = vec4(0.3, 0.36, 0.7, 0.8);
		if (style == 0) { spacing = vec2(3.0, 3.8); win_box = vec4(0.06, 0.14, 0.94, 0.96); }
		else if (style == 1) { spacing = vec2(3.4, 3.1); win_box = vec4(0.22, 0.28, 0.78, 0.84); }
		else if (style == 2) { spacing = vec2(6.0, 4.5); win_box = vec4(0.08, 0.62, 0.92, 0.88); }
		vec2 cell = UV / spacing;
		vec2 id = floor(cell);
		vec2 f = fract(cell);
		vec2 fw = fwidth(cell) * 0.75;
		float win = band(f.x, win_box.x, win_box.z, fw.x) * band(f.y, win_box.y, win_box.w, fw.y);
		if (style <= 1 && id.y < 0.5) {
			// Ground floor: shop windows.
			win = band(f.x, 0.04, 0.96, fw.x) * band(f.y, 0.06, 0.78, fw.y);
		}
		float r1 = hash12(id + vec2(seed * 7.0, seed * 3.0));
		float r2 = hash12(id * 1.7 + vec2(seed * 5.0 + 3.1, seed * 11.0));
		vec3 glass = mix(vec3(0.02, 0.025, 0.035), vec3(0.14, 0.17, 0.22), r1 * 0.7);
		if (style == 0) {
			glass = mix(glass, to_linear(vec3(0.33, 0.42, 0.52)), 0.35);
		}
		float slab = 1.0 - 0.12 * (1.0 - smoothstep(0.0, 0.08 + fw.y, f.y));
		albedo = mix(base * slab, glass, win);
		rough = mix(0.88, 0.06, win);
		metal = mix(0.0, 0.2, win);
		spec = mix(0.4, 0.8, win);
		float lit = step(0.62, r2);
		vec3 warm = mix(vec3(1.0, 0.72, 0.42), vec3(0.8, 0.9, 1.0), step(0.85, r1));
		emit = warm * win * lit * night * (0.8 + 0.8 * r1);
		albedo *= mix(0.7, 1.0, smoothstep(0.0, 3.0, UV.y));
	} else if (style == 4) {
		// Flat roof: gravel.
		albedo = base * (0.82 + 0.18 * hash12(floor(wpos.xz * 1.5)));
		rough = 0.95;
	} else if (style == 5) {
		// Roof tiles.
		float rows = fract(UV.y / 0.32);
		albedo = base * (0.72 + 0.28 * smoothstep(0.0, 0.25, rows));
		rough = 0.85;
	} else if (style == 6) {
		// Sidewalk slabs.
		vec2 t = wpos.xz / 1.5;
		vec2 tf = abs(fract(t) - 0.5);
		float joint = smoothstep(0.455, 0.49, max(tf.x, tf.y));
		vec3 stone = to_linear(vec3(0.58, 0.57, 0.55));
		albedo = stone * (0.9 + 0.1 * hash12(floor(t))) * (1.0 - 0.3 * joint);
		rough = 0.92;
	} else if (style == 7) {
		// Grass.
		float n = vnoise(wpos.xz * 0.35) * 0.6 + vnoise(wpos.xz * 2.1) * 0.4;
		albedo = mix(to_linear(vec3(0.21, 0.33, 0.12)), to_linear(vec3(0.33, 0.45, 0.17)), n);
		rough = 0.95;
		spec = 0.2;
	} else {
		// Plain concrete.
		albedo = base * (0.92 + 0.08 * vnoise(wpos.xz * 0.8 + wpos.y));
		rough = 0.9;
	}

	ALBEDO = albedo;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = spec;
	EMISSION = emit;
}
