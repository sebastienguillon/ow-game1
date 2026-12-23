// The static city: photographed wall and paving textures, and windows with rooms behind
// them. UV2.y is the style (City.S_*), COLOR the tint and the building's seed. Styles 20 and
// up are the parts made by the classes that extend WallBuilder (styles 20 and up, see P_* there).
//
// Textures are projected from world coordinates along each face, so no mesh needs
// texture coordinates or tangents. Rooms are ray-traced boxes: they cost no geometry.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform sampler2DArray surface_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // a = roughness
uniform sampler2DArray surface_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_size[11];    // real size of each texture (m)
uniform sampler2D signs : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;     // names, see SignNames
uniform float night : hint_range(0.0, 1.0) = 0.0;

const int BRICK_RED = 0;
const int BRICK_BROWN = 1;
const int PLASTER = 2;
const int CONCRETE = 3;
const int PAVING = 4;
const int GRAVEL = 5;
const int SIDING = 7;
const int SHINGLES = 8;
const int STEEL = 9;
const int GRASS = 10;

varying vec3 wpos;
varying vec3 wnormal;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnormal = MODEL_NORMAL_MATRIX * NORMAL;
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

float band(float f, float lo, float hi, float fw) {
	return smoothstep(lo - fw, lo + fw, f) * (1.0 - smoothstep(hi - fw, hi + fw, f));
}

vec3 to_linear(vec3 c) {
	return pow(c, vec3(2.2));
}

// What you see through a window. p: where the ray enters (m, from the room's lower left
// corner); d: its direction (x right, y up, z inward); size: width and height of the room.
// kind: 0 home, 1 office, 2 shop.
vec3 room(vec2 p, vec3 d, vec2 size, vec2 id, int kind, float lit) {
	float r1 = hash12(id + 3.7);
	float r2 = hash12(id * 1.31 + 11.0);
	float depth = kind == 2 ? 6.0 : (kind == 1 ? 7.0 : 4.0);
	vec3 inv = 1.0 / max(abs(d), vec3(1e-4));
	float tx = (d.x > 0.0 ? size.x - p.x : p.x) * inv.x;
	float ty = (d.y > 0.0 ? size.y - p.y : p.y) * inv.y;
	float tz = depth * inv.z;
	float t = min(tx, min(ty, tz));
	vec3 h = vec3(p, 0.0) + d * t;
	vec3 wall = kind == 1 ? vec3(0.5, 0.5, 0.48) : mix(vec3(0.55, 0.47, 0.36), vec3(0.42, 0.47, 0.48), r1);
	vec3 c;
	float lamp = 0.0;
	if (t == ty) {
		if (d.y > 0.0) {
			c = vec3(0.62);
			vec2 g = kind == 0 ? abs(h.xz - vec2(size.x * 0.5, depth * 0.5)) - 0.25 : abs(fract(h.xz / vec2(1.6, 1.8)) - 0.5) * vec2(1.6, 1.8) - vec2(0.45, 0.12);
			lamp = 1.0 - smoothstep(0.0, 0.05, max(g.x, g.y));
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
		} else {
			// A picture or a door.
			vec2 q = abs(h.xy - vec2(size.x * mix(0.3, 0.7, r2), kind == 0 ? 1.7 : 1.05)) - (kind == 0 ? vec2(0.45, 0.3) : vec2(0.5, 1.05));
			c = mix(c, mix(vec3(0.1, 0.12, 0.2), vec3(0.3, 0.16, 0.08), r1), 1.0 - step(0.0, max(q.x, q.y)));
		}
	} else {
		c = wall * 0.75;
	}
	// Corners are darker.
	vec3 e = min(h, vec3(size, depth) - h);
	float edge = t == ty ? min(e.x, e.z) : (t == tz ? min(e.x, e.y) : min(e.y, e.z));
	c *= mix(0.5, 1.0, smoothstep(0.0, 1.1, edge));
	// A row of furniture or desks standing in the room.
	float tf = (kind == 2 ? 1.3 : 1.9) * inv.z;
	if (tf < t) {
		vec3 f = vec3(p, 0.0) + d * tf;
		float cell = floor(f.x / 0.85);
		float top = 0.55 + 0.75 * hash12(vec2(cell, 7.0) + id);
		if (f.y < top) {
			c = mix(vec3(0.05, 0.04, 0.035), vec3(0.24, 0.17, 0.12), hash12(vec2(cell, 1.0) + id * 1.9));
			c *= 0.6 + 0.4 * step(0.06, top - f.y);
			h.z = f.z;
		}
	}
	// Daylight fades away from the window; lamps fill the room at night.
	float day = (1.0 - night) * (0.16 * exp(-h.z * 0.5) + 0.02);
	vec3 bulb = kind == 0 ? vec3(1.0, 0.72, 0.42) : (kind == 2 ? vec3(1.0, 0.86, 0.68) : vec3(0.92, 0.96, 1.0));
	float on = kind == 2 ? 1.0 : lit;
	return c * (day + bulb * on * mix(kind == 2 ? 0.17 : 0.06, 0.75, night)) + bulb * lamp * on * mix(0.8, 1.6, night);
}

