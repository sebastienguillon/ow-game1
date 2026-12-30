// Shared by the shaders of Paris: photographed and drawn surfaces, tall French windows, ironwork.
// Needs city_parts.gdshaderinc, and the varyings wpos and wnormal.

uniform sampler2DArray surface_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // a = roughness
uniform sampler2DArray surface_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_size[12];    // real size of each surface (m)

// The layers: ParisLook.SURFACES.
const int LIMESTONE = 0;
const int PLASTER = 1;
const int ZINC = 2;
const int SLATE = 3;
const int COBBLES = 4;
const int GRANITE = 5;
const int ASPHALT = 6;
const int CONCRETE = 7;
const int GRASS = 8;
const int GRAVEL = 9;
const int BRICK = 10;
const int PAVING = 11;

// Styles of buildings, as in tools/paris/buildings.py.
const int OLD = 0;
const int RESTORATION = 1;
const int HAUSSMANN = 2;
const int MODERN = 3;
const int MONUMENT = 4;
const int INTERWAR = 5;

struct Skin {
	vec3 albedo;
	vec3 emit;
	vec3 bent;
	float rough;
	float spec;
};

// Surface `layer` at this pixel. t and b: right and up on the face.
void surface(int layer, vec3 n, vec3 t, vec3 b, inout Skin s) {
	vec2 uv = vec2(dot(wpos, t), -dot(wpos, b)) / tile_size[layer];
	vec4 c = texture(surface_color, vec3(uv, float(layer)));
	vec2 nm = texture(surface_normal, vec3(uv, float(layer))).xy * 2.0 - 1.0;
	s.albedo = c.rgb;
	s.rough = c.a;
	s.bent = normalize(n * sqrt(max(1.0 - dot(nm, nm), 0.05)) + t * nm.x + b * nm.y);
}

float inside(float d, float px) {
	return 1.0 - smoothstep(-0.5 * px, 0.5 * px, d);
}

// A tall window that opens inwards: two leaves with three panes each, net curtains, a room behind.
// m: meters from the lower left corner of the opening; size: of the opening; id: number of the window.
// px: size of a pixel on the wall (m).
void french_window(vec2 m, vec2 size, vec2 id, vec3 dir, vec3 n, vec3 t, vec3 b, float px, int kind, inout Skin s) {
	m = clamp(m, vec2(0.0), size);       // from afar, a pixel can reach over the edge
	float r = hash12(id * 1.7 + 3.1);
	float r2 = hash12(id * 2.9 + 17.0);
	float r3 = hash12(id * 0.7 + 41.0);
	vec3 wood = r3 < 0.75 ? vec3(0.50, 0.49, 0.45) : vec3(0.36, 0.34, 0.30);
	vec2 e = min(m, size - m);
	float frame = inside(min(e.x, e.y) - 0.055, px);
	frame = max(frame, inside(abs(m.x - 0.5 * size.x) - 0.045, px));
	float third = size.y / 3.0;
	float bar = abs(m.y - third * clamp(floor(m.y / third + 0.5), 1.0, 2.0));
	frame = max(frame, inside(bar - 0.016, px) * (kind == 1 ? 0.0 : 1.0));
	// The lowest part is a wooden panel.
	float panel = inside(m.y - 0.32, px) * step(2.0, size.y) * (kind == 0 ? 1.0 : 0.0);
	frame = max(frame, panel);

	float lit = step(0.62, r);
	if (px > 0.08) {
		// Distant windows (>~90 m): skip 3D room raytrace, curtain folds, and glass noise.
		vec3 bulb = kind == 1 ? vec3(0.45, 0.48, 0.50) : vec3(0.50, 0.36, 0.21);
		s.albedo = vec3(0.04);
		s.emit = bulb * lit * mix(0.04, 0.42, night) * 0.9;
		s.bent = n;
		s.rough = 0.08;
		s.spec = 0.7;
	} else {
		vec2 place = m + vec2((3.4 - size.x) * 0.5, 0.2);
		vec3 in_room = room(place, normalize(dir), vec2(3.4, max(size.y + 0.45, 2.6)), id, kind == 1 ? 1 : 0, lit);
		// Net curtains, drawn aside or closed.
		float half_w = 0.5 * size.x;
		float from_side = min(m.x, size.x - m.x) / half_w;
		float open = r2 < 0.25 ? 1.1 : (r2 < 0.8 ? 0.30 + 0.35 * r3 : 0.0);
		float folds = 0.80 + 0.20 * sin(m.x * 70.0 + 4.0 * sin(m.y * 0.9 + r * 9.0)) * clamp(1.0 - px * 20.0, 0.0, 1.0);
		float cloth = (1.0 - smoothstep(open - 0.03, open + 0.03, from_side + 0.10 * sin(m.y * 1.3))) * step(0.001, open);
		vec3 net = vec3(0.33, 0.32, 0.29) * folds;
		s.albedo = mix(vec3(0.0), net, cloth * 0.75);
		s.emit = mix(in_room, net * vec3(1.0, 0.75, 0.45) * lit * night * 0.8, cloth * 0.8) * 0.9;
		vec2 wob = vec2(vnoise(wpos.xz * 1.3 + wpos.y + id), vnoise(wpos.zy * 1.1 + id)) - 0.5;
		s.bent = normalize(n + (t * wob.x + b * wob.y) * 0.012);
		s.rough = 0.04;
		s.spec = 0.8;
	}
	// Shade of the lintel and the reveals.
	float deep = 1.0 - 0.5 * exp(-(size.y - m.y) * 5.0) - 0.25 * exp(-e.x * 9.0);
	s.albedo = mix(s.albedo, wood * (0.75 + 0.25 * smoothstep(0.0, 0.03, min(e.x, e.y))), frame) * deep;
	s.emit *= 1.0 - frame;
	s.rough = mix(s.rough, 0.5, frame);
	s.spec = mix(s.spec, 0.4, frame);
	s.bent = normalize(mix(s.bent, n, frame));
}

