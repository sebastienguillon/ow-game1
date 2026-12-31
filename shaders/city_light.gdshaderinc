// Light from the sky and from sunlit surroundings, for every material.
// CityLight computes it. Its maps wrap around, so world positions are used as they are.
//
// At the end of fragment(), once NORMAL and ROUGHNESS are set:
//	CITY_LIGHT              for rough surfaces
//	CITY_LIGHT_MIRROR(0.3)  when parts smoother than that number should mirror the street

global uniform sampler2D city_map : filter_nearest, repeat_enable;          // r: height / 255 m, gba: colour of what stands there
global uniform sampler2D city_shade : filter_linear, repeat_enable;         // below this height (m) the sun is hidden
global uniform sampler3D city_sky_near : filter_linear, repeat_enable;      // a: average visible sky, rgb: its direction
global uniform sampler3D city_sky_far : filter_linear, repeat_enable;
global uniform sampler3D city_sun_near : filter_linear, repeat_enable;      // the same for sunlight that bounced once
global uniform sampler3D city_sun_far : filter_linear, repeat_enable;
global uniform sampler2D city_sky_picture : filter_linear_mipmap, repeat_enable;   // the photographed sky
global uniform vec4 city_sky_tint;            // its colour now; a: how far it is turned
global uniform vec4 city_light_center;        // xz: middle of the maps, y: 1 when they exist
global uniform vec4 city_sky_color;           // average colour of the sky; a: night, 0 to 1
global uniform vec4 city_sun_color;           // strength of the sun; a: how much brighter the sky is on its side
global uniform vec4 city_sun_dir;             // direction to the sun
global uniform vec4 city_lamps;               // xy: the player, z: where the city ends, w: strength of the street lamps

global uniform sampler2D city_ground : filter_linear, repeat_enable;        // r: street height, g: lamp light (1 m/px 3x3 toroidal clipmap)
global uniform sampler2D city_ground_far : filter_linear, repeat_disable;   // 4 m/px citywide overview beyond city_ground_clip
global uniform vec4 city_ground_area;         // xy: corner of that map, zw: 1 / its size; 0 when the city is level
global uniform vec4 city_ground_clip;         // xy: min xz, zw: max xz currently valid in the 1 m/px clipmap
global uniform vec4 city_ground_tile;         // xy: corner of that map, zw: 1 / clipmap wrap size

const float CITY_MAP_SIZE = 1600.0;                    // see CityLight
const vec2 CITY_VOLUME_SIZE = vec2(400.0, 1600.0);
const float CITY_VOLUME_TOP = 90.0;
const float CITY_VOLUME_EDGE = 0.5 / 12.0;
const vec3 CITY_BOUNCE = vec3(1.45, 1.33, 1.16);       // walls and pavements are warmer than the sun

vec2 city_ground_sample(vec2 p) {
	if (p.x > city_ground_clip.x + 2.0 && p.x < city_ground_clip.z - 2.0
			&& p.y > city_ground_clip.y + 2.0 && p.y < city_ground_clip.w - 2.0) {
		return textureLod(city_ground, (p - city_ground_tile.xy) * city_ground_tile.zw, 0.0).rg;
	}
	return textureLod(city_ground_far, (p - city_ground_area.xy) * city_ground_area.zw, 0.0).rg;
}

// All heights below are above the street.
float city_ground_at(vec2 p) {
	return city_ground_area.z > 0.0 ? city_ground_sample(p).r : 0.0;
}

vec3 city_volume_uvw(vec3 q, float size) {
	return vec3(q.xz / size, clamp(sqrt(max(q.y, 0.0) / CITY_VOLUME_TOP), CITY_VOLUME_EDGE, 1.0 - CITY_VOLUME_EDGE));
}

void city_volumes(vec3 p, vec3 n, out vec4 sky, out vec4 sun) {
	vec2 off = abs(p.xz - city_light_center.xz);
	float r = max(off.x, off.y);
	sky = vec4(0.0, 0.42, 0.0, 0.42);            // far away: open surroundings
	sun = vec4(0.0, -0.04, 0.0, 0.06);
	if (r < 170.0) {
		vec3 uvw = city_volume_uvw(p + n * vec3(1.7, 0.5, 1.7), CITY_VOLUME_SIZE.x);
		sky = textureLod(city_sky_near, uvw, 0.0);
		sun = textureLod(city_sun_near, uvw, 0.0);
	}
	if (r > 140.0 && r < 620.0) {
		vec3 uvw = city_volume_uvw(p + n * vec3(5.0, 1.0, 5.0), CITY_VOLUME_SIZE.y);
		float k = r < 170.0 ? smoothstep(140.0, 170.0, r) : 1.0 - smoothstep(520.0, 620.0, r);
		sky = mix(sky, textureLod(city_sky_far, uvw, 0.0), k);
		sun = mix(sun, textureLod(city_sun_far, uvw, 0.0), k);
	}
}

