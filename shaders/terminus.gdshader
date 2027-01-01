// A main station of the railway from the inside (Terminus; tools/paris/gare_de_lyon.py draws it).
// UV2.x is the number of a finish: its colour and roughness are in `looks`, what it is in `parts`. UV2.y is how much light of the lamps falls on a corner, UV metres on the face, or a place in a picture.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;

#include "res://shaders/city_parts.gdshaderinc"

varying vec3 wpos;
varying vec3 wnormal;
varying vec3 at;                // along the tracks, across them, and the height above the street
varying flat vec4 own;          // colour and roughness, or kind
varying flat int part;
varying float lamplit;

#include "res://shaders/paris_parts.gdshaderinc"

uniform vec4 looks[48];
uniform int parts[48];
uniform vec3 corner;            // where the station's axes begin,
uniform vec3 along;             // and the way they go
uniform vec3 across;
uniform int room_kind = 1;      // 0: a closed hall, 1: below the glass of the sheds, 2: in the open air
uniform sampler2D signs : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D flaps : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;      // the letters of the boards, 16 in a row
uniform sampler2D board : hint_default_black, filter_nearest, repeat_disable;                       // which of them stands where: number / 255
uniform float hour = 10.0;

const int PLAIN = 20;
const int ROOF = 21;
const int SIGN = 22;
const int LAMP_ = 23;
const int WINDOW = 24;
const int ROOM = 25;
const int NEON = 26;
const int BOARD = 27;
const int CLOCK = 28;
const vec3 LAMPLIGHT = vec3(1.0, 0.86, 0.64);
const float LAMPS = 9.0;        // how bright they are

// The roofs of the sheds (gare_de_lyon.py): the middles of both, half as wide as one, the height beside the walls, how steep, and where the glass is.
const vec2 HALVES = vec2(20.5, 61.5);
const float WIDE = 20.5;
const float EAVE = 24.85;
const float RISE = 0.4;
const vec2 GLASS = vec2(2.0, 15.4);
const float BEGIN = 26.0;
const float BAY = 12.3333;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnormal = MODEL_NORMAL_MATRIX * NORMAL;
	vec3 q = wpos - corner;
	at = vec3(dot(q, along), dot(q, across), q.y);
	int k = int(UV2.x + 0.5);
	own = looks[k];
	part = parts[k];
	lamplit = UV2.y;
}

// What comes through the glass above: milky, and grey with the soot of a century.
vec3 through_glass() {
	return city_sky_color.rgb * 0.60 + city_sun_color.rgb * 0.11 * max(city_sun_dir.y, 0.0);
}

// How much of the sun reaches a place below the sheds: it falls through the glass in broad stripes.
float sun_through(vec3 p) {
	vec3 d = city_sun_dir.xyz;
	vec3 way = vec3(dot(d, along), dot(d, across), d.y);
	if (way.z < 0.05) {
		return 0.0;
	}
	// Up to the height of the glass, more or less, then once more with the height there.
	vec2 q = p.xy + way.xy / way.z * (EAVE + 4.0 - p.z);
	for (int i = 0; i < 2; i++) {
		float c = q.y < WIDE * 2.0 ? HALVES.x : HALVES.y;
		q = p.xy + way.xy / way.z * (EAVE + (WIDE - min(abs(q.y - c), WIDE)) * RISE - p.z);
	}
	float x = abs(q.y - (q.y < WIDE * 2.0 ? HALVES.x : HALVES.y));
	float blur = 0.25 + 0.02 * (EAVE - p.z);
	float bay = abs(fract((q.x - BEGIN) / BAY) - 0.5) * BAY;
	return smoothstep(GLASS.x - blur, GLASS.x + blur, x) * smoothstep(GLASS.y + blur, GLASS.y - blur, x) * smoothstep(BAY * 0.5 - 1.5 + blur, BAY * 0.5 - 1.5 - blur, bay)
		* smoothstep(BEGIN - blur, BEGIN + blur, q.x) * smoothstep(211.0 + blur, 211.0 - blur, q.x);
}

// Panes between bars of iron. size: of a pane; returns how much of them is iron, and a number for each pane.
vec2 panes(vec2 uv, vec2 size, float bar) {
	vec2 e = (0.5 - abs(fract(uv / size) - 0.5)) * size;
	vec2 w = max(fwidth(uv), vec2(1e-4));
	vec2 iron = (1.0 - smoothstep(vec2(bar) - w * 0.5, vec2(bar) + w * 0.5, e)) * clamp(vec2(bar) * 2.0 / w, 0.0, 1.0);
	return vec2(max(iron.x, iron.y), hash12(floor(uv / size)));
}