// How much of the view cast-iron bars cover. q: meters along the railing and up from its foot; h: its height.
float ironwork(vec2 q, float h, float px, float kind) {
	float full = kind < 0.5 ? 0.22 : 0.40;
	if (px > 0.045) {
		return full * step(0.0, q.y) * step(q.y, h);
	}
	if (kind > 1.5) {
		// Around a park: pointed bars through two rails, and a post here and there.
		float u = abs(fract(q.x / 0.13) - 0.5) * 0.13;
		float bar = inside(0.065 - u - 0.009 * clamp((h - q.y) / 0.10, 0.0, 1.0), px);
		float post = inside(abs(fract(q.x / 2.4) - 0.5) * 2.4 - 0.026, px) * step(q.y, h - 0.04);
		float beams = max(inside(abs(q.y - 0.12) - 0.016, px), inside(abs(q.y - h + 0.17) - 0.016, px));
		return mix(max(max(bar, post), beams), full * 0.8, smoothstep(0.012, 0.045, px)) * step(0.0, q.y) * step(q.y, h);
	}
	float step_ = kind < 0.5 ? 0.11 : 0.14;
	float x = abs(fract(q.x / step_) - 0.5) * step_;
	float bars = inside(abs(x - 0.5 * step_) - 0.008, px);
	float rails = max(inside(abs(q.y - 0.05) - 0.012, px), max(inside(abs(q.y - h + 0.02) - 0.024, px), inside(abs(q.y - h + 0.16) - 0.009, px)));
	float art = 0.0;
	if (kind > 0.5) {
		// Rings and scrolls between the bars.
		vec2 c = vec2(fract(q.x / 0.28) - 0.5, fract((q.y - 0.05) / 0.36) - 0.5) * vec2(0.28, 0.36);
		art = inside(abs(length(c) - 0.095) - 0.012, px);
		art = max(art, inside(abs(length(c - vec2(0.0, 0.02)) - 0.045) - 0.011, px));
		vec2 k = vec2(abs(c.x) - 0.14, abs(c.y) - 0.18);
		art = max(art, inside(abs(length(k) - 0.055) - 0.011, px));
		bars *= 0.8;
	} else {
		vec2 c = vec2(fract(q.x / step_) - 0.5, (q.y - h + 0.09) / step_);
		art = inside(abs(length(c) * step_ - 0.04) - 0.007, px);
	}
	float near = max(max(bars, rails), art);
	return mix(near, full, smoothstep(0.012, 0.045, px)) * step(0.0, q.y) * step(q.y, h);
}

// The colours of painted wood on ground floors.
vec3 shop_paint(float seed) {
	float k = fract(seed * 0.137);
	return k < 0.18 ? vec3(0.018, 0.045, 0.030) : k < 0.34 ? vec3(0.085, 0.012, 0.012) : k < 0.48 ? vec3(0.012, 0.022, 0.060) :
		k < 0.62 ? vec3(0.016) : k < 0.74 ? vec3(0.10, 0.045, 0.018) : k < 0.86 ? vec3(0.30, 0.27, 0.20) : vec3(0.22, 0.05, 0.02);
}

vec3 door_paint(float seed) {
	float k = fract(seed * 0.217);
	return k < 0.35 ? vec3(0.015, 0.040, 0.030) : k < 0.6 ? vec3(0.012, 0.020, 0.045) : k < 0.85 ? vec3(0.070, 0.030, 0.014) : vec3(0.06, 0.06, 0.055);
}

// Stains, streaks and grime, so that repeated surfaces do not show. up: height above the ground (m).
vec3 weathered(vec3 albedo, vec3 n, vec3 t, float up, float seed) {
	float along = dot(wpos, t);
	float level = abs(n.y);
	float stain = vnoise(vec2(along, level > 0.7 ? wpos.z : wpos.y) * 0.23 + seed) * 0.6 + vnoise(vec2(along * 1.9, wpos.y * 0.21 + wpos.z * level) + seed) * 0.4;
	float grime = level > 0.7 ? 1.0 : mix(0.70, 1.0, smoothstep(0.05, 1.6, up));
	return albedo * (0.80 + 0.36 * stain) * grime;
}
