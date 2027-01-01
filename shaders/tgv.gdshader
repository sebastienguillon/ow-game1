// A car or a bogie of the main lines, in one material but for its panes (train_glass.gdshader): the TGV, the Corail carriages and their locomotive.
// UV.x is the part and UV.y the mark (see tools/blender/tgv.py and corail.py), COLOR.r how much open sky the spot sees (baked).
// Every car is an instance of a MultiMesh. Its custom data (scripts/rail/railway.gd):
//   r, g: how far the doors on its right and on its left are open, 0 to 1
//   b:    of a car that pulls its lamps (0 = dark, 1 = white, 2 = red), of a coach its class
//   a:    of a car that pulls the number of its train (at least 1), of a bogie how far its wheels have turned (rad), of a coach 0
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/paint.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform vec2 wheels = vec2(0.46, 1.5);                    // their radius, and how far an axle is from the middle of its bogie (m)
uniform vec2 door = vec2(0.92, 0.09);                     // how far a door slides, and before that how far it comes out of the wall (m)
uniform vec3 station_corner = vec3(0.0, -1.0e6, 0.0);              // where the axes of the station begin, and the way they go (see terminus.gdshader; `across` is a name that CITY_LIGHT_MIRROR uses)
uniform vec3 station_along = vec3(1.0, 0.0, 0.0);
uniform vec3 station_across = vec3(0.0, 0.0, 1.0);
uniform float ends = 1.0e9;                               // the edge of the map (z), see train.gdshader

varying flat vec4 paint;       // the paint in the sun, and how much more light it gets from everything else
varying flat float vivid;
varying flat float lamps;
varying flat float pulls;      // 1 in a car that pulls
varying vec3 local;
varying vec3 at;              // in the station: along the tracks, across them, and the height above the street

// The paints, as one sees them in the sun (sRGB). The TGV of 1981: orange, off-white, the dark band of the windows, the grey roof. Then those of the other trains, whose parts are numbered from 25 on: of a Corail carriage
// the pale and the dark grey, the doors, the line over the windows in the second class and the roof; of its locomotive the grey of concrete, slate, the orange zigzag and the pale edge of its roof.
const int OTHERS = 25;
const int PAINTS = 9;
const vec3 LIVERY[13] = {
	vec3(0.905, 0.450, 0.135), vec3(0.870, 0.860, 0.815), vec3(0.245, 0.240, 0.245), vec3(0.470, 0.480, 0.485),
	vec3(0.815, 0.815, 0.790), vec3(0.270, 0.265, 0.275), vec3(0.850, 0.370, 0.130), vec3(0.560, 0.740, 0.440), vec3(0.440, 0.435, 0.425),
	vec3(0.690, 0.675, 0.615), vec3(0.330, 0.370, 0.390), vec3(0.890, 0.400, 0.160), vec3(0.800, 0.810, 0.780)};
const vec3 FIRST_CLASS = vec3(0.920, 0.760, 0.230);       // the line over the windows there
const vec3 TINTS[37] = {
	vec3(1.0), vec3(1.0), vec3(1.0), vec3(1.0), vec3(0.030, 0.028, 0.026), vec3(0.012, 0.014, 0.016),
	vec3(0.014), vec3(0.50, 0.51, 0.52), vec3(0.046, 0.040, 0.034), vec3(0.15, 0.14, 0.13), vec3(0.85, 0.83, 0.76), vec3(0.20, 0.006, 0.008),
	vec3(0.055, 0.055, 0.060), vec3(0.040, 0.040, 0.042), vec3(0.76, 0.75, 0.71), vec3(0.11, 0.12, 0.135), vec3(0.56, 0.52, 0.43), vec3(0.33, 0.095, 0.022),
	vec3(0.045, 0.110, 0.29), vec3(0.075, 0.082, 0.052), vec3(0.9, 0.9, 0.84), vec3(0.11, 0.11, 0.12), vec3(0.030, 0.030, 0.032), vec3(0.006),
	vec3(0.76, 0.75, 0.71),
	vec3(1.0), vec3(1.0), vec3(1.0), vec3(1.0), vec3(1.0), vec3(1.0), vec3(1.0), vec3(1.0), vec3(1.0),
	vec3(0.17, 0.140, 0.100), vec3(0.115, 0.095, 0.050), vec3(0.30, 0.085, 0.025)};
