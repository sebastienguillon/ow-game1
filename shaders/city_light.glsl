#[compute]
#version 450
// Fills one tile of a light volume of CityLight: 16 x 16 columns of 12 cells each.
//
// The city is a height map. From the middle of each cell we walk outward in 16 directions
// and keep the steepest roof line met so far: whatever rises above the previous roof line
// is seen at that distance, and the rest up to the zenith is sky. One walk per direction
// thus gives the light from every elevation. The result is the average light and its main
// direction, once for the sky and once for sunlight that bounced off a wall or the ground.

layout(local_size_x = 4, local_size_y = 4, local_size_z = 4) in;

layout(set = 0, binding = 0) uniform sampler2D city_map;
layout(set = 0, binding = 1) uniform sampler2D shade_map;
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image3D sky_out;
layout(rgba16f, set = 0, binding = 3) uniform restrict writeonly image3D sun_out;

layout(push_constant, std430) uniform Params {
	vec4 sun;         // direction to the sun; w = 1 when it shines
	ivec2 tile;       // which tile of the world
	float cell;       // width of a cell (m)
	float first;      // length of the first step (m)
	float growth;     // of the steps
	float map_size;   // width of the maps (m)
	float top;        // height of the volume (m)
	int cells;        // width of the volume
} p;

const int LAYERS = 12;
const int DIRECTIONS = 16;
const int STEPS = 26;

vec4 map_at(vec2 q) {
	return textureLod(city_map, q / p.map_size, 0.0);
}

float height_at(vec2 q) {
	return map_at(q).r * 255.0;
}

// The maps repeat. GLSL leaves % undefined for negative numbers, so it cannot do this.
ivec2 wrap(ivec2 v, int size) {
	return v - size * ivec2(floor((vec2(v) + 0.5) / float(size)));
}

void main() {
	ivec3 id = ivec3(gl_GlobalInvocationID);
	ivec2 column = p.tile * 16 + id.xy;
	ivec3 texel = ivec3(wrap(column, p.cells), id.z);
	vec2 at = (vec2(column) + 0.5) * p.cell;
	float w = (float(id.z) + 0.5) / float(LAYERS);
	float y = p.top * w * w;

	// A cell inside a building takes the light of the nearest place outside.
	float h = height_at(at);
	if (h > y) {
		bool found = false;
		for (int r = 1; r <= 2 && !found; r++) {
			float best = 1e9;
			vec2 to = at;
			for (int k = 0; k < 8; k++) {
				float a = float(k) * 0.7853982;
				vec2 q = at + vec2(cos(a), sin(a)) * p.cell * float(r) * 0.9;
				float hq = height_at(q);
				if (hq <= y && hq < best) {
					best = hq;
					to = q;
					found = true;
				}
			}
			at = to;
			if (!found && h - y < 5.0) {
				y = h + 0.5;
				found = true;
			}
		}
		if (!found) {
			imageStore(sky_out, texel, vec4(0.0, 0.1, 0.0, 0.1));
			imageStore(sun_out, texel, vec4(0.0));
			return;
		}
	}

	vec4 sky = vec4(0.0);
	vec4 sun = vec4(0.0);
	for (int k = 0; k < DIRECTIONS; k++) {
		float a = (float(k) + 0.5) * 6.2831853 / float(DIRECTIONS);
		vec2 dir = vec2(cos(a), sin(a));
		float lo = -1.0;          // sine of the roof line so far
		float flo = -0.7853982;   // (angle + sin * cos) / 2 there
		float t = 0.0;
		float dt = p.first;
		vec2 before = at;
		for (int i = 0; i < STEPS; i++) {
			t += dt;
			dt *= p.growth;
			vec2 q = at + dir * t;
			vec4 m = map_at(q);
			float hq = m.r * 255.0;
			float s = (hq - y) / sqrt((hq - y) * (hq - y) + t * t);
			if (s > lo) {
				float fs = 0.5 * (asin(s) + s * sqrt(max(1.0 - s * s, 0.0)));
				vec4 part = vec4(dir.x * (fs - flo), 0.5 * (s * s - lo * lo), dir.y * (fs - flo), 0.5 * (s - lo));
				// What is there: a wall, or the ground?
				float mid = 0.5 * (s + lo);
				float ym = y + t * mid / sqrt(max(1.0 - mid * mid, 0.01));
				vec3 face = vec3(0.0, 1.0, 0.0);
				vec2 front = q;
				if (hq > 1.0 && ym < hq - 0.3 && ym > 0.0) {
					bool across = height_at(vec2(before.x, q.y)) < hq - 0.5;
					face = across ? vec3(-sign(dir.x), 0.0, 0.0) : vec3(0.0, 0.0, -sign(dir.y));
					front = before;
				}
				vec3 color = m.gba * m.gba;
				float albedo = dot(color, vec3(0.3, 0.5, 0.2)) * (hq > 1.0 ? 0.8 : 1.0);
				bool in_sun = textureLod(shade_map, front / p.map_size, 0.0).r < max(ym, 0.0) + 0.7;
				float lit = in_sun ? max(dot(face, p.sun.xyz), 0.0) : 0.0;
				sun += part * albedo * (lit + 0.05) * p.sun.w;
				sky += part * albedo * 0.45;
				lo = s;
				flo = fs;
			}
			before = q;
		}
		sky += vec4(dir.x * (0.7853982 - flo), 0.5 * (1.0 - lo * lo), dir.y * (0.7853982 - flo), 0.5 * (1.0 - lo));
	}
	// Averages over the sphere, the direction doubled: light on a surface = a + dot(rgb, normal).
	imageStore(sky_out, texel, sky / float(DIRECTIONS));
	imageStore(sun_out, texel, sun / float(DIRECTIONS));
}
