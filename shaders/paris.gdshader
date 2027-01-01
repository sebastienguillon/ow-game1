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
const int LAMP = 11;            // the glass of a street lamp
const int SIGNAL = 12;          // a lens of a traffic light; UV2.x = which, own.r = the one that shines / 2
const int ENAMEL = 13;          // a street name plate; own.rg = its number
const int TILED = 14;           // in the entrances of the métro: UV2.x 0 white tiles, 1 plain, 2 the ceiling; COLOR.a = how much of the lamps' light gets there. 3 and 4: tiles and plain in a station above the streets, 5 and 6 the same where no daylight gets in
const int CARPET = 10;          // the roofs of the city, far away

uniform float flood = 0.0;      // floodlights at the foot of a landmark
uniform sampler2D names : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;     // street names, 256 × 132 per plate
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
		} else if (style == PAINTED && level && abs(UV2.x - 0.06) < 0.001) {        // the water of a basin or a pond: a breath of wind
			float calm = 1.0 - smoothstep(0.02, 0.35, px);
			vec2 w = vec2(vnoise(p * 1.3 + TIME * 0.21), vnoise(p * 1.3 - TIME * 0.17 + 31.0)) + 0.5 * vec2(vnoise(p * 4.1 - TIME * 0.5 + 7.0), vnoise(p * 4.1 + TIME * 0.4 + 57.0)) - 0.75;
			s.bent = normalize(n + (t * w.x + b * w.y) * 0.045 * calm);
		} else if (style == SHOP_GLASS) {
			s.albedo = vec3(0.0);
			s.emit = room(flat_uv, normalize(dir), COLOR.rg * 10.0, vec2(floor(COLOR.b * 64.0 + 0.5) + 5.0, seed), UV2.x > 2.5 ? 3 : 2, 1.0) * 0.9;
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
		} else if (style == LAMP) {
			// From 1 on UV2.x is how brightly it shines in a colour of its own.
			bool plain = UV2.x < 0.6;
			s.albedo = plain ? vec3(0.45, 0.43, 0.38) : color;
			s.rough = 0.25;
			s.emit = plain ? vec3(1.0, 0.66, 0.34) * night * 5.0 : color * night * UV2.x;
		} else if (style == SIGNAL) {
			float on = 1.0 - step(0.5, abs(own.r * 2.0 - UV2.x));
			vec3 light = UV2.x < 0.5 ? vec3(1.0, 0.03, 0.01) : (UV2.x < 1.5 ? vec3(1.0, 0.32, 0.01) : vec3(0.02, 0.85, 0.32));
			s.albedo = light * 0.08;
			s.rough = 0.3;
			s.emit = light * on * 3.2;
		} else if (style == ENAMEL) {
			float number = floor(own.r * 255.0 + 0.5) + floor(own.g * 255.0 + 0.5) * 256.0;
			vec2 q = flat_uv;                                  // 0 to 1, y down
			vec2 grid = vec2(textureSize(names, 0)) / vec2(256.0, 132.0);
			vec2 at = (vec2(mod(number, grid.x), floor(number / grid.x)) + q) / grid;
			float ink = smoothstep(0.35, 0.65, texture(names, at).r);
			vec2 e = min(q, 1.0 - q) * vec2(0.60, 0.32);
			float edge = min(e.x, e.y);
			s.albedo = mix(vec3(0.010, 0.030, 0.150), vec3(0.62), ink);
			s.albedo = mix(vec3(0.012, 0.085, 0.045), s.albedo, step(0.019, edge));
			s.rough = 0.28;
			s.spec = 0.5;
		} else if (style == TILED) {
			float down = city_ground_at(wpos.xz) - wpos.y;
			float lit = UV2.x > 4.5 ? 0.62 : UV2.x > 2.5 ? mix(0.06, 0.62, night) : UV2.x > 1.5 ? 0.5 : 0.55 * clamp((down - 0.7) / 2.6, 0.0, 1.0);
			s.rough = 0.85;
			if (UV2.x < 0.5 || abs(UV2.x - 3.0) < 0.5 || abs(UV2.x - 5.0) < 0.5) {
				vec2 q = vec2(dot(wpos, t), wpos.y) / vec2(0.150, 0.076);
				q.x += 0.5 * mod(floor(q.y), 2.0);
				vec2 e = min(fract(q), 1.0 - fract(q)) * vec2(0.150, 0.076);
				float w = max(fwidth(q.x) * 0.150, fwidth(q.y) * 0.076);
				float joint = 1.0 - smoothstep(0.0015, 0.0030 + w, min(e.x, e.y));
				float near = 1.0 - smoothstep(0.004, 0.030, w);
				float bevel = (1.0 - smoothstep(0.010, 0.016, min(e.x, e.y))) * near;
				vec2 side = e.x < e.y ? vec2(sign(fract(q.x) - 0.5), 0.0) : vec2(0.0, sign(fract(q.y) - 0.5));
				s.bent = normalize(n + (t * side.x + b * side.y) * bevel * 0.35);
				s.albedo *= mix(0.96 + 0.08 * hash12(floor(q)), 0.94, 1.0 - near) * (1.0 - 0.55 * joint * near) * (1.0 - 0.10 * bevel * side.y);
				s.rough = mix(0.16, 0.7, joint);
				s.spec = 0.5;
			} else {
				s.albedo *= 0.85 + 0.25 * vnoise(p * 7.0 + wpos.y * 3.0);
			}
			s.emit = s.albedo * vec3(1.0, 0.93, 0.78) * lit * COLOR.a;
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
		if (abs(fract(UV2.x) - 0.2) < 0.05) {        // sprayed concrete with rounded normals: a texture that turned with them would be smeared
			bool along = abs(n.x) > abs(n.z);
			t = n.y > 0.7 ? vec3(1.0, 0.0, 0.0) : (along ? vec3(0.0, 0.0, -sign(n.x)) : vec3(sign(n.z), 0.0, 0.0));
			b = n.y > 0.7 ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 1.0, 0.0);
		}
		surface(layer, n, t, b, s);
		s.albedo *= color * 3.0;
	}
	if (style == GROOVED) {
		float w = clamp(fwidth(wpos.y) * 8.0, 0.0, 1.0);
		float g = 0.23 - abs(fract(wpos.y / 0.46) - 0.5) * 0.46;
		s.albedo *= 1.0 - 0.55 * (1.0 - smoothstep(0.010, 0.022 + fwidth(wpos.y), g)) * (1.0 - 0.5 * w) * step(abs(n.y), 0.5);
	}
	float ground_y = city_ground_at(wpos.xz);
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
		if (VERTEX.z > -45.0) {
			vec2 cp = p * 0.55 + vec2(vnoise(p * 1.7), vnoise(p * 1.7 + 9.0)) * 0.9;
			float crack = 1.0 - smoothstep(0.0, 0.008 + fwidth(cp.x) * 0.35, abs(vnoise(cp) - 0.5));
			s.albedo *= 1.0 - 0.4 * crack * smoothstep(0.62, 0.8, vnoise(p * 0.11 + 3.0)) * smoothstep(-45.0, -30.0, VERTEX.z);
		}
		s.spec = 0.4;
	} else if (style != PANE && style != SHOP_GLASS && style != LETTERS && style < LAMP) {
		float up = n.y > 0.7 ? 9.0 : wpos.y - ground_y;
		s.albedo = weathered(s.albedo, n, t, up, seed);
	}
	if (flood > 0.0 && night > 0.0 && style != PANE && seed > 9.5) {
		// Glass with a light behind it: the numbers of tools/paris/night.py.
		vec3 lamp;
		if (seed < 13.5) {              // a window: a lamp, a brighter one, a curtain, a tube
			lamp = seed < 10.5 ? vec3(0.62, 0.36, 0.15) : seed < 11.5 ? vec3(0.95, 0.66, 0.34) : seed < 12.5 ? vec3(0.42, 0.25, 0.12) : vec3(0.55, 0.62, 0.62);
		} else {                        // a wall or a band of glass: rooms behind it, a few or some of them lit, or the hall of a station
			bool tall = seed < 19.5;
			float many = tall ? seed - 14.0 : floor((seed - 20.0) / 40.0);
			float storey = tall ? floor((wpos.y - ground_y) / 3.1) : seed;
			float h = fract(sin(dot(vec2(floor(dot(wpos.xz, t.xz) / 3.6), storey), vec2(12.9898, 78.233))) * 43758.5453);
			lamp = many > 1.5 ? vec3(0.46, 0.33, 0.18) * mix(0.75, 1.15, h) : h < (many < 0.5 ? 0.12 : 0.36) ? mix(vec3(0.66, 0.46, 0.24), vec3(0.42, 0.48, 0.48), step(0.5, fract(h * 37.0))) : vec3(0.0);
		}
		s.emit += lamp * night * (0.7 + 0.5 * vnoise(vec2(wpos.x + wpos.z, wpos.y) * 1.4));
	} else if (flood > 0.0 && night > 0.0 && style != PANE && seed < 7.5) {
		float up = max(wpos.y - ground_y, 0.0);
		float spread = 0.75 + 0.35 * sin(wpos.x * 0.21 + 1.0) * sin(wpos.z * 0.23);
		s.emit += s.albedo * vec3(1.0, 0.70, 0.38) * night * flood * 0.95 * clamp(0.6 - 0.75 * n.y, 0.0, 1.0) * spread * smoothstep(-1.0, 5.0, up) / (1.0 + up * 0.016);
	}
	ALBEDO = s.albedo;
	ROUGHNESS = s.rough;
	METALLIC = style == PAINTED && UV2.x < 0.05 ? 1.0 : 0.0;          // the polished steel of the Géode
	SPECULAR = s.spec;
	EMISSION = s.emit;
	NORMAL = normalize((VIEW_MATRIX * vec4(s.bent, 0.0)).xyz);
	CITY_LIGHT_MIRROR_G(0.2, ground_y)
}