// How much of the way is covered where p lies below another street, in a tunnel or under a bridge: 0 in the open, less than 1 near the mouth.
// The river lies as deep, but city_map has nothing there.
float city_covered(vec3 p) {
	float y = p.y + city_ground_at(p.xz);
	float c = 0.0;
	for (int i = 0; i < 4; i++) {
		vec2 q = p.xz + 7.0 * vec2(i == 0 ? 1.0 : i == 1 ? -1.0 : 0.0, i == 2 ? 1.0 : i == 3 ? -1.0 : 0.0);
		c += smoothstep(2.0, 3.0, city_ground_at(q) - y);
	}
	vec4 m = textureLod(city_map, p.xz / CITY_MAP_SIZE, 0.0);
	return m.r > 0.0 || m.g > 0.2 ? smoothstep(-2.5, -3.5, p.y) * smoothstep(0.2, 0.9, c * 0.25) : 0.0;
}

// The lamps in there burn day and night: the brown light of a road tunnel, or that of the tubes in a station below ground (RailTunnel).
global uniform vec3 city_tunnel;

// At night, lamps and windows brighten the streets a little, less and less with the height.
vec3 city_glow(float y) {
	return vec3(1.0, 0.72, 0.46) * (0.02 + 0.10 * exp(-max(y, 0.0) * 0.07)) * city_sky_color.a;
}

// Light of one street lamp, whose head hangs at `head` (x, z), as SpotLight3D computes it.
float city_lamp(vec3 p, vec3 n, vec2 head) {
	if (max(abs(head.x), abs(head.y)) > city_lamps.z) {
		return 0.0;
	}
	vec3 to = vec3(head.x, 8.1, head.y) - p;
	float d = length(to);
	to /= d;
	float near = d / 17.0;
	near = max(1.0 - near * near * near * near, 0.0);
	float rim = max((1.0 - max(to.y, 0.3746)) / 0.6254, 1e-4);      // the cone ends 68 degrees from straight down
	// Real lights take over around the player, see StreetLamps.
	return near * near / max(d, 1.0) * (1.0 - pow(rim, 1.25)) * max(dot(n, to), 0.0) * smoothstep(20.0, 27.0, distance(head, city_lamps.xy));
}

// The nearest lamp on each side of a street. `along`, `across`: position along it and off its middle.
// Lamps stand 11.4, 37.4 and 63.4 m after a crossing on one side, before it on the other (see StreetLayout).
float city_lamp_at(float along, float first) {
	float u = along - first;
	float k = floor(u / 100.0);
	u -= k * 100.0;
	// Three lamps, then a gap: the first one of the next block counts too.
	return first + k * 100.0 + (u > 76.0 ? 100.0 : clamp(floor(u / 26.0 + 0.5), 0.0, 2.0) * 26.0);
}

vec3 city_lamp_light(vec3 p, vec3 n) {
	if (city_ground_area.z > 0.0) {
		// Lamps stand anywhere: their light on the ground is on a map. Walls get less and less of it higher up.
		float g = city_ground_sample(p.xz + n.xz * 1.6).g;
		float up = max(p.y - 3.0, 0.0) * 0.28;
		float real = smoothstep(17.0, 26.0, distance(p.xz, city_lamps.xy));
		return vec3(1.0, 0.539, 0.214) * g * mix(0.62, 1.0, max(n.y, 0.0)) * step(-0.5, n.y) / (1.0 + up * up) * real * city_lamps.w;
	}
	vec2 road = floor(p.xz / 100.0 + 0.5) * 100.0;
	vec2 off = p.xz - road;
	float l = 0.0;
	if (abs(off.y) < 21.0) {
		l += city_lamp(p, n, vec2(city_lamp_at(p.x, 11.4), road.y + 5.05));
		l += city_lamp(p, n, vec2(city_lamp_at(p.x, 36.6), road.y - 5.05));
	}
	if (abs(off.x) < 21.0) {
		l += city_lamp(p, n, vec2(road.x - 5.05, city_lamp_at(p.z, 11.4)));
		l += city_lamp(p, n, vec2(road.x + 5.05, city_lamp_at(p.z, 36.6)));
	}
	return vec3(1.0, 0.539, 0.214) * l * city_lamps.w;
}

