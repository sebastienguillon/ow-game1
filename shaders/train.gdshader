// A car of a train, in one material but for its panes (train_glass.gdshader). UV.x is the part and UV.y the mark (see tools/blender/mp73.py, mp59.py, mf77.py and ma51.py), COLOR.r how much open sky the
// spot sees (baked). Every car is an instance of a MultiMesh. Its custom data (scripts/rail/trains.gd):
//   r, g: how far the doors on its right and on its left are open, 0 to 1
//   b:    its lamps (0 = none, 1 = white, 2 = red), 4 more for the first class, 8 times the number of the train, and 80,000 times the name on its blind (Trains.ENDS)
//   a:    how far its wheels have turned (rad)
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://shaders/city_light.gdshaderinc"
#include "res://shaders/paint.gdshaderinc"

uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform vec3 wheels = vec3(0.5, 4.25, 5.75);              // their radius, and how far the two axles of a bogie are from the middle of the car (m)
uniform vec2 door = vec2(0.63, 0.0);                      // how far a leaf slides, and before that how far it comes out of the wall (m)
uniform bool white = false;                               // the MF 77, the "white metro"
uniform vec3 livery = vec3(0.180, 0.455, 0.610);           // the blue of 1974 to 1992, as one sees it (sRGB)
uniform vec4 belt = vec4(2.095, 2.17, 3.207, 3.125);      // the livery of the others, by height: the dark line from here to there, off-white up to there, and the yellow line of the first class (m)
uniform float cab = -7.4;                                 // in front of here it is dark behind the panes, seen from afar (z)
uniform float ends = 1.0e9;                               // the edge of the map (z), see below

varying flat vec4 blue;        // the paint in the sun, and how much more light it gets from everything else
varying flat vec4 pale;
varying flat float vivid;
varying flat float lamps;
varying flat float first_class;
varying vec3 local;

const vec3 PALE = vec3(0.880, 0.880, 0.835);             // what goes with the blue (sRGB)
const vec3 CHALK = vec3(0.855, 0.870, 0.850);

const vec3 TINTS[32] = {
	vec3(1.0), vec3(1.0), vec3(1.0), vec3(0.016), vec3(0.50, 0.51, 0.52), vec3(0.012, 0.014, 0.016),
	vec3(0.030, 0.029, 0.027), vec3(0.022), vec3(0.20, 0.215, 0.205), vec3(0.022, 0.024, 0.027), vec3(0.85, 0.83, 0.76), vec3(0.22, 0.006, 0.008),
	vec3(0.42, 0.012, 0.016), vec3(0.012, 0.018, 0.075), vec3(0.56, 0.56, 0.52), vec3(0.13, 0.045, 0.022), vec3(0.9, 0.9, 0.86), vec3(0.055, 0.050, 0.046),
	vec3(0.62, 0.60, 0.50), vec3(0.62, 0.60, 0.50), vec3(0.070, 0.085, 0.080), vec3(0.75, 0.30, 0.012), vec3(0.030, 0.032, 0.034), vec3(0.66, 0.44, 0.02),
	vec3(0.30, 0.30, 0.34), vec3(0.075, 0.068, 0.135), vec3(0.60, 0.60, 0.54), vec3(0.085, 0.165, 0.34), vec3(0.030, 0.075, 0.23), vec3(0.33, 0.32, 0.28),
	vec3(0.016, 0.035, 0.17), vec3(0.40, 0.085, 0.028)};
