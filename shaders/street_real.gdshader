// The road surface of the realistic look: photographed asphalt, worn paint, tyre tracks,
// repairs, cracks and manhole covers. Markings follow the same rules as ground.gdshader.
shader_type spatial;
render_mode cull_back, diffuse_burley;

#include "res://shaders/city_light.gdshaderinc"

uniform sampler2DArray surface_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray surface_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float block = 100.0;
uniform float road_half = 7.0;
uniform float lane_w = 3.5;
uniform vec3 line_white : source_color = vec3(0.80, 0.80, 0.77);
uniform vec3 line_yellow : source_color = vec3(0.80, 0.58, 0.14);

const float ASPHALT = 6.0;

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
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x),
		mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}

float stripe(float d, float hw) {
	float fw = fwidth(d);
	return 1.0 - smoothstep(hw - fw, hw + fw, abs(d));
}

// See ground.gdshader. Returns (rgb, mask).
vec4 markings(float across, float along, float to_cross, bool approach) {
	if (to_cross < road_half + 0.4) {
		return vec4(0.0);
	}
	float a = abs(across);
	float yellow = stripe(a - 0.16, 0.06) * step(road_half + 4.3, to_cross);
	float dash = step(fract(along / 9.0), 0.4);
	float white = stripe(a - lane_w, 0.06) * dash * step(road_half + 4.5, to_cross);
	if (approach) {
		float stop_line = stripe(to_cross - (road_half + 4.6), 0.2) * step(0.3, a) * step(a, road_half - 0.5);
		white = max(white, stop_line);
	}
	float fw = fwidth(across) / 1.1;
	float bar = abs(fract(across / 1.1) - 0.5);
	float zone = step(road_half + 0.9, to_cross) * step(to_cross, road_half + 3.6);
	white = max(white, zone * (1.0 - smoothstep(0.25 - fw, 0.25 + fw, bar)) * step(a, road_half - 0.5));
	return yellow > white ? vec4(line_yellow, yellow) : vec4(line_white, white);
}

void fragment() {
	vec2 p = wpos.xz;
	vec2 off = p - round(p / block) * block;
	vec2 d = abs(off);
	vec2 uv = p / 4.04;
	vec4 s = texture(surface_color, vec3(uv, ASPHALT));
	vec2 nm = texture(surface_normal, vec3(uv, ASPHALT)).xy * 2.0 - 1.0;
	float far_n = vnoise(p * 0.09) * 0.6 + vnoise(p * 0.37 + 5.0) * 0.4;
	vec3 col = s.rgb * 0.27 * (0.72 + 0.5 * far_n);
	float rough = s.a;

	// Position across the road and along it, for tracks and patches.
	bool along_z = d.x < road_half && d.y >= road_half;
	bool along_x = d.y < road_half && d.x >= road_half;
	float across = along_z ? off.x : off.y;
	float along = along_z ? p.y : p.x;
	vec4 m = vec4(0.0);
	if (along_z) {
		m = markings(off.x, p.y, d.y, off.x * off.y > 0.0);
	} else if (along_x) {
		m = markings(off.y, p.x, d.x, off.y * off.x < 0.0);
	}
	if (along_z || along_x) {
		// Tyres polish two darker tracks in each lane, oil drips between them.
		float lane = mod(abs(across), lane_w) - lane_w * 0.5;
		float track = exp(-pow((abs(lane) - 0.8) / 0.28, 2.0));
		float oil = exp(-pow(lane / 0.35, 2.0)) * smoothstep(0.35, 0.8, vnoise(vec2(across * 2.0, along * 0.45)));
		col *= 1.0 - 0.13 * track - 0.22 * oil;
		rough -= 0.10 * track + 0.12 * oil;
		// The gutter collects dust.
		float gutter = smoothstep(road_half - 0.9, road_half, abs(across));
		col = mix(col, vec3(0.085, 0.078, 0.067), gutter * 0.45 * vnoise(vec2(along * 0.7, across)));
		// Rectangular repairs, sealed at the edges.
		vec2 grid = vec2(along / 17.0, (across + road_half) / lane_w);
		vec2 id = floor(grid) + (along_z ? 71.0 : 13.0) + floor(p / block) * 31.0;
		if (hash12(id) > 0.72) {
			vec2 q = fract(grid) * vec2(17.0, lane_w);
			vec2 lo = vec2(2.0 + 5.0 * hash12(id + 3.0), 0.35);
			vec2 hi = lo + vec2(2.0 + 6.0 * hash12(id + 9.0), lane_w - 0.9);
			vec2 e = min(q - lo, hi - q);
			float in_ = min(e.x, e.y);
			float fw = fwidth(in_) + 0.004;
			float seal = 1.0 - smoothstep(0.035, 0.035 + fw, abs(in_));
			float patch_ = smoothstep(-fw, fw, in_);
			col = mix(col, s.rgb * 0.19, patch_);
			col = mix(col, vec3(0.018), seal * 0.85);
			rough = mix(rough, 0.55, seal);
			m.a *= 1.0 - 0.6 * patch_;
		}
	}
	// Cracks.
	vec2 cp = p * 0.55 + vec2(vnoise(p * 1.7), vnoise(p * 1.7 + 9.0)) * 0.9;
	float crack = 1.0 - smoothstep(0.0, 0.008 + fwidth(cp.x) * 0.35, abs(vnoise(cp) - 0.5));
	crack *= smoothstep(0.62, 0.8, vnoise(p * 0.11 + 3.0)) * step(0.35, vnoise(p * 0.9 + 17.0));
	col *= 1.0 - 0.4 * crack;

	// Manhole covers near the crossings.
	vec2 mh = off - vec2(1.75, 3.1) * sign(off + 0.001);
	vec2 cover = vec2(min(length(mh), length(d - vec2(1.75, 27.0))), 0.0);
	float r = cover.x;
	float fr = fwidth(r) + 0.002;
	float metal = 1.0 - smoothstep(0.33, 0.33 + fr, r);
	float gap = 1.0 - smoothstep(0.012, 0.012 + fr, abs(r - 0.34));
	float ribs = step(0.5, fract(p.x * 9.0)) * 0.5 + step(0.5, fract(p.y * 9.0)) * 0.5;
	col = mix(col, vec3(0.085, 0.08, 0.075) * (0.7 + 0.5 * ribs), metal);
	col = mix(col, vec3(0.01), gap);

	// Paint wears off where the stones stick out.
	float wear = smoothstep(0.12, 0.42, vnoise(p * 2.3) * 0.5 + vnoise(p * 9.0) * 0.2 + s.g * 0.8);
	float paint = m.a * wear * (1.0 - metal);
	col = mix(col, m.rgb * (0.65 + 0.35 * s.g * 2.0), paint);
	rough = mix(rough, 0.6, paint);

	ALBEDO = col;
	ROUGHNESS = clamp(mix(rough, 0.45, metal), 0.25, 1.0);
	METALLIC = 0.6 * metal;
	SPECULAR = 0.4;
	vec3 bent = normalize(vec3(nm.x, sqrt(max(1.0 - dot(nm, nm), 0.05)), -nm.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	CITY_LIGHT
}