// The sky is brighter on the sun's side.
float city_sky_side(vec3 d) {
	return 1.0 + city_sun_color.a * dot(d.xz, city_sun_dir.xz);
}

// Diffuse light arriving at p on a surface facing n.
vec3 city_irradiance(vec3 p, vec4 sky, vec4 sun, vec3 n) {
	return city_sky_color.rgb * max(sky.a + dot(sky.xyz, n), 0.02) * city_sky_side(n)
		+ city_sun_color.rgb * CITY_BOUNCE * max(sun.a + dot(sun.xyz, n), 0.0) + city_glow(p.y);
}

// What a rough surface mirrors when looking along d.
vec3 city_sheen(vec3 p, vec4 sky, vec4 sun, vec3 d) {
	return city_sky_color.rgb * clamp(sky.a + dot(sky.xyz, d) * 1.3, 0.02, 1.0) * city_sky_side(d)
		+ city_sun_color.rgb * CITY_BOUNCE * max(sun.a + dot(sun.xyz, d) * 1.3, 0.0) + city_glow(p.y);
}

// The sky itself along d (also see sky.gdshader). lod 0 is sharp.
vec3 city_sky(vec3 d, float lod) {
	vec2 uv = vec2(atan(d.x, -d.z) / TAU + 0.5 + city_sky_tint.a, min(acos(clamp(d.y, 0.0, 1.0)) / PI * 2.0, 0.99));
	return min(textureLod(city_sky_picture, uv, lod).rgb, vec3(8.0)) * city_sky_tint.rgb
		+ mix(vec3(0.03, 0.026, 0.028), vec3(0.004, 0.006, 0.015), smoothstep(0.0, 0.5, d.y)) * city_sky_color.a;
}

// Height of what city_map holds. A river lies below the streets: rays pass over it.
float city_top(vec4 m) {
	return m.r > 0.0 || m.g > 0.2 || city_ground_area.z == 0.0 ? m.r * 255.0 : -20.0;
}

// What a smooth surface mirrors along d: the buildings around it, or the sky.
// `bend`: how fast the surface turns from one pixel to the next, to blur small things.
vec3 city_mirror(vec3 p, vec3 n, vec3 d, float bend) {
	p += n * 1.2;
	float t = 0.0;
	float dt = 1.6;
	vec3 q = p;
	vec4 m = vec4(0.0);
	bool hit = false;
	for (int i = 0; i < 16; i++) {
		q = p + d * (t + dt);
		m = textureLod(city_map, q.xz / CITY_MAP_SIZE, 0.0);
		if (q.y < city_top(m)) {
			hit = true;
			break;
		}
		if (q.y > 230.0) {
			break;
		}
		t += dt;
		dt = min(dt * 1.22, 14.0);
	}
	if (!hit) {
		return city_sky(d, 1.5 + log2(1.0 + bend * 200.0));
	}
	for (int i = 0; i < 4; i++) {
		dt *= 0.5;
		q = p + d * (t + dt);
		vec4 s = textureLod(city_map, q.xz / CITY_MAP_SIZE, 0.0);
		if (q.y < city_top(s)) {
			m = s;
		} else {
			t += dt;
		}
	}
	q = p + d * (t + dt + 0.03);      // just inside what was hit
	float h = m.r * 255.0;
	vec3 c = m.gba * m.gba;
	vec3 face = vec3(0.0, 1.0, 0.0);
	if (q.y < h - 0.6) {
		// A wall. Which way does it face?
		bool across = textureLod(city_map, (q.xz - vec2(sign(d.x) * 1.6, 0.0)) / CITY_MAP_SIZE, 0.0).r * 255.0 < max(q.y, 0.1);
		face = across ? vec3(-sign(d.x), 0.0, 0.0) : vec3(0.0, 0.0, -sign(d.z));
		// Rows of windows.
		vec2 f = fract(vec2((across ? q.z : q.x) / 3.2, q.y / 3.3));
		float window = smoothstep(0.22, 0.30, f.x) * smoothstep(0.78, 0.70, f.x) * smoothstep(0.22, 0.30, f.y) * smoothstep(0.88, 0.80, f.y);
		window = mix(window, 0.3, max(smoothstep(40.0, 90.0, t), smoothstep(0.3, 1.2, t * bend)));
		c = mix(c, vec3(0.03, 0.035, 0.04), window * 0.85 * step(0.0, q.y));
	}
	float shade = textureLod(city_shade, (q.xz + face.xz * 2.5) / CITY_MAP_SIZE, 0.0).r;
	float lit = smoothstep(-1.5, 1.5, q.y + 0.5 - shade) * max(dot(face, city_sun_dir.xyz), 0.0);
	vec3 light = city_sun_color.rgb * (lit + 0.03) + city_sky_color.rgb * mix(0.35, 0.75, clamp(q.y / 60.0, 0.0, 1.0)) + city_glow(q.y) * 1.5;
	return c * light;
}

