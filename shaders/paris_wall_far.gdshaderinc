// Lightweight facade shader for distant Paris sheets (far_*.bin, >400 m) and outer suburbs (around_*.bin).
// Draws alias-free bay windows and warm night lights without normal maps, room raycasts, ironwork, or weathering.

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/patchwork.gdshaderinc"
#ifdef FALLS_APART
#include "res://shaders/beyond.gdshaderinc"
varying float inside;
#endif

uniform sampler2DArray surface_color : source_color, filter_linear_mipmap, repeat_enable;
uniform float night : hint_range(0.0, 1.0) = 0.0;

const int LIMESTONE = 0;
const int PLASTER = 1;
const int CONCRETE = 7;
const int BRICK = 10;

const int HAUSSMANN = 2;
const int MODERN = 3;
const int MONUMENT = 4;
const int INTERWAR = 5;

const vec4 OPENING[6] = {vec4(1.05, 0.50, 0.55, 0.0), vec4(1.12, 0.28, 0.55, 0.12), vec4(1.22, 0.16, 0.55, 0.16),
	vec4(1.90, 0.85, 0.35, 0.0), vec4(1.70, 0.90, 0.90, 0.25), vec4(1.45, 0.35, 0.50, 0.0)};

varying vec3 wnormal;
varying flat vec4 spec;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void vertex() {
#ifdef FALLS_APART
	inside = beyond_square((MODEL_MATRIX * vec4(VERTEX, 1.0)).xz).g;
#endif
	if (patchwork && chunk_is_loaded(CUSTOM1.r)) {
		VERTEX = vec3(0.0);
		wnormal = vec3(0.0, 1.0, 0.0);
		spec = vec4(0.0);
	} else {
		wnormal = MODEL_NORMAL_MATRIX * NORMAL;
		spec = CUSTOM0;
	}
}

void fragment() {
#ifdef FALLS_APART
	vec3 here = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (beyond_gone(here.xz, here.y, inside)) {
		discard;
	}
#endif
	float seed = floor(COLOR.a * 255.0 + 0.5);
	int code = int(spec.w + 0.5);
	int style = code % 8;
	int layer = style == HAUSSMANN || style == MONUMENT ? LIMESTONE : (style == MODERN ? CONCRETE : (style == INTERWAR ? (seed < 120.0 ? BRICK : LIMESTONE) : PLASTER));
	vec4 c = textureLod(surface_color, vec3(0.5, 0.5, float(layer)), 6.0);
	vec3 albedo = c.rgb * COLOR.rgb * 3.0 * 0.96;
	float rough = c.a;
	vec3 emit = vec3(0.0);
	float first = spec.x;
	float each = spec.y;
	float bw = spec.z;
	float up = UV.y;
	if (bw > 0.5 && up > -0.2) {
		bool low = up < first;
		float level = low ? -1.0 : min(floor((up - first) / max(each, 1.0)), UV2.x - 1.0);
		float fy = low ? up : up - first - level * each;
		float fh = low ? first : each;
		float bay = floor(UV.x);
		float fx = (UV.x - bay - 0.5) * bw;
		vec4 o = OPENING[style];
		float w = min(o.x, bw - 0.5);
		float foot = low ? 1.0 : o.y;
		float head = low ? first - 0.8 : fh - o.z;
		vec2 e = vec2(abs(fx) - 0.5 * w, abs(fy - 0.5 * (foot + head)) - 0.5 * (head - foot));
		float px = max(-VERTEX.z * 0.0014, 0.14);
		float hole = 1.0 - smoothstep(-0.5 * px, 0.5 * px, max(e.x, e.y));
		if (hole > 0.0) {
			vec2 id = vec2(bay + floor(seed) * 7.0, level + 3.0);
			float lit = step(0.62, hash12(id * 1.7 + 3.1));
			vec3 bulb = style == MODERN ? vec3(0.45, 0.48, 0.50) : vec3(0.50, 0.36, 0.21);
			bool is_shop = low && ((code / 8) % 2 == 1) && ((code / 16) % 2 == 1);
			vec3 win_emit = is_shop ? vec3(0.45, 0.35, 0.22) * mix(0.12, 0.55, night) : bulb * lit * mix(0.04, 0.42, night) * 0.9;
			albedo = mix(albedo, vec3(0.055), hole);
			emit = win_emit * hole;
			rough = mix(rough, 0.25, hole);
		}
	}
	ALBEDO = albedo;
	ROUGHNESS = rough;
	SPECULAR = 0.35;
	EMISSION = emit;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(wnormal), 0.0)).xyz);
	CITY_LIGHT
}
