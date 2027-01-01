// Walls, vaults, floors and stairs of the stations below ground (UnderSkin). The tubes burn day and night, so their light is worked out once at each corner: COLOR.a, up to MOST.
// No other light gets down here. UV: metres along and up the wall, across the floor, or from the edge of a step. UV2.x: the part. COLOR.rgb: its colour.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;

#include "beam.gdshaderinc"

const int PLAIN = 0;
const int TILE = 1;             // white, with a bevel, 15 x 7.5 cm, as in every old station
const int MOUTON = 2;           // orange, of about 1970
const int FLAT = 3;             // Andreu and Motte's
const int UPRIGHT = 4;          // beige, standing in columns
const int PAINT = 5;            // a painted vault
const int ASPHALT = 6;
const int STEP = 7;
const int STONES = 8;
const int STEEL = 9;
const int SHEETS = 10;          // panels of sheet metal, of the 1960s. UV2.y: the colour of their bars
const int NORD = 11;            // a vault of the Nord-Sud company: white tiles, and in COLOR.rgb the double line around the field over each bay. UV.y counts from the nearer wall
const int SLABS = 12;           // of pale stone (Louvre)
const float BAY = 4.0;          // RailStation.BAY
const vec3 WHITE = vec3(0.70, 0.695, 0.65);
const vec3 BARS[5] = { vec3(0.150, 0.300, 0.225), vec3(0.030, 0.090, 0.300), vec3(0.550, 0.330, 0.020), vec3(0.330, 0.020, 0.013), vec3(0.120, 0.045, 0.190) };
const float MOST = 2.0;         // UnderSkin.MOST
const vec3 TUBES = vec3(1.0, 0.96, 0.84);

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(12.9898, 78.233)), dot(i + vec2(1.0, 0.0), vec2(12.9898, 78.233)), dot(i + vec2(0.0, 1.0), vec2(12.9898, 78.233)),
			dot(i + vec2(1.0), vec2(12.9898, 78.233)))) * 43758.5453);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

float one(vec2 id) {
	return fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453);
}

// Tiles of a size (m), every second row moved by `moved` of one. xy: how the tile leans at its bevelled edge, z: how much of a joint, w: a number of its own.
vec4 tiles(vec2 at, vec2 size, float moved, float bevel) {
	vec2 q = at / size;
	q.x += moved * mod(floor(q.y), 2.0);
	vec2 off = (fract(q) - 0.5) * size;
	vec2 edge = size * 0.5 - abs(off);                       // to the nearest edge
	vec2 w = fwidth(at);
	float seen = clamp(1.6 - max(w.x, w.y) / 0.010, 0.0, 1.0);
	vec2 lean = bevel > 0.0 ? sign(off) * smoothstep(bevel + w, vec2(0.002), edge) : vec2(0.0);
	lean *= edge.x < edge.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
	float near = min(edge.x, edge.y);
	float joint = 1.0 - smoothstep(0.0008, 0.0018 + max(w.x, w.y) * 0.9, near);
	return vec4(lean * seen, joint * seen, one(floor(q)));
}

// Stones: x the number of the one that lies there, y how close its edge is (0 to 1).
vec2 stones(vec2 at) {
	vec2 i = floor(at);
	float first = 9.0;
	float second = 9.0;
	float which = 0.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			vec2 cell = i + vec2(float(x), float(y));
			float h = one(cell);
			vec2 d = cell + 0.5 + 0.8 * (vec2(h, fract(h * 57.31)) - 0.5) - at;
			float l = dot(d, d);
			if (l < first) {
				second = first;
				first = l;
				which = h;
			} else {
				second = min(second, l);
			}
		}
	}
	return vec2(which, clamp((sqrt(second) - sqrt(first)) * 2.2, 0.0, 1.0));
}

