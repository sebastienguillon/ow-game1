// The holodeck beyond the edge of the map: a glowing grid on black (see HolodeckChunk for UV and UV2). The ground of the city runs on into it
// and falls apart into tiles.
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, fog_disabled;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/beyond.gdshaderinc"

uniform sampler2DArray surface_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray surface_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_size[12];
uniform sampler2D looks : filter_nearest, repeat_disable;     // a pixel per 50 cm of the edge, a row per side: tint / 3, a: 1 + surface + 16 * style

const vec3 GLOW = vec3(1.0, 0.56, 0.09);
const float GRID = 4.0;            // m
const float FADE_FROM = 210.0;     // The lines end where the squares of the ring may not be loaded (m).
const float FADE_TO = 395.0;
const float APRON = 26.0;          // The last tile of the ground lies this far out (m).

varying vec3 wpos;
varying flat vec2 what;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	what = UV2;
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

// Lines along one axis. px: size of a pixel there. Thinner than a pixel, they get darker instead.
vec2 line(float c, float px) {
	float d = abs(fract(c / GRID - 0.5) - 0.5) * GRID;
	float core = (1.0 - smoothstep(0.03, 0.03 + px * 1.3, d)) * min(0.085 / px, 1.0);
	// The glow is drawn: by day there is none on the lens (see TimeOfDay).
	float glow = exp(-d * d * 10.0) * (1.0 - smoothstep(0.4, 2.0, px));
	return vec2(core, glow);
}

void fragment() {
	int part = int(what.y + 0.5);
	vec2 p = part == 1 ? wpos.zy : (part == 2 ? wpos.xy : wpos.xz);
	vec2 px = max(fwidth(p), vec2(0.0005));
	// The floor appears where the suburbs' ground vanishes. The rest grows up the wall and along the ceiling towards the city.
	float tile = beyond_tile(floor(p / BEYOND_TILE));
	if ((part == 0 ? tile : UV.x + (tile - 0.5) * 0.06) >= city_beyond_at.z) {
		discard;
	}
	float away = length(VERTEX);
	float tiles = smoothstep(0.0, APRON, UV.y);
	vec4 look = vec4(0.0);
	if (part == 0 && what.x >= 0.0 && UV.y < APRON) {
		look = texelFetch(looks, ivec2(int(clamp(UV.x * 2.0, 0.0, 399.0)), int(what.x + 0.5)), 0);
	}
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	METALLIC = 0.0;
	if (look.a > 0.0 && hash12(floor(p) + 71.0) > tiles * 1.12) {
		// The ground, as in paris.gdshader.
		int code = int(look.a * 255.0 + 0.5) - 1;
		int layer = code % 16;
		vec2 uv = vec2(wpos.x, wpos.z) / tile_size[layer];
		vec4 c = texture(surface_color, vec3(uv, float(layer)));
		vec2 nm = texture(surface_normal, vec3(uv, float(layer))).xy * 2.0 - 1.0;
		vec3 bent = normalize(vec3(nm.x, sqrt(max(1.0 - dot(nm, nm), 0.05)), -nm.y));
		vec3 albedo = c.rgb * look.rgb * 3.0;
		if (code >= 16) {
			albedo *= 0.72 + 0.5 * (vnoise(p * 0.09) * 0.6 + vnoise(p * 0.37 + 5.0) * 0.4);
		}
		// The rims of loose tiles begin to glow.
		vec2 e = abs(fract(p) - 0.5);
		float rim = smoothstep(0.5 - 0.02 - px.x, 0.5, max(e.x, e.y)) * smoothstep(0.02, 0.35, tiles);
		ALBEDO = albedo * (1.0 - rim);
		EMISSION = GLOW * rim * 0.45;
		ROUGHNESS = c.a;
		SPECULAR = 0.35;
		NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
		CITY_LIGHT
	} else {
		vec2 a = line(p.x, px.x);
		vec2 b = line(p.y, px.y);
		float l = max(a.x, b.x) * 0.95 + max(a.y, b.y) * 0.10;
		l *= 1.0 - smoothstep(FADE_FROM, FADE_TO, away);
		// Part of the light on the floor is the sun's, so that cars cast a shadow on it.
		bool level = part == 0;
		ALBEDO = level ? GLOW * l * 0.22 + 0.004 : vec3(0.0);
		EMISSION = GLOW * l * (level ? 0.62 : 0.9);
		NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
		IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
		RADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
	}
}