const vec3 FINISH[32] = {      // roughness, metal, specular
	vec3(0.20, 0.0, 0.5), vec3(0.20, 0.0, 0.5), vec3(0.20, 0.0, 0.5), vec3(0.60, 0.0, 0.4), vec3(0.38, 0.9, 0.5), vec3(0.05, 0.0, 0.8),
	vec3(0.85, 0.0, 0.3), vec3(0.90, 0.0, 0.25), vec3(0.55, 0.3, 0.4), vec3(0.60, 0.0, 0.3), vec3(0.15, 0.0, 0.6), vec3(0.10, 0.0, 0.7),
	vec3(0.25, 0.0, 0.5), vec3(0.25, 0.0, 0.5), vec3(0.45, 0.0, 0.4), vec3(0.60, 0.0, 0.35), vec3(0.50, 0.0, 0.3), vec3(0.80, 0.0, 0.3),
	vec3(0.50, 0.0, 0.4), vec3(0.50, 0.0, 0.4), vec3(0.45, 0.0, 0.4), vec3(0.15, 0.0, 0.6), vec3(0.80, 0.0, 0.3), vec3(0.35, 0.0, 0.5),
	vec3(0.45, 0.0, 0.4), vec3(0.60, 0.0, 0.35), vec3(0.50, 0.0, 0.4), vec3(0.40, 0.0, 0.4), vec3(0.85, 0.0, 0.25), vec3(0.65, 0.0, 0.35),
	vec3(0.10, 0.0, 0.7), vec3(0.60, 0.0, 0.35)};

void vertex() {
	int part = int(UV.x + 0.5);
	int mark = int(UV.y + 0.5);
	int state = int(INSTANCE_CUSTOM.b + 0.5);
	lamps = float(state % 4);
	first_class = float((state / 4) % 2);
	local = VERTEX;
	if (mark >= 8) {
		// All ten figures stand in one place: keep the one that is meant.
		int number = (state / 8) % 10000;
		int place = (mark - 8) / 10;
		int figure = place == 0 ? number / 100 : (place == 1 || place == 3 ? number / 10 : number);
		bool shown = figure % 10 == (mark - 8) % 10;
		if (mark == 58) {
			shown = number >= 1000;                       // the 1 before the others
		} else if (mark == 59) {
			shown = first_class > 0.5;
		} else if (mark >= 60) {
			shown = state / 80000 == mark - 60;           // the name on the blind
		}
		if (!shown) {
			VERTEX = vec3(0.0, 2.0, 0.0);
		}
	} else if (mark == 5) {
		// The wheels turn around the nearest of the four axles.
		float axle = sign(VERTEX.z) * (abs(VERTEX.z) > (wheels.y + wheels.z) * 0.5 ? wheels.z : wheels.y);
		float c = cos(INSTANCE_CUSTOM.a);
		float s = sin(INSTANCE_CUSTOM.a);
		vec2 q = VERTEX.yz - vec2(wheels.x, axle);
		VERTEX.yz = vec2(wheels.x, axle) + vec2(c * q.x + s * q.y, c * q.y - s * q.x);
		NORMAL.yz = vec2(c * NORMAL.y + s * NORMAL.z, c * NORMAL.z - s * NORMAL.y);
	} else if (mark > 0) {
		float open = mark < 3 ? INSTANCE_CUSTOM.r : INSTANCE_CUSTOM.g;
		VERTEX.z += (mark == 1 || mark == 3 ? -door.x : door.x) * open;
		VERTEX.x += sign(VERTEX.x) * door.y * smoothstep(0.0, 0.12, open);
	}
	// Nothing carries a train beyond the edge of the map: what reaches over it is pushed back along the car into the plane of the edge. It goes through there as through a wall.
	float over = (MODEL_MATRIX * vec4(VERTEX, 1.0)).z - ends;
	if (over > 0.0) {
		VERTEX.z -= over / MODEL_MATRIX[2].z;
	}
	blue = vec4(0.0);
	pale = vec4(0.0);
	vivid = 0.0;
	if (part < 3) {
		float raised;
		float strong;
		blue.rgb = in_the_sun(livery, raised, vivid);
		blue.a = raised;
		pale.rgb = in_the_sun(white ? CHALK : PALE, raised, strong);
		pale.a = raised;
	}
}