const vec3 FINISH[37] = {      // roughness, metal, specular
	vec3(0.24, 0.0, 0.5), vec3(0.26, 0.0, 0.5), vec3(0.20, 0.0, 0.5), vec3(0.50, 0.0, 0.4), vec3(0.30, 0.0, 0.5), vec3(0.04, 0.0, 0.8),
	vec3(0.70, 0.0, 0.35), vec3(0.36, 0.9, 0.5), vec3(0.85, 0.0, 0.3), vec3(0.50, 0.4, 0.4), vec3(0.12, 0.0, 0.6), vec3(0.10, 0.0, 0.7),
	vec3(0.25, 0.5, 0.5), vec3(0.60, 0.2, 0.35), vec3(0.40, 0.0, 0.4), vec3(0.45, 0.0, 0.4), vec3(0.60, 0.0, 0.35), vec3(0.92, 0.0, 0.2),
	vec3(0.55, 0.0, 0.4), vec3(0.95, 0.0, 0.2), vec3(0.40, 0.0, 0.3), vec3(0.35, 0.0, 0.4), vec3(0.75, 0.0, 0.3), vec3(0.95, 0.0, 0.1),
	vec3(0.40, 0.0, 0.4),
	vec3(0.30, 0.0, 0.5), vec3(0.28, 0.0, 0.5), vec3(0.32, 0.0, 0.5), vec3(0.35, 0.0, 0.5), vec3(0.62, 0.0, 0.35), vec3(0.42, 0.0, 0.4), vec3(0.42, 0.0, 0.4), vec3(0.34, 0.0, 0.5), vec3(0.42, 0.0, 0.4),
	vec3(0.45, 0.6, 0.5), vec3(0.92, 0.0, 0.2), vec3(0.92, 0.0, 0.2)};

// The place of a part in LIVERY, or -1.
int paint_of(int part) {
	return part < 4 ? part : part >= OTHERS && part < OTHERS + PAINTS ? part - OTHERS + 4 : -1;
}

// What the paint mirrors below the glass of the sheds, where the map has no houses: the windows in their walls, the glass in the roof, the floor.
vec3 in_the_shed(vec3 p, vec3 back) {
	vec3 d = vec3(dot(back, station_along), dot(back, station_across), back.y);
	vec3 glass = city_sky_color.rgb * 0.60 + city_sun_color.rgb * 0.11 * max(city_sun_dir.y, 0.0);
	vec3 stone = glass * vec3(0.30, 0.25, 0.19) + vec3(0.060, 0.046, 0.030) * night;
	float far = (d.y > 0.0 ? 82.0 - p.y : p.y) / max(abs(d.y), 1e-3);
	float h = p.z + d.z * far;
	float blur = 0.3 + far * 0.01;
	if (h < 11.4) {
		return stone * 0.8;
	}
	if (h < 24.85) {
		float u = abs(fract((p.x + d.x * far - 26.0) / 6.1667) - 0.5) * 6.1667;
		float pane = smoothstep(14.6 - blur, 14.6 + blur, h) * (1.0 - smoothstep(18.2 - blur, 18.2, h) * smoothstep(20.2 + blur, 20.2, h)) * smoothstep(2.65 + blur, 2.65 - blur, u);
		return mix(stone * (h < 14.6 ? 0.35 : 1.0), city_sky_color.rgb * 0.75, pane);
	}
	vec2 q = p.xy + d.xy / max(d.z, 1e-3) * (29.0 - p.z);
	float x = abs(abs(q.y - 41.0) - 20.5);
	float bay = abs(fract((q.x - 26.0) / 12.3333) - 0.5) * 12.3333;
	return mix(stone * 0.2, glass, smoothstep(1.5, 2.5, x) * smoothstep(16.0, 14.8, x) * smoothstep(5.1, 4.2, bay));
}

