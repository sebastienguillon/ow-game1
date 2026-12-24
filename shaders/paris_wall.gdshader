// Facades of Paris as flat walls: everything on them is drawn here. For courtyards, and for the street
// beyond the reach of ParisDetail, whose modelled facades follow the same measures (see ParisFacades).
//
// UV: bays from the left end, meters above the ground floor. CUSTOM0: height of the ground floor, of the
// others, width of a bay, code (style + 8 on a street + 16 with shops + 32 * number of the door's bay).
// UV2: number of floors above, kind of roof. COLOR: tint / 3; a = the building's seed.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;

#include "res://shaders/city_parts.gdshaderinc"

varying vec3 wpos;
varying vec3 wnormal;
varying flat vec4 spec;

#include "res://shaders/paris_parts.gdshaderinc"
#include "res://shaders/patchwork.gdshaderinc"

// Openings by style: width, foot above the floor, gap below the next floor, width of the stone around it.
const vec4 OPENING[6] = {vec4(1.05, 0.50, 0.55, 0.0), vec4(1.12, 0.28, 0.55, 0.12), vec4(1.22, 0.16, 0.55, 0.16),
	vec4(1.90, 0.85, 0.35, 0.0), vec4(1.70, 0.90, 0.90, 0.25), vec4(1.45, 0.35, 0.50, 0.0)};

void vertex() {
	if (patchwork && chunk_is_loaded(CUSTOM1.r)) {
		VERTEX = vec3(0.0);
	}
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnormal = MODEL_NORMAL_MATRIX * NORMAL;
	spec = CUSTOM0;
}