#define CITY_LIGHT_START_G(ground_y) \
	vec3 cl_p = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; \
	cl_p.y -= (ground_y); \
	vec3 cl_n = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz; \
	vec3 cl_d = reflect(-(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz, cl_n); \
	vec4 cl_sky; \
	vec4 cl_sun; \
	city_volumes(cl_p, cl_n, cl_sky, cl_sun); \
	float cl_c = cl_p.y < -2.5 && city_ground_area.z > 0.0 ? city_covered(cl_p) : 0.0; \
	cl_sky *= 1.0 - cl_c; \
	cl_sun *= 1.0 - cl_c; \
	vec3 cl_i = city_irradiance(cl_p, cl_sky, cl_sun, cl_n) + city_tunnel * cl_c * (0.8 + 0.2 * cl_n.y); \
	if (city_lamps.w > 0.0) { \
		cl_i += city_lamp_light(cl_p, cl_n) * (1.0 - cl_c); \
	} \
	vec3 cl_r = vec3(0.0);

#define CITY_LIGHT_START CITY_LIGHT_START_G(city_ground_at(cl_p.xz))

// The renderer's own shadows end 100 m away (see Look.light). From there on, buildings
// still shade the city through the shade map: AO dims the sun, and the other light makes up for it.
#define CITY_LIGHT_END \
	if (VERTEX.z < -80.0) { \
		float cl_s = textureLod(city_shade, (cl_p.xz + cl_n.xz * 2.5) / CITY_MAP_SIZE, 0.0).r; \
		vec2 cl_o = abs(cl_p.xz - city_light_center.xz); \
		cl_s = max(cl_o.x, cl_o.y) > CITY_MAP_SIZE * 0.49 ? -99.0 : cl_s; \
		float cl_a = mix(1.0, smoothstep(-1.5, 1.5, cl_p.y + 0.8 - cl_s), smoothstep(80.0, 100.0, -VERTEX.z) * (1.0 - city_sky_color.a)); \
		cl_a = max(cl_a, 0.04); \
		cl_i *= AO / cl_a; \
		AO = cl_a; \
		AO_LIGHT_AFFECT = 1.0; \
	} \
	IRRADIANCE = vec4(cl_i, 1.0); \
	RADIANCE = vec4(mix(cl_r, city_tunnel * 0.6, cl_c), 1.0);

#define CITY_LIGHT { \
	CITY_LIGHT_START \
	cl_r = city_sheen(cl_p, cl_sky, cl_sun, cl_d); \
	CITY_LIGHT_END \
}

#define CITY_LIGHT_MIRROR_G(smoother_than, ground_y) { \
	CITY_LIGHT_START_G(ground_y) \
	float cl_b = length(fwidth(cl_n)) * 2.0; \
	float cl_m = ROUGHNESS < smoother_than ? smoothstep(-110.0, -75.0, VERTEX.z) : 0.0; \
	if (cl_m > 0.0) { \
		cl_r = city_mirror(cl_p, cl_n, cl_d, cl_b); \
	} \
	if (cl_m < 1.0) { \
		cl_r = mix(city_sheen(cl_p, cl_sky, cl_sun, cl_d), cl_r, cl_m); \
	} \
	CITY_LIGHT_END \
}

#define CITY_LIGHT_MIRROR(smoother_than) CITY_LIGHT_MIRROR_G(smoother_than, city_ground_at(cl_p.xz))
