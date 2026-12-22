// The road surface: one big plane that follows the player. Lane markings,
// stop lines and crosswalks are drawn from world coordinates, so they cost no
// geometry and line up with the city grid everywhere.
shader_type spatial;
render_mode cull_back, diffuse_burley;

uniform float block = 100.0;
uniform float road_half = 7.0;
uniform float lane_w = 3.5;
uniform float coast = 2024.0;
uniform vec3 asphalt : source_color = vec3(0.2, 0.205, 0.21);
uniform vec3 line_white : source_color = vec3(0.86, 0.86, 0.82);
uniform vec3 line_yellow : source_color = vec3(0.88, 0.66, 0.16);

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

// 1 within hw of zero, antialiased.
float stripe(float d, float hw) {
	float fw = fwidth(d);
	return 1.0 - smoothstep(hw - fw, hw + fw, abs(d));
}

// Markings of a road. across: signed offset from its centerline. along: position
// along it. to_cross: distance to the crossing road's centerline. approach: true
// on the lanes that drive toward the nearest intersection (right-hand traffic).
// Returns (rgb, mask).
vec4 markings(float across, float along, float to_cross, bool approach) {
	if (to_cross < road_half + 0.4) {
		return vec4(0.0);
	}
	float a = abs(across);
	float yellow = stripe(a - 0.16, 0.07);
	float dash = step(fract(along / 9.0), 0.45);
	float white = stripe(a - lane_w, 0.07) * dash;
	white = max(white, stripe(a - (road_half - 0.35), 0.07));
	if (approach) {
		float stop_line = stripe(to_cross - (road_half + 4.3), 0.22) * step(0.3, a) * step(a, road_half - 0.3);
		white = max(white, stop_line);
	}
	float zone = step(road_half + 0.9, to_cross) * step(to_cross, road_half + 3.6);
	float zebra = step(fract(across / 1.1), 0.55) * step(a, road_half - 0.4);
	white = max(white, zone * zebra);
	if (yellow > white) {
		return vec4(line_yellow, yellow);
	}
	return vec4(line_white, white);
}

void fragment() {
	vec2 p = wpos.xz;
	if (max(abs(p.x), abs(p.y)) > coast) {
		discard;
	}
	vec2 off = p - round(p / block) * block;
	vec2 d = abs(off);
	float n = vnoise(p * 0.35) * 0.6 + vnoise(p * 2.7) * 0.4;
	float patches = smoothstep(0.62, 0.7, vnoise(p * 0.08 + 7.0));
	vec3 col = asphalt * (0.82 + 0.3 * n) * (1.0 - 0.12 * patches);
	vec4 m = vec4(0.0);
	if (d.x < road_half && d.y >= road_half) {
		// Road running north-south (along Z).
		m = markings(off.x, p.y, d.y, off.x * off.y > 0.0);
	} else if (d.y < road_half && d.x >= road_half) {
		// Road running east-west (along X).
		m = markings(off.y, p.x, d.x, off.y * off.x < 0.0);
	}
	float wear = 0.75 + 0.25 * vnoise(p * 1.3);
	ALBEDO = mix(col, m.rgb, m.a * wear);
	ROUGHNESS = mix(0.9, 0.7, m.a);
	SPECULAR = 0.35;
}