void fragment() {
	float seed = floor(COLOR.a * 255.0 + 0.5);
	int code = int(spec.w + 0.5);
	int style = code % 8;
	bool street = (code / 8) % 2 == 1;
	bool shops = (code / 16) % 2 == 1;
	float door_bay = float(code / 32) - 1.0;
	float first = spec.x;
	float each = spec.y;
	float bw = spec.z;
	float floors = UV2.x;
	vec3 n = normalize(wnormal);
	vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n));
	vec3 b = vec3(0.0, 1.0, 0.0);
	vec3 ray = -(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
	vec3 dir = vec3(dot(ray, t), dot(ray, b), max(-dot(ray, n), 1e-3));
	vec2 fw = fwidth(vec2(UV.x * max(bw, 0.5), UV.y));
	float px = max(max(fw.x, fw.y), 0.002);

	Skin s;
	s.emit = vec3(0.0);
	s.spec = 0.35;
	int layer = style == HAUSSMANN || style == MONUMENT ? LIMESTONE : (style == MODERN ? CONCRETE : (style == INTERWAR ? (seed < 120.0 ? BRICK : LIMESTONE) : PLASTER));
	surface(layer, n, t, b, s);
	s.albedo *= COLOR.rgb * 3.0;

	float up = UV.y;
	bool low = up < first;
	float level = low ? -1.0 : min(floor((up - first) / max(each, 1.0)), floors - 1.0);
	float fy = low ? up : up - first - level * each;
	float fh = low ? first : each;
	float bay = floor(UV.x);
	float fx = (UV.x - bay - 0.5) * bw;       // from the middle of the bay
	vec2 id = vec2(bay + floor(seed) * 7.0, level + 3.0);

	if (style == HAUSSMANN || style == RESTORATION || style == MONUMENT) {
		// Mouldings between the floors, a shadow below them.
		float edge = min(fy, 9.0);
		float over = fh - fy;
		float line = inside(edge - 0.10, px) * (level == 0.0 || style != RESTORATION ? 1.0 : 0.5);
		s.albedo *= 1.0 + 0.12 * line;
		s.albedo *= 1.0 - 0.38 * inside(over - 0.13, px) * (low ? 1.0 : 0.7);
		if (low && style == HAUSSMANN) {
			// Grooves between the big blocks of the ground floor.
			float g = abs(fract(up / 0.46) - 0.5) * 0.46;
			s.albedo *= 1.0 - 0.45 * inside(0.23 - g - 0.018, px);
		}
	}
	if (bw > 0.5 && up > -0.2) {
		vec4 o = OPENING[style];
		float w = min(o.x, bw - 0.5);
		float foot = o.y;
		float head = fh - o.z;
		int kind = style == MODERN ? 1 : 0;
		bool is_door = low && street && bay == door_bay;
		bool is_shop = low && street && shops && !is_door;
		if (low) {
			foot = 1.0;
			head = first - 0.8;
		}
		if (is_door) {
			w = min(style == OLD ? 1.3 : 2.1, bw - 0.4);
			foot = 0.0;
			head = min(first - 0.5, 3.3);
		}
		if (is_shop) {
			// A wooden front from wall to wall: sign on top, glass between posts, a panel below.
			vec3 paint = shop_paint(seed);
			float h = first - 0.35;
			if (fy < h) {
				float post = inside(0.5 * bw - 0.14 - abs(fx), px);
				float sign_ = 1.0 - inside(fy - (h - 0.62), px);
				float panel = inside(fy - 0.55, px);
				float solid = max(max(post, sign_), panel);
				s.albedo = paint;
				s.rough = 0.45;
				s.bent = n;
				float line = inside(abs(fy - (h - 0.62)) - 0.02, px);
				s.albedo *= 1.0 - 0.5 * line;
				vec2 in_shop = vec2(fx + 0.5 * bw, max(fy, 0.01));       // the wall goes on below the floor
				vec3 goods = room(in_shop, normalize(dir), vec2(bw, first), id, 2, 1.0);
				s.albedo = mix(vec3(0.0), s.albedo, solid);
				s.emit = goods * (1.0 - solid) * 0.9;
				s.rough = mix(0.04, s.rough, solid);
				s.spec = mix(0.8, 0.4, solid);
				// Letters, too far away to read.
				float ink = step(0.45, vnoise(vec2((UV.x * bw) * 5.0, 3.0) + seed)) * inside(abs(fy - (h - 0.32)) - 0.13, px) * inside(abs(fx) - bw * 0.36, px);
				s.albedo = mix(s.albedo, vec3(0.55, 0.47, 0.30), ink * sign_ * 0.7);
				s.emit += ink * sign_ * night * vec3(0.5, 0.40, 0.25);
			}
		} else {
			vec2 m = vec2(fx + 0.5 * w, fy - foot);
			vec2 size = vec2(w, head - foot);
			vec2 e = vec2(abs(fx) - 0.5 * w, abs(fy - 0.5 * (foot + head)) - 0.5 * size.y);
			float hole = inside(max(e.x, e.y), px);
			// Smooth stone around the opening, a sill, and a small cornice above.
			if (o.w > 0.0) {
				float rim = inside(max(e.x - o.w, e.y - o.w), px) * (1.0 - hole);
				s.albedo *= 1.0 + 0.10 * rim;
				float ledge = inside(max(e.x - o.w - 0.08, abs(fy - head - o.w - 0.06) - 0.07), px);
				s.albedo *= 1.0 + 0.10 * ledge - 0.30 * inside(max(e.x - o.w - 0.04, abs(fy - head - o.w + 0.05) - 0.04), px);
			}
			// Shutters folded back against the wall.
			if (!low && (style == OLD || style == RESTORATION) && fract(seed * 0.093) < 0.55 && bw > 2.0 * w - 0.2) {
				float leaf = inside(max(abs(abs(fx) - w) - 0.5 * w + 0.03, e.y), px);
				float slat = mix(1.0, 0.62 + 0.38 * smoothstep(0.1, 0.5, fract(fy / 0.055)), clamp(1.0 - px * 40.0, 0.0, 1.0));
				vec3 paint = fract(seed * 0.31) < 0.6 ? vec3(0.42, 0.41, 0.38) : (fract(seed * 0.31) < 0.8 ? vec3(0.23, 0.26, 0.24) : vec3(0.17, 0.12, 0.08));
				s.albedo = mix(s.albedo, paint * slat, leaf);
				s.rough = mix(s.rough, 0.7, leaf);
				s.bent = normalize(mix(s.bent, n, leaf));
			}
			if (hole > 0.0) {
				Skin p = s;
				if (is_door) {
					vec2 q = vec2(abs(fx), fy);
					float leafs = inside(q.x - 0.012, px);
					vec2 pan = abs(vec2(q.x - 0.25 * w, mod(fy, size.y / 3.0) - size.y / 6.0)) - vec2(0.25 * w - 0.14, size.y / 6.0 - 0.13);
					float edge = inside(abs(max(pan.x, pan.y)) - 0.015, px);
					p.albedo = door_paint(seed) * (1.0 - 0.6 * max(leafs, edge * 0.6)) * (0.6 + 0.4 * smoothstep(0.0, 0.3, size.y - m.y));
					p.rough = 0.35;
					p.bent = n;
				} else {
					french_window(m, size, id, dir, n, t, b, px, kind, p);
				}
				s.albedo = mix(s.albedo, p.albedo, hole);
				s.emit = mix(s.emit, p.emit, hole);
				s.rough = mix(s.rough, p.rough, hole);
				s.spec = mix(s.spec, p.spec, hole);
				s.bent = normalize(mix(s.bent, p.bent, hole));
			}
			// Railings: at each window, or along the whole second and last floor.
			if (!low && style != MODERN && style != MONUMENT) {
				bool whole = style == HAUSSMANN && street && floors >= 4.0 && (level == 1.0 || level == floors - 1.0);
				float iron = ironwork(vec2(UV.x * bw, fy - (whole ? 0.05 : foot)), whole ? 1.0 : 1.0 - foot * 0.8, px, style == HAUSSMANN ? 1.0 : 0.0);
				iron *= whole ? 1.0 : inside(e.x - 0.03, px);
				s.albedo = mix(s.albedo, vec3(0.012), iron);
				s.emit *= 1.0 - iron;
				s.spec = mix(s.spec, 0.3, iron);
				s.rough = mix(s.rough, 0.55, iron);
				if (whole) {
					s.albedo *= 1.0 - 0.35 * inside(abs(fy - each + 0.0) - 0.0, px);
				}
			}
			if (!low && street && style == HAUSSMANN && floors >= 4.0 && (level == 0.0 || level == floors - 2.0)) {
				s.albedo *= 1.0 - 0.45 * smoothstep(0.75, 0.0, fh - fy) * (1.0 - hole * 0.3);      // under the balcony
			}
		}
	}
	// The cornice, and its shadow.
	float to_top = first + floors * each - up;
	if (floors > 0.0) {
		s.albedo *= 1.0 + 0.10 * inside(to_top - 0.28, px) - 0.35 * inside(abs(to_top - 0.36) - 0.08, px);
	}
	s.albedo = weathered(s.albedo, n, t, up, seed);

	ALBEDO = s.albedo;
	ROUGHNESS = s.rough;
	SPECULAR = s.spec;
	EMISSION = s.emit;
	NORMAL = normalize((VIEW_MATRIX * vec4(s.bent, 0.0)).xyz);
	CITY_LIGHT_MIRROR(0.2)
}