void fragment() {
	int part = int(UV2.x + 0.5);
	vec3 c = COLOR.rgb;
	float light = COLOR.a * MOST;
	vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	vec3 along = normalize(cross(up, NORMAL) + vec3(1e-5));
	vec3 rise = cross(NORMAL, along);                        // up the wall, or over the vault
	ROUGHNESS = 0.85;
	SPECULAR = 0.3;
	vec3 n = NORMAL;
	float far = -VERTEX.z;
	if (part == TILE || part == FLAT || part == UPRIGHT || part == MOUTON || part == NORD) {
		vec4 t;
		if (part == NORD) {
			// How far inside the field: along the platform from the border between two bays, or up from the wall.
			float u = abs(fract(UV.x / BAY + 0.5) - 0.5) * BAY - 0.300;
			float q = min(u, UV.y - 0.150);
			float w = max(fwidth(UV.x), fwidth(UV.y));
			float line = smoothstep(-0.5 * w, 0.5 * w, q) - smoothstep(0.075 - 0.5 * w, 0.075 + 0.5 * w, q) + smoothstep(0.150 - 0.5 * w, 0.150 + 0.5 * w, q) - smoothstep(0.225 - 0.5 * w, 0.225 + 0.5 * w, q);
			c = mix(WHITE, c, line);
		}
		if (part == TILE || part == NORD) {
			t = tiles(UV, vec2(0.150, 0.075), 0.5, 0.012);
			c *= 0.97 + 0.06 * t.w;
		} else if (part == FLAT) {
			t = tiles(UV, vec2(0.300, 0.100), 0.0, 0.0);
			c *= 0.96 + 0.08 * t.w;
		} else if (part == UPRIGHT) {
			t = tiles(UV, vec2(0.075, 0.150), 0.0, 0.0);
			c *= 0.90 + 0.18 * t.w;
		} else {
			// Laid level and in line, in two shades and some between them.
			t = tiles(UV, vec2(0.240, 0.075), 0.0, 0.010);
			if (c.b > c.r) {
				c = t.w < 0.34 ? WHITE : c * (t.w < 0.67 ? 0.55 : 1.35);      // Saint-Lazare: white among two blues
			} else {
				c *= mix(vec3(0.62, 0.50, 0.42), vec3(1.16, 1.22, 1.30), step(0.42, t.w) * 0.72 + 0.28 * fract(t.w * 7.3));
			}
		}
		ROUGHNESS = 0.16;
		SPECULAR = 0.5;
		// The light falls from above: an edge that leans up is brighter than one that leans down.
		light *= 1.0 + 0.30 * t.y + 0.06 * t.x;
		n = normalize(n + (rise * t.y + along * t.x) * 0.55);
		c = mix(c, c * vec3(0.45, 0.43, 0.40), t.z);
		// Older dirt low on the wall.
		c *= 0.90 + 0.10 * smoothstep(0.0, 0.5, UV.y) - 0.05 * noise(UV * vec2(1.3, 0.6));
	} else if (part == SLABS) {
		// A metre and a half long, each with a shade and a grain of its own. No tile, so no gloss.
		vec2 q = UV / vec2(1.50, 0.75);
		q.x += 0.5 * mod(floor(q.y), 2.0);
		vec2 away = abs(fract(q + 0.5) - 0.5) * vec2(1.50, 0.75);
		float joint = 1.0 - smoothstep(0.003, 0.004 + max(fwidth(UV.x), fwidth(UV.y)), min(away.x, away.y));
		c *= 0.90 + 0.14 * one(floor(q)) + 0.10 * (noise(UV * vec2(2.2, 9.0) + floor(q) * 7.0) - 0.5) + 0.06 * (noise(UV * 31.0) - 0.5);
		c *= 1.0 - 0.45 * joint;
		ROUGHNESS = 0.55;
	} else if (part == SHEETS) {
		// Panels 1.875 m long, held by bars, most of them the green of water. Folded edges catch the light above and lie in the shade below.
		float w = fwidth(UV.y);
		float y = fract(UV.y / 0.52) * 0.52 - 0.26;
		float bar = smoothstep(0.034 + w, 0.034 - w, abs(y));
		float joint = smoothstep(0.006 + fwidth(UV.x), 0.004, abs(fract(UV.x / 1.875 + 0.5) - 0.5) * 1.875) * (1.0 - bar);
		c = mix(c * (0.97 + 0.05 * noise(UV * vec2(0.8, 3.0))), BARS[int(UV2.y + 0.5)], bar);
		c *= 1.0 - 0.55 * joint;
		light *= 1.0 + 0.35 * bar * clamp(y / 0.034, -1.0, 1.0) - 0.22 * smoothstep(0.075, 0.034, -y) * step(y, -0.034);
		ROUGHNESS = 0.34;
		SPECULAR = 0.5;
	} else if (part == PAINT) {
		// Patches where water came through, and where somebody has painted over them.
		float old = noise(UV * 0.42 + 11.0) * 0.6 + noise(UV * 1.9) * 0.4;
		c *= mix(vec3(1.0), vec3(0.80, 0.755, 0.66), smoothstep(0.55, 0.80, old) * 0.8);
		c *= 0.965 + 0.05 * noise(UV * 23.0) * clamp(1.0 - far / 12.0, 0.0, 1.0);
		ROUGHNESS = 0.55;
	} else if (part == ASPHALT) {
		float grain = (noise(UV * 260.0) - 0.5) * clamp(1.0 - far / 6.0, 0.0, 1.0);
		c *= 0.86 + 0.20 * noise(UV * 1.1) + 0.14 * noise(UV * 7.0) + 0.70 * grain;
		// Chewing gum and worn ways.
		vec2 g = UV * 2.6;
		vec2 spot = fract(g) - 0.5 - 0.35 * vec2(one(floor(g)) - 0.5, one(floor(g) + 7.0) - 0.5);
		c *= 1.0 - 0.45 * step(0.62, one(floor(g) + 3.0)) * smoothstep(0.060, 0.045, length(spot)) * clamp(1.0 - far / 16.0, 0.0, 1.0);
		ROUGHNESS = 0.50 + 0.25 * noise(UV * 3.0);
		SPECULAR = 0.4;
	} else if (part == STEP) {
		c *= 0.88 + 0.25 * noise(UV * 90.0) * clamp(1.0 - far / 8.0, 0.0, 1.0);
		float w = fwidth(UV.y);
		float dark = smoothstep(0.015 - w, 0.015 + w, UV.y) * smoothstep(0.075 + w, 0.075 - w, UV.y);
		c = mix(c, vec3(0.040, 0.038, 0.034), dark);
		ROUGHNESS = 0.6;
	} else if (part == STONES) {
		float seen = clamp(1.4 - max(fwidth(UV.x), fwidth(UV.y)) / 0.022, 0.0, 1.0);
		if (seen > 0.0) {
			vec2 s = stones(UV * 27.0);
			c *= mix(0.92, (0.62 + 0.85 * fract(s.x * 13.7)) * (0.28 + 0.72 * s.y), seen);
		} else {
			c *= 0.92;
		}
		// Oil between the bars.
		c *= 0.62 + 0.38 * smoothstep(0.35, 0.75, abs(abs(UV.y) - 1.5));
	} else if (part == STEEL) {
		METALLIC = 0.6;
		ROUGHNESS = 0.38;
	}
	vec3 mirrored = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz;
	NORMAL = n;
	ALBEDO = c;
	IRRADIANCE = vec4(TUBES * light, 1.0);
	if (beam_from.w > 0.0) {
		IRRADIANCE.rgb += headlamps((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz);
	}
	// What shines in it: the tubes overhead, and the pale walls around.
	RADIANCE = vec4(TUBES * light * (0.40 + 2.6 * smoothstep(0.55, 0.95, mirrored.y)), 1.0);
}

void light() {
}
