// Paris, all but its flat facades: ground, roofs, and the parts of the modelled facades (ParisDetail).
// UV2.y is the style, UV2.x its parameter (mostly the layer), COLOR.rgb the linear tint / 3, COLOR.a the seed.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;

#include "res://shaders/city_parts.gdshaderinc"

varying vec3 wpos;
varying vec3 wnormal;
varying vec2 flat_uv;          // UV in meters, also on stretched parts
varying flat vec2 stretch;
varying flat vec4 own;          // colour and seed of the instance; a = 0 without
varying flat vec2 where;        // a number for each instance

#include "res://shaders/paris_parts.gdshaderinc"

const int SURFACE = 0;
const int STREET = 1;
const int PANE = 2;
const int PAINTED = 3;
const int LOUVERS = 4;
const int SHOP_GLASS = 5;
const int GROOVED = 6;
const int CLOTH = 7;
const int LETTERS = 8;
const int MARKING = 9;          // white paint on the road
const int CARPET = 10;          // the roofs of the city, far away

uniform sampler2D signs : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;     // names, see SignNames

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnormal = MODEL_NORMAL_MATRIX * NORMAL;
	stretch = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
	flat_uv = UV * stretch;
	own = INSTANCE_CUSTOM;
	vec3 at = floor(MODEL_MATRIX[3].xyz * 4.0);
	where = vec2(mod(at.x + at.z * 3.0, 997.0), mod(at.y, 251.0));
}