void fragment() {
	int id = int(UV.x + 0.5);
	float sky = COLOR.r;
	vec3 c = TINTS[id];
	vec3 f = FINISH[id];
	float raised = 1.0;
	float strong = 0.0;
	ROUGHNESS = f.x;
	METALLIC = f.y;
	SPECULAR = f.z;
	if (id < 3) {
		// The livery goes by the height: blue up to the belt, a dark blue line, off-white around the windows, blue again.
		float edge = max(fwidth(local.y) * 0.5, 0.0005);
		// The MF 77 is off-white all over, but for its mask.
		vec2 yellow = white ? vec2(2.992, 3.047) : vec2(belt.w, belt.w + 0.078);
		float light = white ? float(id != 1) : (id == 0 ? smoothstep(belt.y - edge, belt.y + edge, local.y) * smoothstep(belt.z + edge, belt.z - edge, local.y) : float(id == 2));
		c = mix(blue.rgb, pale.rgb, light);
		raised = mix(blue.a, pale.a, light);
		strong = vivid * (1.0 - light);
		if (id == 0) {
			float line = white ? 0.0 : smoothstep(belt.x - edge, belt.x + edge, local.y) * smoothstep(belt.y + edge, belt.y - edge, local.y);
			c = mix(c, vec3(0.014, 0.020, 0.075), line);
			raised = mix(raised, 1.0, line);
			line = first_class * smoothstep(yellow.x - edge, yellow.x + edge, local.y) * smoothstep(yellow.y + edge, yellow.y - edge, local.y) * (white ? step(abs(local.z), 5.98) : 1.0);
			c = mix(c, vec3(0.62, 0.40, 0.012), line);
			raised = mix(raised, 1.15, line);
		}
		// Dust of the brakes and the tyres on the lower part.
		float dust = smoothstep(1.75, 1.0, local.y);
		c = mix(c, vec3(0.13, 0.115, 0.095) / raised, dust * 0.16);
		ROUGHNESS += dust * 0.15;
	}
	ALBEDO = c * mix(0.45, 1.0, sky);
	AO = sky;
	AO_LIGHT_AFFECT = 0.35;
	// The compartment is lit day and night.
	float lamplight = mix(0.16, 0.30, night);
	if (id == 14 || id == 15 || id == 17 || (id >= 26 && id < 30) || id == 31 || (id == 4 && abs(local.x) < 1.13 && local.y > 1.19)) {
		EMISSION = c * vec3(1.0, 1.0, 0.88) * lamplight * sky * (id == 4 ? 0.5 : 1.0);
	} else if (id == 16) {
		EMISSION = vec3(1.0, 1.0, 0.88) * mix(1.6, 1.1, night);
	} else if (id == 5) {
		// From afar one looks through the panes at the lit walls and the dark seats.
		float up = smoothstep(2.25, 3.1, local.y);
		EMISSION = vec3(1.0, 0.98, 0.84) * mix(0.035, 0.26, night) * mix(0.35, 1.0, up) * step(white ? -7.2 : cab, local.z);
	} else if (id == 10) {
		EMISSION = vec3(1.0, 0.92, 0.72) * step(0.5, lamps) * step(lamps, 1.5) * mix(2.2, 5.0, night);
	} else if (id == 30) {
		EMISSION = vec3(0.74, 0.84, 1.0) * step(0.5, lamps) * step(lamps, 1.5) * mix(2.0, 4.5, night);      // the blue glass of the MP 59 and the MP 55
	} else if (id == 11) {
		EMISSION = vec3(1.0, 0.03, 0.02) * step(1.5, lamps) * 2.6;
	} else if (id == 18 || id == 19) {
		EMISSION = c * mix(0.10, 0.30, night) * step(0.5, lamps);
	}
	{
		CITY_LIGHT_MIRROR(0.3)
	}
	if (id < 3) {
		IRRADIANCE.rgb *= raised;
		RADIANCE.rgb *= 1.0 - strong * smoothstep(0.1, 0.6, dot(NORMAL, VIEW)) * 0.8;
	}
}