// A letter on the board.
float flap(vec2 uv, vec2 cells) {
	vec2 q = uv * cells;
	vec2 cell = floor(q);
	float n = floor(texelFetch(board, ivec2(cell), 0).r * 255.0 + 0.5);
	vec2 f = (fract(q) - 0.5) * vec2(0.94, 0.90) + 0.5;
	vec2 from = vec2(mod(n, 16.0), floor(n / 16.0));
	vec2 size = vec2(16.0, 8.0);
	return textureGrad(flaps, (from + f) / size, dFdx(uv) * cells / size, dFdy(uv) * cells / size).r;
}

void fragment() {
	vec3 n = normalize(wnormal);
	bool level = abs(n.y) > 0.94;
	vec3 t = level ? along : normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-4, 0.0, 0.0));
	vec3 b = level ? -across : cross(n, t);
	Skin s;
	s.emit = vec3(0.0);
	s.spec = 0.35;
	s.albedo = own.rgb;
	s.rough = own.a;
	s.bent = n;
	float lamps = room_kind == 0 ? max(night, 0.75) : max(night, room_kind == 1 ? 0.05 : 0.0);
	vec3 glass = through_glass();
	if (part < 12) {
		surface(part, n, t, b, s);
		s.albedo *= own.rgb;
		// Where thousands walk every day, and where the soot of the steam engines still lies.
		float worn = vnoise(at.xy * 0.35) * 0.6 + vnoise(at.xy * 1.9) * 0.4;
		s.albedo *= level ? 0.72 + 0.42 * worn : 0.80 + 0.22 * vnoise(vec2(dot(at.xy, vec2(1.0)), at.z) * 0.6);
	} else if (part == ROOF) {
		vec2 p = panes(UV, vec2(0.52, 2.1), 0.020);
		float dirt = 0.72 + 0.28 * p.y;
		float streak = 0.80 + 0.20 * vnoise(vec2(UV.x * 2.3, UV.y * 0.35));
		s.emit = glass * vec3(0.97, 1.0, 0.93) * dirt * streak * (1.0 - p.x);
		s.albedo = mix(vec3(0.07, 0.075, 0.07), vec3(0.03), p.x);
		s.rough = 0.4;
	} else if (part == WINDOW) {
		vec2 p = panes(UV, vec2(0.75, 0.97), 0.016);
		float dirt = 0.78 + 0.22 * p.y;
		s.emit = (room_kind == 0 ? glass * 1.15 : city_sky_color.rgb * 0.85) * dirt * (1.0 - p.x);
		s.albedo = mix(vec3(0.03), vec3(0.04), p.x);
		s.rough = 0.15;
	} else if (part == ROOM) {
		vec3 ray = -(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
		vec3 dir = vec3(dot(ray, t), dot(ray, b), max(-dot(ray, n), 1e-3));
		vec2 size = vec2(4.3, 3.4);
		vec2 id = floor(UV / size);
		s.emit = room(UV - id * size, normalize(dir), size, id + 3.0, 3, 1.0) * own.rgb * mix(0.55, 0.9, night);
		s.albedo = vec3(0.02);
		s.rough = 0.08;
	} else if (part == SIGN) {
		s.albedo = texture(signs, UV).rgb;
		s.emit = s.albedo * LAMPLIGHT * (0.10 + 0.55 * lamps);
		s.albedo *= 0.8;
		s.rough = 0.3;
	} else if (part == LAMP_) {
		s.emit = LAMPLIGHT * mix(0.9, 3.2, lamps);
	} else if (part == NEON) {
		s.emit = own.rgb * mix(1.0, 2.6, night);
	} else if (part == BOARD) {
		vec2 cells = vec2(56.0, 8.0);
		vec2 q = fract(UV * cells);
		vec2 w = fwidth(UV * cells);
		float gap = max(smoothstep(0.44 + w.x, 0.48, abs(q.x - 0.5)), smoothstep(0.44 + w.y, 0.47, abs(q.y - 0.5))) * clamp(0.15 / max(w.x, w.y), 0.0, 1.0);
		float split = smoothstep(0.02 + w.y, 0.0, abs(q.y - 0.5)) * clamp(0.1 / w.y, 0.0, 1.0);
		float ink = flap(UV, cells);
		s.albedo = mix(vec3(0.016), vec3(0.005), max(gap, split * 0.8)) + vec3(0.70, 0.69, 0.62) * ink * (1.0 - split * 0.6);
		s.emit = s.albedo * LAMPLIGHT * 0.34;
		s.rough = 0.4;
	} else if (part == CLOCK) {
		vec2 q = (UV - 0.5) * 2.0;
		float r = length(q);
		float w = fwidth(r);
		if (r > 1.0) {
			discard;
		}
		float turn = atan(q.x, -q.y) / TAU;
		float ink = 0.0;
		float five = abs(fract(turn * 12.0 + 0.5) - 0.5) / 12.0 * TAU * r;
		ink = max(ink, smoothstep(0.030 + w, 0.030 - w, five) * step(0.68, r) * step(r, 0.90));
		float minute = abs(fract(turn * 60.0 + 0.5) - 0.5) / 60.0 * TAU * r;
		ink = max(ink, smoothstep(0.011 + w, 0.011 - w, minute) * step(0.83, r) * step(r, 0.90));
		for (int k = 0; k < 2; k++) {
			float a = (k == 0 ? hour / 12.0 : floor(fract(hour) * 60.0) / 60.0) * TAU;
			vec2 d = vec2(sin(a), -cos(a));
			float l = dot(q, d);
			float off = abs(q.x * d.y - q.y * d.x);
			float wide = k == 0 ? 0.055 : 0.036;
			ink = max(ink, smoothstep(wide + w, wide - w, off) * step(-0.16, l) * smoothstep((k == 0 ? 0.52 : 0.82) + w, (k == 0 ? 0.52 : 0.82) - w, l));
		}
		ink = max(ink, smoothstep(0.94 - w, 0.94 + w, r));
		s.albedo = mix(vec3(0.72, 0.70, 0.62), vec3(0.01), ink);
		s.emit = s.albedo * LAMPLIGHT * mix(0.12, 0.9, lamps);
		s.rough = 0.25;
	}
	bool shines = part == ROOF || part == LAMP_ || part == NEON || part == WINDOW || part == ROOM;
	if (!shines) {
		s.emit += s.albedo * LAMPLIGHT * lamplit * LAMPS * lamps;
	}
	ALBEDO = s.albedo;
	ROUGHNESS = s.rough;
	SPECULAR = s.spec;
	EMISSION = s.emit;
	NORMAL = normalize((VIEW_MATRIX * vec4(s.bent, 0.0)).xyz);
	if (room_kind == 2) {
		CITY_LIGHT
	} else {
		// In here neither the sky of the city's light nor the sun itself: what comes in does so through the glass, the doors and the open end.
		vec3 day;
		if (room_kind == 1) {
			float open = smoothstep(120.0, 225.0, at.x);
			day = glass * (0.40 + 0.24 * s.bent.y) + city_sky_color.rgb * open * 0.28 * (0.6 + 0.4 * dot(s.bent, along));
			day += city_sun_color.rgb * 0.20 * max(dot(s.bent, city_sun_dir.xyz), 0.0) * sun_through(at) * (1.0 - city_sky_color.a);
			day *= shines ? 0.3 : 1.0;
			if (at.x > 180.0) {
				// Towards the open end it goes over into the light of the place right behind it, or there is an edge across the platforms.
				vec3 p = wpos + along * (211.3 - at.x);
				p.y -= city_ground_at(p.xz);
				vec4 sky;
				vec4 sun;
				city_volumes(p, s.bent, sky, sun);
				vec3 outside = city_irradiance(p, sky, sun, s.bent);
				if (city_lamps.w > 0.0) {
					outside += city_lamp_light(p, s.bent);
				}
				day = mix(day, outside, smoothstep(180.0, 211.0, at.x));
			}
		} else {
			day = city_sky_color.rgb * (0.07 + 0.22 * exp(-max(at.x + 5.35, 0.0) * 0.35) * (0.6 - 0.4 * dot(s.bent, along)));
		}
		// The lights of the renderer have next to no say. At night the moon comes in at the open end.
		AO = room_kind == 1 ? mix(0.02, 1.0, smoothstep(180.0, 211.0, at.x) * city_sky_color.a) : 0.02;
		AO_LIGHT_AFFECT = 1.0;
		IRRADIANCE = vec4(day / AO, 1.0);
		vec3 back = reflect(-(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz, s.bent);
		RADIANCE = vec4(room_kind == 1 ? glass * 0.5 * clamp(back.y + 0.35, 0.05, 1.0) : day * 1.2, 1.0);      // AO has no part in this one
	}
}
