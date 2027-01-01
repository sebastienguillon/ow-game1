// The tunnels (RailTunnel; for the stations below ground see under.gdshader). They have a light of their own, day and night: bulbs along the walls, and what falls out of the windows of the train.
// UV: metres along the line, metres to the left of its middle. UV2: the part, metres above the rails. COLOR.a: how bright the bulbs are here.
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;

instance uniform float base : instance_index(0) = 0.0;      // UV.x counts from here
instance uniform float shared : instance_index(1) = 0.0;    // 1 before a ring, where the train may have come from the other side of it (RailLine.mirror):
uniform float back = 0.0;       // then its place is this less the one on the line, and else this is 0
uniform vec3 train = vec3(-1000.0, 0.0, 0.0);      // the middle of the train along the line, its track beside the middle, how bright its windows are
uniform float half_long = 37.7;                     // half as long is it

#include "beam.gdshaderinc"

const int WALL = 0;             // sooty masonry
const int STEEL = 1;
const int STONES = 2;
const int BULB = 3;
const float APART = 14.0;       // from one bulb to the next (RailTunnel.BULBS)
const float PITCH = 14.79;      // from one car to the next (Trains.PITCH)
const vec3 BULBS = vec3(1.0, 0.74, 0.40);
const vec3 TUBES = vec3(1.0, 0.96, 0.82);     // in the train

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(12.9898, 78.233)), dot(i + vec2(1.0, 0.0), vec2(12.9898, 78.233)), dot(i + vec2(0.0, 1.0), vec2(12.9898, 78.233)),
			dot(i + vec2(1.0), vec2(12.9898, 78.233)))) * 43758.5453);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

void fragment() {
	int part = int(UV2.x + 0.5);
	float s = UV.x;
	float o = UV.y;
	float y = UV2.y;
	vec3 c = COLOR.rgb;
	vec3 light = vec3(0.012, 0.010, 0.008);
	if (part == WALL) {
		// Rows of small stones under old mortar and soot, and stripes where water has run down.
		vec2 q = vec2(s / 0.35, (y + abs(o) * 0.4) / 0.135);
		q.x += 0.5 * mod(floor(q.y), 2.0);
		vec2 e = abs(fract(q) - 0.5);
		float w = max(fwidth(q.x), fwidth(q.y));
		float joint = max(smoothstep(0.44, 0.49, e.x), smoothstep(0.40, 0.48, e.y)) * clamp(1.0 - w * 1.6, 0.0, 1.0);
		float bare = smoothstep(0.35, 0.65, noise(vec2(s * 0.31, y * 0.9 + 3.0)));      // where the mortar has come off
		c *= 0.60 + bare * (0.45 * noise(floor(q) * 1.7) * clamp(1.0 - w, 0.0, 1.0) - 0.28 * joint) + 0.12 * noise(vec2(s, y) * 9.0) + 0.45 * noise(vec2(s * 0.5, y * 0.35));
		c *= 0.72 + 0.5 * noise(vec2(s * 2.3, y * 0.22 + 7.0));
	} else if (part == STONES) {
		c *= 0.45 + 1.1 * noise(vec2(s, o) * 17.0) * clamp(1.0 - fwidth(s) * 6.0, 0.0, 1.0) + 0.25;
	}
	if (part == BULB) {
		c = vec3(1.0);
		light = BULBS * 2.6 * COLOR.a + vec3(0.02);
	} else {
		// The three nearest bulbs. They hang on the left and on the right by turns.
		float n = floor(UV.x / APART + 0.5);
		for (float k = n - 1.0; k < n + 1.5; k += 1.0) {
			vec3 d = vec3(UV.x - k * APART, o - (mod(k, 2.0) * 2.0 - 1.0) * 3.45, UV2.y - 2.55);
			light += BULBS * 0.62 * COLOR.a / (dot(d, d) + 0.75);
		}
		// What falls out of the windows: in patches on the wall close by, and evenly on the other one.
		bool turned = shared * back > 0.5;
		float x = turned ? back - train.x - base - UV.x : UV.x - (train.x - base);
		float off = max(abs((turned ? -o : o) - train.y) - 1.2, 0.1);
		// The middle of a train is that of a car, or a joint between two if their number is even.
		float at = abs(mod(x + 0.5 * PITCH * mod(floor(2.0 * half_long / PITCH + 0.2), 2.0), PITCH) - 0.5 * PITCH);
		float soft = 0.10 + 0.55 * off;
		float pane = smoothstep(1.0 + soft, 1.0 - soft, abs(at - 3.75)) + smoothstep(1.0 + soft, 1.0 - soft, at) + 0.75 * smoothstep(0.5 + soft, 0.5 - soft, abs(at - 1.875))
				+ 0.75 * smoothstep(0.5 + soft, 0.5 - soft, abs(at - 5.625));
		float level = smoothstep(1.75 - 0.7 * off, 2.25, UV2.y) * smoothstep(3.25 + 0.5 * off, 2.95 - 0.2 * off, UV2.y);
		light += TUBES * train.z * min(pane, 1.0) * mix(level, 0.35, 0.18) * smoothstep(half_long - 0.3, half_long - 1.7, abs(x)) * 0.55 / (1.0 + off * off * 0.55);
	}
	if (beam_from.w > 0.0) {
		light += headlamps((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, normalize((INV_VIEW_MATRIX * vec4(cross(dFdy(VERTEX), dFdx(VERTEX)), 0.0)).xyz));
	}
	ALBEDO = c * light;
}