void fragment() {
	int style = int(UV2.y + 0.5);
	int layer = int(UV2.x + 0.5);
	vec3 color = COLOR.rgb;
	float seed = floor(COLOR.a * 255.0 + 0.5);
	if (own.a > 0.0 && COLOR.a < 0.5) {
		// A part of many copies, in the colour of its building: a third, times 3.
		color *= style == LOUVERS ? own.rgb : own.rgb * 3.0;
		seed = floor(own.a * 255.0 + 0.5);
	}
	vec3 n = normalize(wnormal);
	bool level = n.y > 0.94;
	vec3 t = level ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-4, 0.0, 0.0));
	vec3 b = level ? vec3(0.0, 0.0, -1.0) : cross(n, t);
	Skin s;
	s.emit = vec3(0.0);
	s.spec = 0.35;
	vec2 p = wpos.xz;
	if (style >= PANE && style != GROOVED) {
		s.albedo = color;
		s.rough = UV2.x;
		s.bent = n;
		vec3 ray = -(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
		vec3 dir = vec3(dot(ray, t), dot(ray, b), max(-dot(ray, n), 1e-3));
		vec2 fw = fwidth(flat_uv);
		float px = max(max(fw.x, fw.y), 0.0005);
		if (style == PANE) {
			french_window(flat_uv, COLOR.rg * 10.0 * stretch, where + seed, dir, n, t, b, px, layer, s);
		} else if (style == LOUVERS) {
			float slat = 0.62 + 0.38 * smoothstep(0.1, 0.5, fract(wpos.y / 0.055));
			s.albedo *= mix(slat, 0.82, clamp(fwidth(wpos.y) * 30.0, 0.0, 1.0));
		} else if (style == SHOP_GLASS) {
			s.albedo = vec3(0.0);
			s.emit = room(flat_uv, normalize(dir), COLOR.rg * 10.0, vec2(floor(COLOR.b * 64.0 + 0.5) + 5.0, seed), 2, 1.0) * 0.9;
			vec2 wob = vec2(vnoise(p * 0.9 + wpos.y), vnoise(wpos.zy * 0.8)) - 0.5;
			s.bent = normalize(n + (t * wob.x + b * wob.y) * 0.005);
			s.rough = 0.04;
			s.spec = 0.8;
		} else if (style == CLOTH) {
			s.albedo = mix(color, vec3(0.50, 0.47, 0.40), step(0.5, UV2.x) * step(0.5, fract(UV.x / 0.36)));
			s.albedo *= 0.85 + 0.15 * vnoise(p * 9.0);
			s.rough = 0.95;
			s.emit = s.albedo * 0.10 * (1.0 - night);
		} else if (style == LETTERS) {
			int cell = int(UV2.x + 0.5);
			vec2 at = (vec2(float(cell % 4), float(cell / 4)) + vec2(UV.x, 1.0 - UV.y)) / vec2(4.0, 32.0);
			float soft = clamp(fwidth(UV.y) * 64.0 / 12.0, 0.02, 0.5);
			float mark = smoothstep(0.5 - soft, 0.5 + soft, texture(signs, at).r);
			vec3 ink = dot(color, vec3(0.33)) > 0.15 ? vec3(0.05, 0.03, 0.02) : (fract(seed * 0.37) < 0.5 ? vec3(0.72, 0.50, 0.20) : vec3(0.80, 0.77, 0.68));
			s.albedo = mix(color, ink, mark);
			s.emit = ink * mark * night * 0.6;
			s.rough = 0.42;
		} else if (style == CARPET) {
			vec2 grid = p / vec2(34.0, 27.0) + vec2(vnoise(p * 0.004), vnoise(p * 0.004 + 7.0)) * 3.0;
			vec2 id = floor(grid);
			vec2 e = abs(fract(grid) - 0.5);
			float blur = clamp(length(fwidth(grid)), 0.0, 1.0);
			vec3 tone = mix(vec3(0.15, 0.16, 0.175), vec3(0.34, 0.31, 0.265), hash12(id));
			float gap = smoothstep(0.40, 0.44, max(e.x, e.y));
			s.albedo = mix(mix(tone, vec3(0.06), gap), vec3(0.19, 0.185, 0.17), smoothstep(0.35, 1.0, blur)) * (0.8 + 0.4 * vnoise(p * 0.006));
			s.rough = 0.9;
		} else if (style == MARKING) {
			surface(layer, n, t, b, s);
			float worn = vnoise(p * 1.9) * 0.5 + vnoise(p * 9.0) * 0.3 + s.albedo.r * 0.9;
			s.albedo = mix(vec3(0.50, 0.49, 0.46), s.albedo * 0.25, smoothstep(0.55, 0.80, worn) * 0.75);
		}
	} else {
		surface(layer, n, t, b, s);
		s.albedo *= color * 3.0;
	}
	if (style == GROOVED) {
		float w = clamp(fwidth(wpos.y) * 8.0, 0.0, 1.0);
		float g = 0.23 - abs(fract(wpos.y / 0.46) - 0.5) * 0.46;
		s.albedo *= 1.0 - 0.55 * (1.0 - smoothstep(0.010, 0.022 + fwidth(wpos.y), g)) * (1.0 - 0.5 * w) * step(abs(n.y), 0.5);
	}
	if (style == STREET) {
		// Repairs, oil and cracks in the asphalt.
		s.albedo *= 0.72 + 0.5 * (vnoise(p * 0.09) * 0.6 + vnoise(p * 0.37 + 5.0) * 0.4);
		vec2 grid = p / vec2(13.0, 9.0) + vec2(vnoise(p * 0.02), 0.0);
		vec2 id = floor(grid);
		if (hash12(id) > 0.8) {
			vec2 q = fract(grid) * vec2(13.0, 9.0);
			vec2 lo = vec2(1.0 + 4.0 * hash12(id + 3.0), 1.0 + 3.0 * hash12(id + 5.0));
			vec2 e = min(q - lo, lo + vec2(1.5 + 4.0 * hash12(id + 9.0), 1.2 + 1.5 * hash12(id + 11.0)) - q);
			float in_ = min(e.x, e.y);
			float w = fwidth(in_) + 0.004;
			s.albedo *= mix(1.0, 0.75, smoothstep(-w, w, in_));
			s.albedo = mix(s.albedo, vec3(0.02), 0.8 * (1.0 - smoothstep(0.03, 0.03 + w, abs(in_))));
		}
		vec2 cp = p * 0.55 + vec2(vnoise(p * 1.7), vnoise(p * 1.7 + 9.0)) * 0.9;
		float crack = 1.0 - smoothstep(0.0, 0.008 + fwidth(cp.x) * 0.35, abs(vnoise(cp) - 0.5));
		s.albedo *= 1.0 - 0.4 * crack * smoothstep(0.62, 0.8, vnoise(p * 0.11 + 3.0));
		s.spec = 0.4;
	} else if (style != PANE && style != SHOP_GLASS && style != LETTERS) {
		float up = n.y > 0.7 ? 9.0 : wpos.y - city_ground_at(wpos.xz);
		s.albedo = weathered(s.albedo, n, t, up, seed);
	}
	ALBEDO = s.albedo;
	ROUGHNESS = s.rough;
	METALLIC = 0.0;
	SPECULAR = s.spec;
	EMISSION = s.emit;
	NORMAL = normalize((VIEW_MATRIX * vec4(s.bent, 0.0)).xyz);
	CITY_LIGHT_MIRROR(0.2)
}
