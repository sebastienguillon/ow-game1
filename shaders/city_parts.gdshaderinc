// Shared by the shaders of buildings: noise, and the rooms behind windows.
// Declare `uniform float night` first.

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

float band(float f, float lo, float hi, float fw) {
	return smoothstep(lo - fw, lo + fw, f) * (1.0 - smoothstep(hi - fw, hi + fw, f));
}

vec3 to_linear(vec3 c) {
	return pow(max(c, vec3(0.0)), vec3(2.2));
}

// What you see through a window. p: where the ray enters (m, from the room's lower left
// corner); d: its direction (x right, y up, z inward); size: width and height of the room.
// kind: 0 home, 1 office, 2 shop, 3 cafe.
vec3 room(vec2 p, vec3 d, vec2 size, vec2 id, int kind, float lit) {
	float r1 = hash12(id + 3.7);
	float r2 = hash12(id * 1.31 + 11.0);
	float depth = kind >= 2 ? 6.0 : (kind == 1 ? 7.0 : 4.0);
	p = clamp(p, vec2(0.01), size - 0.01);
	vec3 inv = 1.0 / max(abs(d), vec3(1e-4));
	float tx = (d.x > 0.0 ? size.x - p.x : p.x) * inv.x;
	float ty = (d.y > 0.0 ? size.y - p.y : p.y) * inv.y;
	float tz = depth * inv.z;
	float t = min(tx, min(ty, tz));
	vec3 h = vec3(p, 0.0) + d * t;
	vec3 wall = kind == 1 ? vec3(0.5, 0.5, 0.48) : mix(vec3(0.55, 0.47, 0.36), vec3(0.42, 0.47, 0.48), r1);
	if (kind == 3) {
		wall = mix(vec3(0.62, 0.50, 0.30), vec3(0.50, 0.36, 0.20), r1);      // years of smoke
	}
	vec3 wood = vec3(0.13, 0.058, 0.026);
	vec3 c;
	float lamp = 0.0;
	if (t == ty) {
		if (d.y > 0.0) {
			c = vec3(0.62);
			vec2 g = kind == 0 ? abs(h.xz - vec2(size.x * 0.5, depth * 0.5)) - 0.25 : abs(fract(h.xz / vec2(1.6, 1.8)) - 0.5) * vec2(1.6, 1.8) - vec2(0.45, 0.12);
			lamp = 1.0 - smoothstep(0.0, 0.05, max(g.x, g.y));
			if (kind == 3) {
				lamp = 1.0 - smoothstep(0.15, 0.18, length(fract(h.xz / 1.9) - 0.5) * 1.9);
			}
		} else {
			c = kind == 1 ? vec3(0.13, 0.14, 0.16) : vec3(0.22, 0.14, 0.08);
		}
	} else if (t == tz) {
		c = wall * 0.9;
		if (kind == 2) {
			// Shelves full of goods.
			vec2 g = h.xy / vec2(1.0, 0.38);
			float bay = floor(g.x);
			float row = floor(g.y);
			float width = mix(0.07, 0.24, hash12(vec2(bay, row) + id));
			float item = floor(h.x / width);
			float kindof = hash12(vec2(bay, row) * 1.7 + id);
			float each = hash12(vec2(item, row) + id * 1.3);
			vec3 goods = mix(vec3(0.42, 0.33, 0.22), mix(vec3(0.45, 0.10, 0.07), mix(vec3(0.12, 0.22, 0.34), vec3(0.55, 0.52, 0.44), step(0.5, each)), step(0.35, kindof)), step(0.3, fract(kindof * 5.0)));
			goods *= 0.55 + 0.6 * each;
			float tall = 0.45 + 0.45 * hash12(vec2(item, row) * 2.1 + id);
			float there = step(0.08, fract(h.x / width)) * step(0.1, fract(g.y)) * step(fract(g.y), tall) * step(0.05, fract(g.x));
			c = mix(vec3(0.085, 0.065, 0.05), goods * 0.75, there * step(h.y, 2.28));
		} else if (kind == 3) {
			// The bar: bottles in front of a mirror, below them the counter with its zinc top.
			float shelf = (h.y - 1.30) / 0.37;
			float up = fract(shelf) * 0.37;
			float each = hash12(vec2(floor(h.x / 0.10), floor(shelf)) + id);
			vec3 drink = each < 0.45 ? vec3(0.34, 0.14, 0.03) : (each < 0.7 ? vec3(0.03, 0.12, 0.05) : (each < 0.85 ? vec3(0.28, 0.02, 0.02) : vec3(0.55, 0.52, 0.42)));
			float bottle = step(0.12, each) * step(abs(fract(h.x / 0.10) - 0.5), up < 0.17 ? 0.36 : 0.12) * step(up, 0.27);
			vec3 mirror = vec3(0.36, 0.30, 0.22) * (0.65 + 0.5 * vnoise(h.xy * vec2(1.3, 0.9) + id));
			c = mix(mix(mirror, drink, bottle), wood, step(0.335, up));
			c = h.y > 2.41 ? wall * 0.9 : (h.y > 1.30 ? c : (h.y > 1.08 ? wood * 0.6 : (h.y > 1.02 ? vec3(0.55) : wood * mix(0.75, 1.1, step(0.04, abs(fract(h.x / 0.7) - 0.5))))));
		} else {
			// A picture or a door.
			vec2 q = abs(h.xy - vec2(size.x * mix(0.3, 0.7, r2), kind == 0 ? 1.7 : 1.05)) - (kind == 0 ? vec2(0.45, 0.3) : vec2(0.5, 1.05));
			c = mix(c, mix(vec3(0.1, 0.12, 0.2), vec3(0.3, 0.16, 0.08), r1), 1.0 - step(0.0, max(q.x, q.y)));
		}
	} else {
		c = wall * 0.75;
		if (kind == 3) {
			c = h.y < 1.1 ? wood : mix(c, vec3(0.42, 0.36, 0.27), step(abs(h.y - 1.75), 0.45) * step(abs(fract(h.z / 1.6) - 0.5), 0.40));      // mirrors
		}
	}
	// Corners are darker.
	vec3 e = min(h, vec3(size, depth) - h);
	float edge = t == ty ? min(e.x, e.z) : (t == tz ? min(e.x, e.y) : min(e.y, e.z));
	c *= mix(0.5, 1.0, smoothstep(0.0, 1.1, edge));
	// A row of furniture or desks standing in the room.
	float tf = (kind >= 2 ? 1.3 : 1.9) * inv.z;
	if (tf < t) {
		vec3 f = vec3(p, 0.0) + d * tf;
		float cell = floor(f.x / 0.85);
		float top = 0.55 + 0.75 * hash12(vec2(cell, 7.0) + id);
		bool bench = mod(cell, 3.0) > 0.5;
		if (kind == 3) {
			top = bench ? 0.98 : 0.0;
		}
		if (f.y < top) {
			c = mix(vec3(0.05, 0.04, 0.035), vec3(0.24, 0.17, 0.12), hash12(vec2(cell, 1.0) + id * 1.9));
			if (kind == 3) {
				c = f.y > 0.92 ? wood * 1.4 : (r2 < 0.7 ? vec3(0.13, 0.014, 0.011) : vec3(0.022, 0.055, 0.03));      // red or green leather
				c *= 0.72 + 0.28 * smoothstep(0.0, 0.10, abs(fract(f.x / 0.42) - 0.5));
			}
			c *= 0.6 + 0.4 * step(0.06, top - f.y);
			h.z = f.z;
		}
	}
	// Daylight fades away from the window; lamps fill the room at night.
	float day = (1.0 - night) * (0.16 * exp(-h.z * 0.5) + 0.02);
	vec3 bulb = kind == 0 || kind == 3 ? vec3(1.0, 0.72, 0.42) : (kind == 2 ? vec3(1.0, 0.86, 0.68) : vec3(0.92, 0.96, 1.0));
	float on = kind >= 2 ? 1.0 : lit;
	return c * (day + bulb * on * mix(kind >= 2 ? 0.17 : 0.06, 0.75, night)) + bulb * lamp * on * mix(0.8, 1.6, night);
}