void vertex() {
	int part = int(UV.x + 0.5);
	int mark = int(UV.y + 0.5);
	lamps = INSTANCE_CUSTOM.b;
	pulls = step(0.5, INSTANCE_CUSTOM.a);
	local = VERTEX;
	bool shown = true;
	if (mark >= 30) {
		shown = int(INSTANCE_CUSTOM.b + 0.5) == mark - 29;      // what only one of both classes has
	} else if (mark >= 8) {
		// All ten figures stand in one place: keep the one that is meant.
		int number = int(INSTANCE_CUSTOM.a + 0.5);
		shown = (mark < 18 ? number / 10 : number) % 10 == (mark - 8) % 10;
	} else if (mark == 5) {
		float axle = sign(VERTEX.z) * wheels.y;
		float c = cos(INSTANCE_CUSTOM.a);
		float s = sin(INSTANCE_CUSTOM.a);
		vec2 q = VERTEX.yz - vec2(wheels.x, axle);
		VERTEX.yz = vec2(wheels.x, axle) + vec2(c * q.x + s * q.y, c * q.y - s * q.x);
		NORMAL.yz = vec2(c * NORMAL.y + s * NORMAL.z, c * NORMAL.z - s * NORMAL.y);
	} else if (mark > 0) {
		float open = mark < 3 ? INSTANCE_CUSTOM.r : INSTANCE_CUSTOM.g;
		VERTEX.z -= door.x * open;
		VERTEX.x += sign(VERTEX.x) * door.y * smoothstep(0.0, 0.12, open);
	}
	if (!shown) {
		VERTEX = vec3(0.0, 2.0, 0.0);
	}
	float over = (MODEL_MATRIX * vec4(VERTEX, 1.0)).z - ends;
	if (over > 0.0) {
		VERTEX.z -= over / MODEL_MATRIX[2].z;
	}
	vec3 q = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - station_corner;
	at = vec3(dot(q, station_along), dot(q, station_across), q.y);
	paint = vec4(1.0);
	vivid = 0.0;
	int painted = paint_of(part);
	if (painted >= 0) {
		float raised;
		paint.rgb = in_the_sun(part == OTHERS + 3 && INSTANCE_CUSTOM.b < 1.5 ? FIRST_CLASS : LIVERY[painted], raised, vivid);
		paint.a = raised;
	}
}

void fragment() {
	int id = int(UV.x + 0.5);
	bool painted = paint_of(id) >= 0;
	float sky = COLOR.r;
	vec3 c = TINTS[id];
	vec3 f = FINISH[id];
	ROUGHNESS = f.x;
	METALLIC = f.y;
	SPECULAR = f.z;
	if (painted) {
		c = paint.rgb;
		// Brown dust of brakes and rails on the skirts.
		float dust = smoothstep(1.35, 0.45, local.y);
		c = mix(c, vec3(0.12, 0.085, 0.055) / paint.a, dust * 0.30);
		ROUGHNESS += dust * 0.25;
	} else if (id == 24) {
		// The upper half of the letters TGV runs out in stripes.
		float h = (local.y - 2.08) / 0.34;
		float edge = max(fwidth(h) * 4.0, 0.02);
		float stripe = abs(fract(h * 4.0) - 0.5) * 2.0;
		float gap = smoothstep(0.62 - h * 0.25 - edge, 0.62 - h * 0.25 + edge, stripe) * step(0.0, h);
		c = mix(c, vec3(0.046), gap);
	}
	ALBEDO = c * mix(0.45, 1.0, sky);
	AO = sky;
	AO_LIGHT_AFFECT = 0.35;
	float lamplight = mix(0.15, 0.26, night);
	if ((id >= 16 && id <= 19) || id >= 35) {
		EMISSION = c * vec3(1.0, 0.95, 0.80) * lamplight * sky;      // lit day and night
	} else if (id == 20) {
		EMISSION = vec3(1.0, 0.96, 0.82) * mix(1.5, 1.0, night);
	} else if (id == 5) {
		// From afar one looks through the panes at the lit ceiling and the dark seats.
		float up = smoothstep(1.85, 2.45, local.y);
		EMISSION = vec3(1.0, 0.94, 0.76) * mix(0.012, 0.20, night) * mix(0.35, 1.0, up) * (1.0 - pulls);
	} else if (id == 10) {
		EMISSION = vec3(1.0, 0.93, 0.76) * step(0.5, lamps) * step(lamps, 1.5) * step(local.z, 0.0) * pulls * mix(2.2, 5.0, night);      // at its front only
	} else if (id == 11) {
		EMISSION = vec3(1.0, 0.03, 0.02) * step(1.5, lamps) * step(local.z, 0.0) * pulls * 2.6;
	}
	if (at.x > 26.0 && at.x < 211.0 && at.y > 0.0 && at.y < 82.0) {
		CITY_LIGHT
		vec3 n = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
		RADIANCE = vec4(in_the_shed(at, reflect(-(INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz, n)), 1.0);
	} else {
		CITY_LIGHT_MIRROR(0.3)
	}
	if (painted) {
		IRRADIANCE.rgb *= paint.a;
		RADIANCE.rgb *= 1.0 - vivid * smoothstep(0.1, 0.6, dot(NORMAL, VIEW)) * 0.8;
	}
}
