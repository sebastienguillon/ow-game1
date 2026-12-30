// Lightweight shader for distant Paris sheets (far_*.bin, >400 m away) and outer suburbs (around_*.bin).
// Keeps register usage minimal: skips normal maps, asphalt noise, weathering, reflections, and close-up styles.

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/patchwork.gdshaderinc"
#ifdef FALLS_APART
#include "res://shaders/beyond.gdshaderinc"
varying float inside;
#endif

uniform sampler2DArray surface_color : source_color, filter_linear_mipmap, repeat_enable;
uniform float night : hint_range(0.0, 1.0) = 0.0;

const int STREET = 1;
const int PAINTED = 3;
const int CARPET = 10;

varying vec3 wpos;
varying vec3 wnormal;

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

void vertex() {
#ifdef FALLS_APART
	inside = beyond_square((MODEL_MATRIX * vec4(VERTEX, 1.0)).xz).g;
#endif
	if (patchwork && chunk_is_loaded(CUSTOM1.r)) {
		VERTEX = vec3(0.0);
		wpos = vec3(0.0);
		wnormal = vec3(0.0, 1.0, 0.0);
	} else {
		wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		wnormal = MODEL_NORMAL_MATRIX * NORMAL;
	}
}

void fragment() {
#ifdef FALLS_APART
	if (beyond_gone(wpos.xz, 0.0, inside)) {
		discard;
	}
#endif
	int style = int(UV2.y + 0.5);
	vec3 n = normalize(wnormal);
	vec3 albedo;
	float rough;
	float spec = 0.35;
	if (style == CARPET) {
		vec2 p = wpos.xz;
		vec2 grid = p / vec2(34.0, 27.0) + vec2(vnoise(p * 0.004), vnoise(p * 0.004 + 7.0)) * 3.0;
		vec2 id = floor(grid);
		vec2 e = abs(fract(grid) - 0.5);
		float blur = clamp(length(fwidth(grid)), 0.0, 1.0);
		vec3 tone = mix(vec3(0.15, 0.16, 0.175), vec3(0.34, 0.31, 0.265), hash12(id));
		float gap = smoothstep(0.40, 0.44, max(e.x, e.y));
		albedo = mix(mix(tone, vec3(0.06), gap), vec3(0.19, 0.185, 0.17), smoothstep(0.35, 1.0, blur)) * (0.8 + 0.4 * vnoise(p * 0.006));
		rough = 0.9;
	} else if (style == PAINTED) {
		albedo = COLOR.rgb;
		rough = UV2.x;
	} else {
		int layer = int(UV2.x + 0.5);
		// The smallest mipmap: one pixel with the middle colour of the whole texture.
		vec4 c = textureLod(surface_color, vec3(0.5, 0.5, float(layer)), 12.0);
		albedo = c.rgb * COLOR.rgb * 3.0 * (style == STREET ? 0.97 : 0.96);
		rough = c.a;
		if (style == STREET) {
			spec = 0.4;
		}
	}
	ALBEDO = albedo;
	ROUGHNESS = rough;
	METALLIC = 0.0;
	SPECULAR = spec;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	CITY_LIGHT
}