// Photographed surface `layer` at this pixel: colour, roughness and bent normal.
void surface(int layer, vec3 n, vec3 t, vec3 b, inout vec3 color, inout float rough, inout vec3 normal, float strength) {
	vec2 uv = vec2(dot(wpos, t), -dot(wpos, b)) / tile_size[layer];
	vec4 s = texture(surface_color, vec3(uv, float(layer)));
	vec2 nm = texture(surface_normal, vec3(uv, float(layer))).xy * 2.0 - 1.0;
	nm *= strength;
	color = s.rgb;
	rough = s.a;
	normal = normalize(n * sqrt(max(1.0 - dot(nm, nm), 0.05)) + t * nm.x + b * nm.y);
}

void fragment() {
	int style = int(UV2.y + 0.5);
	vec3 tint = to_linear(COLOR.rgb);
	float seed = floor(COLOR.a * 255.0 + 0.5);
	vec3 n = normalize(wnormal);
	// Right and up on the face, as seen from outside.
	vec3 t = abs(n.y) > 0.7 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), n));
	vec3 b = abs(n.y) > 0.7 ? vec3(0.0, 0.0, -1.0) : cross(n, t);
	vec3 ray = -(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
	vec3 dir = vec3(dot(ray, t), dot(ray, b), max(-dot(ray, n), 1e-3));

	vec3 albedo = tint;
	vec3 bent = n;
	float rough = 0.85;
	float metal = 0.0;
	float spec = 0.4;
	vec3 emit = vec3(0.0);

	if (style <= 3 || style == 21) {
		// A wall with windows drawn on it, or a real pane (21).
		vec2 spacing = vec2(3.6, 3.0);
		vec4 box = vec4(0.3, 0.36, 0.7, 0.8);
		int kind = 0;
		if (style == 0) { spacing = vec2(3.0, 3.8); box = vec4(0.07, 0.2, 0.93, 0.93); kind = 1; }
		else if (style == 1) { spacing = vec2(3.4, 3.1); box = vec4(0.29, 0.27, 0.71, 0.83); }
		else if (style == 2) { spacing = vec2(6.0, 4.5); box = vec4(0.08, 0.62, 0.92, 0.88); }
		vec2 cell = UV / spacing;
		vec2 id = floor(cell);
		vec2 f = fract(cell);
		float win = 1.0;
		float frame = 0.0;
		if (style == 21) {
			// UV: meters inside the room; UV2.x: room number * 4 + kind; COLOR.rg: room size / 10.
			kind = int(UV2.x + 0.5) % 4;
			id = vec2(floor(UV2.x * 0.25 + 0.01), 3.0);
			spacing = COLOR.rg * 10.0;
			box = kind == 0 ? vec4(0.29, 0.27, 0.71, 0.83) : vec4(0.07, 0.2, 0.93, 0.93);
			f = UV / spacing;
		} else {
			vec2 fw = fwidth(cell) * 0.75;
			bool shop = style <= 1 && id.y < 0.5;
			if (shop) { box = vec4(0.05, 0.1, 0.95, 0.78); kind = 2; }
			win = band(f.x, box.x, box.z, fw.x) * band(f.y, box.y, box.w, fw.y);
			vec2 edge = min(f - box.xy, box.zw - f) * spacing;
			vec2 bar = abs(f - 0.5 * (box.xy + box.zw)) * spacing;
			float line = min(min(edge.x, edge.y), style == 1 && !shop ? bar.y : bar.x);
			frame = win * (1.0 - smoothstep(0.05, 0.05 + max(fw.x * spacing.x, 0.01), line));
			int layer = style == 3 ? (seed < 165.0 ? SIDING : (seed < 205.0 ? BRICK_RED : PLASTER)) : style == 2 ? STEEL : style == 1 ? (seed < 115.0 ? BRICK_RED : (seed < 200.0 ? BRICK_BROWN : PLASTER)) : (style == 0 && seed < 90.0 ? PLASTER : CONCRETE);
			surface(layer, n, t, b, albedo, rough, bent, 1.0);
			// Also in FacadeBuilder.add_building and HouseBuilder.
			albedo *= style == 3 ? (layer == BRICK_RED ? mix(vec3(1.0), tint * 1.5, 0.35) : tint * (layer == SIDING ? 1.5 : 1.9)) :
				style == 2 ? tint * 2.1 : layer <= BRICK_BROWN ? mix(vec3(1.0), tint * 2.2, 0.35) : (style == 0 ? 0.25 + tint * 1.9 : mix(vec3(dot(tint, vec3(0.3333))), tint, 0.5) * 2.3);
			// Shadow under the lintel, light sill.
			albedo *= 1.0 - 0.35 * win * smoothstep(0.12, 0.0, (box.w - f.y) * spacing.y);
			float sill = band(f.x, box.x - 0.03, box.z + 0.03, fw.x) * band(f.y, box.y - 0.05, box.y - 0.005, fw.y);
			albedo = mix(albedo, vec3(0.42, 0.4, 0.37), sill * (style == 1 ? 1.0 : 0.0));
		}
		float r2 = hash12(id * 1.7 + vec2(seed * 5.0 + 3.1, seed * 11.0));
		float r3 = hash12(id * 2.9 + vec2(seed * 2.0, seed * 7.0 + 1.0));
		if (win > 0.001) {
			float lit = step(0.6, r2);
			vec2 key = id + vec2(seed * 3.0, seed);
			vec3 inside = room(f * spacing, normalize(dir), spacing, key, kind, lit);
			// Blinds, pulled down by a different amount in every window.
			float drop = kind == 2 ? 0.0 : (r3 > 0.45 ? fract(r3 * 7.0) * 0.8 : 0.0);
			float blind = step(1.0 - drop, (f.y - box.y) / (box.w - box.y));

			vec3 cloth = mix(vec3(0.42, 0.39, 0.33), vec3(0.5, 0.5, 0.5), hash12(key)) * (0.85 + 0.15 * step(0.5, fract(f.y * spacing.y * 12.0)));
			inside = mix(inside, cloth * (vec3(1.0, 0.75, 0.45) * lit * night * 0.4), blind);
			vec3 glass = mix(vec3(0.0), cloth * 0.45, blind);
			albedo = mix(albedo, glass, win);
			// Old panes are never perfectly flat: it shows in what they mirror.
			vec2 wob = vec2(vnoise(wpos.xz * 1.3 + wpos.y + key), vnoise(wpos.zy * 1.1 + key)) - 0.5;
			bent = normalize(mix(bent, n + (t * wob.x + b * wob.y) * (kind == 0 ? 0.010 : 0.003), win));
			rough = mix(rough, 0.04, win);
			spec = mix(spec, kind == 1 ? 1.0 : 0.8, win);
			metal = mix(metal, kind == 1 ? 0.4 : 0.0, win);
			albedo = mix(albedo, vec3(0.32, 0.38, 0.42), win * (kind == 1 ? 0.6 : 0.0) * (1.0 - blind));
			emit = inside * win * (kind == 1 ? 0.7 : 0.9);
		}
		if (frame > 0.0) {
			albedo = mix(albedo, style == 1 ? vec3(0.5, 0.49, 0.46) : vec3(0.05), frame);
			rough = mix(rough, 0.5, frame);
			metal *= 1.0 - frame;
			emit *= 1.0 - frame;
		}
	} else if (style == 20) {
		int layer = int(UV2.x + 0.5);
		if (layer == SHINGLES) {
			// Rows run along the eaves, whatever the slope.
			t = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-4, 0.0, 0.0));
			b = cross(n, t);
		}
		surface(layer, n, t, b, albedo, rough, bent, 1.0);
		albedo *= COLOR.rgb * 3.0;   // linear tint, stored divided by 3
	} else if (style == 22) {
		rough = UV2.x;
	} else if (style == 23) {
		// Awning cloth.
		albedo *= mix(1.0, 0.35 + 0.9 * step(0.5, fract(UV.x / 0.5)), step(0.5, UV2.x));
		albedo *= 0.85 + 0.15 * vnoise(wpos.xz * 9.0);
		rough = 0.95;
		emit = albedo * 0.10 * (1.0 - night);   // light through the cloth
	} else if (style == 24) {
		rough = 0.35;
		emit = tint * mix(0.05, 1.3, night);
	} else if (style == 25) {
		// Tactile paving at the crossings.
		vec2 g = abs(fract(wpos.xz / 0.067) - 0.5);
		float dot_ = 1.0 - smoothstep(0.22, 0.32, length(g));
		albedo *= (0.75 + 0.35 * dot_) * (0.85 + 0.2 * vnoise(wpos.xz * 5.0));
		rough = 0.8;
	} else if (style == 4) {
		surface(GRAVEL, n, t, b, albedo, rough, bent, 1.0);
		albedo *= 1.5 * mix(vec3(1.0), tint * 2.0, 0.4);
	} else if (style == 5) {
		t = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-4, 0.0, 0.0));
		b = cross(n, t);
		surface(SHINGLES, n, t, b, albedo, rough, bent, 1.0);
		albedo *= tint * 5.0;
	} else if (style == 6) {
		surface(PAVING, n, t, b, albedo, rough, bent, 1.0);
		albedo *= 1.3;
	} else if (style == 7) {
		float g = vnoise(wpos.xz * 0.35) * 0.6 + vnoise(wpos.xz * 2.1) * 0.4;
		surface(GRASS, n, t, b, albedo, rough, bent, 0.8);
		albedo *= mix(vec3(0.85, 0.92, 0.8), vec3(1.4, 1.22, 1.05), g);
		spec = 0.15;
	} else if (style == 26) {
		// Lettering. UV: position in the cell of the name, from its lower left corner; UV2.x = cell + 128 * colour.
		int cell = int(UV2.x + 0.5) % 128;
		int ink = int(UV2.x + 0.5) / 128;
		vec2 in_cell = clamp(UV, 0.0, 1.0);
		vec2 at = (vec2(float(cell % 4), float(cell / 4)) + vec2(in_cell.x, 1.0 - in_cell.y)) / vec2(4.0, 32.0);
		float d = texture(signs, at).r;
		float soft = clamp(fwidth(UV.y) * 64.0 / 12.0, 0.02, 0.5);
		float mark = smoothstep(0.5 - soft, 0.5 + soft, d) * step(abs(UV.x - 0.5), 0.5) * step(abs(UV.y - 0.5), 0.5);
		vec3 light = ink == 0 ? vec3(0.80, 0.77, 0.68) : (ink == 1 ? vec3(0.72, 0.50, 0.20) : vec3(0.86, 0.86, 0.84));
		albedo = mix(tint, light, mark);
		rough = 0.45;
	} else {
		surface(CONCRETE, n, t, b, albedo, rough, bent, 1.0);
		albedo *= tint * 2.2;
	}

	bool plain = style != 21 && style != 24;
	if (plain && style != 26) {
		// Large stains and streaks, so that repeated textures do not show; grime near the ground.
		float along = dot(wpos, t);
		float stain = vnoise(vec2(along, abs(n.y) > 0.7 ? wpos.z : wpos.y) * 0.23 + seed) * 0.6 + vnoise(vec2(along * 1.9, wpos.y * 0.21 + wpos.z * abs(n.y)) + seed) * 0.4;
		float grime = abs(n.y) > 0.7 ? 1.0 : mix(0.72, 1.0, smoothstep(0.1, 1.4, wpos.y));
		albedo *= mix(1.0, (0.78 + 0.4 * stain) * grime, 1.0 - step(0.5, metal));
	}
	ALBEDO = albedo;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = spec;
	EMISSION = emit;
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	CITY_LIGHT_MIRROR(0.2)
}
